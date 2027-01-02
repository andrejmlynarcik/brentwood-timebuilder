// Paints the time of day onto the map: ground and building colours, lit windows, the
// sunrise and sunset sky. The clock and its curves come from src/game/daylight.ts.
import type { GeoJSONSource, Map as MlMap } from "maplibre-gl";
import type { Plot } from "@/game/rules";
import { darkness, hourOf, litShare, warmth } from "@/game/daylight";
import { dayNight, mix } from "./colour";

export const DAY = {
  paper: "#f2ead8",
  water: "#9cc3d6",
  plot: "#dccfb0",
  plotLine: "#85754f",
  parkEmpty: "#e6e3c4",
  park: "#93b874",
  wood: "#6f9a5c",
  road: "#444545",
  roadEdge: "#8e877a",
  lane: "#3f9a68",
  laneEdge: "#fffaf0",
  path: "#b3a482",
  carPark: "#d3cdbf",
  bay: "#fffdf6",
  rail: "#4a4640",
  ties: "#9a917f",
  ink: "#3a342a",
  landmarkEmpty: "#f3da86",
  fog: "#c9bfa6",
  fogLine: "#8a7a5c",
};
type Palette = typeof DAY;
export const NIGHT: Palette = {
  paper: "#1a2132",
  water: "#132c44",
  plot: "#283046",
  plotLine: "#56617c",
  parkEmpty: "#212b35",
  park: "#2c4735",
  wood: "#233b2c",
  road: "#2a2d37",
  roadEdge: "#5c5c63",
  lane: "#1f5a40",
  laneEdge: "#6b748c",
  path: "#4a5268",
  carPark: "#2b3246",
  bay: "#6b748c",
  rail: "#0c0f16",
  ties: "#3a4050",
  ink: "#dde1ee",
  landmarkEmpty: "#6d6030",
  fog: "#0f1420",
  fogLine: "#7683a3",
};

const isBuilt = ["boolean", ["feature-state", "built"], false];
const isLit = ["boolean", ["feature-state", "lit"], false];
/** A steady number from 0 to 1 for each plot: which buildings switch their lights on first. */
const order = (id: number) => {
  const x = Math.sin(id * 12.9898) * 43758.5453;
  return x - Math.floor(x);
};

interface Options {
  /** The plots with buildings drawn at the moment, and those of them that are finished. */
  getPlots: () => Plot[];
  getClock: () => number;
  getBuilt: () => ReadonlySet<number>;
  sky: HTMLElement | null;
  /** Called when the darkness changes, for the layers this file does not own. */
  onDarkness: (d: number) => void;
  /** Called with the share of buildings whose lights are on. */
  onLit: (share: number) => void;
}

export interface Daylight {
  stop: () => void;
  /** Moves the window glow to the plots that are drawn now. */
  refresh: () => void;
}

export function startDaylight(map: MlMap, o: Options): Daylight {
  const glow = () =>
    ({
      type: "FeatureCollection",
      features: o
        .getPlots()
        .filter((p) => p.k !== "park")
        .map((p) => ({
          type: "Feature",
          id: p.id,
          properties: { r: Math.min(28, Math.max(7, Math.sqrt(p.a) * 0.9)) },
          geometry: { type: "Point", coordinates: p.c },
        })),
    }) as never;
  map.addSource("plot-glow", { type: "geojson", data: glow() });
  map.addLayer(
    {
      id: "plot-glow",
      type: "circle",
      source: "plot-glow",
      minzoom: 14.5,
      paint: {
        "circle-radius": [
          "interpolate",
          ["exponential", 2],
          ["zoom"],
          15,
          ["*", ["get", "r"], 0.35],
          19,
          ["*", ["get", "r"], 5.5],
        ],
        "circle-color": "#ffcf7a",
        "circle-blur": 1,
        "circle-opacity": 0,
        "circle-pitch-alignment": "map",
      },
    } as never,
    "buildings",
  );

  const set = (layer: string, prop: string, value: unknown) => {
    if (map.getLayer(layer)) map.setPaintProperty(layer, prop as never, value as never);
  };
  const lit = new Set<number>();
  let darkKey = -1;
  let warmKey = -1;
  let litKey = "";

  const paint = (d: number) => {
    const c = Object.fromEntries(
      (Object.keys(DAY) as (keyof Palette)[]).map((k) => [k, mix(DAY[k], NIGHT[k], d)]),
    ) as Palette;
    set("bg", "background-color", c.paper);
    set("parks", "fill-color", [
      "case",
      isBuilt,
      ["case", ["==", ["get", "w"], 1], c.wood, c.park],
      c.parkEmpty,
    ]);
    set("parks", "fill-outline-color", c.plotLine);
    set("water", "fill-color", c.water);
    set("paths", "line-color", c.path);
    set("car-parks", "fill-color", c.carPark);
    set("car-park-bays", "line-color", c.bay);
    for (const cls of [0, 1, 2]) {
      set(`road-edge-${cls}`, "line-color", c.roadEdge);
      set(`road-${cls}`, "line-color", c.road);
      set(`lanes-${cls}`, "line-color", c.lane);
      set(`lane-edges-${cls}`, "line-color", c.laneEdge);
    }
    set("rail", "line-color", c.rail);
    set("rail-ties", "line-color", c.ties);
    set("buildings", "fill-extrusion-color", [
      "case",
      isBuilt,
      dayNight(
        d,
        ["to-color", ["get", "col"]],
        [
          "to-color",
          ["case", ["all", isLit, ["==", ["get", "body"], 1]], ["get", "lcol"], ["get", "ncol"]],
        ],
      ),
      ["case", ["==", ["get", "k"], "landmark"], c.landmarkEmpty, c.plot],
    ]);
    set("plot-lines", "line-color", ["case", ["==", ["get", "k"], "landmark"], c.ink, c.plotLine]);
    set("road-names", "text-color", c.ink);
    set("road-names", "text-halo-color", c.paper);
    set("fog", "fill-color", c.fog);
    set("tiles-for-sale", "fill-color", c.fog);
    set("tiles-for-sale-line", "line-color", c.fogLine);
    set("tile-prices", "text-color", c.ink);
    set("tile-prices", "text-halo-color", c.fog);
    set("plot-glow", "circle-opacity", ["case", isLit, 0.5 * d, 0]);
    o.onDarkness(d);
  };

  const switchLights = (share: number) => {
    const built = o.getBuilt();
    const flip = (id: number, on: boolean) => {
      if (on) lit.add(id);
      else lit.delete(id);
      for (const source of ["plots", "plot-glow"])
        if (on) map.setFeatureState({ source, id }, { lit: true });
        else map.removeFeatureState({ source, id }, "lit");
    };
    for (const id of [...lit]) if (!built.has(id)) flip(id, false);
    for (const id of built) {
      const want = order(id) < share;
      if (want !== lit.has(id)) flip(id, want);
    }
  };

  const apply = () => {
    const hour = hourOf(o.getClock());
    const d = darkness(hour);
    const dk = Math.round(d * 24);
    if (dk !== darkKey) {
      darkKey = dk;
      paint(dk / 24);
    }
    const wk = Math.round(warmth(hour) * 10);
    if (wk !== warmKey && o.sky) {
      warmKey = wk;
      o.sky.style.opacity = String((wk / 10) * 0.34);
    }
    // Lights come on as it gets dark and go off as it gets light.
    const share = d > 0.3 ? litShare(hour) : 0;
    const lk = `${Math.round(share * 25)}:${o.getBuilt().size}`;
    if (lk !== litKey) {
      litKey = lk;
      switchLights(share);
      o.onLit(share);
    }
  };
  apply();
  const timer = setInterval(apply, 250);
  return {
    stop: () => clearInterval(timer),
    refresh: () => {
      (map.getSource("plot-glow") as GeoJSONSource | undefined)?.setData(glow());
      litKey = ""; // other plots are drawn now, so look again at which are lit
      apply();
    },
  };
}
