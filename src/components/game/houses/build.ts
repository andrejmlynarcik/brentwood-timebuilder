// Builds ordinary British buildings from map outlines: Victorian terraces, 1930s semis, post-war
// and tile-hung houses, garages, high street shops. Houses that share a wall match, and most
// houses in a street share a style, because one builder usually put up the lot.
// Pure TypeScript: no three.js and no map imports.
import type { DrawnPlot } from "@/game/rules";
import { modelOf, type Common, type Part } from "../models";
import { slovakSite, wallsOf } from "./slovak";
import { londonAreaOf, londonBlockLook, londonHouseLook, londonStyle } from "./londonAreas";
import { MAT, Mesh, WIN, type P2, type P3, type Skin } from "./mesh";
import {
  area,
  frontOf,
  inset,
  metresFrom,
  rectangles,
  sides,
  tidy,
  turned,
  type Edge,
  type Rect,
  type Site,
} from "./outline";

const STOREY = 2.7;
export const SHOP_GROUND = 3.3;
const WHITE = "#f4f1e8";
const TERRACOTTA = "#b5623f";
const LEAD = "#6b6f78";
const FELT = "#77736b";

/** A steady number from 0 to 1 for a plot; `salt` gives independent ones. */
export const chance = (id: number, salt: number): number => {
  let x = Math.imul(id + 1, 374761393) ^ Math.imul(salt + 7, 668265263);
  x = Math.imul(x ^ (x >>> 13), 1274126177);
  return ((x ^ (x >>> 16)) >>> 0) / 4294967296;
};
export const choose = <T>(list: readonly T[], r: number): T =>
  list[Math.min(list.length - 1, Math.floor(r * list.length))] as T;
const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));

/** The same order in which dayLayer.ts switches on the glow round each plot. */
export const lightOrder = (id: number) => {
  const x = Math.sin(id * 12.9898) * 43758.5453;
  return x - Math.floor(x);
};

type End = "hip" | "gable" | "party" | "open";

interface Roof {
  z: number;
  rise: number;
  ends: [End, End];
  skin: Skin;
  /** What the triangles under a gable are made of. */
  wall: Skin;
  eaves?: number;
}

/** A pitched roof whose ridge runs along the first side of the rectangle. */
function pitchedRoof(m: Mesh, [a, b, c, d]: Rect, r: Roof): void {
  const [L, W] = sides([a, b, c, d]);
  if (L < 0.3 || W < 0.3) return;
  const out = r.eaves ?? 0.35;
  const U: P2 = [(b[0] - a[0]) / L, (b[1] - a[1]) / L];
  const V: P2 = [(c[0] - b[0]) / W, (c[1] - b[1]) / W];
  const low = r.z + 0.1 - (out * r.rise) / (W / 2);
  const top = r.z + 0.1 + r.rise;
  const over = r.ends.map((e) =>
    e === "hip" ? out : e === "gable" ? 0.18 : e === "party" ? 0.04 : 0,
  ) as P2;
  const both = r.ends[0] === "hip" && r.ends[1] === "hip";
  const back = Math.min(W / 2, L * (both ? 0.5 : 0.9));
  const corner = (p: P2, end: 0 | 1, side: -1 | 1): P3 => {
    const o = over[end] * (end ? 1 : -1);
    return [p[0] + U[0] * o + V[0] * out * side, p[1] + U[1] * o + V[1] * out * side, low];
  };
  const ridge = (p: P2, q: P2, end: 0 | 1): P3 => {
    const o = r.ends[end] === "hip" ? -back : over[end];
    const k = o * (end ? 1 : -1);
    return [(p[0] + q[0]) / 2 + U[0] * k, (p[1] + q[1]) / 2 + U[1] * k, top];
  };
  const [A, B, C, D] = [corner(a, 0, -1), corner(b, 1, -1), corner(c, 1, 1), corner(d, 0, 1)];
  const [R0, R1] = [ridge(a, d, 0), ridge(b, c, 1)];
  m.slope(A, B, R1, R0, r.skin);
  m.slope(C, D, R0, R1, r.skin);
  const trim: Skin = { col: WHITE, mat: MAT.plain };
  const gutter = (p: P3, q: P3) => m.wall([p[0], p[1]], [q[0], q[1]], low - 0.2, low, trim);
  gutter(A, B);
  gutter(C, D);
  const finish = (end: 0 | 1, p: P3, q: P3, wp: P2, wq: P2, apex: P3) => {
    const kind = r.ends[end];
    if (kind === "hip") {
      m.slope(p, q, apex, apex, r.skin);
      gutter(p, q);
    } else if (kind !== "open") {
      const n: P3 = end ? [U[0], U[1], 0] : [-U[0], -U[1], 0];
      const mid: P2 = [(wp[0] + wq[0]) / 2, (wp[1] + wq[1]) / 2];
      m.face(
        [
          [...wp, r.z],
          [...wq, r.z],
          [...mid, top - 0.05],
        ],
        [
          [0, r.z],
          [W, r.z],
          [W / 2, top],
        ],
        n,
        r.wall,
      );
      if (kind === "gable") {
        const drop = (x: P3): P3 => [x[0], x[1], x[2] - 0.22];
        m.face(
          [drop(p), drop(apex), apex, p],
          [
            [0, 0],
            [1, 0],
            [1, 1],
            [0, 1],
          ],
          n,
          trim,
        );
        m.face(
          [drop(apex), drop(q), q, apex],
          [
            [0, 0],
            [1, 0],
            [1, 1],
            [0, 1],
          ],
          n,
          trim,
        );
      }
    }
  };
  finish(1, B, C, b, c, R1);
  finish(0, D, A, d, a, R0);
}

/** A small upright box lined up with a direction. */
export function box(
  m: Mesh,
  at: P2,
  dir: P2,
  hu: number,
  hv: number,
  z0: number,
  z1: number,
  s: Skin,
) {
  const p = (u: number, v: number): P2 => [
    at[0] + dir[0] * u - dir[1] * v,
    at[1] + dir[1] * u + dir[0] * v,
  ];
  m.prism([p(-hu, -hv), p(hu, -hv), p(hu, hv), p(-hu, hv)], z0, z1, s);
}

export function chimney(m: Mesh, at: P2, ridge: P2, z0: number, z1: number, col: string, pots = 2) {
  box(m, at, ridge, 0.32, 0.55, z0, z1, { col, mat: MAT.brick });
  const clay: Skin = { col: TERRACOTTA, mat: MAT.plain };
  for (let i = 0; i < pots; i++) {
    const v = (i - (pots - 1) / 2) * 0.5;
    const spot = (du: number, dv: number): P2 => [
      at[0] + ridge[0] * du - ridge[1] * (v + dv),
      at[1] + ridge[1] * du + ridge[0] * (v + dv),
    ];
    m.prism([spot(-0.15, -0.13), spot(0.15, -0.13), spot(0, 0.17)], z1, z1 + 0.5, clay);
  }
}

export const on = (e: Edge, u: number, out = 0): P2 => [
  e.a[0] + ((e.b[0] - e.a[0]) * u) / e.w + e.n[0] * out,
  e.a[1] + ((e.b[1] - e.a[1]) * u) / e.w + e.n[1] * out,
];
export const dirOf = (e: Edge): P2 => [(e.b[0] - e.a[0]) / e.w, (e.b[1] - e.a[1]) / e.w];

/** A bay window with slanting cheeks and a small roof of its own. */
function bayWindow(m: Mesh, e: Edge, u: number, w: number, z1: number, wall: Skin, roof: Skin) {
  const deep = 0.7;
  const base = [on(e, u - w / 2), on(e, u + w / 2)] as const;
  const face = [on(e, u - w * 0.3, deep), on(e, u + w * 0.3, deep)] as const;
  const s = (width: number): Skin => ({ ...wall, win: WIN.bay, bay: width });
  const cheek = Math.hypot(w * 0.2, deep);
  m.wall(base[0], face[0], 0, z1, s(cheek));
  m.wall(face[0], face[1], 0, z1, s(w * 0.6));
  m.wall(face[1], base[1], 0, z1, s(cheek));
  const top = [on(e, u - w * 0.25, 0.02), on(e, u + w * 0.25, 0.02)] as const;
  const [p, q, r, t] = [
    on(e, u - w / 2 - 0.12, 0),
    on(e, u - w * 0.3 - 0.05, deep + 0.12),
    on(e, u + w * 0.3 + 0.05, deep + 0.12),
    on(e, u + w / 2 + 0.12, 0),
  ];
  const at = (x: P2, z: number): P3 => [...x, z];
  const h = z1 + 0.65;
  m.slope(at(p, z1), at(q, z1), at(top[0], h), at(top[0], h), roof);
  m.slope(at(q, z1), at(r, z1), at(top[1], h), at(top[0], h), roof);
  m.slope(at(r, z1), at(t, z1), at(top[1], h), at(top[1], h), roof);
}

/** A small gable over the front wall, its roof running back into the main one. */
function frontGable(
  m: Mesh,
  e: Edge,
  u: number,
  w: number,
  deep: number,
  z: number,
  back: number,
  wall: Skin,
  roof: Skin,
) {
  if (deep > 0.1) {
    const [l0, l1] = [on(e, u - w / 2), on(e, u - w / 2, deep)];
    const [r0, r1] = [on(e, u + w / 2), on(e, u + w / 2, deep)];
    m.wall(l0, l1, 0, z, { ...wall, win: WIN.none });
    m.wall(l1, r1, 0, z, { ...wall, bay: w, win: WIN.casement });
    m.wall(r1, r0, 0, z, { ...wall, win: WIN.none });
  }
  const rect: Rect = [
    on(e, u + w / 2, deep),
    on(e, u + w / 2, -back),
    on(e, u - w / 2, -back),
    on(e, u - w / 2, deep),
  ];
  const tudor = wall.mat === MAT.brickTudor ? WIN.tudorFront : WIN.none;
  pitchedRoof(m, rect, {
    z,
    rise: w * 0.45,
    ends: ["gable", "open"],
    skin: roof,
    wall: { ...wall, win: tudor },
    eaves: 0.2,
  });
}

type Style = "victorian" | "thirties" | "postwar" | "tudor" | "cottage";

const BRICKS = ["#9c5a45", "#a8674f", "#8f5444", "#bfa274", "#b07a5a"];
const BUFF = ["#c9a67c", "#b98a68", "#c2a272", "#a86f55"];
const RENDERS = ["#f2ead6", "#f4f1e8", "#efe0bd", "#e9d2c0", "#e6e4da"];
const PLAIN_TILES = ["#8a4c3e", "#955a46", "#7d4a3e", "#74493e"];
const CONCRETE = ["#7a5748", "#6d5a50", "#84513f", "#6b6660"];
const SLATES = ["#5c636c", "#666a70", "#525a64"];
const HUNG = ["#9a5744", "#8f4f3f", "#a5664d"];

function styleFor(s: Site, units: number): Style {
  const [x, y] = s.plot.c;
  // Most of a street goes by the block it is in, the rest by the house itself.
  const block = Math.floor(x * 700) * 7919 + Math.floor(y * 1100);
  const r = chance(chance(s.group, 1) < 0.7 ? block : s.group, 2);
  const pick = (list: [Style, number][]) => {
    let left = r;
    for (const [style, share] of list) if ((left -= share) < 0) return style;
    return list[0]?.[0] ?? "thirties";
  };
  if (s.joined >= 3 || units >= 3)
    return pick([
      ["victorian", 0.6],
      ["postwar", 0.4],
    ]);
  if (s.joined === 2 || units === 2)
    return pick([
      ["thirties", 0.65],
      ["postwar", 0.2],
      ["victorian", 0.15],
    ]);
  return pick([
    ["thirties", 0.34],
    ["postwar", 0.24],
    ["tudor", 0.2],
    ["cottage", 0.12],
    ["victorian", 0.1],
  ]);
}

interface Look {
  wall: Skin;
  win: Skin["win"];
  roof: Skin;
  slope: number; // rise per metre run
  hip: boolean;
}

function lookOf(style: Style, id: number): Look {
  const r = (salt: number) => chance(id, salt);
  switch (style) {
    case "victorian": {
      const cream = r(3) < 0.2;
      return {
        wall: {
          col: choose(cream ? RENDERS : BRICKS, r(4)),
          mat: cream ? MAT.render : MAT.brick,
        },
        win: WIN.sash,
        roof: { col: choose(SLATES, r(5)), mat: MAT.slate },
        slope: 0.72,
        hip: false,
      };
    }
    case "thirties": {
      const kind = r(3);
      return {
        wall: {
          col: choose(kind > 0.85 ? RENDERS : BRICKS, r(4)),
          col2: choose(kind > 0.6 ? HUNG : RENDERS, r(6)),
          mat: kind > 0.85 ? MAT.render : kind > 0.6 ? MAT.brickTile : MAT.brickRender,
        },
        win: WIN.casement,
        roof: { col: choose(PLAIN_TILES, r(5)), mat: MAT.tile },
        slope: 0.85,
        hip: r(7) < 0.75,
      };
    }
    case "tudor":
      return {
        wall: {
          col: choose(BRICKS, r(4)),
          col2: choose(RENDERS, r(6) * 0.5),
          mat: r(3) < 0.6 ? MAT.brickTudor : MAT.brickTile,
          ...(r(3) >= 0.6 && { col2: choose(HUNG, r(6)) }),
        },
        win: WIN.casement,
        roof: { col: choose(PLAIN_TILES, r(5)), mat: MAT.tile },
        slope: 0.95,
        hip: r(7) < 0.35,
      };
    case "cottage":
      return {
        wall: {
          col: choose(RENDERS, r(4)),
          mat: r(3) < 0.55 ? MAT.boards : MAT.render,
        },
        win: WIN.small,
        roof: { col: choose(PLAIN_TILES, r(5)), mat: MAT.tile },
        slope: 1,
        hip: r(7) < 0.2,
      };
    case "postwar":
      return {
        wall: {
          col: choose(BUFF, r(4)),
          col2: choose([...HUNG, WHITE, WHITE], r(6)),
          mat: r(3) < 0.5 ? MAT.brickTile : MAT.brick,
        },
        win: WIN.casement,
        roof: { col: choose(CONCRETE, r(5)), mat: MAT.tile },
        slope: 0.6,
        hip: false,
      };
  }
}

const dot = (a: P2, b: P2) => a[0] * b[0] + a[1] * b[1];

/** The rectangles under a building's roofs, with ridges along `ridge` for the main one. */
function roofPlan(s: Site, ridge: P2 | null): Rect[] | null {
  const longest = s.edges.reduce((m, e) => (e.w > m.w ? e : m));
  let rects: Rect[] | null;
  if (s.ring.length === 4) rects = [s.ring as Rect];
  else {
    rects = rectangles(s.ring, dirOf(longest));
    // Lines up the corners with the real walls, which are rarely quite square.
    rects =
      rects?.map(
        (r) =>
          r.map((p) => {
            const near = s.ring.find((q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < 1);
            return near ?? p;
          }) as Rect,
      ) ?? null;
  }
  return (
    rects?.map((r, i) => {
      const [L, W] = sides(r);
      const u: P2 = [(r[1][0] - r[0][0]) / (L || 1), (r[1][1] - r[0][1]) / (L || 1)];
      const lengthways = i === 0 && ridge ? Math.abs(dot(u, ridge)) > 0.7 : L >= W;
      return lengthways ? r : turned(r);
    }) ?? null
  );
}

const partyAt = (s: Site, p: P2, q: P2): boolean => {
  const mid: P2 = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
  return s.edges.some((e) => {
    if (!e.party) return false;
    const u = dot([mid[0] - e.a[0], mid[1] - e.a[1]], dirOf(e));
    const off = dot([mid[0] - e.a[0], mid[1] - e.a[1]], e.n);
    return Math.abs(off) < 1 && u > -0.5 && u < e.w + 0.5;
  });
};

/** Puts roofs on a building and returns the main one's rectangle and rise. */
export function roofOver(
  m: Mesh,
  s: Site,
  z: number,
  ridge: P2 | null,
  look: Pick<Look, "roof" | "slope" | "hip">,
  wall: Skin,
  most = 5,
): { rect: Rect; rise: number } | null {
  const plan = roofPlan(s, ridge);
  const blank: Skin = { ...wall, win: WIN.none };
  if (!plan) {
    // Slanting walls: every side slopes in to a small flat top.
    const small = Math.sqrt(Math.abs(area(s.ring)));
    const d = Math.min(small * 0.28, 3);
    const low = inset(s.ring, -0.3);
    const high = inset(s.ring, d);
    if (area(high) < area(s.ring) * 0.1) {
      m.lid(low, z + 0.15, look.roof);
      return null;
    }
    const rise = Math.min(most, d * look.slope);
    low.forEach((a, i) => {
      const j = (i + 1) % low.length;
      const b = low[j] as P2;
      const [c, e] = [high[j] as P2, high[i] as P2];
      m.slope([...a, z], [...b, z], [...c, z + rise], [...e, z + rise], look.roof);
    });
    m.lid(high, z + rise, look.roof);
    return null;
  }
  let first: { rect: Rect; rise: number } | null = null;
  const covered = plan.reduce((sum, r) => sum + sides(r)[0] * sides(r)[1], 0);
  if (covered < area(s.ring) * 0.97 || plan.length > 1) m.lid(s.ring, z + 0.02, look.roof);
  plan.forEach((rect, i) => {
    const across = sides(rect)[1];
    const rise = Math.min(most, (across / 2) * look.slope);
    const end = (p: P2, q: P2): End =>
      partyAt(s, p, q) ? "party" : look.hip && sides(rect)[0] > across * 0.55 ? "hip" : "gable";
    const ends: [End, End] = [end(rect[3], rect[0]), end(rect[1], rect[2])];
    pitchedRoof(m, rect, { z, rise, ends, skin: look.roof, wall: blank });
    if (i === 0) first = { rect, rise };
  });
  return first;
}

const storeysOf = (h: number) => clamp(Math.round((h - 1.4) / 2.8), 1, 12);

function house(m: Mesh, s: Site): number {
  const { plot } = s;
  const front = frontOf(s);
  if (!front) return block(m, s, "flats");
  // One outline can hold several houses in a row.
  const deep = Math.abs(area(s.ring)) / front.w;
  const units =
    s.joined === 1 && front.w > 16 && deep < 13
      ? Math.min(12, Math.round(front.w / 5.6))
      : s.joined === 1 && front.w > 12.5 && deep < 11 && chance(plot.id, 9) < 0.5
        ? 2
        : 1;
  const storeys = Math.min(4, storeysOf(plot.h));
  const londonArea = londonAreaOf(plot);
  const londonBlockId = Math.floor(plot.c[0] * 700) * 7919 + Math.floor(plot.c[1] * 1100);
  const usual = londonArea
    ? londonStyle(londonArea, s.joined, units, chance(chance(s.group, 1) < 0.7 ? londonBlockId : s.group, 2))
    : styleFor(s, units);
  // Timbered fronts and cottages are never tall.
  const style = storeys > 2 && (usual === "tudor" || usual === "cottage") ? "postwar" : usual;
  const look = londonArea ? londonHouseLook(londonArea, style, s.group) : lookOf(style, s.group);
  const own = (salt: number) => chance(plot.id, salt);
  const z = storeys * STOREY + 0.15;
  const wide = front.w / units;
  const bays = wide < 4 ? 2 : wide < 8 ? 2 : wide < 11.5 ? 3 : 4;
  const width = wide / bays;
  // Joined houses mirror each other about the shared wall, unless they are in a long row.
  const k = s.edges.indexOf(front);
  const before = s.edges[(k + s.edges.length - 1) % s.edges.length] as Edge;
  const shared = before.party ? 0 : 1;
  const inner = chance(s.group, 12) < 0.4;
  const atStart = s.joined === 2 ? (shared === 0) === inner : chance(s.group, 13) < 0.5;
  const door = bays === 3 && s.joined === 1 && units === 1 ? 1 : atStart ? 0 : bays - 1;
  const bayAt = door === 0 ? bays - 1 : 0;

  for (const e of s.edges) {
    const base: Skin = { ...look.wall, storeys };
    if (e === front)
      m.wall(e.a, e.b, 0, z, {
        ...base,
        win: look.win ?? WIN.none,
        bay: width,
        door,
        period: bays,
      });
    else if (e.party || e.w < 2.2) m.wall(e.a, e.b, 0, z, { ...base, win: WIN.none });
    else {
      const facing = dot(e.n, front.n);
      const plain = Math.abs(facing) < 0.5;
      const n = Math.max(1, Math.round(e.w / (plain ? 5.5 : 3)));
      const win = plain ? (e.w < 4.5 ? WIN.none : WIN.small) : look.win;
      m.wall(e.a, e.b, 0, z, { ...base, win: win ?? WIN.none, bay: e.w / n });
    }
  }

  const wallOf = s.edges.find((e) => e.party);
  const ridge: P2 | null = wallOf ? wallOf.n : units > 1 ? dirOf(front) : null;
  const roof = roofOver(m, s, z, ridge, look, { ...look.wall, storeys });

  const porch = { ...look.roof };
  const frontIsEaves = roof
    ? Math.abs(dot(dirOf(front), dirOf(asEdge(roof.rect[0], roof.rect[1])))) > 0.7
    : false;
  for (let i = 0; i < units; i++) {
    const from = i * wide;
    const u = from + (bayAt + 0.5) * width;
    const d = from + (door + 0.5) * width;
    const gable =
      frontIsEaves &&
      roof &&
      storeys > 1 &&
      (style === "tudor" || (style === "thirties" && chance(s.group, 14) < 0.6));
    if (gable && roof) {
      const w = Math.min(3.4, width * 0.98);
      const back = Math.min(sides(roof.rect)[1] / 2, (w * 0.45) / look.slope + 0.6);
      frontGable(m, front, u, w, 0.6, z, back, { ...look.wall, storeys }, look.roof);
    } else if (
      width > 2.1 &&
      (style === "thirties" || (style === "victorian" && wide > 4.4 && chance(s.group, 15) < 0.7))
    )
      bayWindow(
        m,
        front,
        u,
        Math.min(2.8, width * 0.94),
        STOREY - 0.1,
        { ...look.wall, storeys: 1 },
        style === "victorian" ? look.roof : { col: LEAD, mat: MAT.flat },
      );
    // Over the door: a pitched porch, or a flat canopy.
    if (style === "cottage" || style === "tudor") {
      const r: Rect = [
        on(front, d + 0.85, 0.9),
        on(front, d + 0.85, 0),
        on(front, d - 0.85, 0),
        on(front, d - 0.85, 0.9),
      ];
      pitchedRoof(m, r, {
        z: 2.3,
        rise: 0.75,
        ends: ["gable", "open"],
        skin: porch,
        wall: { col: WHITE, mat: MAT.plain },
        eaves: 0.1,
      });
      for (const x of [-0.75, 0.75])
        box(m, on(front, d + x, 0.8), dirOf(front), 0.06, 0.06, 0, 2.3, {
          col: WHITE,
          mat: MAT.plain,
        });
    } else if (style === "postwar")
      box(m, on(front, d, 0.35), dirOf(front), 0.8, 0.35, 2.35, 2.5, {
        col: WHITE,
        mat: MAT.plain,
      });
  }

  if (roof && (style !== "postwar" || chance(s.group, 16) < 0.5)) {
    const [a, b, c, dd] = roof.rect;
    const L = sides(roof.rect)[0];
    const u = dirOf(asEdge(a, b));
    const start: P2 = [(a[0] + dd[0]) / 2, (a[1] + dd[1]) / 2];
    const top = z + roof.rise + 0.95;
    const col =
      look.wall.mat === MAT.render || look.wall.mat === MAT.boards ? "#a5573f" : look.wall.col;
    const spot = (x: number, pots = 2) =>
      chimney(
        m,
        [start[0] + u[0] * x, start[1] + u[1] * x],
        u,
        z + roof.rise * 0.4,
        top,
        col,
        pots,
      );
    if (units > 1)
      for (let i = 0; i <= units; i += units > 2 ? 1 : 2)
        spot(clamp((L * i) / units, 0.4, L - 0.4), units > 2 ? 2 : 3);
    else if (partyAt(s, dd, a)) spot(0.35);
    else if (partyAt(s, b, c)) spot(L - 0.35);
    else spot(own(17) < 0.5 ? Math.min(L / 2, sides(roof.rect)[1] / 2 + 0.2) : L * 0.72);
  }
  return z;
}

const asEdge = (a: P2, b: P2): Edge => {
  const w = Math.hypot(b[0] - a[0], b[1] - a[1]) || 0.01;
  return { a, b, w, n: [(b[1] - a[1]) / w, (a[0] - b[0]) / w], party: false };
};

/** A flat roof behind a low parapet. */
export function parapet(m: Mesh, ring: P2[], z: number, coping: string, felt: string = FELT): void {
  const inner = inset(ring, 0.35);
  ring.forEach((a, i) => {
    const j = (i + 1) % ring.length;
    m.cap([a, ring[j] as P2, inner[j] as P2, inner[i] as P2], z, { col: coping, mat: MAT.plain });
  });
  m.lid(inner, z - 0.4, { col: felt, mat: MAT.flat });
}

/** Shops, flats, public buildings and works. Returns the height of the walls. */
function block(m: Mesh, s: Site, kind: Exclude<Common, "home" | "small">): number {
  const { plot } = s;
  const r = (salt: number) => chance(plot.id, salt);
  const front = frontOf(s);
  const size = Math.abs(area(s.ring));
  const across = size / Math.max(...s.edges.map((e) => e.w));
  const londonArea = londonAreaOf(plot);
  // Only low, wide sheds of outer London keep the big-box treatment; City and Canary Wharf offices,
  // West End stores and inner-borough works are multi-storey buildings with rows of windows.
  const shed =
    size > 700 &&
    (kind === "generic" || kind === "shop") &&
    (!londonArea || (londonArea === "outer" && plot.h <= 8));
  const storeys = Math.max(kind === "flats" ? 2 : 1, storeysOf(plot.h));
  const z = shed
    ? Math.max(6, plot.h)
    : kind === "shop"
      ? SHOP_GROUND + Math.max(1, storeys - 1) * STOREY + 0.2
      : storeys * (kind === "civic" ? 3.2 : STOREY) + 0.2;
  const london = londonArea ? londonBlockLook(londonArea, kind, shed, r) : null;
  const wall: Skin =
    london?.wall ??
    (shed
      ? { col: choose(["#8f999f", "#a7aca8", "#7d8a86", "#b3b0a6"], r(4)), mat: MAT.cladding }
      : kind === "shop"
        ? r(3) < 0.62
          ? { col: choose(BRICKS, r(4)), mat: MAT.brick }
          : r(3) < 0.72 && storeys < 4
            ? { col: choose(RENDERS, r(4)), col2: WHITE, mat: MAT.brickTudor }
            : { col: choose(RENDERS, r(4)), mat: MAT.render }
        : kind === "civic"
          ? { col: choose(["#a5573f", "#b0664c", "#c2a272", "#b87a55"], r(4)), mat: MAT.brick }
          : {
              col: choose(BUFF, r(4)),
              mat: r(3) < 0.3 ? MAT.brickRender : MAT.brick,
              col2: choose(RENDERS, r(6)),
            });
  const flatTop = across > (shed ? 60 : 15) || ((londonArea === "city" || londonArea === "canary") && !shed);
  const upper =
    london?.win ??
    (kind === "shop"
      ? r(5) < 0.6
        ? WIN.shopSash
        : WIN.shopCasement
      : kind === "civic"
        ? WIN.grid
        : kind === "flats"
          ? WIN.casement
          : r(5) < 0.5
            ? WIN.sash
            : WIN.grid);
  const top = flatTop ? z + 0.7 : z;
  for (const e of s.edges) {
    const isFront = e === front;
    const facing = front ? dot(e.n, front.n) : 0;
    const n = Math.max(1, Math.round(e.w / (shed ? 6 : plot.garage ? 4 : 3)));
    let win: Skin["win"] = upper;
    if (e.party || e.w < 2.2) win = WIN.none;
    else if (plot.garage && kind === "generic") win = isFront ? WIN.roller : WIN.none;
    else if (shed) win = !isFront ? WIN.none : kind === "shop" ? WIN.shopfront : WIN.roller;
    else if (kind === "shop" && !isFront)
      win = facing > 0.5 ? upper : facing < -0.5 ? WIN.small : WIN.none;
    m.wall(e.a, e.b, 0, top, {
      ...wall,
      storeys,
      win: win ?? WIN.none,
      bay: e.w / n,
      ...(isFront &&
        kind !== "shop" &&
        !plot.garage &&
        !shed && {
          door: Math.floor(n / 2),
          period: Math.min(31, Math.max(n, kind === "flats" ? 6 : n)),
        }),
    });
  }
  if (kind === "shop" && front) {
    // The name board over the shop window, and sometimes a blind.
    const colour = choose(
      ["#2f4f45", "#1f3a5f", "#7a2430", "#35353a", "#8a6a2f", "#4a3a5c", "#e9e2d0"],
      r(8),
    );
    const w = front.w / 2 - 0.1;
    box(m, on(front, front.w / 2, 0.12), dirOf(front), w, 0.14, 2.75, 3.35, {
      col: colour,
      mat: MAT.plain,
    });
    if (!shed && r(9) < 0.4) {
      const [p, q] = [on(front, 0.3, 1.1), on(front, front.w - 0.3, 1.1)];
      const [c, d] = [on(front, front.w - 0.3, 0.26), on(front, 0.3, 0.26)];
      m.slope([...p, 2.2], [...q, 2.2], [...c, 2.75], [...d, 2.75], {
        col: choose(["#a33b35", "#2f5f4a", "#294b73", "#c9a24a"], r(10)),
        mat: MAT.metal,
      });
    }
  }
  if (flatTop) {
    parapet(
      m,
      s.ring,
      top,
      london ? (london.wall.mat === MAT.cladding ? "#b9c2c6" : "#d9d2c2") : "#cfc8b8",
    );
    if (size > 250) {
      const [cx, cy] = metresCentre(s.ring);
      box(m, [cx, cy], dirOf(front ?? (s.edges[0] as Edge)), 1.6, 1.1, z + 0.3, z + 1.9, {
        col: "#a39d90",
        mat: MAT.cladding,
      });
    }
    if (london) {
      // Roofscape for London flat roofs: air-handling units, vents and rooflights, so the City and
      // the inner boroughs seen from above are not a field of blank grey lids.
      const inner = inset(s.ring, 2.0);
      if (area(inner) > 16) {
        const xs = inner.map((p) => p[0]);
        const ys = inner.map((p) => p[1]);
        const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
        const w = x1 - x0;
        const d = y1 - y0;
        const dir = dirOf(front ?? (s.edges[0] as Edge));
        const deck = z + 0.3;
        const cols = ["#a8adae", "#8e979a", "#b9bfc1", "#9aa1a3"];
        const units = w > 14 && d > 12 ? 3 : w > 8 && d > 8 ? 2 : 1;
        for (let i = 0; i < units; i++) {
          const u = (chance(plot.id, 40 + i) - 0.5) * 0.6 * w;
          const v = (chance(plot.id, 50 + i) - 0.5) * 0.52 * d;
          const sx = Math.min(w * 0.34, 1.2 + chance(plot.id, 60 + i) * 2.0);
          const sy = Math.min(d * 0.3, 1.0 + chance(plot.id, 70 + i) * 1.5);
          const hh = 0.7 + chance(plot.id, 80 + i) * 1.0;
          if (Math.abs(u) + sx / 2 > w / 2 || Math.abs(v) + sy / 2 > d / 2) continue;
          box(m, [x0 + w / 2 + u, y0 + d / 2 + v], dir, sx, sy, deck, deck + hh, {
            col: cols[(i + plot.id) % cols.length] ?? "#a8adae",
            mat: MAT.cladding,
          });
          box(m, [x0 + w / 2 + u, y0 + d / 2 + v], dir, sx * 0.68, sy * 0.56, deck + hh, deck + hh + 0.18, {
            col: "#6f7a80",
            mat: MAT.metal,
          });
        }
        if (w > 11 && d > 8) {
          const strips = w > 22 ? 4 : 2;
          const v = (chance(plot.id, 91) - 0.5) * 0.22 * d;
          for (let i = 0; i < strips; i++) {
            const u = (i - (strips - 1) / 2) * Math.min(5.2, w * 0.19);
            if (Math.abs(u) + 2.1 > w / 2 || Math.abs(v) + 0.8 > d / 2) continue;
            box(m, [x0 + w / 2 + u, y0 + d / 2 + v], dir, 3.8, 1.3, deck, deck + 0.32, {
              col: i % 2 ? "#6e8e9e" : "#9fc0cf",
              mat: MAT.metal,
            });
          }
        }
      }
    }
    return top - 0.4;
  }
  const joinedWall = s.edges.find((e) => e.party);
  const ridge = joinedWall && kind === "shop" ? joinedWall.n : null;
  const roof = roofOver(
    m,
    s,
    z,
    ridge,
    {
      roof:
        london?.roof ??
        (shed
          ? { col: "#9aa1a4", mat: MAT.metal }
          : kind === "flats"
            ? { col: choose(CONCRETE, r(7)), mat: MAT.tile }
            : r(7) < 0.6
              ? { col: choose(SLATES, r(7)), mat: MAT.slate }
              : { col: choose(PLAIN_TILES, r(7)), mat: MAT.tile }),
      slope: london?.slope ?? (shed ? 0.16 : kind === "flats" ? 0.55 : 0.7),
      hip: london ? london.hip : !shed && r(11) < (kind === "flats" ? 0.7 : 0.3),
    },
    { ...wall, storeys },
  );
  if (roof && kind === "shop" && !shed) {
    const [a, b, c, d] = roof.rect;
    const u = dirOf(asEdge(a, b));
    const p: P2 = partyAt(s, b, c)
      ? [(b[0] + c[0]) / 2 - u[0] * 0.4, (b[1] + c[1]) / 2 - u[1] * 0.4]
      : [(a[0] + d[0]) / 2 + u[0] * 0.4, (a[1] + d[1]) / 2 + u[1] * 0.4];
    chimney(
      m,
      p,
      u,
      z + roof.rise * 0.4,
      z + roof.rise + 0.9,
      wall.mat === MAT.brick ? wall.col : "#a5573f",
      3,
    );
  }
  return z;
}

/** A car showroom: one tall storey of glass under a coloured band, with a flat roof. */
function showroom(m: Mesh, s: Site): number {
  const r = (salt: number) => chance(s.plot.id, salt);
  const front = frontOf(s);
  const size = Math.abs(area(s.ring));
  const z = clamp(s.plot.h, size > 200 ? 5.2 : 3.6, 9);
  const wall: Skin = { col: choose(["#e4e6e6", "#c9cdcf", "#8d9499"], r(4)), mat: MAT.cladding };
  const band = choose(["#1f3a5f", "#23262b", "#9c2430", "#4a5258", "#1d4f9f"], r(8));
  for (const e of s.edges) {
    const facing = front ? dot(e.n, front.n) : 0;
    // Glass towards the street and round the corners; the workshop is at the back.
    const glass = !e.party && e.w > 3 && facing > -0.4;
    const n = Math.max(1, Math.round(e.w / 3));
    m.wall(e.a, e.b, 0, z, {
      ...wall,
      storeys: 1,
      win: glass ? WIN.shopfront : !e.party && e.w > 8 ? WIN.roller : WIN.none,
      bay: e.w / n,
    });
    if (glass)
      box(m, on(e, e.w / 2, 0.12), dirOf(e), e.w / 2 + 0.1, 0.16, z - (size > 200 ? 1.5 : 0.8), z, {
        col: band,
        mat: MAT.plain,
      });
  }
  parapet(m, s.ring, z, "#d5d8d8");
  return z - 0.4;
}

const metresCentre = (r: P2[]): P2 => [
  r.reduce((t, p) => t + p[0], 0) / r.length,
  r.reduce((t, p) => t + p[1], 0) / r.length,
];

/** Garages and sheds. */
function outbuilding(m: Mesh, s: Site): number {
  const r = (salt: number) => chance(s.plot.id, salt);
  const size = area(s.ring);
  const shed = size < 11 || (size < 16 && r(1) < 0.4);
  const z = shed ? 1.9 : 2.3;
  const wall: Skin = shed
    ? { col: choose(["#8a6a48", "#75604a", "#6f7f6c", "#8b8f8a"], r(2)), mat: MAT.boards }
    : { col: choose(BRICKS, r(2)), mat: MAT.brick };
  // The door goes on a short side, the one nearer the street.
  const short = Math.min(...s.edges.map((e) => e.w)) + 0.8;
  const front = s.edges.reduce<Edge | null>((best, e) => {
    if (e.w > short || e.w < 1.4) return best;
    return !best || dot(e.n, s.street) > dot(best.n, s.street) ? e : best;
  }, null);
  for (const e of s.edges) {
    const n = !shed && e.w > 5 ? 2 : 1;
    m.wall(e.a, e.b, 0, z, e === front ? { ...wall, win: WIN.garage, bay: e.w / n } : wall);
  }
  if (!shed && r(3) < 0.45) m.lid(inset(s.ring, -0.12), z + 0.02, { col: FELT, mat: MAT.flat });
  else
    roofOver(
      m,
      s,
      z,
      null,
      {
        roof: shed
          ? { col: "#5a5b58", mat: MAT.flat }
          : { col: choose(PLAIN_TILES, r(4)), mat: MAT.tile },
        slope: shed ? 0.4 : 0.6,
        hip: false,
      },
      wall,
      2,
    );
  return z;
}

/** A model put together from parts in models.ts. */
function fromParts(m: Mesh, s: Site, parts: Part[], toM: (p: [number, number]) => P2): number {
  let walls = 0;
  const londonArea = londonAreaOf(s.plot);
  const fallbackWin = londonArea
    ? londonBlockLook(
        londonArea,
        s.plot.k === "shop" ? "shop" : s.plot.k === "civic" ? "civic" : s.plot.k === "home" ? "flats" : "generic",
        false,
        (salt) => chance(s.plot.id, salt),
      ).win
    : undefined;
  for (const p of parts) {
    const skin: Skin = { mat: MAT.plain, ...p.skin, col: p.col };
    if (p.body && londonArea && !skin.win && p.t - p.b > 4)
      skin.win =
        p.t - p.b > 12 && (londonArea === "city" || londonArea === "canary")
          ? WIN.grid
          : (fallbackWin ?? WIN.grid);
    if (p.roof === "flat") {
      parapet(m, s.ring, p.b + 0.6, p.col);
      const face: Skin = {
        mat: MAT.plain,
        ...parts[0]?.skin,
        col: parts[0]?.col ?? p.col,
        win: WIN.none,
      };
      for (const e of s.edges) m.wall(e.a, e.b, p.b, p.b + 0.6, face);
      continue;
    }
    if (p.roof) {
      const across = Math.min(...sidesOf(s));
      roofOver(
        m,
        s,
        p.b,
        null,
        { roof: skin, slope: ((p.t - p.b) * 2) / Math.max(1, across), hip: p.roof === "hip" },
        {
          ...(parts[0]?.skin ?? {}),
          col: parts[0]?.col ?? p.col,
          mat: parts[0]?.skin?.mat ?? MAT.plain,
        },
        p.t - p.b,
      );
      continue;
    }
    const ring = p.body ? s.ring : tidyPart(p.ring.map(toM));
    if (ring.length < 3) continue;
    if (p.taper !== undefined) {
      const [cx, cy] = metresCentre(ring);
      const up = ring.map(([x, y]): P2 => [
        cx + (x - cx) * (p.taper ?? 0),
        cy + (y - cy) * (p.taper ?? 0),
      ]);
      ring.forEach((a, i) => {
        const j = (i + 1) % ring.length;
        m.slope(
          [...a, p.b],
          [...(ring[j] as P2), p.b],
          [...(up[j] as P2), p.t],
          [...(up[i] as P2), p.t],
          skin,
        );
      });
      continue;
    }
    ring.forEach((a, i) => {
      const b = ring[(i + 1) % ring.length] as P2;
      const w = Math.hypot(b[0] - a[0], b[1] - a[1]);
      const n = Math.max(1, Math.round(w / (skin.bay ?? 3)));
      m.wall(a, b, p.b, p.t, {
        ...skin,
        win: w < 2.2 || s.edges.find((e) => e.a === a)?.party ? WIN.none : (skin.win ?? WIN.none),
        bay: w / n,
        storeys: Math.max(1, Math.round((p.t - p.b) / 3)),
      });
    });
    m.lid(ring, p.t, {
      ...skin,
      mat: p.skin?.mat === MAT.flat ? MAT.flat : MAT.plain,
      win: WIN.none,
    });
    if (p.body) walls = p.t;
  }
  return walls;
}

const tidyPart = (points: P2[]): P2[] => {
  const r = points.slice(0, -1);
  return area(r) < 0 ? r.reverse() : r;
};

const sidesOf = (s: Site): number[] => {
  const longest = s.edges.reduce((m, e) => (e.w > m.w ? e : m));
  return [longest.w, area(s.ring) / longest.w];
};

/** Adds one building to a tile's mesh. */
export function buildSite(m: Mesh, s: Site, origin: [number, number]): void {
  const { plot } = s;
  const model = modelOf(plot);
  const size = area(s.ring);
  const across = Math.min(...sidesOf(s));
  m.begin(Math.floor(chance(plot.id, 0) * 127), lightOrder(plot.id));
  if (plot.dealer) showroom(m, s);
  else if (plot.y && !plot.garage && plot.k !== "landmark") slovakSite(m, s);
  else if (typeof model !== "string") fromParts(m, s, model, metresFrom(origin));
  else if (model === "small") outbuilding(m, s);
  else if (model === "home" && size < 700 && across < 15) house(m, s);
  else if (model === "generic" && size < 260 && across < 12) house(m, s);
  else block(m, s, model === "home" ? "flats" : model);
  m.end(plot.id);
}

/**
 * The plain solids that stay in the map's own layer, hidden just inside the building, so that a
 * tap still finds the plot. Until three.js has loaded they stand in for it.
 */
export function tapParts(p: DrawnPlot): Part[] {
  const origin = p.g[0] as [number, number];
  const toM = metresFrom(origin);
  const kx = 111320 * Math.cos((origin[1] * Math.PI) / 180);
  const ring = tidy(p.g.map(toM));
  const back = (r: P2[]): [number, number][] =>
    [...r, r[0] as P2].map(([x, y]) => [origin[0] + x / kx, origin[1] + y / 110540]);
  const model = modelOf(p);
  const col = "#c9b08c";
  if (ring.length < 3 || area(ring) < 1) return [{ ring: p.g, b: 0, t: 1, col, body: 1 }];
  const shrunk = (d: number) => {
    const r = inset(ring, d);
    return area(r) > 0.5 && area(r) < area(ring)
      ? r
      : ring.map(([x, y]): P2 => {
          const [cx, cy] = metresCentre(ring);
          return [cx + (x - cx) * 0.8, cy + (y - cy) * 0.8];
        });
  };
  if (typeof model !== "string") {
    const body = model.find((q) => q.body);
    const towers = model.filter(
      (q) => !q.body && !q.roof && q.taper === undefined && q.t - q.b > 4,
    );
    return [
      { ring: back(shrunk(0.25)), b: 0, t: Math.max(0.1, (body?.t ?? 1) - 0.2), col, body: 1 },
      ...towers.map((q): Part => {
        const r = inset(tidyPart(q.ring.map(toM)), 0.2);
        return { ring: back(r), b: 0, t: q.t - 0.3, col, body: 0 };
      }),
    ];
  }
  const storeys = p.dealer ? 1 : Math.min(4, storeysOf(p.h));
  const walls = model === "small" ? 1.7 : p.y ? wallsOf(p) - 0.4 : storeys * STOREY - 0.2;
  const small = Math.min(
    ...sidesOf({
      ring,
      edges: ring.map((a, i) => asEdge(a, ring[(i + 1) % ring.length] as P2)),
    } as Site),
  );
  const parts: Part[] = [{ ring: back(shrunk(0.25)), b: 0, t: walls, col, body: 1 }];
  // A core under the ridge, so that a tap on the roof counts too. Wings have lower roofs, which it would pierce.
  if (model !== "small" && !p.dealer && ring.length === 4 && small < 15 && small > 4)
    parts.push({
      ring: back(shrunk(small * 0.3)),
      b: walls,
      t: walls + small * 0.12,
      col,
      body: 0,
    });
  return parts;
}
