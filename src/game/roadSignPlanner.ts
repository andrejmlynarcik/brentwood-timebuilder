// Works out where the road signs stand. The map data has none, so they follow from the roads: what
// is one-way, where a side street meets a main road, where a town begins. It looks at everything on
// the ground, so tools/osm/roadsigns.ts runs it ahead of time and the game reads roadsigns.json.
// Pure TypeScript: no React, no map imports.
import { CITY, ofCity } from "./city";
import { Squares, joinRoads, surveyLamps, type LampGround } from "./lampPlanner";
import { PARKED } from "./parked";
import type { RoadSign, SignKind } from "./roadSigns";
import { ROAD_HALF_M, stopLine } from "./signals";
import { KX, KY, roadsNear, type Edge, type Graph, type LL, type RoadIn } from "./traffic";

/** Speed limits that are signed: towns, open country, and open country on a road split in two. */
const SPEED = ofCity<{ town: SignKind; country: SignKind; dual: SignKind } | null>({
  brentwood: { town: "speed30", country: "speed60", dual: "speed70" },
  bratislava: { town: "speed50", country: "speed90", dual: "speed90" },
  london: null, // all of it is town, and the pack has no good sign for its 20 mph
});
const COUNTRY_M = 800; // shorter gaps between houses don't change the limit
const TOWN_M = 200;

const KERB_M = [0.9, 1.5, 2.2]; // from the edge of the road to the post, the nearest that is free
const BEFORE_M = [5, 7, 9, 12, 15]; // from the middle of a junction back to the sign
const APART_M = 4;
const LIGHTS_M = 35; // no STOP sign this close to traffic lights
const RING_MOST_M = 250; // the way round a roundabout
const RING_LEAST_M = 20;
const ROUND = 0.75; // how much like a circle it has to be: a circle is 1
const RING_POINTS = 8; // a block of one-way streets has fewer corners than a circle has points
const ONE_WAY_LEAST_M = 20; // shorter ones are part of a junction
const WAITING_GAP_M = 90; // between "no waiting" signs among shops
const STEP_M = 10;

const dist = (a: LL, b: LL) => Math.hypot(a[0] - b[0], a[1] - b[1]);

export function planSigns(ground: LampGround, roads: RoadIn[], g: Graph): RoadSign[] {
  const { isFree, settingAt } = surveyLamps(ground, g.origin);
  const pos = (n: number) => g.pos[n] as LL;
  const arms = (n: number) => g.adj[n] ?? [];
  const towards = (a: number, b: number): LL => {
    const len = dist(pos(a), pos(b)) || 1;
    return [(pos(b)[0] - pos(a)[0]) / len, (pos(b)[1] - pos(a)[1]) / len];
  };
  /** Whether traffic may drive into node n along this arm of it. */
  const leadsIn = (n: number, e: Edge) => !arms(e.to).find((x) => x.to === n)?.wrongWay;
  const isOneWay = (n: number, e: Edge) => !!e.wrongWay || !leadsIn(n, e);

  const out: RoadSign[] = [];
  const stood = new Squares<LL>(30);
  const put = (kind: SignKind, p: LL, [ux, uy]: LL) => {
    stood.add(p, [p], APART_M);
    out.push({
      kind,
      c: [g.origin[0] + p[0] / KX, g.origin[1] + p[1] / KY],
      heading: (Math.atan2(ux, uy) * 180) / Math.PI,
    });
  };
  /** Stands a sign beside the road for traffic heading along u, on its own side or the far one. */
  const beside = (kind: SignKind, at: LL, u: LL, cls: number, side: 1 | -1 = 1): boolean => {
    for (const kerb of KERB_M) {
      const m = ((ROAD_HALF_M[cls] ?? 1.5) + kerb) * CITY.hand * side;
      const p: LL = [at[0] - u[1] * m, at[1] + u[0] * m];
      if (!isFree(p, true) || stood.at(p).some((q) => dist(p, q) < APART_M)) continue;
      put(kind, p, u);
      return true;
    }
    return false;
  };
  /** The same on an arm of a junction, for traffic coming in, or for traffic turning into it. */
  const onArm = (kind: SignKind, n: number, e: Edge, into: boolean, side: 1 | -1 = 1) =>
    BEFORE_M.some((back) => {
      const { line, ux, uy } = stopLine(g, n, e.to, back);
      return beside(kind, line, into ? [-ux, -uy] : [ux, uy], e.cls, side);
    });

  const rings = ringNodes(g, isOneWay);
  const lights = new Squares<LL>(30);
  for (const h of g.signals.heads) lights.add(h.line, [h.line], LIGHTS_M);
  const hasLights = (p: LL) => lights.at(p).some((q) => dist(p, q) < LIGHTS_M);
  const parked = PARKED.map(({ c }): LL => [(c[0] - g.origin[0]) * KX, (c[1] - g.origin[1]) * KY]);

  /** How far a one-way road runs from n before anything joins it. */
  const runOf = (n: number, e: Edge) => {
    let [from, at, len] = [n, e.to, e.len];
    while (len < ONE_WAY_LEAST_M) {
      const on = arms(at).filter((x) => x.to !== from);
      const next = on[0];
      if (on.length !== 1 || !next) break;
      [from, at, len] = [at, next.to, len + next.len];
    }
    return len;
  };

  g.pos.forEach((_, n) => {
    const all = arms(n);
    if (all.length < 2 || all.some((e) => e.cls > 2)) return;
    for (const e of all) {
      const others = all.filter((x) => x !== e);
      const u = towards(e.to, n); // the way traffic comes in
      const turn = (x: Edge) => {
        const v = towards(n, x.to);
        return { ahead: u[0] * v[0] + u[1] * v[1], left: u[0] * v[1] - u[1] * v[0] };
      };

      if (e.wrongWay) {
        // The end of a one-way road, unless it only carries on or joins another one.
        const carriesOn = others.some((x) => isOneWay(n, x) && !x.wrongWay && turn(x).ahead > 0.7);
        const reached = others.some((x) => leadsIn(n, x));
        if (!carriesOn && reached && !rings.has(n) && runOf(n, e) >= ONE_WAY_LEAST_M)
          for (const side of e.cls < 2 ? ([1, -1] as const) : ([1] as const))
            onArm("noEntry", n, e, true, side);
      } else if (e.busOnly && others.some((x) => !x.busOnly && leadsIn(n, x))) {
        // Roads shut by a parked car count as bus roads too, and get no sign.
        const shut = parked.some((p) => dist(p, pos(n)) < 40 || dist(p, pos(e.to)) < 40);
        if (!shut) onArm("buses", n, e, true);
      }
      if (!leadsIn(n, e) || e.busOnly) continue;

      if (rings.has(n)) {
        if (!rings.has(e.to) && e.cls < 2)
          onArm(CITY.hand > 0 ? "roundaboutLeft" : "roundaboutRight", n, e, false);
        continue;
      }
      const main = others.filter((x) => x.cls === 0);
      if (e.cls === 1 && main.length > 1 && main.every((x) => Math.abs(turn(x).ahead) < 0.7)) {
        if (!hasLights(pos(n))) onArm("stop", n, e, false);
        continue;
      }
      // A road on which every other way out is closed by a one-way road.
      const ways = others.filter((x) => !x.wrongWay && !x.busOnly);
      const way = ways[0];
      if (e.cls > 1 || isOneWay(n, e) || !way || ways.length > 1 || ways.length === others.length)
        continue;
      const { ahead, left } = turn(way);
      if (ahead > 0.7 && others.length < 3) continue; // passing one closed side street
      onArm(ahead > 0.7 ? "ahead" : left > 0 ? "turnLeft" : "turnRight", n, e, false);
    }
  });

  /** Whether traffic may drive along u at a point on a road, and whether the road is one-way. */
  const roadAt = (p: LL, u: LL) => {
    let best: { d: number; from: number; e: Edge } | null = null;
    for (const [from, e] of roadsNear(g, p, 2)) {
      const v = towards(from, e.to);
      if (u[0] * v[0] + u[1] * v[1] < 0.9) continue;
      const a = pos(from);
      const d = Math.abs((p[0] - a[0]) * v[1] - (p[1] - a[1]) * v[0]);
      const along = (p[0] - a[0]) * v[0] + (p[1] - a[1]) * v[1];
      if (along > -1 && along < e.len + 1 && d < (best?.d ?? 1)) best = { d, from, e };
    }
    return best && { open: !best.e.wrongWay, oneWay: isOneWay(best.from, best.e) };
  };
  const toM = (p: LL): LL => [(p[0] - g.origin[0]) * KX, (p[1] - g.origin[1]) * KY];
  const streets = joinRoads(
    roads.filter((r) => r.cls < 2 && !r.busOnly).map((r) => ({ ...r, line: r.line.map(toM) })),
  );
  for (const { cls, line } of streets) {
    const spots = walk(line);
    if (cls === 0 && SPEED) {
      const open = countryside(spots.map(({ p }) => settingAt(p) === "country"));
      for (let i = 1; i < spots.length; i++) {
        if (open[i] === open[i - 1]) continue;
        for (const way of [1, -1]) {
          const limit = (oneWay: boolean): SignKind =>
            (way > 0 ? open[i] : open[i - 1]) ? (oneWay ? SPEED.dual : SPEED.country) : SPEED.town;
          for (let k = 0; k < 5; k++) {
            const s = spots[i + k * way];
            if (!s) break;
            const u: LL = [s.u[0] * way, s.u[1] * way];
            const road = roadAt(s.p, u);
            if (road?.open && beside(limit(road.oneWay), s.p, u, cls)) break;
          }
        }
      }
    }
    let since = WAITING_GAP_M / 2;
    let way = 1;
    for (const s of spots) {
      since += STEP_M;
      if (since < WAITING_GAP_M || settingAt(s.p) !== "centre") continue;
      const placed = [way, -way].some((w) => {
        const u: LL = [s.u[0] * w, s.u[1] * w];
        return roadAt(s.p, u)?.open && beside("noWaiting", s.p, u, cls);
      });
      if (!placed) continue;
      since = 0;
      way = -way;
    }
  }
  return out;
}

/** A place every few metres along a line, with the way the line runs there. */
function walk(line: LL[]): { p: LL; u: LL }[] {
  const out: { p: LL; u: LL }[] = [];
  let next = STEP_M / 2;
  for (let i = 1; i < line.length; i++) {
    const a = line[i - 1] as LL;
    const b = line[i] as LL;
    const len = dist(a, b);
    if (len < 0.01) continue;
    const u: LL = [(b[0] - a[0]) / len, (b[1] - a[1]) / len];
    for (; next < len; next += STEP_M) out.push({ p: [a[0] + u[0] * next, a[1] + u[1] * next], u });
    next -= len;
  }
  return out;
}

/** Which steps of a road lie in open country, leaving out gaps and hamlets too short to sign. */
export function countryside(raw: boolean[]): boolean[] {
  const drop = (from: boolean[], what: boolean, least: number) => {
    const out = [...from];
    for (let i = 0, j = 0; i < from.length; i = j) {
      for (j = i; j < from.length && from[j] === from[i];) j++;
      if (from[i] === what && (j - i) * STEP_M < least) out.fill(!what, i, j);
    }
    return out;
  };
  return drop(drop(raw, true, COUNTRY_M), false, TOWN_M);
}

/** The junctions on roundabouts: small one-way rings that go round the way traffic there does. */
function ringNodes(g: Graph, isOneWay: (n: number, e: Edge) => boolean): Set<number> {
  const found = new Set<number>();
  const pos = (n: number) => g.pos[n] as LL;
  const onward = (n: number) => (g.adj[n] ?? []).filter((e) => !e.wrongWay && isOneWay(n, e));
  g.pos.forEach((_, start) => {
    if (found.has(start)) return;
    for (const first of onward(start)) {
      const ring = [start];
      let [from, at, len] = [start, first.to, first.len];
      while (at !== start && len < RING_MOST_M && !ring.includes(at)) {
        ring.push(at);
        const a = pos(from);
        const b = pos(at);
        const come = Math.atan2(b[1] - a[1], b[0] - a[0]);
        // Exits leave on the outside, so the ring is always the turn furthest to the inside.
        const inward = (e: Edge) => {
          const c = pos(e.to);
          const bend = Math.atan2(c[1] - b[1], c[0] - b[0]) - come;
          return -CITY.hand * Math.atan2(Math.sin(bend), Math.cos(bend));
        };
        const next = onward(at).sort((x, y) => inward(y) - inward(x))[0];
        if (!next) break;
        [from, at, len] = [at, next.to, len + next.len];
      }
      if (at !== start || len < RING_LEAST_M || len > RING_MOST_M) continue;
      if (ring.length < RING_POINTS) continue;
      const area =
        ring.reduce((sum, n, i) => {
          const p = pos(n);
          const q = pos(ring[(i + 1) % ring.length] as number);
          return sum + p[0] * q[1] - q[0] * p[1];
        }, 0) / 2; // above zero when it goes round anticlockwise
      if ((-CITY.hand * area * 4 * Math.PI) / len ** 2 < ROUND) continue;
      for (const n of ring) found.add(n);
    }
  });
  return found;
}
