// Street life on the map: traffic lights, lamps, bus stops, station platforms, cars and buses.
// Trains are 3D models: see trainLayer.ts. Positions come from OpenStreetMap; movement comes from src/game/traffic.ts.
import type { GeoJSONSource, Map as MlMap } from "maplibre-gl";
import type { CityData } from "@/game/data";
import type { TileData } from "@/game/tileLoader";
import {
  EMPTY_STREET,
  KX,
  KY,
  activeVehicles,
  createTraffic,
  networkFrom,
  setBusFleet,
  setBusLand,
  setCarArea,
  stepTraffic,
  partPoses,
  partsOf,
  vehiclePose,
  roadsNear,
  type LL,
  type Pose,
  type RawNetwork,
  type StreetData,
  type Traffic,
  midRoad,
  type Vehicle,
  TRAM,
} from "@/game/traffic";
import { smellOf } from "@/game/council";
import { onGround, roadHeight } from "@/game/bridges";
import { CITY } from "@/game/city";
import { CAR_KINDS, PARKABLE, carFor } from "@/game/carFleet";
import { HALF_CAR, KERB_BAY_M, type Bay } from "@/game/carParks";
import { hourOf, parkedShare, trafficShare } from "@/game/daylight";
import { BUS_ROUTES, BUS_STOPS, typesOn, type Bus, type BusRoute } from "@/game/buses";
import { tileCentre, type TileId } from "@/game/grid";
import { FORECOURTS, carsForSale } from "@/game/forecourts";
import { PARKED } from "@/game/parked";
import {
  STRIDE_FRAMES,
  WALK_FAR_M,
  WALK_MOST,
  WALK_NEAR_M,
  createCrowd,
  gatherCrowd,
  moveCrowd,
  onPlatform,
  stepPeople,
  waitingAt,
  walkerPoses,
  type WalkerPose,
} from "@/game/people";
import { ROAD_M, buildPavements, zebrasOf, type Pavements, type Street } from "@/game/pavements";
import { FAST } from "@/game/cycling";
import { OTHERS, TAXI, bayLines, setCabs, type Taxis } from "@/game/taxis";
import { SIGN_KINDS, loadSigns, signsIn, type PackedSigns } from "@/game/roadSigns";
import { aspectAt, type Aspect, headAspect } from "@/game/signals";
import type { Placed, VehicleLayer } from "./vehicleLayer";
import type { Model } from "./vehicleModels";
import { isLow, landInView } from "./groundView";
import { nearOpen } from "./landLayer";
import type { Nose } from "./rideCamera";
import { dayNight, mix, nightOf } from "./colour";

const BUS = "#c8102e";
// First and Brentwood Community Transport run green and blue buses; the other two are approximate.
const BUS_COLOURS: Record<BusRoute["operator"], string> = {
  "Stagecoach London": BUS,
  "Arriva London": BUS,
  "Blue Triangle": BUS,
  "First Essex": "#3f9b46",
  NIBSbuses: "#c9921a",
  "Central Connect": "#7a4a9c",
  "Brentwood Community Transport": "#2f6fb5",
  "London Buses": BUS,
  DPB: "#d0161f",
};
const RAILWAY = CITY.id === "brentwood" ? "#6950a1" : CITY.id === "london" ? "#c8102e" : "#1f4e8c"; // the Elizabeth line, or ŽSR
// Red, amber and green lenses, lit and unlit, and which are lit for each thing a light shows.
const LENS_LIT = ["#ff2a1c", "#ffa812", "#1fe07a"];
const LENS_OFF = ["#3a100d", "#3a290c", "#0c2e1c"];
const LIT: Record<Aspect, boolean[]> = {
  red: [true, false, false],
  ready: [true, true, false],
  green: [false, false, true],
  amber: [false, true, false],
};
const CARS = 160;
const FOR_SALE = 200; // of each model, outside the dealerships near the view
const SIGNS = 400; // of each kind, near the view
const SIGNS_ZOOM = 16; // from further away they are too small to see
const SIGN_SCALE = 1.4; // a little larger than life, like the traffic lights
const IN_CAR_PARKS = 900; // cars drawn at once, those nearest the middle of the view
const FULLNESS_STEPS = 40; // how finely the car parks fill and empty over the day
const STRIPE_M = 0.6; // from one stripe of a crossing to the next
const FLAGS = ["#c8202c", "#1d4f9f", "#e8a317", "#2f8f57", "#f3f4f4"];
const HEAPS = 400; // of garbage bags
const HEAPS_AT_WORST = 0.7; // share of the lamps with a heap beside them
const SMELL = "#8fa62a";
const MARKING = "#cfc8b6"; // the paint of the road pack, as ROAD_PAINT in roadLayer.ts
const MARKING_NIGHT = "#6b7189";
const LAMPS = 2500; // posts near the view
const LAMP_REACH_M = 2.28; // from the foot of a lamp post to under its light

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

/** What carries the player along. */
export interface Passenger {
  /** The front of the vehicle has moved on. Null while it is away from open land. */
  follow: (nose: Nose | null, seconds: number, nextStop: string | undefined) => void;
  /** Whether the vehicle itself would be in the picture. */
  looksBack: () => boolean;
  /** The line no longer runs. */
  onGone: () => void;
}

export interface StreetLife {
  stop: () => void;
  /** Draws what stands and walks near the view again, after it has moved. */
  look: () => void;
  /** The bus, trolleybus or tram under a finger on the screen, and how far down the screen. */
  busAt: (p: { x: number; y: number }) => { bus: Bus; y: number } | null;
  /** Keeps a passenger on this vehicle, or lets them off. */
  ride: (bus: Bus | null, passenger?: Passenger) => void;
  /** 0 by day, 1 at night: lamps glow and street furniture darkens. */
  setDarkness: (d: number) => void;
  /** Puts traffic on the roads, once they have loaded. */
  start: (net: RawNetwork) => void;
  /** Redraws the street furniture after the view or the player's land has changed. */
  refresh: () => void;
  /** Redraws the cars for sale after a dealership has been built or come into view. */
  showForecourts: () => void;
  /** Redraws the cars in the car parks after their bays have loaded. */
  showCarParks: () => void;
  /** How many buses the player runs on each route. */
  setFleet: (buses: Record<string, number>) => void;
  /** The player's taxis. Until they buy the rank, other people's cabs work it. */
  setTaxis: (taxis: Taxis) => void;
  /** Garbage left in the streets, 0 to 1: heaps of bags beside the lamps, and their smell. */
  setLitter: (share: number) => void;
}

const AWAY_ON_BOARD_S = 1.5; // passengers skip land that isn't shown
const FINGER_PX = 20;
const RIDE_REACH_M = 220; // how far along the street people are seen from a vehicle

/** A fixed number from 0 to 1 for a place, so a heap stays where it is while others come and go. */
const chance = ([lon, lat]: LL) => {
  const x = Math.sin(lon * 1e5 * 12.9898 + lat * 1e5 * 78.233) * 43758.5453;
  return x - Math.floor(x);
};

const firstPoint = ({ geometry: g }: Feature): LL =>
  g.type === "Point" ? g.coordinates : (g.coordinates[0]?.[0] ?? [0, 0]);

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

/** The way from a lamp to the middle of the nearest road, which its arm reaches over. */
function overRoad(c: LL, roads: LL[][]): { ux: number; uy: number } {
  let best = { d: Infinity, ux: 1, uy: 0 };
  for (const line of roads)
    for (let i = 1; i < line.length; i++) {
      const [a, b] = [line[i - 1] as LL, line[i] as LL];
      const [ax, ay] = [(a[0] - c[0]) * KX, (a[1] - c[1]) * KY];
      const [dx, dy] = [(b[0] - a[0]) * KX, (b[1] - a[1]) * KY];
      const t = Math.min(1, Math.max(0, -(ax * dx + ay * dy) / (dx * dx + dy * dy || 1)));
      const [x, y] = [ax + dx * t, ay + dy * t];
      const d = Math.hypot(x, y);
      if (d > 0.1 && d < best.d) best = { d, ux: x / d, uy: y / d };
    }
  return best;
}

/** Bus stops, platforms and station signs, as solid shapes and as points for the labels. */
function furnish(street: StreetData, lamps: Placed[]) {
  const fixed: Feature[] = [];
  const points: Feature[] = [];
  for (const { c, ux, uy } of lamps) {
    const head: LL = [c[0] + (ux * LAMP_REACH_M) / KX, c[1] + (uy * LAMP_REACH_M) / KY];
    points.push({
      type: "Feature",
      properties: { k: "lamp" },
      geometry: { type: "Point", coordinates: head },
    });
  }
  for (const s of street.stops) {
    points.push({
      type: "Feature",
      properties: { k: "stop", n: s.name },
      geometry: { type: "Point", coordinates: s.c },
    });
  }
  for (const p of street.platforms) {
    fixed.push({
      type: "Feature",
      properties: { edge: 1, b: 0, t: 1, col: "#b9b2a2", ncol: nightOf("#b9b2a2") },
      geometry: { type: "Polygon", coordinates: [p.g] },
    });
    if (p.roof)
      fixed.push({
        type: "Feature",
        properties: { edge: 1, b: 4, t: 4.4, col: "#7d8a8f", ncol: nightOf("#7d8a8f") },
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
  return { fixed, points, lamps };
}

/** True when a platform outline lies on a drivable street (map roads of class 0, 1 or 2).
 * Underground platforms are mapped at street level in OpenStreetMap and must not be drawn
 * as blocks standing on the road. */
function platformOnRoad(g: LL[], roads: TileData["roads"]): boolean {
  if (g.length < 3 || !roads.length) return false;
  const [ox, oy] = g[0] as LL;
  const poly = g.map(([lon, lat]) => [(lon - ox) * KX, (lat - oy) * KY] as [number, number]);
  const inside = (x: number, y: number) => {
    let hit = false;
    for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
      const [xi, yi] = poly[i]!,
        [xj, yj] = poly[j]!;
      if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) hit = !hit;
    }
    return hit;
  };
  const cross = (
    ax: number,
    ay: number,
    bx: number,
    by: number,
    cx: number,
    cy: number,
    dx: number,
    dy: number,
  ) => {
    const d1 = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
    const d2 = (bx - ax) * (dy - ay) - (by - ay) * (dx - ax);
    const d3 = (dx - cx) * (ay - cy) - (dy - cy) * (ax - cx);
    const d4 = (dx - cx) * (by - cy) - (dy - cy) * (bx - cx);
    return ((d1 > 0 && d2 < 0) || (d1 < 0 && d2 > 0)) && ((d3 > 0 && d4 < 0) || (d3 < 0 && d4 > 0));
  };
  for (const [cls, line] of roads) {
    if (cls > 2 || line.length < 2) continue;
    for (let i = 1; i < line.length; i++) {
      const [x0, y0] = [(line[i - 1]![0] - ox) * KX, (line[i - 1]![1] - oy) * KY] as [
        number,
        number,
      ];
      const [x1, y1] = [(line[i]![0] - ox) * KX, (line[i]![1] - oy) * KY] as [number, number];
      const len = Math.hypot(x1 - x0, y1 - y0);
      const n = Math.max(1, Math.ceil(len));
      for (let k = 1; k <= n; k++) {
        const x = x0 + ((x1 - x0) * k) / n,
          y = y0 + ((y1 - y0) * k) / n;
        if (inside(x, y)) return true;
      }
      for (let j = 0; j < poly.length; j++) {
        const [ax, ay] = poly[j]!,
          [bx, by] = poly[(j + 1) % poly.length]!;
        if (cross(x0, y0, x1, y1, ax, ay, bx, by)) return true;
      }
    }
  }
  return false;
}

/** The same for a tile. The lamps of the old town come with its tiles too. */
const furnished = new WeakMap<TileData, ReturnType<typeof furnish>>();
function furnishTile(t: TileData, oldRoads: CityData["roads"]) {
  let done = furnished.get(t);
  if (!done) {
    const s = t.street ?? {};
    const street: StreetData = {
      ...EMPTY_STREET,
      stops: (s.stops ?? []).map(([lon, lat, name]) => ({ c: [lon, lat], name })),
      platforms: (s.platforms ?? [])
        .filter((p) => !platformOnRoad(p.g as LL[], t.roads ?? []))
        .map((p) => ({ ...p, roof: p.roof === 1 })),
      station: s.station ?? null,
    };
    const lamps = t.lamps ?? [];
    const near = ([x, y]: LL) =>
      lamps.some((l) => Math.abs(l[0] - x) < 0.003 && Math.abs(l[1] - y) < 0.002);
    const roads = [
      ...t.roads.flatMap(([cls, line]) => (cls < 3 ? [line] : [])),
      ...oldRoads.flatMap((r) => (r.cls < 3 && r.line.some(near) ? [r.line] : [])),
    ];
    done = furnish(
      street,
      lamps.map((c) => ({ c, ...overRoad(c, roads) })),
    );
    furnished.set(t, done);
  }
  return done;
}

/** How high each vehicle stood when it was last drawn. */
const stood = new WeakMap<Vehicle, number>();
/** Lifts a vehicle, or a part of it, onto the bridge or into the underpass it is driving through. */
const lifted = (p: Pose, v: Vehicle): Pose & { z: number; climb: number } => {
  const at = roadHeight(midRoad(p, v.cls), p.ux, p.uy, v.cls, stood.get(v));
  stood.set(v, at.z);
  return { ...p, ...at };
};
const walkerModel = (who: number, frame: number) => `walker-${who}-${frame}`;
const SAME_WALKERS = 64; // of one character in one frame of the stride; WALK_MOST share 112 of them
const PAVE_AGAIN_M = 120; // how far the view moves before the pavements are worked out again
const SHELTER_M: LL = [1.65, 0.8]; // half a bus shelter with its sign and bin
const SHELTER_MOVE_M = 6; // at most, to get out of the road
const TRACK_M = 1.5; // half the width of a tram, with a little room
const PLATFORM_M = 1; // the height of a station platform
/** Names a street by its ends, in network.json as on the tiles. */
const streetKey = (line: LL[]) =>
  [line[0]!, line[line.length - 1]!].flatMap((c) => c.map((x) => Math.round(x * 1e6))).join();
const PAINT_MAX_M = 0.05;
const LABEL_MAX_M = 2; // labels are drawn on the ground, so one far below its bus is left out

/** The way the road nearest to a stop runs, which its shelter stands along. */
function streetAt(graph: Traffic["graph"], c: LL): { ux: number; uy: number } {
  const x = (c[0] - graph.origin[0]) * KX;
  const y = (c[1] - graph.origin[1]) * KY;
  let [ux, uy] = [1, 0];
  let best = Infinity;
  for (const [from, edge] of roadsNear(graph, [x, y], 25)) {
    const p = graph.pos[from] as LL;
    const q = graph.pos[edge.to] as LL;
    const [dx, dy] = [q[0] - p[0], q[1] - p[1]];
    const len = Math.hypot(dx, dy);
    if (len < 0.5) continue;
    const f = Math.max(0, Math.min(1, ((x - p[0]) * dx + (y - p[1]) * dy) / (len * len)));
    const d = Math.hypot(p[0] + dx * f - x, p[1] + dy * f - y);
    if (d < best) {
      best = d;
      ux = dx / len;
      uy = dy / len;
    }
  }
  return { ux, uy };
}

/**
 * Where the shelter of a stop stands. Many stops are mapped on the road or the track itself, and
 * those move to the side, where nothing drives through them. Null if there is no room.
 */
export function shelterAt(
  graph: Traffic["graph"],
  c: LL,
): { c: LL; ux: number; uy: number } | null {
  const p: LL = [(c[0] - graph.origin[0]) * KX, (c[1] - graph.origin[1]) * KY];
  const lines = [graph.near, graph.tracks].flatMap((near) =>
    [...roadsNear({ near }, p, 20)].map(([from, e]) => ({
      a: graph.pos[from] as LL,
      b: graph.pos[e.to] as LL,
      clear: (e.cls === TRAM ? TRACK_M : (ROAD_M[e.cls] ?? 1)) + SHELTER_M[1],
    })),
  );
  const off = (q: LL, { a, b }: (typeof lines)[0]) => {
    const [dx, dy] = [b[0] - a[0], b[1] - a[1]];
    const f = ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / (dx * dx + dy * dy || 1);
    const t = Math.max(0, Math.min(1, f));
    return Math.hypot(a[0] + dx * t - q[0], a[1] + dy * t - q[1]);
  };
  const isClear = (q: LL) => lines.every((l) => off(q, l) >= l.clear);
  if (isClear(p)) return { c, ...streetAt(graph, c) };
  const { a, b } = lines.reduce((best, l) => (off(p, l) < off(p, best) ? l : best));
  const len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
  const [ux, uy] = [(b[0] - a[0]) / len, (b[1] - a[1]) / len];
  for (let d = 0.5; d <= SHELTER_MOVE_M; d += 0.5)
    for (const side of [d, -d]) {
      const q: LL = [p[0] + uy * side, p[1] - ux * side];
      if (isClear(q)) return { c: lonLat(graph.origin, q), ux, uy };
    }
  return null;
}

const lonLat = (origin: LL, m: LL): LL => [origin[0] + m[0] / KX, origin[1] + m[1] / KY];

export function addStreet(
  map: MlMap,
  data: CityData,
  before: string,
  getClock: () => number,
  /** Where things are drawn and buses run, which includes land the player is only looking at. */
  isOpen: (c: LL) => boolean,
  /** The player's own land, where garbage piles up. */
  isMine: (c: LL) => boolean,
  /** The tiles near the view, whose street furniture is drawn with the old town's. */
  nearTiles: () => TileData[],
  /** The open tiles near the view, which cars are kept on. */
  carTiles: () => ReadonlySet<TileId>,
  /** Whether a building near the view stands, by plot id. */
  isUp: (plot: number) => boolean,
  /** Says when the open land has changed. */
  landSize: () => number,
  /** The bays of the car parks near the view. */
  bays: () => Bay[],
): StreetLife {
  const { street } = data;
  const { fixed, points } = furnish(street, []);

  let sim: Traffic | null = null;
  const crowd = createCrowd();
  /** The pavements around the view, and the people who stand waiting there. */
  let pavements: Pavements | null = null;
  let waiting: (WalkerPose & { z?: number })[] = [];
  let busyStreets = new Set<string>(); // those without traffic but with many shops
  // Stop lines on the approach side, and the pack's stripes where people cross.
  const marks: Feature[] = [];
  const paintMarks = ({ signals, origin }: Traffic["graph"]) => {
    const mark = (m: LL, ux: number, uy: number, along: number, across: number, cls = 0) => {
      // Paint lies on the flat map, so a road that is raised or sunk goes without.
      if (Math.abs(roadHeight(lonLat(origin, m), ux, uy, cls).z) > PAINT_MAX_M) return;
      marks.push({
        type: "Feature",
        properties: {},
        geometry: {
          type: "Polygon",
          coordinates: [rect(lonLat(origin, m), ux, uy, along, across)],
        },
      });
    };
    for (const h of signals.heads) {
      const w = (ROAD_M[h.cls] ?? 1.5) / 2;
      mark([h.line[0] - h.uy * w, h.line[1] + h.ux * w], h.ux, h.uy, 0.16, w - 0.15, h.cls);
    }
    const rank = sim?.rank;
    if (rank) {
      // The bay of the taxi rank: a line along the kerb and one between each two spaces.
      const { graph } = sim as Traffic;
      const a = graph.pos[rank.from] as LL;
      const b = graph.pos[rank.edge.to] as LL;
      const ux = (b[0] - a[0]) / rank.edge.len;
      const uy = (b[1] - a[1]) / rank.edge.len;
      for (const { at, side, along, across } of bayLines())
        mark([a[0] + ux * at - uy * side, a[1] + uy * at + ux * side], ux, uy, along, across);
    }
    for (const c of signals.sites) {
      if (c.kind !== "crossing") continue;
      const half = ROAD_M[c.cls] ?? 1.5;
      for (let k = -half + STRIPE_M / 2; k < half; k += STRIPE_M)
        mark(
          [c.centre[0] - c.uy * k, c.centre[1] + c.ux * k],
          c.ux,
          c.uy,
          1.4,
          STRIPE_M / 4,
          c.cls,
        );
    }
  };

  // Platforms (marked "edge") may reach a little past the player's land, like the trains.
  const isNear = nearOpen(isOpen);
  const nearby = () => nearTiles().map((t) => furnishTile(t, data.roads));
  const furniture = () => {
    const near = nearby();
    const open = (all: Feature[]) =>
      all.filter((f) => (f.properties["edge"] ? isNear : isOpen)(firstPoint(f)));
    return Object.entries({
      "street-fixed": [...open(fixed), ...near.flatMap((t) => t.fixed)],
      "street-points": [...open(points), ...near.flatMap((t) => t.points)],
      "street-marks": open(marks),
    });
  };
  for (const [id, all] of furniture()) map.addSource(id, { type: "geojson", data: fc(all) });
  map.addSource("street-garbage", { type: "geojson", data: fc([]) });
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
  map.addLayer(
    {
      id: "street-smell",
      type: "circle",
      source: "street-garbage",
      minzoom: 14.5,
      paint: {
        "circle-radius": ["interpolate", ["exponential", 2], ["zoom"], 14.5, 4, 19, 70],
        "circle-color": SMELL,
        "circle-opacity": 0,
        "circle-blur": 0.9,
      },
    },
    before,
  );
  map.addLayer(extrusion("street-fixed", "street-fixed", ["get", "col"]), before);
  map.addLayer(
    {
      id: "street-marks",
      type: "fill",
      source: "street-marks",
      minzoom: 16,
      // Not quite opaque, or MapLibre draws it before the road surfaces, which then cover it.
      paint: { "fill-color": MARKING, "fill-opacity": 0.99 },
    },
    "buildings", // under everything that stands up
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
        "text-color": station ? RAILWAY : BUS,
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
  // Cars and lights are 3D models, drawn by a layer that loads with three.js.
  let models: VehicleLayer | null = null;
  let cabTypes: { id: string; black: boolean; colours: string[] }[] = [];
  const busModels: string[] = [];
  let stopped = false;
  interface Post {
    head: number;
    c: LL;
    ux: number;
    uy: number;
    z: number;
  }
  let allPosts: Post[] = [];
  let posts: Post[] = [];
  const saleModel = (id: string) => `sale-${id}`;
  const lotModel = (id: string) => `lot-${id}`;
  const busModel = (doubleDecker = false) => (doubleDecker ? "bus-double" : "bus-single");
  const shown: Aspect[] = [];
  const showSignals = (always = false) => {
    if (!sim || !models) return;
    const { graph, t } = sim;
    // Only the lights that stand on open land are drawn.
    const now = new Map(posts.map((p) => [p.head, headAspect(graph.signals, p.head, t)]));
    if (!always && [...now].every(([i, a]) => a === shown[i])) return;
    for (const [i, a] of now) shown[i] = a;
    for (const lens of [0, 1, 2]) {
      const lit = (p: Post) => LIT[now.get(p.head) ?? "red"][lens] ?? false;
      const on = LENS_LIT[lens] ?? "";
      models.place(
        `lens-${lens}`,
        posts.map((p) => ({ ...p, tint: lit(p) ? on : (LENS_OFF[lens] ?? "") })),
      );
      models.place(
        `halo-${lens}`,
        posts.filter(lit).map((p) => ({ ...p, tint: on })),
      );
    }
  };
  const showLamps = () =>
    models?.place(
      "lamp-post",
      nearby().flatMap((t) => t.lamps),
    );
  let litter = 0;
  const showLitter = () => {
    const lamps = litter ? nearby().flatMap((t) => t.lamps) : [];
    const heaps = lamps
      .filter(({ c }) => isMine(c) && chance(c) < litter * HEAPS_AT_WORST)
      .slice(0, HEAPS)
      .map(({ c }): Placed => {
        const a = chance([c[1], c[0]]) * 2 * Math.PI;
        const [ux, uy] = [Math.cos(a), Math.sin(a)];
        return { c: [c[0] + (ux * 0.9) / KX, c[1] + (uy * 0.9) / KY], ux, uy };
      });
    models?.place("garbage", heaps);
    (map.getSource("street-garbage") as GeoJSONSource | undefined)?.setData(
      fc(
        heaps.map(({ c }) => ({
          type: "Feature",
          properties: {},
          geometry: { type: "Point", coordinates: c },
        })),
      ),
    );
    const smell = smellOf({ open: true, litter });
    map.setPaintProperty("street-smell", "circle-opacity", smell ? 0.15 + 0.4 * smell : 0);
  };
  const setLitter = (share: number) => {
    if (share === litter) return;
    litter = share;
    showLitter();
  };
  const showParked = () => {
    for (const model of new Set(PARKED.map((p) => p.model)))
      models?.place(
        model,
        PARKED.filter((p) => p.model === model && isOpen(p.c)).map((p): Placed => {
          const a = (p.heading * Math.PI) / 180;
          return { c: p.c, ux: Math.sin(a), uy: Math.cos(a), tint: p.colour };
        }),
      );
  };
  /** Cars in the car parks in view: more by day than at night. */
  let fullness = -1;
  const showCarParks = () => {
    if (!models) return;
    fullness = Math.round(parkedShare(hourOf(getClock())) * FULLNESS_STEPS);
    const cars = PARKABLE.map((): Placed[] => []);
    if (map.getZoom() >= 14.5) {
      const share = fullness / FULLNESS_STEPS;
      const view = landInView(map);
      const [mx, my] = [KERB_BAY_M / KX, KERB_BAY_M / KY]; // for a car half in view
      const [w, e] = [view.getWest() - mx, view.getEast() + mx];
      const [s, n] = [view.getSouth() - my, view.getNorth() + my];
      const { lng, lat } = map.getCenter();
      const far = ([x, y]: LL) => ((x - lng) * KX) ** 2 + ((y - lat) * KY) ** 2;
      const taken = bays()
        .filter(({ c, order }) => {
          const [x, y] = c;
          return order < share && x > w && x < e && y > s && y < n && isOpen(c);
        })
        .map((bay) => ({ bay, d: far(bay.c) }))
        .sort((a, b) => a.d - b.d)
        .slice(0, IN_CAR_PARKS);
      for (const { bay } of taken) {
        const { kind, tint } = carFor(bay.pick, PARKABLE);
        const a = (bay.heading * Math.PI) / 180;
        cars[kind]?.push({ c: bay.c, ux: Math.sin(a), uy: Math.cos(a), tint });
      }
    }
    PARKABLE.forEach((k, i) => models?.place(lotModel(k.id), cars[i] ?? []));
  };
  const shelters = new Map<LL, ReturnType<typeof shelterAt>>();
  /** The place of a stop's shelter, worked out once. */
  const shelter = (stop: LL) => {
    let at = shelters.get(stop);
    if (at === undefined) shelters.set(stop, (at = shelterAt((sim as Traffic).graph, stop)));
    return at;
  };
  let pavedFor = "";
  let pavedAt: LL = [0, 0];
  /** The pavements around a place, made again when it or the land in view has changed enough. */
  const paveAround = (c: LL): Pavements => {
    const { graph } = sim as Traffic;
    const metresTo = ([x, y]: LL) => Math.hypot((x - c[0]) * KX, (y - c[1]) * KY);
    const key = [...carTiles()].sort().join();
    if (pavements && key === pavedFor && metresTo(pavedAt) < PAVE_AGAIN_M) return pavements;
    pavedFor = key;
    pavedAt = c;
    const reach = WALK_FAR_M + PAVE_AGAIN_M;
    const streets: Street[] = [];
    const add = (cls: number, line: LL[], name?: string) => {
      if (cls > 2) return;
      const fast = FAST.test(name ?? "") || (cls === 0 && !name); // as motorways have none
      const busy = busyStreets.has(streetKey(line));
      for (const part of onGround(line, cls))
        for (let i = 1; i < part.length; i++) {
          const [a, b] = [part[i - 1] as LL, part[i] as LL];
          const half = Math.hypot((a[0] - b[0]) * KX, (a[1] - b[1]) * KY) / 2;
          if (metresTo([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]) - half < reach)
            streets.push({ cls, line: [a, b], fast, busy });
        }
    };
    for (const r of data.roads) add(r.cls, r.line, r.name);
    const tiles = nearTiles();
    for (const t of tiles) for (const [cls, line, name] of t.roads) add(cls, line, name);
    const zebras = zebrasOf(graph).filter((z) => metresTo(z.at) < reach);
    const spots = new Map<string, LL>(); // both ways of one stop often share a place
    for (const { c: stop } of BUS_STOPS.values())
      if (metresTo(stop) < reach)
        spots.set(`${Math.round(stop[0] * 1e5)}_${Math.round(stop[1] * 1e5)}`, stop);
    const close = (ring: LL[]) => ring.some((p) => metresTo(p) < reach);
    const platforms = [...fixed, ...tiles.flatMap((t) => furnishTile(t, data.roads).fixed)]
      .flatMap(({ properties, geometry: g }) =>
        properties["b"] === 0 && g.type === "Polygon" ? [g.coordinates[0] as LL[]] : [],
      )
      .filter(close);
    const solid = [
      ...[data.oldPlots, ...tiles.map((t) => t.plots)].flatMap((plots) =>
        plots.flatMap((p) => (p.k !== "park" && close(p.g) ? [p.g] : [])),
      ),
      // Roads run over the water on bridges, which have no place for people yet.
      ...[data.water, ...tiles.map((t) => t.water)].flat(),
      ...platforms,
      ...[...spots.values()].flatMap((stop) => {
        const at = shelter(stop);
        return at ? [rect(at.c, at.ux, at.uy, ...SHELTER_M)] : [];
      }),
      ...PARKED.map(({ c: car, heading }) => {
        const a = (heading * Math.PI) / 180;
        return rect(car, Math.sin(a), Math.cos(a), ...HALF_CAR);
      }),
    ];
    const now = buildPavements(streets, zebras, graph.origin, solid);
    if (pavements) moveCrowd(pavements, now, crowd);
    pavements = now;

    const toM = ([x, y]: LL): LL => [(x - now.origin[0]) * KX, (y - now.origin[1]) * KY];
    waiting = [
      ...[...spots.values()].flatMap((stop) => waitingAt(now, toM(shelter(stop)?.c ?? stop))),
      ...platforms.flatMap((g) => onPlatform(g.map(toM)).map((p) => ({ ...p, z: PLATFORM_M }))),
    ];
    return now;
  };
  /** Brings people to the streets around the middle of the view. */
  const gather = () => {
    if (!sim || map.getZoom() < 14.5) return;
    const { lng, lat } = map.getCenter();
    const { clientWidth, clientHeight } = map.getCanvas();
    const pixel = (360 * KX) / (512 * 2 ** map.getZoom()); // metres
    const across = Math.max(clientWidth, clientHeight) * pixel;
    const reach = isLow(map)
      ? RIDE_REACH_M
      : Math.min(WALK_FAR_M, Math.max(WALK_NEAR_M, across * 1.2));
    const paved = paveAround([lng, lat]);
    const at: LL = [(lng - paved.origin[0]) * KX, (lat - paved.origin[1]) * KY];
    gatherCrowd(paved, crowd, at, reach, (m) => isOpen(lonLat(paved.origin, m)));
    showPeople();
  };
  let characters = 0; // none until their models have loaded
  /** Pedestrians on the pavements near the view, fewer at night. */
  const showPeople = () => {
    if (!models || !pavements || !characters) return;
    const share = 0.35 + 0.65 * trafficShare(hourOf(getClock()));
    const view = landInView(map);
    const [mx, my] = [14 / KX, 14 / KY];
    const [w, e] = [view.getWest() - mx, view.getEast() + mx];
    const [s, n] = [view.getSouth() - my, view.getNorth() + my];
    const lists = Array.from({ length: characters }, () =>
      Array.from({ length: STRIDE_FRAMES + 1 }, (): Placed[] => []),
    );
    const draw = ({ m, ux, uy, look, frame, z }: (typeof waiting)[0]) => {
      const c = lonLat(origin, m);
      if (c[0] < w || c[0] > e || c[1] < s || c[1] > n || !isOpen(c)) return;
      lists[look % characters]?.[frame]?.push({ c, ux, uy, ...(z ? { z } : {}) });
    };
    const { origin } = pavements;
    for (const p of walkerPoses(pavements, crowd.people, share)) draw(p);
    for (const p of waiting) if (p.look % 100 < share * 100) draw(p);
    lists.forEach((frames, who) =>
      frames.forEach((list, f) => models?.place(walkerModel(who, f), list)),
    );
  };
  /** One generic shelter at every bus, trolleybus and tram stop near the view, on open land. */
  const showStops = () => {
    if (!models || !sim) return;
    const view = landInView(map);
    const [mx, my] = [45 / KX, 45 / KY];
    const [w, e] = [view.getWest() - mx, view.getEast() + mx];
    const [s, n] = [view.getSouth() - my, view.getNorth() + my];
    const seen = new Set<string>();
    const list: Placed[] = [];
    for (const stop of BUS_STOPS.values()) {
      const c = stop.c;
      if (c[0] < w || c[0] > e || c[1] < s || c[1] > n || !isOpen(c)) continue;
      // Tram and bus platforms of one stop often share a place; keep one shelter for them.
      const key = `${Math.round(c[0] * 1e5)}_${Math.round(c[1] * 1e5)}`;
      if (seen.has(key)) continue;
      seen.add(key);
      const at = shelter(c);
      // The same blue stop sign in both cities, set along the street it serves.
      if (at) list.push({ ...at, tint: "#2f6fb2" });
    }
    models.place("stop", list);
  };
  let signs: PackedSigns | null = null;
  const showSigns = () => {
    if (!models || !signs) return;
    const lists = new Map(SIGN_KINDS.map((kind): [string, Placed[]] => [kind, []]));
    if (map.getZoom() >= SIGNS_ZOOM) {
      const view = landInView(map);
      // Half a view more on each side, so that a short pan finds them standing.
      const mx = (view.getEast() - view.getWest()) / 2;
      const my = (view.getNorth() - view.getSouth()) / 2;
      const [w, e] = [view.getWest() - mx, view.getEast() + mx];
      const [s, n] = [view.getSouth() - my, view.getNorth() + my];
      for (const tile of carTiles())
        for (const { kind, c, heading } of signsIn(signs, tile)) {
          if (c[0] < w || c[0] > e || c[1] < s || c[1] > n || !isOpen(c)) continue;
          const a = (heading * Math.PI) / 180;
          lists.get(kind)?.push({ c, ux: Math.sin(a), uy: Math.cos(a) });
        }
    }
    for (const [kind, list] of lists) models.place(`sign-${kind}`, list);
  };
  const addSigns = async (layer: VehicleLayer) => {
    const [{ loadRoadSigns }, packed] = await Promise.all([
      import("./roadSignModels"),
      loadSigns(),
    ]);
    const meshes = await loadRoadSigns(SIGN_SCALE);
    if (stopped) return;
    for (const mesh of meshes) layer.addMesh(`sign-${mesh.name}`, mesh, SIGNS);
    signs = packed;
    layer.setDarkness(dark);
    showSigns();
  };
  // People arrive and leave all day, also when nothing else on the streets moves.
  const comings = setInterval(() => {
    const now = Math.round(parkedShare(hourOf(getClock())) * FULLNESS_STEPS);
    if (now !== fullness && !document.hidden) showCarParks();
  }, 500);
  const strays = setInterval(() => {
    if (!document.hidden) gather(); // for those who have walked out of reach
  }, 5000);
  const look = () => {
    showCarParks();
    showStops();
    gather();
    showSigns();
  };
  let ridden: Bus | null = null;
  let passenger: Passenger | undefined;
  const onMoved = () => {
    if (!ridden) look(); // a ride moves the map at every frame, and says itself when to look
  };
  map.on("moveend", onMoved);
  /** Cars for sale outside the dealerships that stand, with a flag at the end of each row. */
  let forSale = "";
  const showForecourts = (always = false) => {
    if (!models) return;
    const up = FORECOURTS.filter((f) => isUp(f.plot));
    const key = up.map((f) => f.plot).join();
    if (!always && key === forSale) return;
    forSale = key;
    const cars = PARKABLE.map((): Placed[] => []);
    for (const { c, heading, pick } of carsForSale(isUp)) {
      const { kind, tint } = carFor(pick, PARKABLE);
      const a = (heading * Math.PI) / 180;
      cars[kind]?.push({ c, ux: Math.sin(a), uy: Math.cos(a), tint });
    }
    PARKABLE.forEach((k, i) => models?.place(saleModel(k.id), cars[i] ?? []));
    models.place(
      "flag",
      up.flatMap((f) =>
        f.flags.map(([x, y]): Placed => {
          const a = (f.heading * Math.PI) / 180;
          const tint = FLAGS[f.plot % FLAGS.length] ?? "";
          return { c: lonLat(f.c, [x, y]), ux: Math.sin(a), uy: Math.cos(a), tint };
        }),
      ),
    );
  };
  const showPosts = () => {
    posts = allPosts.filter((p) => isOpen(p.c));
    models?.place("signal", posts);
    showSignals(true);
  };
  const loadModels = (origin: LL) =>
    Promise.all([
      import("maplibre-gl"),
      import("./vehicleLayer"),
      import("./vehicleModels"),
      import("./busModels"),
      CITY.id === "bratislava" ? import("./mhdModels") : null,
    ]).then(([ml, { createVehicleLayer }, m, { buildRoutemaster, buildSingleDecker }, mhd]) => {
      if (stopped) return;
      const layer = createVehicleLayer(map, ml.MercatorCoordinate, "street-models", origin, 14.5);
      map.addLayer(layer, before);
      // The cars come in a file of their own, so everything else need not wait for them.
      void import("./carModels")
        .then(({ loadCars }) => loadCars())
        .then((cars) => {
          if (stopped) return;
          for (const { id, road, lot } of cars) {
            layer.addModel(id, road, CARS);
            if (!lot) continue;
            layer.addModel(saleModel(id), { skin: road.skin }, FOR_SALE);
            layer.addModel(lotModel(id), lot, IN_CAR_PARKS);
          }
          showForecourts(true);
          showCarParks();
        })
        .catch(() => undefined); // without them the roads are only emptier
      layer.addModel("flag", m.buildFlag(), FOR_SALE);
      const addBus = (id: string, model: Model, max: number) => {
        layer.addModel(id, model, max);
        busModels.push(id);
      };
      for (const double of [true, false]) {
        const most = BUS_ROUTES.filter((r) => !typesOn(r).length && !!r.doubleDecker === double);
        addBus(
          busModel(double),
          double ? buildRoutemaster() : buildSingleDecker(),
          most.reduce((n, r) => n + r.buses, 0),
        );
      }
      if (mhd)
        for (const id of new Set(BUS_ROUTES.flatMap(typesOn))) {
          const most = BUS_ROUTES.filter((r) => typesOn(r).includes(id));
          const max = most.reduce((n, r) => n + r.buses, 0);
          mhd.buildStock(id).forEach((part, i) => addBus(`${id}-${i}`, part, max));
        }
      for (const t of m.CAB_MODELS) layer.addModel(t.id, t.build(), TAXI.spaces);
      layer.addModel("estima", m.buildEstima(), PARKED.length);
      layer.addModel("hrv", m.buildHrv(), PARKED.length);
      layer.addModel("a1", m.buildA1(), PARKED.length);
      layer.addModel("troc", m.buildTroc(), PARKED.length);
      layer.addModel("astragtc", m.buildAstraGtc(), PARKED.length);
      layer.addModel("voyager", m.buildVoyager(), PARKED.length);
      layer.addModel("yariscross", m.buildYarisCross(), PARKED.length);
      layer.addModel("lamp-post", m.buildLampPost(), LAMPS);
      layer.addModel("garbage", m.buildGarbage(), HEAPS);
      layer.addModel("signal", m.buildSignalPost(), allPosts.length);
      layer.addModel("stop", m.buildStop(), BUS_STOPS.size);
      for (const lens of [0, 1, 2]) {
        layer.addModel(`lens-${lens}`, m.buildLens(lens), allPosts.length);
        layer.addModel(`halo-${lens}`, m.buildHalo(lens), allPosts.length);
      }
      cabTypes = m.CAB_MODELS;
      models = layer;
      showPosts();
      showParked();
      showPeople();
      showStops();
      void addSigns(layer).catch(() => undefined); // the streets do without them
      showForecourts(true);
      showCarParks();
      showLamps();
      showLitter();
      layer.setDarkness(dark);
      // The people come in a file of their own, and the streets don't wait for them.
      void import("./walkers")
        .then((w) => w.loadWalkers())
        .then(({ people: shapes, picture }) => {
          if (stopped) return;
          layer.setPeoplePicture(picture);
          shapes.forEach((frames, who) =>
            frames.forEach((shape, f) =>
              layer.addModel(walkerModel(who, f), { people: shape }, SAME_WALKERS),
            ),
          );
          characters = shapes.length;
          showPeople();
        })
        .catch(() => undefined);
    });

  const setDarkness = (d: number) => {
    dark = d;
    map.setPaintProperty(
      "street-fixed",
      "fill-extrusion-color",
      dayNight(d, ["to-color", ["get", "col"]], ["to-color", ["get", "ncol"]]) as never,
    );
    map.setPaintProperty("street-glow", "circle-opacity", 0.03 + 0.62 * d);
    map.setPaintProperty("street-marks", "fill-color", mix(MARKING, MARKING_NIGHT, d));
    models?.setDarkness(d);
  };

  // Cars keep near the view, and buses to open land.
  let fleet: Record<string, number> = {};
  let taxis = OTHERS;
  let known = -1;
  const showBusLand = (on: Traffic) => {
    if (known !== landSize()) setBusLand(on, (tile) => isOpen(tileCentre(tile)));
    known = landSize();
  };
  const showTraffic = () => {
    if (!sim) return;
    showBusLand(sim);
    setCabs(sim, taxis);
    setCarArea(sim, carTiles(), CARS);
  };
  const setFleet = (buses: Record<string, number>) => {
    fleet = buses;
    if (!sim) return;
    showBusLand(sim); // first, so that new buses are spread over all of it
    setBusFleet(sim, fleet);
  };

  const setTaxis = (t: Taxis) => {
    taxis = t.rank ? t : OTHERS;
    if (sim) setCabs(sim, taxis);
  };

  const refresh = () => {
    for (const [id, all] of furniture())
      (map.getSource(id) as GeoJSONSource | undefined)?.setData(fc(all));
    showPosts();
    showParked();
    showCarParks();
    gather();
    showStops();
    showSigns();
    showLamps();
    if (litter) showLitter();
    showTraffic();
  };

  // People who ask for reduced motion get the street furniture without moving traffic.
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let raf = 0;
  const start = (net: RawNetwork) => {
    if (stopped || sim) return;
    sim = createTraffic(networkFrom(net), { cars: 0, buses: false });
    const walks = networkFrom({ roads: net.walks ?? [], signals: [], exits: [], drives: {} }).roads;
    busyStreets = new Set(walks.flatMap((r) => (r.cls === 0 ? [streetKey(r.line)] : [])));
    const { signals, origin } = sim.graph;
    paintMarks(sim.graph);
    allPosts = signals.heads.flatMap((h, head) =>
      h.posts.map((p) => ({
        head,
        c: lonLat(origin, p),
        ux: h.ux,
        uy: h.uy,
        z: roadHeight(lonLat(origin, h.line), h.ux, h.uy, h.cls).z,
      })),
    );
    refresh();
    setFleet(fleet);
    void loadModels(origin).catch(() => undefined); // without three.js the streets are only emptier
    if (!still) raf = requestAnimationFrame(tick);
  };
  const stop = () => {
    stopped = true;
    clearInterval(comings);
    clearInterval(strays);
    map.off("moveend", onMoved);
    cancelAnimationFrame(raf);
  };

  /** Whether the cars at a zebra are held from now until someone is across. */
  const mayCross = (site: number, seconds: number) => {
    const { graph, t } = sim as Traffic;
    const lights = graph.signals.sites[site];
    return !!lights && [0, seconds].every((s) => aspectAt(lights, 0, t + s) === "red");
  };
  const busAt: StreetLife["busAt"] = (p) => {
    if (!sim || still || map.getZoom() < 14.5) return null;
    const perMetre = (512 * 2 ** map.getZoom()) / (360 * KX); // pixels
    const reach = Math.max(FINGER_PX, 1.6 * perMetre);
    // A vehicle is drawn above the ground it stands on.
    const up = 1.5 * perMetre * Math.sin((map.getPitch() * Math.PI) / 180);
    const out = new Set(activeVehicles(sim, trafficShare(hourOf(getClock()))));
    let best: ReturnType<StreetLife["busAt"]> = null;
    let nearest = reach;
    for (const bus of sim.buses) {
      const v = bus.vehicle;
      if (!v || !out.has(v)) continue;
      const parts = partsOf(v);
      partPoses(sim, v).forEach(({ c, ux, uy }, i) => {
        if (!isOpen(c)) return;
        for (const along of [-0.4, 0, 0.4]) {
          const d = along * (parts[i] ?? 0);
          const q = map.project([c[0] + (ux * d) / KX, c[1] + (uy * d) / KY]);
          const off = Math.hypot(q.x - p.x, q.y - up - p.y);
          if (off < nearest) {
            nearest = off;
            best = { bus, y: q.y };
          }
        }
      });
    }
    return best;
  };
  /** Takes the passenger to where their vehicle is now. */
  const carry = (on: Traffic, bus: Bus, seconds: number) => {
    if (!on.buses.includes(bus)) return passenger?.onGone();
    const v = bus.vehicle;
    const p = v && partPoses(on, v)[0];
    if (!v || !p || !isOpen(p.c)) {
      bus.away = Math.min(bus.away, AWAY_ON_BOARD_S);
      return passenger?.follow(null, seconds, undefined);
    }
    const { c, ux, uy, z, climb } = lifted(p, v);
    const half = (partsOf(v)[0] ?? 0) / 2;
    const nose: LL = [c[0] + (ux * half) / KX, c[1] + (uy * half) / KY];
    const stop = v.run?.trip.halts[v.run.halt]?.stop.name;
    passenger?.follow({ c: nose, ux, uy, z: z + climb * half, climb }, seconds, stop);
  };
  const ride: StreetLife["ride"] = (bus, by) => {
    ridden = bus;
    passenger = by;
    if (sim) sim.ridden = bus;
  };
  let last = performance.now();
  let drawn = 0;
  const tick = (now: number) => {
    raf = requestAnimationFrame(tick);
    const dt = Math.min(0.1, (now - last) / 1000);
    last = now;
    if (document.hidden || !sim) return;
    const hour = hourOf(getClock());
    const share = trafficShare(hour);
    stepTraffic(sim, dt, share);
    if (pavements) stepPeople(pavements, crowd.people, dt, mayCross);
    if (now - drawn < (ridden ? 28 : 40) || (!ridden && map.getZoom() < 14.5)) return;
    const seconds = Math.min(0.1, (now - drawn) / 1000);
    drawn = now;
    if (ridden) carry(sim, ridden, seconds);
    const unseen = passenger?.looksBack() ? ridden?.vehicle : null;
    showSignals();
    const numbers: Feature[] = [];
    const buses = new Map(busModels.map((id): [string, Placed[]] => [id, []]));
    const showBus = (id: string, p: Placed) => buses.get(id)?.push(p);
    const cars = CAR_KINDS.map((): Placed[] => []);
    for (const v of activeVehicles(sim, share)) {
      if (v === unseen) continue;
      if (v.kind === "cab") continue; // drawn below, with those at the rank
      const p = lifted(vehiclePose(sim, v), v);
      if (!isOpen(p.c)) continue;
      if (v.kind === "car") {
        const { kind, tint } = carFor(v.tint);
        cars[kind]?.push({ ...p, tint });
        continue;
      }
      const route = v.run?.route;
      if (!route) continue;
      const col = BUS_COLOURS[route.operator];
      const stock = v.run?.stock;
      if (stock)
        partPoses(sim, v).forEach((q, i) =>
          showBus(`${stock}-${i}`, { ...lifted(q, v), tint: col }),
        );
      else showBus(busModel(route.doubleDecker), { ...p, tint: col });
      if (Math.abs(p.z) > LABEL_MAX_M) continue;
      numbers.push({
        type: "Feature",
        properties: { n: route.no, col },
        geometry: { type: "Point", coordinates: p.c },
      });
    }
    CAR_KINDS.forEach((k, i) => models?.place(k.id, cars[i] ?? []));
    for (const { id, black, colours } of cabTypes) {
      const cabs = (sim.rank?.cabs ?? []).flatMap((c) => {
        const p = c.black === black && sim ? vehiclePose(sim, c.vehicle) : null;
        return p && isOpen(p.c)
          ? [{ ...lifted(p, c.vehicle), tint: colours[c.vehicle.tint % colours.length] }]
          : [];
      });
      models?.place(id, cabs as Placed[]);
    }
    for (const [id, copies] of buses) models?.place(id, copies);
    showPeople();
    (map.getSource("street-bus-numbers") as GeoJSONSource | undefined)?.setData(fc(numbers));
  };
  return {
    start,
    stop,
    look,
    busAt,
    ride,
    setDarkness,
    refresh,
    showForecourts,
    showCarParks,
    setFleet,
    setTaxis,
    setLitter,
  };
}
