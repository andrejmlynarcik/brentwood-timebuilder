// Real bus routes through Brentwood: which stops each one serves, the way it drives between
// them, and the buses running on it. Pure TypeScript: no React, no map imports.
// Routes and stop order: bustimes.org timetables, December 2026. Stop positions: OpenStreetMap,
// or the published stop position where OpenStreetMap has none.
import {
  KX,
  KY,
  newVehicle,
  type Graph,
  type LL,
  type RoadIn,
  type StreetData,
  type Traffic,
  type Vehicle,
} from "./traffic";

export interface BusStop {
  name: string;
  c: LL;
  /** The position is not reliable to one side of the road, so either direction may use it. */
  either?: true;
}

const stop = (name: string, lon: number, lat: number): BusStop => ({ name, c: [lon, lat] });
const shared = (name: string, lon: number, lat: number): BusStop => ({
  name,
  c: [lon, lat],
  either: true,
});

// A trailing N, E, S or W is the way buses are heading when they call there.
export const BUS_STOPS = {
  stationN: stop("Brentwood Railway Station", 0.299024, 51.613415),
  stationS: stop("Brentwood Railway Station", 0.299419, 51.614045),
  queensN: stop("Queens Road Roundabout", 0.299619, 51.615682),
  queensS: stop("Queens Road Roundabout", 0.299301, 51.617047),
  crownE: stop("Crown Street (Stop K)", 0.299256, 51.619703),
  crownW: stop("Crown Street (Stop J)", 0.299319, 51.619605),
  highA: stop("High Street (Stop A)", 0.304969, 51.621176),
  highB: stop("High Street (Stop B)", 0.304745, 51.621119),
  highC: stop("High Street (Stop C)", 0.304513, 51.621055),
  highE: stop("High Street (Stop E)", 0.305051, 51.620975),
  highF: stop("High Street (Stop F)", 0.304645, 51.620861),
  highG: stop("High Street (Stop G)", 0.304461, 51.620812),
  sainsburys: stop("Brentwood Sainsbury's", 0.304236, 51.621742),
  // London Road
  parishHall: shared("South Weald Parish Hall", 0.280065, 51.613769),
  kavanaghs: shared("Kavanaghs Road", 0.285066, 51.615263),
  cemeteryE: stop("London Road Cemetery", 0.291357, 51.617324),
  cemeteryW: stop("London Road Cemetery", 0.290637, 51.616991),
  policeE: stop("Police Station", 0.295539, 51.618802),
  policeW: stop("Police Station", 0.295275, 51.61861),
  // Ongar Road and Doddinghurst Road
  northRoad: stop("North Road", 0.302991, 51.623543),
  burland: stop("Burland Road", 0.301918, 51.624581),
  doddinghurstE: stop("Doddinghurst Road", 0.300274, 51.625756),
  doddinghurstW: stop("Doddinghurst Road", 0.299255, 51.626164),
  robinHoodE: stop("The Robin Hood", 0.29541, 51.628066),
  robinHoodW: stop("The Robin Hood", 0.295183, 51.627995),
  ongarRoad: stop("Ongar Road", 0.299471, 51.626501),
  kimpton: shared("Kimpton Avenue", 0.298598, 51.629229),
  highland: stop("Highland Avenue", 0.304401, 51.625687),
  retreat: stop("The Retreat", 0.291063, 51.62618),
  calcott: stop("Calcott Close", 0.28985, 51.625323),
  porters: stop("Porters Close", 0.288504, 51.625565),
  highwood: stop("Highwood Close", 0.290135, 51.627826),
  // Shenfield Road
  middletonHallE: stop("Middleton Hall Lane", 0.311304, 51.623859),
  middletonHallW: stop("Middleton Hall Lane", 0.311286, 51.623778),
  crescentE: stop("Crescent Drive", 0.313334, 51.624853),
  crescentW: stop("Crescent Drive", 0.312581, 51.624388),
  middletonRoadE: stop("Middleton Road", 0.31506, 51.626123),
  middletonRoadW: stop("Middleton Road", 0.316117, 51.62701),
  // Ingrave Road and Cherry Avenue
  wilsons: stop("Wilsons Corner", 0.306121, 51.620814),
  councilE: stop("Council Offices", 0.30865, 51.618542),
  councilW: stop("Council Offices", 0.308449, 51.618564),
  queensRoadW: stop("Queen's Road", 0.30678, 51.619916),
  commonE: stop("Shenfield Common", 0.311787, 51.617446),
  commonW: stop("Shenfield Common", 0.311713, 51.617403),
  hogarth: shared("Hogarth Avenue", 0.315129, 51.615546),
  bridgeE: stop("Bridge Close", 0.31774, 51.613557),
  bridgeW: stop("Bridge Close", 0.317585, 51.613573),
  masonsE: stop("Masons", 0.319986, 51.612077),
  masonsW: stop("Masons", 0.319904, 51.612025),
  orchard: stop("Orchard Avenue", 0.317593, 51.614292),
  mapleE: stop("Maple Close", 0.320308, 51.614004),
  mapleW: stop("Maple Close", 0.319192, 51.613954),
  cherry: shared("Cherry Avenue", 0.324365, 51.613727),
  // Warley
  warleyMountN: stop("Warley Mount", 0.298685, 51.611258),
  warleyMountS: stop("Warley Mount", 0.298768, 51.610285),
  mountCrescent: stop("Mount Crescent", 0.30233, 51.611229),
  southDrive: stop("South Drive", 0.304811, 51.609777),
  hartswood: stop("Hartswood Road", 0.31018, 51.609977),
  uplands: stop("Uplands Road", 0.310006, 51.609118),
  headley: stop("Headley Chase", 0.305573, 51.608566),
  rhapsody: shared("Rhapsody Crescent", 0.290223, 51.609184),
  clements: stop("Clements Park School", 0.290477, 51.610526),
  crescentRoad: stop("Crescent Road", 0.293669, 51.611381),
} satisfies Record<string, BusStop>;

/** Where the roads in the game leave the map, and where buses go from there. */
const EXITS = {
  toRomford: [0.275557, 51.612211],
  toOngar: [0.293435, 51.62828],
  toPilgrimsHatch: [0.297347, 51.631955],
  toShenfield: [0.321152, 51.63062],
  toIngrave: [0.324477, 51.610315],
  toHutton: [0.324781, 51.613678],
  toWarley: [0.297667, 51.60762],
  // The estate roads meet Ongar Road just off the map.
  toCostead: [0.292601, 51.628013],
  toGreenshaw: [0.29267, 51.628078],
  toClementsPark: [0.291017, 51.608251],
} satisfies Record<string, LL>;

type Place = keyof typeof BUS_STOPS | keyof typeof EXITS;

export interface BusRoute {
  no: string;
  operator:
    | "Stagecoach London"
    | "First Essex"
    | "NIBSbuses"
    | "Central Connect"
    | "Brentwood Community Transport";
  doubleDecker?: true;
  buses: number;
  /** Trips across the map, in order and then round again. Between two trips the bus is off the map. */
  trips: Place[][];
}

const FROM_STATION: Place[] = ["stationN", "queensN", "crownE"];
const TO_STATION: Place[] = ["crownW", "queensS", "stationS"];
const FROM_WARLEY: Place[] = ["toWarley", "warleyMountN", ...FROM_STATION];
const TO_WARLEY: Place[] = [...TO_STATION, "warleyMountS", "toWarley"];
const TO_SHENFIELD: Place[] = ["middletonHallE", "crescentE", "middletonRoadE", "toShenfield"];
const FROM_SHENFIELD: Place[] = ["toShenfield", "middletonRoadW", "crescentW", "middletonHallW"];
const TO_HUTTON: Place[] = [
  "wilsons",
  "councilE",
  "commonE",
  "hogarth",
  "orchard",
  "mapleE",
  "cherry",
  "toHutton",
];
const FROM_HUTTON: Place[] = [
  "toHutton",
  "cherry",
  "mapleW",
  "hogarth",
  "commonW",
  "councilW",
  "queensRoadW",
];
const FROM_ONGAR: Place[] = ["toOngar", "robinHoodE", "doddinghurstE", "burland"];
const TO_ONGAR: Place[] = ["northRoad", "doddinghurstW", "robinHoodW", "toOngar"];
const FROM_HATCH: Place[] = ["toPilgrimsHatch", "kimpton", "doddinghurstE", "burland"];
const TO_HATCH: Place[] = ["northRoad", "ongarRoad", "kimpton", "toPilgrimsHatch"];
const COSTEAD: Place[] = ["toCostead", "retreat", "calcott", "porters", "highwood", "toGreenshaw"];
// Between these two the bus is off the map, on the south side of Warley.
const TO_WARLEY_ESTATES: Place[] = [
  ...TO_STATION,
  ...(["mountCrescent", "southDrive", "hartswood", "uplands", "headley", "toWarley"] as const),
];
const FROM_CLEMENTS_PARK: Place[] = [
  "toClementsPark",
  "rhapsody",
  "clements",
  "crescentRoad",
  ...FROM_STATION,
];

/** Every public route that runs through Brentwood; school-day-only and summer-only services are left out. */
export const BUS_ROUTES: BusRoute[] = [
  {
    no: "498",
    operator: "Stagecoach London",
    doubleDecker: true,
    buses: 3,
    trips: [
      [
        ...([
          "toRomford",
          "parishHall",
          "kavanaghs",
          "cemeteryE",
          "policeE",
          "crownE",
          "highA",
          "sainsburys",
        ] as const),
        ...([
          "highF",
          "crownW",
          "policeW",
          "cemeteryW",
          "kavanaghs",
          "parishHall",
          "toRomford",
        ] as const),
      ],
    ],
  },
  {
    no: "81",
    operator: "NIBSbuses",
    buses: 2,
    trips: [[...FROM_SHENFIELD, "highG", ...TO_STATION, ...FROM_STATION, "highA", ...TO_SHENFIELD]],
  },
  {
    no: "351",
    operator: "First Essex",
    buses: 2,
    trips: [
      [...FROM_SHENFIELD, "highG", ...TO_WARLEY],
      [...FROM_WARLEY, "highA", ...TO_SHENFIELD],
    ],
  },
  {
    no: "9",
    operator: "NIBSbuses",
    buses: 1,
    trips: [[...FROM_HUTTON, "highE", ...TO_STATION, ...FROM_STATION, "highB", ...TO_HUTTON]],
  },
  {
    no: "21",
    operator: "NIBSbuses",
    buses: 1,
    trips: [[...FROM_ONGAR, "highF", ...TO_STATION, ...FROM_STATION, "highB", ...TO_ONGAR]],
  },
  {
    no: "60",
    operator: "Central Connect",
    buses: 1,
    trips: [
      [...FROM_WARLEY, "highC", ...TO_HATCH],
      [...FROM_HATCH, "highG", ...TO_WARLEY],
    ],
  },
  {
    no: "251",
    operator: "Central Connect",
    buses: 1,
    trips: [
      [...FROM_SHENFIELD, "highE", ...TO_WARLEY],
      [...FROM_WARLEY, "highB", ...TO_SHENFIELD],
    ],
  },
  {
    no: "808",
    operator: "Brentwood Community Transport",
    buses: 1,
    trips: [
      ["toShenfield", "crescentW", "middletonHallW", "highE", ...TO_WARLEY],
      [...FROM_WARLEY, "highA", "middletonHallE", "toShenfield"],
    ],
  },
  {
    no: "61",
    operator: "NIBSbuses",
    buses: 1,
    trips: [[...FROM_HATCH, ...TO_STATION, ...FROM_STATION, "highB", ...TO_HATCH]],
  },
  {
    no: "64",
    operator: "Central Connect",
    buses: 1,
    trips: [
      [...FROM_WARLEY, "highB", ...TO_ONGAR],
      [...FROM_ONGAR, "highG", ...TO_WARLEY],
    ],
  },
  {
    no: "269",
    operator: "NIBSbuses",
    buses: 1,
    trips: [[...FROM_WARLEY, "highB", "northRoad", "highland", "highE", ...TO_WARLEY]],
  },
  {
    no: "565",
    operator: "NIBSbuses",
    buses: 1,
    trips: [
      [
        ...([
          "toIngrave",
          "masonsW",
          "bridgeW",
          "hogarth",
          "commonW",
          "councilW",
          "queensRoadW",
        ] as const),
        ...(["northRoad", "highland", "highE"] as const),
        ...TO_STATION,
        ...FROM_STATION,
        ...([
          "highC",
          "wilsons",
          "councilE",
          "commonE",
          "hogarth",
          "bridgeE",
          "masonsE",
          "toIngrave",
        ] as const),
      ],
    ],
  },
  {
    no: "71",
    operator: "NIBSbuses",
    buses: 1,
    trips: [
      COSTEAD,
      [...FROM_ONGAR, "highE", ...TO_WARLEY_ESTATES],
      [...FROM_CLEMENTS_PARK, "highC", ...TO_ONGAR],
    ],
  },
  {
    no: "72",
    operator: "NIBSbuses",
    buses: 1,
    trips: [
      COSTEAD,
      [...FROM_ONGAR, "highE", ...TO_WARLEY_ESTATES],
      [...FROM_CLEMENTS_PARK, "highC", ...TO_ONGAR],
      COSTEAD,
    ],
  },
  {
    no: "37",
    operator: "First Essex",
    buses: 1,
    trips: [[...FROM_HATCH, "highG", ...TO_STATION, ...FROM_STATION, "highC", ...TO_HATCH]],
  },
  {
    no: "80A",
    operator: "First Essex",
    buses: 1,
    trips: [[...FROM_SHENFIELD, "highF", ...TO_STATION, ...FROM_STATION, "highB", ...TO_HUTTON]],
  },
  {
    no: "80C",
    operator: "First Essex",
    buses: 1,
    trips: [[...FROM_HUTTON, "highF", ...TO_STATION, ...FROM_STATION, "highB", ...TO_SHENFIELD]],
  },
];

/**
 * Roads in brentwood.json (by index) that are one-way: the two halves of a split road, and the
 * roundabouts at Wilson's Corner, William Hunter Way and Queen's Road. Traffic follows the line.
 */
export const ONE_WAY_ROADS = [
  ...[28, 376, 377, 460, 624, 625, 629, 630, 669, 760, 761, 1155, 1156, 1157, 1158], // William Hunter Way
  ...[627, 628, 739, 740, 741, 742, 743, 744, 764, 772, 1121, 1192, 1193], // Wilson's Corner
  ...[369, 370, 371, 388, 389, 390, 413, 414, 545], // Queen's Road
];

const oneWay = new Set(ONE_WAY_ROADS);
/** The town's roads with the one-way ones marked. */
export const withOneWay = (roads: RoadIn[]): RoadIn[] =>
  roads.map((r, i) => (oneWay.has(i) ? { ...r, oneWay: true } : r));

/** Stops to draw: the routes' own, plus any others in the street data. */
export function allBusStops(street: StreetData): { c: LL; name: string }[] {
  const ours: { c: LL; name: string }[] = Object.values(BUS_STOPS);
  const near = (a: LL, b: LL) => Math.hypot((a[0] - b[0]) * KX, (a[1] - b[1]) * KY) < 5;
  return [...ours, ...street.stops.filter((s) => !ours.some((o) => near(o.c, s.c)))];
}

export interface BusTrip {
  nodes: number[];
  /** Metres from the start of the trip to each node. */
  cum: number[];
  /** Halts in travel order: s metres along the stretch from nodes[i] to nodes[i + 1]. */
  halts: { i: number; s: number; stop: BusStop }[];
}
export interface BusPlan {
  route: BusRoute;
  trips: BusTrip[];
}

/** What a bus on the road carries: its trip, and how far along it is. */
export interface BusRun {
  route: BusRoute;
  trip: BusTrip;
  planned: number; // stretches already handed out as the next one to drive
  at: number; // stretch the bus is on now
  halt: number; // next halt
}

const STOP_SNAP_M = 30;
const CLASS_COST = [1, 1.4, 4]; // buses keep to bigger roads
const U_TURN_COST = 600;

interface Arc {
  a: number;
  b: number;
}
interface Spot {
  arcs: Arc[];
  along: number;
  len: number;
}

function planner(g: Graph) {
  const n = g.pos.length;
  const id = (a: number, b: number) => a * n + b;
  const nodeOf = (p: LL) => g.index.get(`${p[0]},${p[1]}`);

  const spots = new Map<BusStop, Spot | null>();
  /** The stretch of road a stop is on, in the direction that has the stop on the left. */
  const snap = (s: BusStop): Spot | null => {
    const known = spots.get(s);
    if (known !== undefined) return known;
    const x = (s.c[0] - g.origin[0]) * KX;
    const y = (s.c[1] - g.origin[1]) * KY;
    let bestD = STOP_SNAP_M;
    let best: Spot | null = null;
    g.adj.forEach((edges, a) => {
      const p = g.pos[a] as LL;
      for (const e of edges) {
        if (e.cls > 1 || e.wrongWay) continue;
        const q = g.pos[e.to] as LL;
        const ux = (q[0] - p[0]) / e.len;
        const uy = (q[1] - p[1]) / e.len;
        const along = Math.min(e.len, Math.max(0, (x - p[0]) * ux + (y - p[1]) * uy));
        const d = Math.hypot(p[0] + ux * along - x, p[1] + uy * along - y);
        const left = ux * (y - p[1]) - uy * (x - p[0]) >= 0;
        if (d >= bestD || (!left && !s.either)) continue;
        bestD = d;
        const arcs = [{ a, b: e.to }];
        if (s.either && !g.adj[e.to]?.find((x) => x.to === a)?.wrongWay)
          arcs.push({ a: e.to, b: a });
        best = { arcs, along, len: e.len };
      }
    });
    spots.set(s, best);
    return best;
  };

  /** Cheapest drive from the end of one stretch to the end of any of the goals. */
  const drive = (from: Arc, goals: Arc[]): number[] | null => {
    const goal = new Set(goals.map((x) => id(x.a, x.b)));
    const cost = new Map<number, number>([[id(from.a, from.b), 0]]);
    const back = new Map<number, number>();
    const done = new Set<number>();
    const heap: [number, number][] = [[0, id(from.a, from.b)]];
    const push = (item: [number, number]) => {
      let i = heap.push(item) - 1;
      while (i > 0) {
        const up = (i - 1) >> 1;
        if ((heap[up] as [number, number])[0] <= item[0]) break;
        heap[i] = heap[up] as [number, number];
        i = up;
      }
      heap[i] = item;
    };
    const pop = (): [number, number] => {
      const top = heap[0] as [number, number];
      const last = heap.pop() as [number, number];
      if (heap.length) {
        let i = 0;
        for (;;) {
          let c = 2 * i + 1;
          if (c >= heap.length) break;
          if (
            c + 1 < heap.length &&
            (heap[c + 1] as [number, number])[0] < (heap[c] as [number, number])[0]
          )
            c++;
          if ((heap[c] as [number, number])[0] >= last[0]) break;
          heap[i] = heap[c] as [number, number];
          i = c;
        }
        heap[i] = last;
      }
      return top;
    };
    while (heap.length) {
      const [d, arc] = pop();
      if (done.has(arc)) continue;
      done.add(arc);
      if (d > 0 && goal.has(arc)) {
        const nodes: number[] = [];
        for (let x: number | undefined = arc; x !== undefined && back.has(x); x = back.get(x))
          nodes.push(x % n);
        return nodes.reverse();
      }
      const a = Math.floor(arc / n);
      const b = arc % n;
      for (const e of g.adj[b] ?? []) {
        const next = id(b, e.to);
        if (e.wrongWay || done.has(next)) continue;
        const c = d + e.len * (CLASS_COST[e.cls] ?? 4) + (e.to === a ? U_TURN_COST : 0);
        if (c >= (cost.get(next) ?? Infinity)) continue;
        cost.set(next, c);
        back.set(next, arc);
        push([c, next]);
      }
    }
    return null;
  };

  return (places: Place[]): BusTrip | null => {
    const [first, ...rest] = places;
    const start = first && first in EXITS ? nodeOf(EXITS[first as keyof typeof EXITS]) : undefined;
    const out = start === undefined ? undefined : g.adj[start]?.find((e) => !e.wrongWay);
    if (start === undefined || !out) return null;
    const nodes = [start, out.to];
    const halts: BusTrip["halts"] = [];
    for (const place of rest) {
      const from = { a: nodes[nodes.length - 2] as number, b: nodes[nodes.length - 1] as number };
      if (place in EXITS) {
        const end = nodeOf(EXITS[place as keyof typeof EXITS]);
        if (end === undefined) return null;
        const goals = g.adj.flatMap((edges, a) =>
          edges.some((e) => e.to === end) ? [{ a, b: end }] : [],
        );
        const leg = drive(from, goals);
        if (!leg) return null;
        nodes.push(...leg);
        continue;
      }
      const s = BUS_STOPS[place as keyof typeof BUS_STOPS];
      const spot = snap(s);
      if (!spot) return null;
      const same = spot.arcs.findIndex((x) => x.a === from.a && x.b === from.b);
      const last = halts[halts.length - 1];
      const alongOf = (k: number) => (k === 0 ? spot.along : spot.len - spot.along);
      // Two stops can share one stretch of road.
      if (same < 0 || (last?.i === nodes.length - 2 && last.s >= alongOf(same))) {
        const leg = drive(from, spot.arcs);
        if (!leg) return null;
        nodes.push(...leg);
      }
      const a = nodes[nodes.length - 2];
      const k = spot.arcs.findIndex((x) => x.a === a && x.b === nodes[nodes.length - 1]);
      halts.push({ i: nodes.length - 2, s: alongOf(k), stop: s });
    }
    const cum = [0];
    for (let i = 1; i < nodes.length; i++) {
      const e = g.adj[nodes[i - 1] as number]?.find((x) => x.to === nodes[i]);
      cum.push((cum[i - 1] ?? 0) + (e?.len ?? 0));
    }
    return { nodes, cum, halts };
  };
}

/** Works out the drive for every route. Routes that do not fit the given roads are left out. */
export function planBuses(g: Graph): BusPlan[] {
  const plan = planner(g);
  return BUS_ROUTES.flatMap((route) => {
    const trips = route.trips.map(plan);
    return trips.every((t) => t !== null) ? [{ route, trips }] : [];
  });
}

/** One bus in service, on the map or waiting to come back onto it. */
export interface Bus {
  plan: BusPlan;
  trip: number;
  away: number; // seconds until it is back on the map
  vehicle: Vehicle | null;
  rank: number; // buses with a low rank run even at quiet hours
}

export const BUS_STOP_WAIT_S = 4;
export const BUS_AWAY_S = 20;
const BUS_PACE = 0.85;
const ENTRY_SPEED = 7; // m/s
const HALT_REACHED_M = 0.05;

function enter(g: Graph, bus: Bus, at: number): Vehicle | null {
  const trip = bus.plan.trips[bus.trip] as BusTrip;
  const from = trip.nodes[at] as number;
  const to = trip.nodes[at + 1] as number;
  const e = g.adj[from]?.find((x) => x.to === to);
  if (!e) return null;
  const halt = trip.halts.findIndex((h) => h.i >= at);
  return {
    ...newVehicle("bus", from, e),
    speed: ENTRY_SPEED,
    pace: BUS_PACE,
    tint: bus.rank,
    run: {
      route: bus.plan.route,
      trip,
      planned: at + 1,
      at,
      halt: halt < 0 ? trip.halts.length : halt,
    },
  };
}

/** Puts the buses out, spread along their routes. */
export function startBuses(g: Graph, plans: BusPlan[]): Bus[] {
  const buses: Bus[] = [];
  const most = Math.max(0, ...plans.map((p) => p.route.buses));
  for (let k = 0; k < most; k++)
    plans.forEach((plan, r) => {
      if (k >= plan.route.buses) return;
      // Where in the whole round this bus starts: evenly apart on a route, scattered between routes.
      const round = (((k / plan.route.buses + r * 0.618) % 1) + 1) % 1;
      const total = plan.trips.reduce((x, t) => x + t.nodes.length - 1, 0);
      let at = Math.floor(round * total);
      let trip = 0;
      while (at >= (plan.trips[trip] as BusTrip).nodes.length - 1) {
        at -= (plan.trips[trip] as BusTrip).nodes.length - 1;
        trip++;
      }
      const bus: Bus = { plan, trip, away: 0, vehicle: null, rank: buses.length };
      bus.vehicle = enter(g, bus, at);
      buses.push(bus);
    });
  return buses;
}

/**
 * Halts buses at their stops, tells them how far the next one is, and takes them off and onto the
 * map. Runs before the vehicles move.
 */
export function stepBuses(sim: Traffic, dt: number): void {
  for (const bus of sim.buses) {
    const v = bus.vehicle;
    if (!v?.run) {
      bus.away -= dt;
      if (bus.away > 0) continue;
      bus.trip = (bus.trip + 1) % bus.plan.trips.length;
      bus.vehicle = enter(sim.graph, bus, 0);
      if (bus.vehicle) sim.vehicles.push(bus.vehicle);
      continue;
    }
    const { run } = v;
    const { nodes, cum, halts } = run.trip;
    while (run.at < nodes.length - 2 && (nodes[run.at] !== v.from || nodes[run.at + 1] !== v.to))
      run.at++;
    const gone = (cum[run.at] ?? 0) + v.s;
    const next = () => {
      const h = halts[run.halt];
      return h && (cum[h.i] ?? 0) + h.s - gone;
    };
    let left = next();
    if (left !== undefined && left < HALT_REACHED_M) {
      run.halt++;
      v.wait = BUS_STOP_WAIT_S;
      left = next();
    }
    if (left === undefined) delete v.haltIn;
    else v.haltIn = left;
    if (run.at === nodes.length - 2 && v.s >= v.len && v.wait <= 0) {
      sim.vehicles.splice(sim.vehicles.indexOf(v), 1);
      bus.vehicle = null;
      bus.away = BUS_AWAY_S;
    }
  }
}
