// The player's land on the map: fog over everything else, and the tiles next door that are for
// sale. The fog only covers the ground, so the other layers leave out what stands on closed land.
import type { GeoJSONSource, GeoJSONSourceSpecification, Map as MlMap } from "maplibre-gl";
import { GRID, tileBounds, tileCentre, type Bounds, type TileId } from "@/game/grid";
import type { CityData } from "@/game/data";
import { DAY } from "./dayLayer";

export interface TileForSale {
  id: TileId;
  label: string;
  affordable: boolean;
}

type LL = [number, number];
const ring = ({ w, s, e, n }: Bounds): LL[] => [
  [w, s],
  [e, s],
  [e, n],
  [w, n],
  [w, s],
];
const area = (b: Bounds, properties: Record<string, unknown> = {}) => ({
  type: "Feature",
  properties,
  geometry: { type: "Polygon", coordinates: [ring(b)] },
});
const fc = (features: unknown[]) => ({ type: "FeatureCollection", features }) as never;
const FAR = 0.5; // degrees of fog around the grid

const grid: Bounds = {
  w: tileBounds(`${GRID.west}_0`).w,
  s: tileBounds(`0_${GRID.south}`).s,
  e: tileBounds(`${GRID.east}_0`).e,
  n: tileBounds(`0_${GRID.north}`).n,
};

const VEIL = 0.3; // over land that is shown but not the player's

/**
 * Fog everywhere but on the given tiles, as one strip per run of closed tiles in a row. Tiles in
 * `veiled` get only a thin veil.
 */
function fogAround(clear: ReadonlySet<TileId>, veiled: ReadonlySet<TileId> = new Set()) {
  const { w, s, e, n } = grid;
  const out = [
    area({ w: w - FAR, e: e + FAR, s: s - FAR, n: s }, { o: 1 }),
    area({ w: w - FAR, e: e + FAR, s: n, n: n + FAR }, { o: 1 }),
    area({ w: w - FAR, e: w, s, n }, { o: 1 }),
    area({ w: e, e: e + FAR, s, n }, { o: 1 }),
  ];
  for (let row = GRID.south; row <= GRID.north; row++) {
    const fogOn = (col: number) => {
      const id = `${col}_${row}`;
      return col > GRID.east || clear.has(id) ? 0 : veiled.has(id) ? VEIL : 1;
    };
    let from = GRID.west;
    for (let col = GRID.west + 1; col <= GRID.east + 1; col++) {
      const o = fogOn(from);
      if (col <= GRID.east && fogOn(col) === o) continue;
      if (o) {
        const first = tileBounds(`${from}_${row}`);
        out.push(area({ ...first, e: tileBounds(`${col - 1}_${row}`).e }, { o }));
      }
      from = col;
    }
  }
  return fc(out);
}

/** The part of the map the player can move around in: their land, what is for sale, and a margin. */
export function landBounds(tiles: Iterable<TileId>): [LL, LL] {
  let [w, s, e, n] = [Infinity, Infinity, -Infinity, -Infinity];
  for (const id of tiles) {
    const b = tileBounds(id);
    [w, s, e, n] = [Math.min(w, b.w), Math.min(s, b.s), Math.max(e, b.e), Math.max(n, b.n)];
  }
  const mx = 0.004;
  const my = 0.0025;
  return [
    [w - mx, s - my],
    [e + mx, n + my],
  ];
}

const EDGE_LON = 0.0008; // about 55 m
const EDGE_LAT = 0.0005;
/** On open land or just past its edge: the railway runs along one, and half a train looks broken. */
export const nearOpen =
  (isOpen: (c: LL) => boolean) =>
  ([x, y]: LL): boolean =>
    [-1, 0, 1].some((i) => [-1, 0, 1].some((j) => isOpen([x + i * EDGE_LON, y + j * EDGE_LAT])));

/** Road names on open land only: each road is cut into the stretches that lie there. */
export function openRoadNames(roads: CityData["roads"], isOpen: (c: LL) => boolean): unknown[] {
  const out: unknown[] = [];
  for (const r of roads) {
    if (!r.name) continue;
    let run: LL[] = [];
    const end = () => {
      if (run.length > 1)
        out.push({
          type: "Feature",
          properties: { n: r.name },
          geometry: { type: "LineString", coordinates: run },
        });
      run = [];
    };
    for (const c of r.line) {
      if (isOpen(c)) run.push(c);
      else end();
    }
    end();
  }
  return out;
}

/** Sources and layers for the fog, to go into the map's style. */
export const landSources: Record<string, GeoJSONSourceSpecification> = {
  fog: { type: "geojson", data: fogAround(new Set()) },
  "tiles-for-sale": { type: "geojson", data: fc([]) },
  "tile-prices": { type: "geojson", data: fc([]) },
};
export const fogLayers = [
  // Without antialiasing, or the strips show hairlines where they meet.
  {
    id: "fog",
    type: "fill",
    source: "fog",
    paint: { "fill-color": DAY.fog, "fill-opacity": ["get", "o"], "fill-antialias": false },
  },
  {
    id: "tiles-for-sale",
    type: "fill",
    source: "tiles-for-sale",
    paint: { "fill-color": DAY.fog, "fill-opacity": ["get", "o"], "fill-antialias": false },
  },
  {
    id: "tiles-for-sale-line",
    type: "line",
    source: "tiles-for-sale",
    paint: { "line-color": DAY.fogLine, "line-width": 1.5, "line-dasharray": [4, 3] },
  },
];
export const priceLayer = {
  id: "tile-prices",
  type: "symbol",
  source: "tile-prices",
  layout: {
    "text-field": ["get", "label"],
    "text-font": ["Noto Sans Regular"],
    "text-size": ["interpolate", ["linear"], ["zoom"], 13, 10, 17, 16],
    "text-line-height": 1.35,
    "text-allow-overlap": true,
    "text-ignore-placement": true,
  },
  paint: {
    "text-color": DAY.ink,
    "text-halo-color": DAY.fog,
    "text-halo-width": 2,
    "text-opacity": ["case", ["get", "affordable"], 1, 0.75],
  },
};

/** `shown` holds the tiles to show although they are not the player's. */
export function showLand(
  map: MlMap,
  tiles: ReadonlySet<TileId>,
  sale: TileForSale[],
  shown: ReadonlySet<TileId>,
): void {
  const set = (id: string, data: never) =>
    (map.getSource(id) as GeoJSONSource | undefined)?.setData(data);
  set("fog", fogAround(new Set([...tiles, ...sale.map((t) => t.id)]), shown));
  set(
    "tiles-for-sale",
    fc(sale.map((t) => area(tileBounds(t.id), { o: shown.has(t.id) ? VEIL : 0.86 }))),
  );
  showPrices(map, sale);
}

export function showPrices(map: MlMap, sale: TileForSale[]): void {
  const features = sale.map(({ id, label, affordable }) => ({
    type: "Feature",
    properties: { label, affordable },
    geometry: { type: "Point", coordinates: tileCentre(id) },
  }));
  (map.getSource("tile-prices") as GeoJSONSource | undefined)?.setData(fc(features));
}
