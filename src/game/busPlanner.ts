// Works out how each bus line drives from stop to stop. It takes a second or two for all of them,
// so tools/osm/drives.ts runs it once and the game reads the answer from network.json.
import { CITY } from "./city";
import { BUS_ROUTES, BUS_STOPS, packDrive, type BusTrip, type RawDrive } from "./buses";
import { KX, KY, TRAM, roadsNear, type Graph, type LL } from "./traffic";

const STOP_SNAP_M = 30;
const CLASS_COST = [1, 1.4, 4, 1]; // buses keep to bigger roads
const U_TURN_COST = 5000;
const EXIT_COST = [0, 300, 3000]; // and leave the map by them
// A stop belongs to the nearest road, on the side traffic keeps to. Where that makes no sensible drive, say
// because the position is a little off, another road close by will do.
const WRONG_SIDE_COST = 250;
const FURTHER_COST = 12; // a metre
const YARD_COST = 500; // a stop is seldom on a service road
const SEARCH_BEYOND = 1500; // how much dearer a drive is still worth knowing

interface Arc {
  from: number;
  to: number;
}
interface Spot extends Arc {
  along: number;
  cost: number;
}
interface Drive {
  cost: number;
  nodes: number[]; // every node passed, starting with the two of the stretch it set out from
}

/** Plans trips over these roads: null for a trip that does not fit them. */
export function planner(g: Graph) {
  const n = g.pos.length;
  const id = (x: Arc) => x.from * n + x.to;
  const edge = (from: number, to: number) => g.adj[from]?.find((e) => e.to === to);

  let tram = false; // trams and buses share their stops, but not the ways between them
  const spots = new Map<string, Spot[]>();
  /** The stretches of road a stop may be on, in the direction buses call there. */
  const snap = (code: string): Spot[] => {
    const known = spots.get(`${tram}${code}`);
    if (known) return known;
    const stop = BUS_STOPS.get(code);
    const found = new Map<number, Spot & { d: number }>();
    if (stop) {
      const x = (stop.c[0] - g.origin[0]) * KX;
      const y = (stop.c[1] - g.origin[1]) * KY;
      for (const [from, e] of roadsNear({ near: tram ? g.tracks : g.near }, [x, y], STOP_SNAP_M)) {
        if (e.wrongWay) continue;
        const p = g.pos[from] as LL;
        const q = g.pos[e.to] as LL;
        const ux = (q[0] - p[0]) / e.len;
        const uy = (q[1] - p[1]) / e.len;
        const along = Math.min(e.len, Math.max(0, (x - p[0]) * ux + (y - p[1]) * uy));
        const d = Math.hypot(p[0] + ux * along - x, p[1] + uy * along - y);
        if (d > STOP_SNAP_M) continue;
        const side = (ux * (y - p[1]) - uy * (x - p[0])) * CITY.hand;
        const arc = { from, to: e.to };
        const cost = (side >= 0 ? 0 : WRONG_SIDE_COST) + (e.cls === 2 ? YARD_COST : 0);
        found.set(id(arc), { ...arc, along, d, cost });
      }
    }
    const nearest = Math.min(...[...found.values()].map((s) => s.d));
    const out = [...found.values()]
      .map(({ d, ...s }) => ({ ...s, cost: s.cost + (d - nearest) * FURTHER_COST }))
      .sort((a, b) => a.cost - b.cost)
      // Up to eight stretches: a stop in a bus station or turning circle may need a service road
      // beyond the five cheapest main-road arcs to be reached on the way round (e.g. route 15 at Blackwall).
      .slice(0, 8);
    spots.set(`${tram}${code}`, out);
    return out;
  };

  // Stretches on which a bus can come onto the map, and leave it.
  interface Edges {
    entries: Spot[];
    ways: Spot[];
  }
  const byRoad: Edges = { entries: [], ways: [] };
  const byTrack: Edges = { entries: [], ways: [] };
  for (const node of g.exits)
    for (const e of g.adj[node] ?? []) {
      const { entries, ways } = e.cls === TRAM ? byTrack : byRoad;
      const spot = { along: 0, cost: EXIT_COST[e.cls] ?? 0 };
      if (!e.wrongWay) entries.push({ from: node, to: e.to, ...spot });
      if (!edge(e.to, node)?.wrongWay) ways.push({ from: e.to, to: node, ...spot });
    }

  /** The cheapest drives from the end of any of these stretches to the end of each goal. */
  const drive = (starts: Spot[], goals: Spot[]): (Drive | undefined)[] => {
    const wanted = new Set(goals.map(id));
    const cost = new Map<number, number>();
    const back = new Map<number, number>();
    const done = new Set<number>();
    const heap: [number, number][] = [];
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
    for (const x of starts) {
      cost.set(id(x), x.cost);
      push([x.cost, id(x)]);
    }
    let enough = Infinity;
    let left = wanted.size;
    while (heap.length && left > 0) {
      const [d, arc] = pop();
      if (d > enough) break;
      if (done.has(arc)) continue;
      done.add(arc);
      if (wanted.has(arc)) {
        left--;
        enough = Math.min(enough, d + SEARCH_BEYOND);
      }
      const from = Math.floor(arc / n);
      const to = arc % n;
      for (const e of g.adj[to] ?? []) {
        const next = to * n + e.to;
        if (e.wrongWay || done.has(next)) continue;
        const c = d + e.len * (CLASS_COST[e.cls] ?? 4) + (e.to === from ? U_TURN_COST : 0);
        if (c >= (cost.get(next) ?? Infinity)) continue;
        cost.set(next, c);
        back.set(next, arc);
        push([c, next]);
      }
    }
    return goals.map((goal) => {
      let arc = id(goal);
      if (!done.has(arc)) return undefined;
      const nodes: number[] = [];
      for (let x = back.get(arc); x !== undefined; x = back.get(arc)) {
        nodes.push(arc % n);
        arc = x;
      }
      nodes.push(arc % n, Math.floor(arc / n));
      return { cost: (cost.get(id(goal)) ?? 0) + goal.cost, nodes: nodes.reverse() };
    });
  };

  /** One way to have come this far. */
  interface Step {
    spot: Spot;
    cost: number;
    before: Step | null;
    leg: number[]; // nodes driven since the step before
    code: string;
  }

  return (codes: string[], onTracks = false): BusTrip | null => {
    tram = onTracks;
    const { entries, ways } = tram ? byTrack : byRoad;
    let steps: Step[] = [];
    codes.forEach((code, k) => {
      const goals = code ? snap(code) : ways;
      if (k === 0) {
        if (code)
          steps = goals.map((spot) => {
            return { spot, cost: spot.cost, before: null, leg: [spot.from, spot.to], code };
          });
        return;
      }
      const best = new Map<Spot, Step>();
      const offer = (spot: Spot, before: Step | null, cost: number, leg: number[]) => {
        if (cost < (best.get(spot)?.cost ?? Infinity))
          best.set(spot, { spot, cost, before, leg, code });
      };
      if (k === 1 && !codes[0])
        drive(entries, goals).forEach((d, i) => {
          if (d) offer(goals[i] as Spot, null, d.cost, d.nodes);
        });
      for (const s of steps) {
        const here = { ...s.spot, cost: 0 };
        // Two stops can share one stretch of road.
        const same = goals.find((x) => id(x) === id(here) && x.along > here.along);
        if (same) offer(same, s, s.cost + same.cost, []);
        const others = goals.filter((x) => id(x) !== id(here));
        drive([here], others).forEach((d, i) => {
          if (d) offer(others[i] as Spot, s, s.cost + d.cost, d.nodes.slice(2));
        });
      }
      steps = [...best.values()];
    });
    if (!steps.length) return null;
    const way: Step[] = [];
    for (let s: Step | null = steps.reduce((a, b) => (b.cost < a.cost ? b : a)); s; s = s.before)
      way.unshift(s);
    const nodes: number[] = [];
    const halts: BusTrip["halts"] = [];
    for (const { leg, code, spot } of way) {
      nodes.push(...leg);
      const stop = BUS_STOPS.get(code);
      if (stop) halts.push({ i: nodes.length - 2, s: spot.along, stop });
    }
    const cum = [0];
    for (let i = 1; i < nodes.length; i++)
      cum.push((cum[i - 1] ?? 0) + (edge(nodes[i - 1] as number, nodes[i] as number)?.len ?? 0));
    const [first, last] = [way[0]?.spot, way[way.length - 1]?.spot];
    const round = codes[0] !== "" && first && last && id(first) === id(last);
    return { nodes, cum, halts, ...(round ? { round } : {}) };
  };
}

/** The drives of every line, as they are kept in network.json. */
export function allDrives(g: Graph): Record<string, RawDrive[]> {
  const plan = planner(g);
  const out: Record<string, RawDrive[]> = {};
  for (const { no, trips, tram } of BUS_ROUTES)
    out[no] = trips.map((codes, k) => {
      const trip = plan(codes, tram);
      if (!trip) throw new Error(`Trip ${k + 1} of route ${no} does not fit the roads`);
      return packDrive(trip);
    });
  return out;
}
