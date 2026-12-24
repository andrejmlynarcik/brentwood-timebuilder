// Street life on the map: traffic lights, lamps, bus stops, station platforms and moving
// vehicles. Positions come from OpenStreetMap; movement comes from src/game/traffic.ts.
import type { GeoJSONSource, Map as MlMap } from "maplibre-gl";
import type { CityData } from "@/game/data";
import {
  KX,
  KY,
  activeVehicles,
  createTraffic,
  scatterLamps,
  signalPhase,
  stepTraffic,
  trainPoses,
  vehiclePose,
  type LL,
  type Pose,
} from "@/game/traffic";
import { allBusStops, type BusRoute } from "@/game/buses";
import { darkness, hourOf, trafficShare } from "@/game/daylight";
import { dayNight, mix, nightOf } from "./colour";

const CAR_COLOURS = ["#3f5f8a", "#b8463a", "#e8e2d2", "#4a4a4a", "#6f8f6a", "#c9a23f", "#8a8f98"];
const BUS = "#c8102e";
const BUS_GLASS = "#2b3238";
const BUS_BLIND = "#ffb52e";
// First and Brentwood Community Transport run green and blue buses; the other two are approximate.
const BUS_COLOURS: Record<BusRoute["operator"], string> = {
  "Stagecoach London": BUS,
  "First Essex": "#3f9b46",
  NIBSbuses: "#c9921a",
  "Central Connect": "#7a4a9c",
  "Brentwood Community Transport": "#2f6fb5",
};
const TRAIN = "#f1f0f4";
const TRAIN_BAND = "#6950a1";
const POLE = "#4a4640";
const LAMP_HEAD = "#ffe9a8";
const HEADLIGHT = "#fff6cf";
const TAIL_LIGHT = "#ff3b30";
const SIGNAL_COLOURS = ["#3fbf5f", "#f2b01e", "#e0362c"];

type Feature = {
  type: "Feature";
  id?: number;
  properties: Record<string, string | number>;
  geometry: { type: "Polygon"; coordinates: LL[][] } | { type: "Point"; coordinates: LL };
};
const fc = (features: Feature[]) => ({ type: "FeatureCollection", features }) as never;

/** A rectangle hl metres long and hw metres wide (half sizes), pointing along the heading. */
function rect(c: LL, ux: number, uy: number, hl: number, hw: number): LL[] {
  const corner = (a: number, b: number): LL => [
    c[0] + (ux * hl * a - uy * hw * b) / KX,
    c[1] + (uy * hl * a + ux * hw * b) / KY,
  ];
  return [corner(1, 1), corner(1, -1), corner(-1, -1), corner(-1, 1), corner(1, 1)];
}
const box = (
  c: LL,
  half: number,
  b: number,
  t: number,
  col: string,
  pose?: Pose,
  halfW = half,
  id?: number,
): Feature => ({
  type: "Feature",
  ...(id === undefined ? {} : { id }),
  properties: { b, t, col, ncol: nightOf(col) },
  geometry: { type: "Polygon", coordinates: [rect(c, pose?.ux ?? 1, pose?.uy ?? 0, half, halfW)] },
});

/** Lamp heads and other lights keep their colour after dark. */
const glowing = (f: Feature): Feature => {
  f.properties["ncol"] = f.properties["col"] ?? "";
  return f;
};
const ahead = (p: Pose, m: number): LL => [p.c[0] + (p.ux * m) / KX, p.c[1] + (p.uy * m) / KY];

/** A bus body: coloured panels with a band of windows on each deck and a lit blind at the front. */
function busParts(
  route: BusRoute,
  p: Pose,
  shade: (col: string) => string,
  lit: number,
): Feature[] {
  const body = shade(BUS_COLOURS[route.operator]);
  const glass = mix(BUS_GLASS, "#ffe9a8", lit * 0.6);
  const [half, wide] = route.doubleDecker ? [5.45, 1.27] : [4.9, 1.22];
  // Heights where the paint changes, from the skirt up; every second band is windows.
  const bands = route.doubleDecker ? [0.3, 1.3, 2.1, 2.75, 3.6, 4.35] : [0.3, 1.25, 2.3, 2.9];
  const parts = bands
    .slice(1)
    .map((top, i) => box(p.c, half, bands[i] ?? 0, top, i % 2 ? glass : body, p, wide));
  const blind = route.doubleDecker ? 2.2 : 2.4;
  parts.push(box(ahead(p, half), 0.08, blind, blind + 0.4, BUS_BLIND, p, wide * 0.7));
  return parts;
}

export interface StreetLife {
  stop: () => void;
  /** 0 by day, 1 at night: lamps glow and street furniture darkens. */
  setDarkness: (d: number) => void;
}

function shrink(g: LL[], f: number): LL[] {
  let x = 0;
  let y = 0;
  for (const p of g) {
    x += p[0];
    y += p[1];
  }
  x /= g.length || 1;
  y /= g.length || 1;
  return g.map((p): LL => [x + (p[0] - x) * f, y + (p[1] - y) * f]);
}

export function addStreet(
  map: MlMap,
  data: CityData,
  before: string,
  getClock: () => number,
): StreetLife {
  const { street } = data;
  const fixed: Feature[] = [];
  const points: Feature[] = [];
  for (const c of street.signals) fixed.push(box(c, 0.22, 0, 3.4, POLE));
  // OpenStreetMap records very few lamps here, so the rest are scattered along the roads.
  for (const c of [...street.lamps, ...scatterLamps(data.roads, street.lamps)]) {
    fixed.push(box(c, 0.14, 0, 5.2, POLE), glowing(box(c, 0.45, 5.2, 5.6, LAMP_HEAD)));
    points.push({
      type: "Feature",
      properties: { k: "lamp" },
      geometry: { type: "Point", coordinates: c },
    });
  }
  for (const s of allBusStops(street)) {
    fixed.push(box(s.c, 0.12, 0, 2.6, POLE), box(s.c, 0.4, 2.6, 3.2, BUS));
    points.push({
      type: "Feature",
      properties: { k: "stop", n: s.name },
      geometry: { type: "Point", coordinates: s.c },
    });
  }
  for (const p of street.platforms) {
    fixed.push({
      type: "Feature",
      properties: { b: 0, t: 1, col: "#b9b2a2", ncol: nightOf("#b9b2a2") },
      geometry: { type: "Polygon", coordinates: [p.g] },
    });
    if (p.roof)
      fixed.push({
        type: "Feature",
        properties: { b: 4, t: 4.4, col: "#7d8a8f", ncol: nightOf("#7d8a8f") },
        geometry: { type: "Polygon", coordinates: [shrink(p.g, 0.7)] },
      });
  }
  if (street.station)
    points.push({
      type: "Feature",
      properties: {
        k: "station",
        n: `${street.station.name} station${street.station.line ? ` · ${street.station.line} line` : ""}`,
      },
      geometry: { type: "Point", coordinates: street.station.c },
    });
  const heads = street.signals.map((c, i) => box(c, 0.55, 3.4, 4.8, POLE, undefined, 0.55, i));

  map.addSource("street-fixed", { type: "geojson", data: fc(fixed) });
  map.addSource("street-points", { type: "geojson", data: fc(points) });
  map.addSource("street-signals", { type: "geojson", data: fc(heads) });
  map.addSource("street-vehicles", { type: "geojson", data: fc([]) });
  map.addSource("street-bus-numbers", { type: "geojson", data: fc([]) });

  const extrusion = (id: string, source: string, color: unknown) =>
    ({
      id,
      type: "fill-extrusion",
      source,
      minzoom: 14.5,
      paint: {
        "fill-extrusion-height": ["get", "t"],
        "fill-extrusion-base": ["get", "b"],
        "fill-extrusion-color": color,
        "fill-extrusion-vertical-gradient": false,
      },
    }) as never;
  map.addLayer(
    {
      id: "street-glow",
      type: "circle",
      source: "street-points",
      filter: ["==", ["get", "k"], "lamp"],
      minzoom: 15,
      paint: {
        "circle-radius": ["interpolate", ["exponential", 2], ["zoom"], 15, 3, 19, 46],
        "circle-color": "#ffd76a",
        "circle-opacity": 0,
        "circle-blur": 0.8,
        "circle-pitch-alignment": "map",
      },
    },
    before,
  );
  map.addLayer(extrusion("street-fixed", "street-fixed", ["get", "col"]), before);
  map.addLayer(extrusion("street-vehicles", "street-vehicles", ["get", "col"]), before);
  map.addLayer(
    extrusion("street-signals", "street-signals", [
      "match",
      ["number", ["feature-state", "ph"], 0],
      1,
      SIGNAL_COLOURS[1],
      2,
      SIGNAL_COLOURS[2],
      SIGNAL_COLOURS[0],
    ]),
    before,
  );
  map.addLayer({
    id: "street-stop-dots",
    type: "circle",
    source: "street-points",
    filter: ["==", ["get", "k"], "stop"],
    minzoom: 15,
    paint: {
      "circle-radius": ["interpolate", ["linear"], ["zoom"], 15, 2, 18, 5],
      "circle-color": BUS,
      "circle-stroke-color": "#fffaf0",
      "circle-stroke-width": 1.5,
    },
  });
  // Bus stop names only appear close up, so they do not crowd the town view.
  for (const station of [true, false])
    map.addLayer({
      id: station ? "street-station-label" : "street-stop-labels",
      type: "symbol",
      source: "street-points",
      filter: ["==", ["get", "k"], station ? "station" : "stop"],
      minzoom: station ? 14 : 16.8,
      layout: {
        "text-field": ["get", "n"],
        "text-font": ["Noto Sans Regular"],
        "text-size": station ? 13 : 10,
        "text-offset": [0, 1],
        "text-anchor": "top",
      },
      paint: {
        "text-color": station ? TRAIN_BAND : BUS,
        "text-halo-color": "#fffaf0",
        "text-halo-width": 1.6,
      },
    } as never);

  map.addLayer({
    id: "street-bus-numbers",
    type: "symbol",
    source: "street-bus-numbers",
    minzoom: 15,
    layout: {
      "text-field": ["get", "n"],
      "text-font": ["Noto Sans Regular"],
      "text-size": ["interpolate", ["linear"], ["zoom"], 15, 10, 18, 15],
      "text-offset": [0, -1.4],
      "text-allow-overlap": true,
      "text-ignore-placement": true,
    },
    paint: { "text-color": "#fffaf0", "text-halo-color": ["get", "col"], "text-halo-width": 2.5 },
  } as never);

  let dark = 0;
  const setDarkness = (d: number) => {
    dark = d;
    map.setPaintProperty(
      "street-fixed",
      "fill-extrusion-color",
      dayNight(d, ["to-color", ["get", "col"]], ["to-color", ["get", "ncol"]]) as never,
    );
    map.setPaintProperty("street-glow", "circle-opacity", 0.03 + 0.62 * d);
  };

  // People who ask for reduced motion get the street furniture without moving traffic.
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches)
    return { stop: () => undefined, setDarkness };

  const sim = createTraffic(data.roads, street, { cars: 70, buses: true });
  const phases = street.signals.map(() => -1);
  let raf = 0;
  let last = performance.now();
  let drawn = 0;
  const tick = (now: number) => {
    raf = requestAnimationFrame(tick);
    const dt = Math.min(0.1, (now - last) / 1000);
    last = now;
    if (document.hidden) return;
    stepTraffic(sim, dt);
    phases.forEach((prev, i) => {
      const ph = signalPhase(i, sim.t);
      if (ph === prev) return;
      phases[i] = ph;
      map.setFeatureState({ source: "street-signals", id: i }, { ph });
    });
    if (now - drawn < 40 || map.getZoom() < 14.5) return;
    drawn = now;
    const out: Feature[] = [];
    const numbers: Feature[] = [];
    // Fewer vehicles are out at quiet hours; after dark they dim and switch their lights on.
    const hour = hourOf(getClock());
    const night = darkness(hour) > 0.4;
    const shade = (col: string) => mix(col, "#121829", dark * 0.6);
    for (const v of activeVehicles(sim, trafficShare(hour))) {
      const p = vehiclePose(sim, v);
      const route = v.run?.route;
      const half = route ? (route.doubleDecker ? 5.45 : 4.9) : 2.1;
      if (route) {
        out.push(...busParts(route, p, shade, dark));
        numbers.push({
          type: "Feature",
          properties: { n: route.no, col: BUS_COLOURS[route.operator] },
          geometry: { type: "Point", coordinates: p.c },
        });
      } else {
        const col = CAR_COLOURS[v.tint % CAR_COLOURS.length] ?? "#4a4a4a";
        out.push(
          box(p.c, half, 0.25, 1.1, shade(col), p, 0.9),
          box(p.c, 1.1, 1.1, 1.6, shade("#2f3338"), p, 0.8),
        );
      }
      if (night) {
        const w = route ? 1.22 : 0.9;
        out.push(
          box(ahead(p, half), 0.14, 0.5, 1, HEADLIGHT, p, w),
          box(ahead(p, -half), 0.14, 0.5, 1, TAIL_LIGHT, p, w),
        );
      }
    }
    // Carriage windows stay lit, so trains show up at night.
    for (const tr of sim.trains)
      for (const p of trainPoses(sim, tr))
        out.push(
          box(p.c, 10.6, 0.4, 1.5, shade(TRAIN_BAND), p, 1.4),
          box(p.c, 10.6, 1.5, 3.9, mix(TRAIN, "#ffe9a8", dark * 0.5), p, 1.4),
        );
    (map.getSource("street-vehicles") as GeoJSONSource | undefined)?.setData(fc(out));
    (map.getSource("street-bus-numbers") as GeoJSONSource | undefined)?.setData(fc(numbers));
  };
  raf = requestAnimationFrame(tick);
  return { stop: () => cancelAnimationFrame(raf), setDarkness };
}
