// The shapes of the roads on the ground, for roadLayer.ts to cover with the surfaces of the road
// pack (tools/roads/build_pack.py). Every road of the map gets a pavement and plain asphalt, which
// run together at junctions like the pack's crossroads. Lines are painted on the main and named
// roads only, and stop where another road joins. Points are metres from FLYOVER_ORIGIN.
import { FLYOVER_ORIGIN } from "@/game/flyovers";
import { KX, KY, type LL, type RoadIn } from "@/game/traffic";

/** Triangles on the ground: x, y, z for each corner, and its place in the picture. */
export interface Flat {
  at: number[];
  uv: number[];
}
export interface RoadShapes {
  pavement: Flat;
  asphalt: Flat;
  /** Asphalt with its lines. */
  lined: Flat;
  /** Lines across the road where it gives way. */
  stops: Flat;
}

/** Half the width of each class of road as the flat map draws it, with its pavement and without. */
export const EDGE_M = [3.47, 2.43, 1.39, 1.6];
export const ROAD_M = [2.71, 1.9, 1.08, 0];
/** Across the picture of the road: where the pavement ends, and the middle line begins. */
export const PAVEMENT_U = 0.11;
const MIDDLE_U = 0.45;
/** The picture shows sixteen pieces of the pack, each as long as it is wide. */
export const pictureLength = (cls: number) => (EDGE_M[cls] ?? 2) * 2 * 16;
const ASPHALT_M = 6; // the size of its picture

const SHARP = 0.9; // cosine of a bend that leaves a gap on its outside
const ROUND = 8; // corners of the round end of a road
const MITRE_MAX = 1.6;
const KERB_M = 0.6; // from the corner of a junction to where the lines begin
const BACK_MAX_M = 12;
const LINED_MIN_M = 1.5;
const AT_LIGHTS_M = 30; // traffic lights this near have stop lines of their own
const STOP_LINES = [0.15, 0.6]; // the pack paints two across, this far into the road
const STOP_M = 0.16;

const flat = (): Flat => ({ at: [], uv: [] });
export const metresAt = (c: LL): LL => [
  (c[0] - FLYOVER_ORIGIN[0]) * KX,
  (c[1] - FLYOVER_ORIGIN[1]) * KY,
];
const nodeKey = (c: LL) => `${Math.round(c[0] * 1e6)}_${Math.round(c[1] * 1e6)}`;

type Corner = [x: number, y: number, u: number, v: number];
function triangle(to: Flat, ...corners: [Corner, Corner, Corner]) {
  for (const [x, y, u, v] of corners) {
    to.at.push(x, y, 0);
    to.uv.push(u, v);
  }
}
function quad(to: Flat, a: Corner, b: Corner, c: Corner, d: Corner) {
  triangle(to, a, b, c);
  triangle(to, a, c, d);
}

/** A line with the directions of its stretches, and how far along each point is. */
interface Course {
  pts: LL[];
  dir: LL[];
  s: number[];
}
function courseOf(line: LL[]): Course | null {
  const out: Course = { pts: [], dir: [], s: [] };
  for (const p of line) {
    const last = out.pts[out.pts.length - 1];
    if (last) {
      const len = Math.hypot(p[0] - last[0], p[1] - last[1]);
      if (len < 0.01) continue;
      out.dir.push([(p[0] - last[0]) / len, (p[1] - last[1]) / len]);
      out.s.push((out.s[out.s.length - 1] ?? 0) + len);
    } else out.s.push(0);
    out.pts.push(p);
  }
  return out.pts.length > 1 ? out : null;
}

/** The part of a course from one place to another, each point with its sideways direction. */
function stretch({ pts, dir, s }: Course, from: number, to: number) {
  const out: { p: LL; n: LL; s: number }[] = [];
  const end = (at: number) => {
    let i = 0;
    while (i < dir.length - 1 && (s[i + 1] ?? 0) <= at) i++;
    const [p, d] = [pts[i] as LL, dir[i] as LL];
    const k = at - (s[i] ?? 0);
    out.push({ p: [p[0] + d[0] * k, p[1] + d[1] * k], n: [-d[1], d[0]], s: at });
  };
  end(from);
  for (let i = 1; i < pts.length - 1; i++) {
    const at = s[i] ?? 0;
    if (at <= from + 0.01 || at >= to - 0.01) continue;
    const [a, b] = [dir[i - 1] as LL, dir[i] as LL];
    const [x, y] = [a[0] + b[0], a[1] + b[1]];
    const len = Math.hypot(x, y);
    if (len < 0.1) continue;
    const wide = Math.min(MITRE_MAX, 2 / len) / len; // so that the road keeps its width in a bend
    out.push({ p: pts[i] as LL, n: [-y * wide, x * wide], s: at });
  }
  end(to);
  return out;
}

/** What lies on the ground of every road: its pavement and its asphalt. */
function surface(out: RoadShapes, cls: number, course: Course) {
  const edge = EDGE_M[cls] ?? 1.39;
  const road = ROAD_M[cls] ?? 1.08;
  const long = pictureLength(cls);
  const ground = (x: number, y: number): Corner => [x, y, x / ASPHALT_M, y / ASPHALT_M];
  const way = stretch(course, 0, course.s[course.s.length - 1] ?? 0);
  for (let i = 1; i < way.length; i++) {
    const [a, b] = [way[i - 1] as (typeof way)[0], way[i] as (typeof way)[0]];
    const on = (q: typeof a, off: number): LL => [q.p[0] + q.n[0] * off, q.p[1] + q.n[1] * off];
    for (const k of [1, -1]) {
      const side = (q: typeof a, off: number, u: number): Corner => [
        ...on(q, k * off),
        u,
        q.s / long,
      ];
      quad(
        out.pavement,
        side(a, edge, 0),
        side(a, road, PAVEMENT_U),
        side(b, road, PAVEMENT_U),
        side(b, edge, 0),
      );
    }
    quad(
      out.asphalt,
      ground(...on(a, road)),
      ground(...on(a, -road)),
      ground(...on(b, -road)),
      ground(...on(b, road)),
    );
  }
  // Round at its ends and in sharp bends, to fill the corners where roads meet.
  course.pts.forEach((c, i) => {
    const [a, b] = [course.dir[i - 1], course.dir[i]];
    if (a && b && a[0] * b[0] + a[1] * b[1] > SHARP) return;
    for (let k = 0; k < ROUND; k++) {
      const [t, w] = [(k / ROUND) * 2 * Math.PI, ((k + 1) / ROUND) * 2 * Math.PI];
      const rim = (angle: number, r: number): LL => [
        c[0] + Math.cos(angle) * r,
        c[1] + Math.sin(angle) * r,
      ];
      // From the middle out the picture runs from its middle to its edge, as on the road itself.
      const ring = (angle: number): Corner => [...rim(angle, edge), 0, (angle * edge) / long];
      triangle(out.pavement, [...c, 0.5, (t * edge) / long], ring(t), ring(w));
      triangle(out.asphalt, ground(...c), ground(...rim(t, road)), ground(...rim(w, road)));
    }
  });
}

/** One road leaving a junction. */
interface Arm {
  cls: number;
  ux: number;
  uy: number;
  /** Traffic on this one-way road only drives away from here. */
  leaves: boolean;
}

/** How far from the middle of a junction the lines of this arm begin. */
export function setback(arm: Arm, arms: Arm[]): number {
  let back = 0;
  const half = ROAD_M[arm.cls] ?? 0;
  for (const other of arms) {
    if (other === arm) continue;
    const cos = arm.ux * other.ux + arm.uy * other.uy;
    const sin = Math.abs(arm.ux * other.uy - arm.uy * other.ux);
    if (cos < 0 && sin < 0.35) continue; // the same road going on
    back = Math.max(back, ((ROAD_M[other.cls] ?? 0) + half * cos) / Math.max(sin, 0.2));
  }
  return Math.min(BACK_MAX_M, back + KERB_M);
}

/** The arms that give way: all but the two that make the biggest and straightest road. */
export function givingWay(arms: Arm[]): Arm[] {
  let through: Arm[] = [];
  let best = Infinity;
  arms.forEach((a, i) => {
    for (const b of arms.slice(i + 1)) {
      const score = a.cls + b.cls + 1.5 * (1 + a.ux * b.ux + a.uy * b.uy);
      if (score >= best) continue;
      best = score;
      through = [a, b];
    }
  });
  return arms.filter((a) => !through.includes(a) && !a.leaves);
}

/**
 * The shapes of these roads. `drawn` are the map's own, which have every lane; `net` are those that
 * traffic runs on, joined at their real junctions and with their one-way streets.
 */
export function buildRoads(
  drawn: { cls: number; line: LL[] }[],
  net: RoadIn[],
  lights: LL[],
): RoadShapes {
  const out: RoadShapes = { pavement: flat(), asphalt: flat(), lined: flat(), stops: flat() };
  for (const { cls, line } of drawn) {
    const course = courseOf(line.map(metresAt));
    if (course) surface(out, cls, course);
  }

  const nodes = new Map<string, { at: LL; arms: Arm[] }>();
  const roads = net.flatMap(({ cls, line, oneWay = false }) => {
    const course = courseOf(line.map(metresAt));
    if (!course || course.pts.length !== line.length) return [];
    const ends = line.map((c, i) => {
      const key = nodeKey(c);
      const node = nodes.get(key) ?? { at: course.pts[i] as LL, arms: [] };
      nodes.set(key, node);
      const [a, b] = [course.dir[i - 1], course.dir[i]];
      const back: Arm | null = a ? { cls, ux: -a[0], uy: -a[1], leaves: false } : null;
      const on: Arm | null = b ? { cls, ux: b[0], uy: b[1], leaves: oneWay } : null;
      if (back) node.arms.push(back);
      if (on) node.arms.push(on);
      return { node, back, on };
    });
    return [{ cls, oneWay, course, ends }];
  });

  for (const { cls, oneWay, course, ends } of roads) {
    const total = course.s[course.s.length - 1] ?? 0;
    const long = pictureLength(cls);
    const road = ROAD_M[cls] ?? 0;
    const lines = (from: number, to: number) => {
      if (to - from < LINED_MIN_M) return;
      const way = stretch(course, from, to);
      // A one-way street has no middle line, so each half is stretched from the kerb to its middle.
      const inner = oneWay ? MIDDLE_U : 0.5;
      for (let i = 1; i < way.length; i++) {
        const [a, b] = [way[i - 1] as (typeof way)[0], way[i] as (typeof way)[0]];
        for (const k of [1, -1]) {
          const side = (q: typeof a, off: number, u: number): Corner => [
            q.p[0] + q.n[0] * off * k,
            q.p[1] + q.n[1] * off * k,
            k > 0 ? u : 1 - u,
            q.s / long,
          ];
          quad(
            out.lined,
            side(a, road, PAVEMENT_U),
            side(a, 0, inner),
            side(b, 0, inner),
            side(b, road, PAVEMENT_U),
          );
        }
      }
    };
    let from = 0;
    ends.forEach(({ node, back, on }, i) => {
      const s = course.s[i] ?? 0;
      if (node.arms.length > 2) {
        if (back) lines(from, s - setback(back, node.arms));
        from = on ? s + setback(on, node.arms) : total;
      } else if (!on) lines(from, s);
    });
  }

  for (const { at, arms } of nodes.values()) {
    if (arms.length < 3) continue;
    if (lights.some((l) => Math.hypot(l[0] - at[0], l[1] - at[1]) < AT_LIGHTS_M)) continue;
    for (const arm of givingWay(arms)) {
      const back = setback(arm, arms);
      if (back >= BACK_MAX_M) continue; // a slip road that joins at a narrow angle
      const half = (ROAD_M[arm.cls] ?? 0) * 0.86;
      for (const line of STOP_LINES) {
        const on = (along: number, off: number): Corner => [
          at[0] + arm.ux * (back + along) - arm.uy * off,
          at[1] + arm.uy * (back + along) + arm.ux * off,
          0,
          0,
        ];
        quad(
          out.stops,
          on(line, half),
          on(line, -half),
          on(line + STOP_M, -half),
          on(line + STOP_M, half),
        );
      }
    }
  }
  return out;
}
