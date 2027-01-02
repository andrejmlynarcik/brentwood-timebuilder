import { forwardRef, memo, useEffect, useImperativeHandle, useMemo, useRef, useState } from "react";
import type { CameraOptions, GeoJSONSource, Map as MlMap, Marker } from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import workerUrl from "maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url";
import { BRIDGES, onGround } from "@/game/bridges";
import { CITY } from "@/game/city";
import { vehiclesOut } from "@/game/economy";
import { loadTransport, loadUnderground, type CityData } from "@/game/data";
import { RANK_AT, RANK_TILE, type Taxis } from "@/game/taxis";
import { isRoofed, loadFlyovers, setFlyovers } from "@/game/flyovers";
import { tileBounds, tileIdAt, type TileId } from "@/game/grid";
import { PLACED_LANDMARKS, landmarkById } from "@/game/landmarks";
import { LANE_M, laneSigns, laneStreets } from "@/game/cycling";
import type { HiddenPlace } from "@/game/hidden";
import type { Found } from "@/game/search";
import type { DrawnPlot } from "@/game/rules";
import { carParksIn, loadCarParks, type CarParkFile, type CarParks } from "@/game/carParks";
import { lampsIn } from "@/game/lamps";
import { unpackTile } from "@/game/packTile";
import { previewLand } from "@/game/previewLand";
import { pickGround, pickTiles, tilesAtZoom, type TileData } from "@/game/tileLoader";
import { GLB_PLOT_ALIASES, LAST_TOWN_ID, glbModelFor } from "@/game/glbModels";
import { tapParts } from "./houses/build";
import type { HouseLayer } from "./houses/houseLayer";
import { TRAM } from "@/game/traffic";
import type { Bus } from "@/game/buses";
import type { BridgeLayer } from "./bridgeLayer";
import type { FlyoverLayer } from "./flyoverLayer";
import type { RoadLayer } from "./roadLayer";
import type { GlbLayer } from "./glbLayer";
import { addStreet, type StreetLife } from "./streetLayer";
import type { TrainLife } from "./trainLayer";
import { DAY as C, startDaylight, type Daylight } from "./dayLayer";
import { litOf, nightOf } from "./colour";
import { landInView } from "./groundView";
import { startRideCamera, type RideCamera } from "./rideCamera";
import {
  fogLayers,
  landBounds,
  landSources,
  nearOpen,
  openRoadNames,
  priceLayer,
  showLand,
  showPrices,
  type TileForSale,
} from "./landLayer";

export interface CityMapHandle {
  /** Flies to a place, in so many milliseconds or as long as the distance asks for. */
  focus: (c: [number, number], zoom?: number, ms?: number) => void;
  /** Where the map is looking now. */
  centre: () => [number, number] | null;
  /** Leave a building interior if the player is in one. */
  leaveInterior: () => void;
  /** Puts the player in the driver's seat of a bus, trolleybus or tram, or lets them off. */
  ride: (bus: Bus | null) => void;
  /** Turns the passenger's head back to the road. */
  lookAhead: () => void;
}

/** What a passenger is told. */
export interface RideView {
  bus: Bus;
  nextStop: string | undefined;
  /** Between two stretches of land that are shown. */
  away: boolean;
  /** In a tunnel, where there is nothing to see. */
  dark: boolean;
  /** Not looking at the road. */
  turned: boolean;
}

interface Props {
  data: CityData;
  built: ReadonlySet<number>;
  /** The player's land. Nothing outside it is drawn, unless all land is shown. */
  tiles: ReadonlySet<TileId>;
  /** Shows the land that isn't the player's too, to look at only. */
  showAll: boolean;
  /** Tiles next door that can be bought. */
  forSale: TileForSale[];
  /** How many buses the player has bought for each route, and how many trains. */
  buses: Record<string, number>;
  trains: number;
  taxis: Taxis;
  /** The player's tiles with cycle lanes. */
  lanes: ReadonlySet<TileId>;
  /** Garbage left in the streets, 0 to 1. */
  litter: number;
  /** The surprises, which stand on their own ground whatever is built. */
  hidden: HiddenPlace[];
  onHiddenTap: (place: HiddenPlace) => void;
  onTap: (plotId: number) => void;
  onTileTap: (id: TileId) => void;
  /** A landmark on land that is not the player's. */
  onFarLandmark: (landmarkId: string) => void;
  onRankTap: () => void;
  onBusTap: (bus: Bus) => void;
  /** Called when something changes for the passenger, and with null when the ride is over. */
  onRide: (ride: RideView | null) => void;
  /** Game days played so far, read every frame for the time of day. */
  getClock: () => number;
  /** Called when the player enters or leaves a building interior (plot id, or null outside). */
  onInteriorChange?: (plotId: number | null) => void;
  /** A search result to put a pin on. A street is painted along its length as well. */
  found: Found | null;
}

const GESTURES = [
  "dragPan",
  "dragRotate",
  "scrollZoom",
  "touchZoomRotate",
  "touchPitch",
  "doubleClickZoom",
  "boxZoom",
  "keyboard",
] as const;
const BREATH_MS = 120; // between two jobs of redrawing during a ride
const UNDERGROUND_M = -1; // a road this low is in a cutting or a tunnel

const isBuilt = ["boolean", ["feature-state", "built"], false];
const roadWidth = (m: number) => [
  "interpolate",
  ["exponential", 2],
  ["zoom"],
  13,
  m * 0.12,
  19,
  m * 7.5,
];

/** A street that was searched for: the same by day and night, and like nothing else on the map. */
const FOUND_COLOUR = "#e0672f";

/** A metre on the ground, in the units of roadWidth(). */
const UNITS_PER_M = 1.44;
const ROAD_UNITS = [10, 7, 4]; // width of each class of road

/** A white bicycle, painted taller than it is so that it looks right to riders. */
function bicycle(): ImageData | null {
  const c = document.createElement("canvas");
  c.width = 64;
  c.height = 88;
  const g = c.getContext("2d");
  if (!g) return null;
  g.scale(1, 2);
  g.strokeStyle = "#ffffff";
  g.lineWidth = 5;
  g.lineCap = "round";
  g.lineJoin = "round";
  for (const x of [15, 49]) {
    g.beginPath();
    g.arc(x, 28, 11, 0, 2 * Math.PI);
    g.stroke();
  }
  g.beginPath();
  for (const [x, y] of [
    [15, 28],
    [25, 12],
    [43, 12],
    [31, 28],
    [15, 28],
  ] as const)
    g.lineTo(x, y);
  g.moveTo(49, 28);
  g.lineTo(42, 6);
  g.lineTo(48, 6);
  g.moveTo(31, 28);
  g.lineTo(23, 7);
  g.moveTo(19, 7);
  g.lineTo(27, 7);
  g.stroke();
  return g.getImageData(0, 0, c.width, c.height);
}
/** Hidden houses share the model layer with the plots, so their numbers are below zero. */
const hiddenKey = (h: HiddenPlace) => -1 - h.key;

// The map library is a separate download; on a flaky connection it can fail once,
// so try a few times before giving up.
async function loadMapLibrary() {
  for (let attempt = 0; ; attempt++) {
    try {
      return await import("maplibre-gl");
    } catch (err) {
      if (attempt >= 2) throw err;
      await new Promise((r) => setTimeout(r, 800 * (attempt + 1)));
    }
  }
}

const CityMap = forwardRef<CityMapHandle, Props>(function CityMap(
  {
    data,
    built,
    tiles,
    showAll,
    forSale,
    buses: bought,
    trains,
    taxis,
    lanes,
    litter,
    hidden,
    onHiddenTap,
    onTap,
    onTileTap,
    onFarLandmark,
    onRankTap,
    onBusTap,
    onRide,
    getClock,
    onInteriorChange,
    found,
  },
  ref,
) {
  const el = useRef<HTMLDivElement>(null);
  const sky = useRef<HTMLDivElement>(null);
  const mapRef = useRef<MlMap | null>(null);
  const markers = useRef(new Map<number, Marker>());
  const rankPin = useRef<Marker | null>(null);
  const applied = useRef(new Set<number>());
  const glbRef = useRef<GlbLayer | null>(null);
  const darkRef = useRef(0);
  // The map is made once: tiles loaded later reach it through this ref and redrawLand.
  const dataRef = useRef(data);
  dataRef.current = data;
  const builtRef = useRef(built);
  builtRef.current = built;
  const tapRef = useRef(onTap);
  tapRef.current = onTap;
  const hiddenRef = useRef(hidden);
  hiddenRef.current = hidden;
  const hiddenTapRef = useRef(onHiddenTap);
  hiddenTapRef.current = onHiddenTap;
  const rankTapRef = useRef(onRankTap);
  rankTapRef.current = onRankTap;
  const busTapRef = useRef(onBusTap);
  busTapRef.current = onBusTap;
  const onRideRef = useRef(onRide);
  onRideRef.current = onRide;
  const rideRef = useRef<RideCamera | null>(null);
  const lookRef = useRef<() => (() => void)[]>(() => []);
  const tileTapRef = useRef(onTileTap);
  tileTapRef.current = onTileTap;
  const farLandmarkRef = useRef(onFarLandmark);
  farLandmarkRef.current = onFarLandmark;
  /** The tiles to draw: the player's, or every one there is. */
  const allTiles = useMemo(() => new Set(data.tiles.keys()), [data.tiles]);
  const shown: ReadonlySet<TileId> = showAll ? allTiles : tiles;
  const buses = useMemo(() => vehiclesOut(bought, shown), [bought, shown]);
  const landRef = useRef({ tiles, shown, forSale });
  landRef.current = { tiles, shown, forSale };
  /** Where the player was looking when all land was shown, to go back to. */
  const viewBefore = useRef<CameraOptions | null>(null);
  const fleetRef = useRef({ buses, trains, taxis, litter });
  fleetRef.current = { buses, trains, taxis, litter };
  const lifeRef = useRef<{ street: StreetLife | null; trains: TrainLife | null }>({
    street: null,
    trains: null,
  });
  const lanesRef = useRef(lanes);
  lanesRef.current = lanes;
  const redrawLanes = useRef<() => void>(() => {});
  const redrawLand = useRef<() => void>(() => {});
  const syncBuilt = useRef<() => void>(() => {});
  const interiorRef = useRef<number | null>(null);
  const hiddenLabels = useRef<string[]>([]);
  const onInteriorRef = useRef(onInteriorChange);
  onInteriorRef.current = onInteriorChange;
  const [ready, setReady] = useState(false);
  const [failed, setFailed] = useState(false);

  /** Locks the map's gestures and hides its labels and pins, for a view of another kind. */
  const coverMap = (m: MlMap) => {
    for (const g of GESTURES) m[g].disable();
    const labels = (m.getStyle()?.layers ?? [])
      .filter((l) => l.type === "symbol" && l.layout?.visibility !== "none")
      .map((l) => l.id);
    hiddenLabels.current = labels;
    for (const id of labels) m.setLayoutProperty(id, "visibility", "none");
    m.getContainer().dataset["covered"] = "";
  };
  const uncoverMap = (m: MlMap) => {
    for (const g of GESTURES) m[g].enable();
    for (const id of hiddenLabels.current) m.setLayoutProperty(id, "visibility", "visible");
    hiddenLabels.current = [];
    delete m.getContainer().dataset["covered"];
  };

  /** Starts a ride, or ends the one going on. */
  const ride = (bus: Bus | null) => {
    const m = mapRef.current;
    const { street } = lifeRef.current;
    if (!m || !street || interiorRef.current !== null) return;
    if (rideRef.current) {
      const camera = rideRef.current;
      rideRef.current = null;
      street.ride(null);
      uncoverMap(m);
      camera.stop();
      onRideRef.current(null);
    }
    if (!bus) return;
    let view: RideView = { bus, nextStop: undefined, away: false, dark: false, turned: false };
    const tell = (news: Partial<RideView>) => {
      const next = { ...view, ...news };
      const keys = Object.keys(news) as (keyof RideView)[];
      if (keys.every((k) => view[k] === next[k])) return;
      view = next;
      onRideRef.current(view);
    };
    coverMap(m);
    const todo: (() => void)[] = [];
    let jobs: ReturnType<typeof setTimeout> | undefined;
    const camera: RideCamera = startRideCamera(
      m,
      () => {
        // The jobs are spread out, so that the ride does not stand still for all of them at once.
        clearTimeout(jobs);
        todo.push(...lookRef.current());
        const work = () => {
          if (rideRef.current !== camera) return;
          todo.shift()?.();
          if (todo.length) jobs = setTimeout(work, BREATH_MS);
        };
        work();
      },
      (turned) => tell({ turned }),
    );
    rideRef.current = camera;
    camera.setDarkness(darkRef.current);
    street.ride(bus, {
      looksBack: camera.looksBack,
      onGone: () => ride(null),
      follow: (nose, seconds, nextStop) => {
        if (!nose) return tell({ away: true });
        camera.follow(nose, seconds);
        tell({ away: false, dark: nose.z < UNDERGROUND_M && isRoofed(nose.c), nextStop });
      },
    });
    onRideRef.current(view);
  };

  /** Swap between the map view and a building interior; locks map gestures while inside. */
  const leaveInterior = useRef<() => void>(() => {});
  leaveInterior.current = () => {
    const glb = glbRef.current;
    if (!glb || interiorRef.current === null) return;
    glb.exit();
    interiorRef.current = null;
    const m = mapRef.current;
    if (m) {
      uncoverMap(m);
      const cv = m.getCanvas();
      cv.style.cursor = "";
      m.triggerRepaint();
    }
    onInteriorRef.current?.(null);
  };
  const enterInterior = useRef<(plotId: number) => void>(() => {});
  enterInterior.current = (plotId) => {
    const glb = glbRef.current;
    const m = mapRef.current;
    if (!glb || !m) return;
    if (!glb.enter(plotId)) return;
    interiorRef.current = plotId;
    coverMap(m); // the interior is a full-screen three.js view
    const cv = m.getCanvas();
    cv.style.cursor = "";
    m.triggerRepaint();
    onInteriorRef.current?.(plotId);
  };

  useImperativeHandle(ref, () => ({
    focus: (c, zoom = 17.6, ms) =>
      mapRef.current?.flyTo({ center: c, zoom, speed: 1.4, ...(ms ? { duration: ms } : {}) }),
    centre: () => {
      const c = mapRef.current?.getCenter();
      return c ? [c.lng, c.lat] : null;
    },
    leaveInterior: () => leaveInterior.current(),
    ride,
    lookAhead: () => rideRef.current?.lookAhead(),
  }));

  useEffect(() => {
    let cancelled = false;
    let map: MlMap | null = null;
    let street: StreetLife | null = null;
    let trains: TrainLife | null = null;
    let day: Daylight | null = null;
    let houses: HouseLayer | null = null;
    let bridges: BridgeLayer | null = null;
    let flyovers: FlyoverLayer | null = null;
    let roads: RoadLayer | null = null;
    setFlyovers(null); // roads lie flat until the layer that draws the others is there
    let lit = 0;
    const data = dataRef.current; // the old town, which never changes
    void loadMapLibrary().then(
      (ml) => {
        if (cancelled || !el.current) return;
        ml.setWorkerUrl(workerUrl);
        const poly = (g: [number, number][]) => ({ type: "Polygon" as const, coordinates: [g] });
        // Plots with a hand-made GLB keep only a low plinth in the extrusion layer, so they
        // stay tappable while three.js draws the model itself.
        const glbModels = data.oldPlots.flatMap((p) => {
          const model = glbModelFor(p);
          return model ? [{ plotId: p.id, model }] : [];
        });
        const glbPlots = new Set(glbModels.map((m) => m.plotId));
        /** Plots on tiles loaded later can have a model too; they join the list when drawn. */
        const hasGlb = (p: DrawnPlot): boolean => {
          if (glbPlots.has(p.id)) return true;
          // A plot covered by another plot's GLB (the other half of 8-10 Moorgate) gets the low
          // plinth and no ordinary building, so the GLB's entrance is visible and clickable.
          if (GLB_PLOT_ALIASES[p.id] !== undefined) {
            glbPlots.add(p.id);
            return true;
          }
          const model = p.id > LAST_TOWN_ID ? glbModelFor(p) : undefined;
          if (!model) return false;
          glbPlots.add(p.id);
          glbModels.push({ plotId: p.id, model });
          glbRef.current?.add([{ plotId: p.id, model }]);
          glbRef.current?.setVisible(p.id, isStanding(p));
          return true;
        };
        const plinth = (p: DrawnPlot) => ({
          ring: p.g,
          b: 0,
          // The ground under a petrol station's canopy, so that its pumps don't sink in.
          // The water round a boat is kept as low, and the colour of a shadow on the river.
          t: p.boat ? 0.02 : p.fuel ? 0.12 : 0.6,
          col: p.fuel ? "#b8b6ac" : p.boat ? "#8db4c9" : "#cfc6b0",
          body: 1 as const,
        });
        // houseLayer.ts draws every other building. This layer holds plain solids hidden inside
        // them: they catch taps, and one feature-state write per plot raises them.
        const isOpen = (c: [number, number]) => {
          const id = tileIdAt(c);
          return id !== null && landRef.current.tiles.has(id);
        };
        const isShown = (c: [number, number]) => {
          const id = tileIdAt(c);
          return id !== null && landRef.current.shown.has(id);
        };
        /** Finished by the player, or on land they are only looking at, which is shown finished. */
        const isStanding = (p: DrawnPlot) =>
          builtRef.current.has(p.id) || (!isOpen(p.c) && isShown(p.c));
        const isForSale = (c: [number, number]) => {
          const id = tileIdAt(c);
          return landRef.current.forSale.some((t) => t.id === id);
        };
        const featuresOf = (p: DrawnPlot): unknown[] =>
          p.k === "park"
            ? [
                {
                  type: "Feature" as const,
                  id: p.id,
                  properties: { k: p.k, w: p.w ?? 0, body: 1 },
                  geometry: poly(p.g),
                },
              ]
            : (hasGlb(p) ? [plinth(p)] : tapParts(p)).map((m) => ({
                type: "Feature" as const,
                id: p.id,
                properties: {
                  k: p.k,
                  b: m.b,
                  t: m.t,
                  col: m.col,
                  ncol: nightOf(m.col),
                  lcol: litOf(m.col),
                  body: m.body,
                },
                geometry: poly(m.ring),
              }));
        const fc = (features: unknown[]) => ({ type: "FeatureCollection", features }) as never;
        const oldPlots = new Map<TileId, DrawnPlot[]>();
        for (const p of data.oldPlots) {
          if (p.id > LAST_TOWN_ID) continue;
          const id = tileIdAt(p.c);
          if (id) oldPlots.set(id, [...(oldPlots.get(id) ?? []), p]);
        }
        /** Tiles that are only being looked at. */
        const preview = previewLand(() => {
          if (cancelled) return;
          drawGround();
          drawNear();
        });
        const loadPreview = () => {
          const { shown, tiles } = landRef.current;
          const looking = shown === tiles ? [] : [...ground, ...near];
          preview.want(looking.filter((id) => !dataRef.current.land.has(id)));
        };
        /** Those of these tiles that have loaded. A tile can be bought before it has arrived. */
        const unpacked = new Map<TileId, TileData>(); // the drawn ones only
        const landOf = (ids: Iterable<TileId>): TileData[] =>
          [...ids].flatMap((id) => {
            const packed = dataRef.current.land.get(id) ?? preview.get(id);
            if (!packed) return [];
            const tile = unpacked.get(id) ?? {
              ...unpackTile(packed),
              lamps: lampsIn(data.lamps, id),
            };
            unpacked.set(id, tile);
            return tile;
          });
        let carParks: CarParkFile = {};
        const bayed = new Map<TileId, CarParks>(); // the drawn ones only
        const carParksOf = (id: TileId): CarParks => {
          const held = bayed.get(id) ?? carParksIn(carParks, id);
          bayed.set(id, held);
          return held;
        };
        const plotsOf = (id: TileId): DrawnPlot[] => [
          ...(oldPlots.get(id) ?? []),
          ...landOf([id]).flatMap((t) => t.plots),
        ];
        // Green space, roads and water are drawn on the open land in view and a margin round it,
        // but buildings only on the tiles nearest the middle, because they are most of the work
        // for a phone.
        const START = CITY.centre;
        const START_ZOOM = 16.4;
        let near = new Set<TileId>();
        const lookNear = (): boolean => {
          const c = map?.getCenter();
          const at: [number, number] = c ? [c.lng, c.lat] : START;
          const max = tilesAtZoom(map?.getZoom() ?? START_ZOOM);
          const now = pickTiles(landRef.current.shown, at, near, max);
          const same = now.length === near.size && now.every((id) => near.has(id));
          near = new Set(now);
          return !same;
        };
        let ground = new Set<TileId>();
        /** Picks the tiles to draw the ground of. True if they changed. */
        const lookGround = (afresh = false): boolean => {
          const v = map && landInView(map);
          const view = v
            ? { w: v.getWest(), s: v.getSouth(), e: v.getEast(), n: v.getNorth() }
            : tileBounds(tileIdAt(START) ?? CITY.startTiles[0] ?? "");
          const now = pickGround(landRef.current.shown, view, afresh ? new Set() : ground);
          if (now) ground = now;
          for (const id of unpacked.keys())
            if (!ground.has(id) && !near.has(id)) unpacked.delete(id);
          for (const id of bayed.keys()) if (!ground.has(id) && !near.has(id)) bayed.delete(id);
          return now !== null;
        };
        lookNear();
        lookGround();
        const buildingsOf = new Map<TileId, { size: number; features: unknown[] }>();
        const tileBuildings = (id: TileId): unknown[] => {
          const plots = plotsOf(id);
          const held = buildingsOf.get(id);
          if (held?.size === plots.length) return held.features;
          const features = plots.filter((p) => p.k !== "park").flatMap(featuresOf);
          buildingsOf.set(id, { size: plots.length, features });
          return features;
        };
        /** Hands the drawn tiles to the layer that draws ordinary buildings. */
        const showHouses = () =>
          houses?.show(
            [...near].map((id) => {
              const size = plotsOf(id).length;
              return {
                id,
                size,
                load: () => {
                  const b = tileBounds(id);
                  const by = ([x, y]: [number, number]) =>
                    x > b.w - 0.001 && x < b.e + 0.001 && y > b.s - 0.0007 && y < b.n + 0.0007;
                  return {
                    plots: plotsOf(id),
                    roads: [
                      ...data.roads
                        .filter((r) => r.cls < 3 && r.line.some(by))
                        .map((r) => ({ line: r.line, named: !!r.name })),
                      ...landOf([id]).flatMap((t) =>
                        t.roads.flatMap(([c, line, n]) => (c < 3 ? [{ line, named: !!n }] : [])),
                      ),
                    ],
                  };
                },
              };
            }),
          );
        const plotFeatures = () => {
          for (const id of buildingsOf.keys()) if (!near.has(id)) buildingsOf.delete(id);
          const parks = [...ground]
            .flatMap(plotsOf)
            .filter((p) => p.k === "park")
            .flatMap(featuresOf);
          return [...parks, ...[...near].flatMap(tileBuildings)];
        };
        const line = (coordinates: [number, number][], properties: object = {}) => ({
          type: "Feature",
          properties,
          geometry: { type: "LineString", coordinates },
        });
        const roadNames = () =>
          fc([
            ...openRoadNames(data.roads, isShown),
            ...landOf(near).flatMap((t) =>
              t.roads.flatMap(([, l, n]) => (n ? [line(l, { n })] : [])),
            ),
          ]);
        const open = () => landOf(ground);
        const waterFeatures = () =>
          fc(
            [...data.water, ...open().flatMap((t) => t.water)].map((g) => ({
              type: "Feature",
              properties: {},
              geometry: poly(g),
            })),
          );
        type Drawn = [cls: number, line: [number, number][]];
        const roadsOf = (tiles: TileData[]) =>
          tiles.flatMap((t) => t.roads.map(([c, l]): Drawn => [c, l]));
        const roadFeatures = () =>
          fc(
            [...data.roads.map((r): Drawn => [r.cls, r.line]), ...roadsOf(open())].flatMap(
              ([c, l]) => (c > 2 ? [l] : onGround(l, c)).map((part) => line(part, { c })),
            ),
          );
        /** The lanes on the ground drawn now, and the bicycles painted on those near the view. */
        const laneFeatures = () => {
          const streets = (id: TileId) =>
            lanesRef.current.has(id)
              ? laneStreets(dataRef.current, id).flatMap((s) =>
                  onGround(s.line, s.cls).map((part) => ({ ...s, line: part })),
                )
              : [];
          return fc([
            ...[...ground].flatMap(streets).map((s) => line(s.line, { c: s.cls })),
            ...[...near].flatMap((id) =>
              laneSigns(streets(id)).map(({ c, turn }) => ({
                type: "Feature",
                properties: { turn },
                geometry: { type: "Point", coordinates: c },
              })),
            ),
          ]);
        };
        const carParkFeatures = () =>
          fc(
            [...ground]
              .flatMap((id) => carParksOf(id).areas)
              .map((g) => ({ type: "Feature", properties: {}, geometry: poly(g) })),
          );
        const bayFeatures = () =>
          fc(
            [...near].map((id) => ({
              type: "Feature",
              properties: {},
              geometry: { type: "MultiLineString", coordinates: carParksOf(id).lines },
            })),
          );
        /** Bays kept for reserved parking: a yellow box on the tarmac and its lettering along the bay. */
        const reservedFeatures = () => {
          const kept = [...near].flatMap((id) => carParksOf(id).reserved);
          return fc([
            ...kept.map((r) => ({ type: "Feature", properties: {}, geometry: poly(r.box) })),
            ...kept.map((r) => line(r.line, { t: r.label })),
          ]);
        };
        const railFeatures = () =>
          fc(
            [...data.rail, ...open().flatMap((t) => t.rail.flatMap((l) => onGround(l, TRAM)))].map(
              (l) => line(l),
            ),
          );

        map = new ml.Map({
          container: el.current,
          center: START,
          zoom: START_ZOOM,
          pitch: 52,
          bearing: -18,
          minZoom: 13.6,
          // 22.5 zooms to about 2 cm a pixel, so a car can be looked at as if from a metre away.
          maxZoom: 22.5,
          // 85 degrees lets the camera drop almost to ground level and look along the street.
          maxPitch: 85,
          maxBounds: landBounds([
            ...landRef.current.tiles,
            ...landRef.current.forSale.map((t) => t.id),
          ]),
          // Credits live on the Credits screen in Game.tsx: MapLibre's own box covers a phone screen.
          attributionControl: false,
          style: {
            version: 8,
            glyphs: "https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf",
            sources: {
              ...landSources,
              "road-names": { type: "geojson", data: roadNames() },
              plots: { type: "geojson", data: fc(plotFeatures()) },
              water: { type: "geojson", data: waterFeatures() },
              roads: { type: "geojson", data: roadFeatures() },
              rail: { type: "geojson", data: railFeatures() },
              lanes: { type: "geojson", data: laneFeatures() },
              "car-parks": { type: "geojson", data: carParkFeatures() },
              "car-park-bays": { type: "geojson", data: bayFeatures() },
              "reserved-bays": { type: "geojson", data: reservedFeatures() },
            },
            layers: [
              { id: "bg", type: "background", paint: { "background-color": C.paper } },
              {
                id: "parks",
                type: "fill",
                source: "plots",
                filter: ["==", ["get", "k"], "park"],
                paint: {
                  "fill-color": [
                    "case",
                    isBuilt,
                    ["case", ["==", ["get", "w"], 1], C.wood, C.park],
                    C.parkEmpty,
                  ],
                  "fill-outline-color": C.plotLine,
                },
              },
              { id: "water", type: "fill", source: "water", paint: { "fill-color": C.water } },
              {
                id: "car-parks",
                type: "fill",
                source: "car-parks",
                paint: { "fill-color": C.carPark },
              },
              {
                id: "car-park-bays",
                type: "line",
                source: "car-park-bays",
                minzoom: 16,
                paint: { "line-color": C.bay, "line-width": roadWidth(0.12 * UNITS_PER_M) },
              },
              {
                id: "reserved-bays-paint",
                type: "fill",
                source: "reserved-bays",
                minzoom: 16,
                filter: ["==", ["geometry-type"], "Polygon"],
                paint: {
                  "fill-color": "#e6bf3c",
                  "fill-opacity": 0.6,
                  "fill-outline-color": "#a97c12",
                },
              },
              {
                id: "reserved-bays-name",
                type: "symbol",
                source: "reserved-bays",
                minzoom: 16.2,
                filter: ["==", ["geometry-type"], "LineString"],
                layout: {
                  "symbol-placement": "line",
                  "text-field": ["get", "t"],
                  "text-font": ["Noto Sans Regular"],
                  "text-size": ["interpolate", ["linear"], ["zoom"], 16.2, 6, 19.5, 11],
                  "text-letter-spacing": 0.1,
                },
                paint: {
                  "text-color": "#6d5208",
                  "text-halo-color": "#f0d77a",
                  "text-halo-width": 1,
                },
              },
              {
                id: "paths",
                type: "line",
                source: "roads",
                filter: ["==", ["get", "c"], 3],
                minzoom: 15,
                paint: { "line-color": C.path, "line-width": 1.2, "line-dasharray": [2, 2] },
              },
              // Cycle lanes lie under the roads, so only their outer edges show, and any road that
              // crosses one covers it.
              ...["lane-edges", "lanes"].flatMap((id, i) =>
                [2, 1, 0].map((cls) => ({
                  id: `${id}-${cls}`,
                  type: "line",
                  source: "lanes",
                  filter: ["==", ["get", "c"], cls],
                  layout: { "line-cap": "round", "line-join": "round" },
                  paint: {
                    "line-color": i ? C.lane : C.laneEdge,
                    "line-width": roadWidth(
                      (ROAD_UNITS[cls] ?? 4) + 2 * UNITS_PER_M * (LANE_M + (i ? 0 : 0.2)),
                    ),
                  },
                })),
              ),
              {
                id: "lane-signs",
                type: "symbol",
                source: "lanes",
                filter: ["has", "turn"],
                minzoom: 17,
                layout: {
                  "icon-image": "bicycle",
                  "icon-rotate": ["get", "turn"],
                  "icon-rotation-alignment": "map",
                  "icon-pitch-alignment": "map",
                  "icon-allow-overlap": true,
                  "icon-ignore-placement": true,
                  "icon-size": ["interpolate", ["exponential", 2], ["zoom"], 17, 0.05, 20, 0.4],
                },
              },
              ...[2, 1, 0].flatMap((cls) => {
                const m = ROAD_UNITS[cls] ?? 4;
                const filter = ["==", ["get", "c"], cls];
                const layout = { "line-cap": "round", "line-join": "round" };
                return [
                  {
                    id: `road-edge-${cls}`,
                    type: "line",
                    source: "roads",
                    filter,
                    layout,
                    paint: {
                      "line-color": C.roadEdge,
                      "line-width": roadWidth(m),
                      "line-gap-width": 0,
                    },
                  },
                  {
                    id: `road-${cls}`,
                    type: "line",
                    source: "roads",
                    filter,
                    layout,
                    paint: { "line-color": C.road, "line-width": roadWidth(m * 0.78) },
                  },
                ];
              }),
              {
                id: "rail",
                type: "line",
                source: "rail",
                paint: { "line-color": C.rail, "line-width": roadWidth(3) },
              },
              {
                id: "rail-ties",
                type: "line",
                source: "rail",
                paint: {
                  "line-color": C.ties,
                  "line-width": roadWidth(1.6),
                  "line-dasharray": [3, 3],
                },
              },
              {
                id: "found-street",
                type: "line",
                source: "road-names",
                filter: ["==", ["get", "n"], ""],
                layout: { "line-cap": "round", "line-join": "round" },
                paint: {
                  "line-color": FOUND_COLOUR,
                  "line-width": roadWidth(8),
                  "line-opacity": 0.75,
                },
              },
              ...fogLayers,
              {
                id: "buildings",
                type: "fill-extrusion",
                source: "plots",
                filter: ["!=", ["get", "k"], "park"],
                paint: {
                  "fill-extrusion-height": ["case", isBuilt, ["get", "t"], 0],
                  "fill-extrusion-base": ["case", isBuilt, ["get", "b"], 0],
                  "fill-extrusion-color": [
                    "case",
                    isBuilt,
                    ["get", "col"],
                    ["case", ["==", ["get", "k"], "landmark"], C.landmarkEmpty, C.plot],
                  ],
                  "fill-extrusion-vertical-gradient": true,
                },
              },
              {
                id: "plot-lines",
                type: "line",
                source: "plots",
                filter: ["all", ["!=", ["get", "k"], "park"], ["==", ["get", "body"], 1]],
                minzoom: 14.5,
                paint: {
                  "line-color": ["case", ["==", ["get", "k"], "landmark"], C.ink, C.plotLine],
                  "line-width": 1,
                  "line-dasharray": [2, 1.5],
                  "line-opacity": ["case", isBuilt, 0, 1],
                },
              },
              {
                id: "road-names",
                type: "symbol",
                source: "road-names",
                minzoom: 15,
                layout: {
                  "symbol-placement": "line",
                  "text-field": ["get", "n"],
                  "text-font": ["Noto Sans Regular"],
                  "text-size": 11,
                  "text-letter-spacing": 0.08,
                },
                paint: { "text-color": C.ink, "text-halo-color": C.paper, "text-halo-width": 1.5 },
              },
              priceLayer,
            ] as never,
          },
        });
        mapRef.current = map;
        map.touchPitch.enable();
        // Street names are drawn over the 3D buildings when the map is tilted, so they only show on
        // the flat map; on a tilted view (where they would float across facades) they are hidden.
        const showRoadNames = () => {
          if (!map?.getLayer("road-names")) return;
          map.setLayoutProperty("road-names", "visibility", map.getPitch() > 22 ? "none" : "visible");
        };
        map.on("pitch", showRoadNames);
        map.on("load", showRoadNames);
        map.on("styleimagemissing", ({ id }) => {
          const image = id === "bicycle" && bicycle();
          if (image && !map?.hasImage(id)) map?.addImage(id, image);
        });

        /** The hidden house under this pixel, unless a building drawn there stands before it. */
        const hiddenAt = (p: { x: number; y: number }, front: unknown): HiddenPlace | undefined => {
          const all = hiddenRef.current;
          const key = glbRef.current?.pickModel(
            p,
            all.map((h) => hiddenKey(h)),
            front === undefined ? 8 : 0,
          );
          const place = all.find((h) => hiddenKey(h) === key);
          const id = place && typeof front === "number" ? front : undefined;
          if (!map || !place || id === undefined || !applied.current.has(id)) return place;
          const plot = [...near].flatMap(plotsOf).find((q) => q.id === id);
          // Lower on the screen is nearer to the camera.
          return plot && map.project(plot.c).y > map.project(place.at).y ? undefined : place;
        };

        map.on("click", (e) => {
          if (!map || rideRef.current) return;
          // Interior mode: only the exit object responds; otherwise the click is swallowed.
          if (interiorRef.current !== null) {
            const it = glbRef.current?.pick(e.point);
            if (it?.kind === "exit") leaveInterior.current();
            return;
          }
          // Clicking a building's entrance (e.g. Sainsbury's) steps inside it.
          const it = glbRef.current?.pick(e.point);
          if (it?.kind === "enter") {
            enterInterior.current(it.plotId);
            return;
          }
          const { x, y } = e.point;
          const exact = map.queryRenderedFeatures(e.point, { layers: ["buildings"] });
          const secret = hiddenAt(e.point, exact[0]?.id);
          if (secret) return hiddenTapRef.current(secret);
          const tapped = street?.busAt(e.point);
          const wall = tapped && [...near].flatMap(plotsOf).find((p) => p.id === exact[0]?.id);
          // Lower on the screen is nearer to the camera.
          if (tapped && !(wall && isStanding(wall) && map.project(wall.c).y > tapped.y))
            return busTapRef.current(tapped.bus);
          const ground: [number, number] = [e.lngLat.lng, e.lngLat.lat];
          // Land that is only being looked at answers as land, not as plots to build on.
          const mine = (id: unknown) => {
            const p = typeof id === "number" ? dataRef.current.plotById.get(id) : undefined;
            return p && isOpen(p.c) ? p : undefined;
          };
          const front = exact[0]?.id;
          // A tall building hides ground that may belong to another tile, so ask the building.
          const its =
            front !== undefined && !mine(front)
              ? [...near].find(
                  (id) => !landRef.current.tiles.has(id) && plotsOf(id).some((p) => p.id === front),
                )
              : undefined;
          // A landmark answers with its own card, whoever owns its land.
          const lm = its && [...plotsOf(its)].find((p) => p.id === front)?.lm;
          if (lm) return farLandmarkRef.current(lm);
          if (its || (!isOpen(ground) && !exact.some((f) => mine(f.id)))) {
            const tile = its ?? tileIdAt(ground);
            if (tile) tileTapRef.current(tile);
            return;
          }
          const hits = exact.length
            ? exact
            : map.queryRenderedFeatures(
                [
                  [x - 12, y - 12],
                  [x + 12, y + 12],
                ],
                { layers: ["buildings"] },
              );
          let best: number | null = null;
          let bestD = Infinity;
          for (const f of hits) {
            const p = mine(f.id);
            if (!p) continue;
            const d = Math.hypot((p.c[0] - e.lngLat.lng) * 0.62, p.c[1] - e.lngLat.lat);
            if (d < bestD) {
              bestD = d;
              best = p.id;
            }
          }
          if (best === null) {
            const park = map.queryRenderedFeatures(e.point, { layers: ["parks"] })[0];
            best = mine(park?.id)?.id ?? null;
          }
          if (best !== null) tapRef.current(best);
        });

        // Show a pointer cursor over clickable entrance / exit objects.
        map.on("mousemove", (e) => {
          const cv = map?.getCanvas();
          if (!cv || rideRef.current) return;
          const it = glbRef.current?.pick(e.point);
          const want = it ? "pointer" : "";
          if (cv.style.cursor !== want) cv.style.cursor = want;
        });

        const pins = [
          ...data.oldPlots.flatMap((p) =>
            p.k === "landmark" && p.lm ? [{ id: p.id, c: p.c, lm: p.lm }] : [],
          ),
          ...PLACED_LANDMARKS.map((l) => ({ id: l.plot, c: l.at, lm: l.id })),
        ];
        for (const { id, c, lm } of pins) {
          const pin = document.createElement("button");
          pin.type = "button";
          pin.className = "landmark-pin";
          pin.setAttribute("aria-label", landmarkById(lm)?.name ?? "Landmark");
          const star = document.createElement("span");
          star.textContent = "★";
          pin.append(star);
          // MapLibre positions the marker by writing a transform on its element, so the
          // rotated pin must sit inside a plain wrapper or the two transforms fight.
          const holder = document.createElement("div");
          holder.className = "landmark-marker";
          holder.append(pin);
          pin.addEventListener("click", (ev) => {
            ev.stopPropagation();
            if (isOpen(c)) tapRef.current(id);
            else farLandmarkRef.current(lm);
          });
          markers.current.set(
            id,
            new ml.Marker({ element: holder, anchor: "bottom" }).setLngLat(c).addTo(map),
          );
        }

        const rank = document.createElement("div");
        const rankButton = document.createElement("button");
        rankButton.type = "button";
        rankButton.className = "taxi-pin";
        rankButton.textContent = "TAXI";
        rankButton.setAttribute("aria-label", "Taxi rank");
        rankButton.addEventListener("click", (ev) => {
          ev.stopPropagation();
          rankTapRef.current();
        });
        rank.append(rankButton);
        rank.hidden = !isOpen(RANK_AT);
        rankPin.current = new ml.Marker({ element: rank, anchor: "bottom", offset: [0, -14] })
          .setLngLat(RANK_AT)
          .addTo(map);

        const transport = loadTransport();
        /** Raises and sinks the roads that cross, before anything drives on them. */
        const raised = new Promise<void>((done) => {
          const m = map;
          m?.once("load", () => {
            void Promise.all([import("./flyoverLayer"), loadFlyovers()])
              .then(([{ createFlyoverLayer }, all]) => {
                if (cancelled || !all) return;
                flyovers = createFlyoverLayer(m, ml.MercatorCoordinate, all);
                m.addLayer(flyovers, "buildings"); // above the ground, below all that stands on it
                flyovers.setDarkness(darkRef.current);
                setFlyovers(all);
                drawGround();
                drawLanes();
                roads?.show(ground, true);
              })
              .catch(() => undefined) // roads cross on the ground if three.js fails to load
              .finally(done);
          });
        });
        {
          const m = map;
          m.once("load", () => {
            if (cancelled) return;
            street = addStreet(
              m,
              data,
              "plot-lines",
              getClock,
              isShown,
              isOpen,
              () => landOf(near),
              () => near,
              (id) => applied.current.has(id),
              () => landRef.current.shown.size,
              () => [...near].flatMap((id) => carParksOf(id).bays),
            );
            void loadCarParks().then((file) => {
              if (cancelled) return;
              carParks = file;
              bayed.clear();
              drawCarParks();
              street?.showCarParks();
            });
            void Promise.all([transport, raised]).then(([t]) => t && street?.start(t));
            street.setFleet(fleetRef.current.buses);
            street.setTaxis(fleetRef.current.taxis);
            street.setLitter(fleetRef.current.litter);
            lifeRef.current.street = street;
            day = startDaylight(m, {
              getPlots: () => [...near].flatMap(plotsOf),
              getClock,
              getBuilt: () => applied.current,
              sky: sky.current,
              onDarkness: (d) => {
                street?.setDarkness(d);
                trains?.setDarkness(d);
                glbRef.current?.setDarkness(d);
                houses?.setDarkness(d);
                bridges?.setDarkness(d);
                flyovers?.setDarkness(d);
                roads?.setDarkness(d);
                rideRef.current?.setDarkness(d);
                darkRef.current = d;
              },
              onLit: (share) => {
                lit = share;
                houses?.setLit(share);
              },
            });
          });
        }

        {
          const m = map;
          m.once("load", () => {
            void Promise.all([import("./roadLayer"), transport])
              .then(([{ createRoadLayer }, t]) => {
                if (cancelled || !t) return;
                roads = createRoadLayer(m, ml.MercatorCoordinate, t, (tiles) =>
                  [
                    ...data.roads
                      .filter((r) => r.line.some((c) => tiles.has(tileIdAt(c) ?? "")))
                      .map((r): Drawn => [r.cls, r.line]),
                    ...roadsOf(landOf(tiles)),
                  ].flatMap(([cls, line]) => (cls < 3 ? [{ cls, line }] : [])),
                );
                m.addLayer(roads, "rail"); // over the map's own roads, under rails and fog
                roads.setDarkness(darkRef.current);
                roads.show(ground);
              })
              .catch(() => undefined); // plain roads stand in if three.js fails to load
          });
        }

        {
          const m = map;
          m.once("load", () => {
            void Promise.all([import("./trainLayer"), transport, loadUnderground()])
              .then(([{ addTrains }, t, underground]) =>
                t?.railway || underground.length
                  ? addTrains(
                      m,
                      ml.MercatorCoordinate,
                      t?.railway,
                      underground,
                      "plot-lines",
                      getClock,
                      () => cancelled,
                      nearOpen(isOpen),
                    )
                  : null,
              )
              .then((life) => {
                trains = life;
                lifeRef.current.trains = life;
                life?.setFleet(fleetRef.current.trains);
                life?.setDarkness(darkRef.current);
              })
              .catch(() => undefined); // the town works without trains if three.js fails to load
          });
        }

        {
          const m = map;
          m.once("load", () => {
            void import("./houses/houseLayer")
              .then(({ createHouseLayer }) => {
                if (cancelled) return;
                houses = createHouseLayer(m, ml.MercatorCoordinate, hasGlb);
                m.addLayer(houses, "plot-lines");
                houses.setDarkness(darkRef.current);
                houses.setLit(lit);
                houses.setBuilt(new Set(applied.current));
                showHouses();
              })
              .catch(() => undefined); // the plain solids stand in if three.js fails to load
          });
        }

        if (BRIDGES.length) {
          const m = map;
          m.once("load", () => {
            void import("./bridgeLayer")
              .then(({ createBridgeLayer }) => {
                if (cancelled) return;
                bridges = createBridgeLayer(m, ml.MercatorCoordinate, isShown);
                m.addLayer(bridges, "plot-lines");
                bridges.setDarkness(darkRef.current);
              })
              .catch(() => undefined); // roads end at the river if three.js fails to load
          });
        }

        if (glbModels.length) {
          const m = map;
          m.once("load", () => {
            void import("./glbLayer")
              .then(({ createGlbLayer }) => createGlbLayer(m, ml.MercatorCoordinate, glbModels))
              .then((layer) => {
                if (cancelled) return;
                m.addLayer(layer, "plot-lines");
                layer.add(glbModels); // any that tiles brought in while three.js loaded
                glbRef.current = layer;
                layer.setDarkness(darkRef.current);
                for (const { plotId } of glbModels)
                  layer.setVisible(
                    plotId,
                    builtRef.current.has(plotId) || applied.current.has(plotId),
                  );
                showHidden();
              })
              .catch(() => undefined); // keep the plinth if three.js fails to load
          });
        }

        const set = (id: string, d: never) =>
          (map?.getSource(id) as GeoJSONSource | undefined)?.setData(d);
        /** Puts up the hidden houses on the tiles drawn now. Their models load when first needed. */
        const hiddenUp = new Set<number>();
        const showHidden = () => {
          const glb = glbRef.current;
          if (!glb) return;
          const want = hiddenRef.current.filter((h) => {
            const tile = tileIdAt(h.at);
            return tile !== null && near.has(tile) && isShown(h.at);
          });
          const keys = new Set(want.map(hiddenKey));
          for (const key of hiddenUp) if (!keys.has(key)) glb.setVisible(key, false);
          hiddenUp.clear();
          for (const h of want) {
            const key = hiddenKey(h);
            const url = `/models/hidden/${h.house.id}.glb`;
            glb.add([{ plotId: key, model: { url, at: h.at, rotation: h.rotation } }]);
            glb.setVisible(key, true);
            hiddenUp.add(key);
          }
        };
        /** Raises the standing buildings among the plots drawn now, and forgets the others. */
        syncBuilt.current = () => {
          if (!map) return;
          const built = builtRef.current;
          const want = new Set<number>();
          const add = (p: DrawnPlot) => isStanding(p) && want.add(p.id);
          for (const id of ground) for (const p of plotsOf(id)) if (p.k === "park") add(p);
          for (const id of near) for (const p of plotsOf(id)) add(p);
          const had = applied.current;
          for (const id of want)
            if (!had.has(id)) map.setFeatureState({ source: "plots", id }, { built: true });
          for (const id of had)
            if (!want.has(id)) map.removeFeatureState({ source: "plots", id }, "built");
          applied.current = want;
          houses?.setBuilt(want);
          street?.showForecourts();
          for (const { plotId } of glbModels) {
            const aliasUp = Object.entries(GLB_PLOT_ALIASES).some(([extra, base]) => Number(base) === plotId && (built.has(Number(extra)) || want.has(Number(extra))));
            glbRef.current?.setVisible(plotId, built.has(plotId) || want.has(plotId) || aliasUp);
          }
          showHidden();
        };
        const drawLanes = () => set("lanes", laneFeatures());
        redrawLanes.current = drawLanes;
        const drawCarParks = () => {
          set("car-parks", carParkFeatures());
          set("car-park-bays", bayFeatures());
          set("reserved-bays", reservedFeatures());
        };
        const drawPlots = () => {
          set("car-park-bays", bayFeatures());
          set("reserved-bays", reservedFeatures());
          set("plots", fc(plotFeatures()));
          syncBuilt.current();
          showHouses();
          set("road-names", roadNames());
          drawLanes();
        };
        const drawStreet = () => {
          street?.refresh();
          day?.refresh();
        };
        const drawNear = () => {
          drawPlots();
          drawStreet();
        };
        const drawGround = () => {
          set("water", waterFeatures());
          set("car-parks", carParkFeatures());
          set("roads", roadFeatures());
          set("rail", railFeatures());
          flyovers?.show(ground);
        };
        /** What has to be drawn again now that the view has moved, one job after the other. */
        lookRef.current = () => {
          const newNear = lookNear();
          const newGround = lookGround();
          const redraw = newNear || newGround;
          return [
            ...(newGround ? [drawGround] : []),
            () => roads?.show(ground),
            ...(redraw ? [drawPlots, drawStreet] : [() => rideRef.current && street?.look()]),
            loadPreview,
          ];
        };
        map.on("moveend", () => {
          if (!rideRef.current) for (const job of lookRef.current()) job();
        });
        redrawLand.current = () => {
          if (!map) return;
          lookNear();
          lookGround(true);
          loadPreview();
          drawNear();
          drawGround();
          roads?.show(ground, true);
          trains?.refresh();
          bridges?.refresh();
          for (const [id, mk] of markers.current) {
            const { lng, lat } = mk.getLngLat();
            const mine = isOpen([lng, lat]);
            // On land for sale, or only being looked at, the star shows what is there to buy.
            const next = !mine && (isShown([lng, lat]) || isForSale([lng, lat]));
            const pin = mk.getElement();
            pin.hidden = next ? false : !mine || !dataRef.current.plotById.has(id);
            pin.dataset["next"] = next ? "true" : "false";
          }
        };

        // "load", not "idle": moving traffic keeps the map busy, so it never goes idle.
        map.once("load", () => !cancelled && setReady(true));
      },
      () => {
        if (!cancelled) setFailed(true);
      },
    );
    return () => {
      cancelled = true;
      day?.stop();
      street?.stop();
      trains?.stop();
      markers.current.clear();
      applied.current = new Set();
      interiorRef.current = null;
      rideRef.current = null;
      glbRef.current = null;
      lifeRef.current = { street: null, trains: null };
      redrawLand.current = () => {};
      lookRef.current = () => [];
      redrawLanes.current = () => {};
      syncBuilt.current = () => {};
      map?.remove();
      mapRef.current = null;
    };
  }, [getClock]);

  useEffect(() => {
    if (!ready) return;
    syncBuilt.current();
    for (const [id, m] of markers.current)
      m.getElement().dataset["built"] = built.has(id) ? "true" : "false";
  }, [built, ready, hidden]);

  // Buying a tile lifts the fog and draws what was under it.
  useEffect(() => {
    const map = mapRef.current;
    if (ready && map) redrawLand.current();
  }, [tiles, data, ready, shown]);
  useEffect(() => {
    const map = mapRef.current;
    if (!ready || !map) return;
    const { forSale: sale } = landRef.current;
    const buyable = new Set([...tiles, ...sale.map((t) => t.id)]);
    showLand(map, tiles, sale, showAll ? allTiles : new Set());
    if (showAll) {
      const { lng, lat } = map.getCenter();
      viewBefore.current ??= {
        center: [lng, lat],
        zoom: map.getZoom(),
        pitch: map.getPitch(),
        bearing: map.getBearing(),
      };
    } else if (viewBefore.current) {
      // Back to where the player was, if they have wandered off their land.
      const { lng, lat } = map.getCenter();
      const at = tileIdAt([lng, lat]);
      if (!at || !buyable.has(at)) map.jumpTo(viewBefore.current);
      viewBefore.current = null;
    }
    map.setMaxBounds(landBounds(showAll ? allTiles : buyable));
  }, [tiles, ready, showAll, allTiles]);
  useEffect(() => {
    if (ready && mapRef.current) showPrices(mapRef.current, forSale);
  }, [forSale, ready]);
  useEffect(() => {
    const map = mapRef.current;
    if (!ready || !map || !found) return;
    if (found.kind === "street") map.setFilter("found-street", ["==", ["get", "n"], found.name]);
    const pin = document.createElement("div");
    pin.className = "found-pin";
    pin.textContent = found.name;
    let marker: Marker | null = null;
    let gone = false;
    void loadMapLibrary().then((ml) => {
      if (gone) return;
      marker = new ml.Marker({ element: pin, anchor: "bottom" }).setLngLat(found.c).addTo(map);
    });
    return () => {
      gone = true;
      marker?.remove();
      if (mapRef.current === map) map.setFilter("found-street", ["==", ["get", "n"], ""]);
    };
  }, [found, ready]);
  useEffect(() => {
    if (ready) redrawLanes.current();
  }, [lanes, ready]);
  useEffect(() => {
    lifeRef.current.street?.setFleet(buses);
  }, [buses, ready]);
  useEffect(() => {
    lifeRef.current.street?.setTaxis(taxis);
  }, [taxis, ready]);

  useEffect(() => {
    lifeRef.current.street?.setLitter(litter);
  }, [litter, ready]);
  useEffect(() => {
    if (rankPin.current) rankPin.current.getElement().hidden = !tiles.has(RANK_TILE);
  }, [tiles, ready]);
  useEffect(() => {
    lifeRef.current.trains?.setFleet(trains);
  }, [trains, ready]);

  return (
    <div className="absolute inset-0" data-map data-map-ready={ready ? "" : undefined}>
      <div ref={el} className="h-full w-full" />
      <div
        ref={sky}
        aria-hidden
        className="sky-glow pointer-events-none absolute inset-0 opacity-0"
      />
      {failed && (
        <div className="absolute inset-0 flex flex-col items-center justify-center gap-3 bg-background px-6 text-center">
          <p className="text-sm text-muted-foreground">
            The map didn't finish loading. Check your connection and try again.
          </p>
          <button
            type="button"
            onClick={() => window.location.reload()}
            className="rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground"
          >
            Reload the map
          </button>
        </div>
      )}
    </div>
  );
});

export default memo(CityMap);
