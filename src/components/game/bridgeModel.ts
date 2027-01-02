// The shapes of the bridges over the Danube, built in code along the lines in src/game/bridges.ts:
// a concrete girder (Lanfranconi), a deck hung from one pylon (SNP), steel trusses (Starý most and
// Prístavný most) and a pair of leaning arches (Apollo). Every part is filed under the map tile it
// stands on, so that a bridge can be drawn as far as the player's land goes.
// Points are metres: x east, y north, z up from BRIDGE_ORIGIN. No three.js and no map imports.
import { BRIDGES, BRIDGE_ORIGIN, type Bridge, type BridgeId, type Way } from "@/game/bridges";
import { tileIdAt, type TileId } from "@/game/grid";
import { KX, KY } from "@/game/traffic";
import lampPost from "./lampPost.json";

type V3 = [number, number, number];

/** Triangles with a colour each: 9 numbers and one colour per triangle. */
export interface Part {
  at: number[];
  colours: string[];
}
export interface TilePart {
  solid: Part;
  /** Lamp heads, which shine after dark. */
  lamps: Part;
}

const COLOURS: Record<BridgeId, { deck: string; steel: string; rail: string; pier: string }> = {
  lanfranconi: { deck: "#c9c0ae", steel: "#b9af9b", rail: "#2f8c88", pier: "#b5ab98" },
  snp: { deck: "#d3d6d6", steel: "#d9dbdc", rail: "#8b9196", pier: "#bdb8ac" },
  stary: { deck: "#c4c6bd", steel: "#7f9a8c", rail: "#6d8779", pier: "#b9ae98" },
  apollo: { deck: "#e4e8ea", steel: "#f4f6f6", rail: "#3568ad", pier: "#cfcdc6" },
  pristavny: { deck: "#c6bfae", steel: "#aaa28d", rail: "#8f8a7c", pier: "#b7af9d" },
};
const ROAD = "#4b4c4d"; // the asphalt and paint of the road pack
const LINE = "#cfc8b6";
const PATH = "#d8c9ac";
const TRACK = "#4a4640";
const POLE = "#a3a7a8";
const LAMP = "#ffe9a8";

const STEP_M = 8;
const SOLID_M = 2.2; // a lower ramp than this stands on earth, not on piers
const LAMP_GAP_M = 34;

/** Puts bodies together, filed by tile. flyoverModel.ts uses it too. */
export class Builder {
  readonly tiles = new Map<TileId, TilePart>();
  private part: TilePart = { solid: { at: [], colours: [] }, lamps: { at: [], colours: [] } };

  /** Files what follows under the tile of this place. */
  on(x: number, y: number) {
    const id = tileIdAt([BRIDGE_ORIGIN[0] + x / KX, BRIDGE_ORIGIN[1] + y / KY]) ?? "";
    let part = this.tiles.get(id);
    if (!part) {
      part = { solid: { at: [], colours: [] }, lamps: { at: [], colours: [] } };
      this.tiles.set(id, part);
    }
    this.part = part;
  }

  /** The lamp post of the road pack, its arm reaching towards a place. */
  lampPost(foot: V3, towards: V3) {
    const [x, y] = [towards[0] - foot[0], towards[1] - foot[1]];
    const len = Math.hypot(x, y) || 1;
    const [ux, uy] = [x / len, y / len];
    for (const [shape, part, colour] of [
      [lampPost.post, this.part.solid, POLE],
      [lampPost.glass, this.part.lamps, LAMP],
    ] as const)
      for (let i = 0; i + 2 < shape.length; i += 3) {
        const [on = 0, up = 0, right = 0] = shape.slice(i, i + 3);
        part.at.push(foot[0] + ux * on + uy * right, foot[1] + uy * on - ux * right, foot[2] + up);
        if (i % 9 === 0) part.colours.push(colour);
      }
  }

  /** A body with six flat sides: four corners at one end, and the same four at the other. */
  solid(a: [V3, V3, V3, V3], b: [V3, V3, V3, V3], colour: string, lamp = false, top = colour) {
    const all = [...a, ...b];
    const mid = [0, 1, 2].map((k) => all.reduce((n, p) => n + (p[k as 0] ?? 0), 0) / 8) as V3;
    const to = lamp ? this.part.lamps : this.part.solid;
    const side = (p: V3, q: V3, r: V3, s: V3, col: string) => {
      const u = [r[0] - p[0], r[1] - p[1], r[2] - p[2]] as const;
      const v = [s[0] - q[0], s[1] - q[1], s[2] - q[2]] as const;
      const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
      const out =
        (n[0] ?? 0) * (p[0] + r[0] - 2 * mid[0]) +
        (n[1] ?? 0) * (p[1] + r[1] - 2 * mid[1]) +
        (n[2] ?? 0) * (p[2] + r[2] - 2 * mid[2]);
      const [Q, S] = out < 0 ? [s, q] : [q, s];
      to.at.push(...p, ...Q, ...r, ...p, ...r, ...S);
      to.colours.push(col, col);
    };
    side(a[0], a[1], a[2], a[3], colour);
    side(b[0], b[1], b[2], b[3], colour);
    for (let i = 0; i < 4; i++) {
      const j = (i + 1) % 4;
      side(a[i] as V3, a[j] as V3, b[j] as V3, b[i] as V3, i === 0 ? top : colour);
    }
  }

  /** A straight bar between two points, w wide and h deep. */
  bar(p: V3, q: V3, w: number, h: number, colour: string, lamp = false) {
    const d = [q[0] - p[0], q[1] - p[1], q[2] - p[2]] as const;
    const flat = Math.hypot(d[0], d[1]);
    const len = Math.hypot(flat, d[2]) || 1;
    const side: V3 = flat > 0.01 ? [-d[1] / flat, d[0] / flat, 0] : [1, 0, 0];
    const up: V3 = [
      (d[1] * side[2] - d[2] * side[1]) / len,
      (d[2] * side[0] - d[0] * side[2]) / len,
      (d[0] * side[1] - d[1] * side[0]) / len,
    ];
    const ends = [p, q].map((c) =>
      [
        [1, 1],
        [-1, 1],
        [-1, -1],
        [1, -1],
      ].map(([i = 0, j = 0]): V3 => [
        c[0] + (side[0] * i * w + up[0] * j * h) / 2,
        c[1] + (side[1] * i * w + up[1] * j * h) / 2,
        c[2] + (side[2] * i * w + up[2] * j * h) / 2,
      ]),
    ) as [[V3, V3, V3, V3], [V3, V3, V3, V3]];
    this.solid(ends[0], ends[1], colour, lamp);
  }
}

/** Places beside a line: so far along, so far to the left, so high. */
const beside = (way: Way) => {
  const across = (s: number): [number, number] => {
    // Taken over a few metres, so that the deck turns a corner without a gap.
    const [a, b] = [way.point(Math.max(0, s - 5)), way.point(Math.min(way.length, s + 5))];
    const len = Math.hypot(b.x - a.x, b.y - a.y) || 1;
    return [-(b.y - a.y) / len, (b.x - a.x) / len];
  };
  return (s: number, off: number, z: number): V3 => {
    const p = way.point(s);
    const [nx, ny] = across(s);
    return [p.x + nx * off, p.y + ny * off, z];
  };
};
type Beside = ReturnType<typeof beside>;

/** Calls f for each short stretch of a line, with its two ends. */
function stretches(from: number, to: number, step: number, f: (a: number, b: number) => void) {
  const n = Math.max(1, Math.round((to - from) / step));
  for (let i = 0; i < n; i++) f(from + ((to - from) * i) / n, from + ((to - from) * (i + 1)) / n);
}

/** A slab between two offsets, its top and underside given along the way. */
function slab(
  m: Builder,
  at: Beside,
  [a, b]: [number, number],
  [left, right]: [number, number],
  top: (s: number) => number,
  under: (s: number) => number,
  colour: string,
  surface = colour,
) {
  const end = (s: number): [V3, V3, V3, V3] => [
    at(s, left, top(s)),
    at(s, right, top(s)),
    at(s, right, Math.min(top(s) - 0.05, under(s))),
    at(s, left, Math.min(top(s) - 0.05, under(s))),
  ];
  m.solid(end(a), end(b), colour, false, surface);
}

/** A handrail with posts along one edge. */
function railing(
  m: Builder,
  at: Beside,
  a: number,
  b: number,
  off: number,
  z: (s: number) => number,
  colour: string,
) {
  for (const h of [0.6, 1.15]) m.bar(at(a, off, z(a) + h), at(b, off, z(b) + h), 0.1, 0.12, colour);
  m.bar(at(a, off, z(a)), at(a, off, z(a) + 1.15), 0.12, 0.12, colour);
}

/** A pier in the river stands on a wider foot. */
function pier(
  m: Builder,
  at: Beside,
  s: number,
  half: number,
  top: number,
  colour: string,
  thick = 3,
) {
  if (top < 1) return;
  const ring = (z: number, w: number, t: number): [V3, V3, V3, V3] => [
    at(s - t / 2, w, z),
    at(s - t / 2, -w, z),
    at(s + t / 2, -w, z),
    at(s + t / 2, w, z),
  ];
  m.solid(ring(top, half, thick), ring(0, half * 0.94, thick), colour);
  m.solid(ring(1, half + 1, thick + 2), ring(0, half + 1.4, thick + 2.8), colour);
}

/** A zigzag of steel between two chords, standing at one offset. */
function truss(
  m: Builder,
  at: Beside,
  [from, to]: [number, number],
  off: number,
  low: (s: number) => number,
  high: (s: number) => number,
  panel: number,
  thick: number,
  colour: string,
) {
  stretches(from, to, panel, (a, b) => {
    const mid = (a + b) / 2;
    const c = at(mid, off, 0);
    m.on(c[0], c[1]);
    m.bar(at(a, off, low(a)), at(b, off, low(b)), thick, thick, colour);
    m.bar(at(a, off, high(a)), at(b, off, high(b)), thick, thick, colour);
    m.bar(at(a, off, low(a)), at(mid, off, high(mid)), thick * 0.8, thick * 0.8, colour);
    m.bar(at(mid, off, high(mid)), at(b, off, low(b)), thick * 0.8, thick * 0.8, colour);
  });
}

/** Depth of the girder under the road. Lanfranconi's swells towards the two piers of its main span. */
function depthOf(b: Bridge): (s: number) => number {
  // Over the houses at the end of Most SNP the deck is thinner than over the river.
  if (b.id === "snp") return (s) => (s < 860 ? 2.6 : Math.max(1.1, 2.6 - (s - 860) / 30));
  if (b.id !== "lanfranconi")
    return () => ({ stary: 1.2, apollo: 1.8, pristavny: 1.3 })[b.id as "stary"];
  const main = [b.piers[3] ?? 0, b.piers[4] ?? 0];
  return (s) => {
    const off = Math.min(...main.map((p) => Math.abs(s - p)));
    return 2.2 + 4 * Math.max(0, 1 - off / 75) ** 2;
  };
}

/** How far a truss bridge is a truss: over the water, with solid ground at both ends. */
const HARBOUR_TRUSS: [number, number] = [290, 840];
const OLD_TRUSS: [number, number] = [407, 725];
/** The arches of Apollo spring from its two piers in the river. */
const ARCH = { rise: 36, foot: 12.2, crown: 4.6, tube: 2.3 };

/** Where the pylon of Most SNP stands, and its size, the same as in ufo() of landmarks.py. */
const PYLON = {
  c: [17.104585, 48.136866],
  top: 82.4,
  feet: [-13.7, 14.9],
  stays: [62, 135, 215, -78],
};

function deck(m: Builder, b: Bridge) {
  const at = beside(b.axis);
  const col = COLOURS[b.id];
  const depth = depthOf(b);
  const z = (s: number) => b.height(s) + 0.05;
  const [from, to] = b.span;
  const [p0, p1] = b.paths;
  // Walkways hang a little lower than the road where they do so in life.
  const drop = { lanfranconi: 1.8, snp: 1.2, stary: 0, apollo: 0, pristavny: 0 }[b.id];
  const walkway = (s: number) =>
    b.id === "pristavny" && b.railHeight ? b.railHeight(s) + 0.05 : z(s) - drop;
  let lamp = 0;
  stretches(from, to, STEP_M, (a, c) => {
    const mid = (a + c) / 2;
    const p = at(mid, 0, 0);
    m.on(p[0], p[1]);
    const h = b.height(mid);
    const under = h < SOLID_M ? () => 0 : (s: number) => Math.max(0.2, z(s) - depth(s));
    const span: [number, number] = [a, c];
    if (b.id === "lanfranconi" && h >= SOLID_M) {
      // Two box girders side by side, each with its own thin deck.
      slab(m, at, span, [b.road, -b.road], z, (s) => z(s) - 0.6, col.deck, ROAD);
      for (const side of [1, -1])
        slab(m, at, span, [side * 9, side * 2.6], (s) => z(s) - 0.6, under, col.steel);
    } else {
      const surface = b.id === "stary" ? col.deck : ROAD;
      slab(m, at, span, [b.road, -b.road], z, under, col.deck, surface);
    }
    if (mid > p0 && mid < p1) {
      const inner = b.id === "pristavny" ? 11 : b.road + 0.3;
      for (const side of [1, -1]) {
        slab(
          m,
          at,
          span,
          [side * b.half, side * inner],
          walkway,
          (s) => walkway(s) - 0.5,
          col.deck,
          PATH,
        );
        railing(m, at, a, c, side * (b.half - 0.15), walkway, col.rail);
      }
    }
    if (h < 0.3) return;
    if (b.id !== "stary") {
      for (const side of [1, -1]) railing(m, at, a, c, side * (b.road - 0.2), z, col.rail);
      // The barrier between the two directions, and a broken line down the middle of each.
      m.bar(at(a, 0, z(a) + 0.4), at(c, 0, z(c) + 0.4), 0.3, 0.7, col.pier);
    }
    if (mid - lamp > LAMP_GAP_M) {
      lamp = mid;
      // Over the walkways of Starý most, and back to back in the middle of the others.
      const tram = b.id === "stary";
      const off = tram ? b.half - 0.5 : 0.01;
      if (!tram || (mid >= p0 && mid <= p1))
        for (const side of [1, -1]) {
          const foot = at(mid, side * off, z(mid));
          m.lampPost(foot, at(mid, tram ? 0 : side * 9, z(mid)));
        }
    }
  });
  // Broken white lines between the lanes of the roads themselves.
  for (const { way, height } of [...b.roads, ...b.slips].filter(() => b.id !== "stary")) {
    const on = beside(way);
    const end = b.slips.find((r) => r.way === way)?.down ?? way.length;
    for (let s = 4; s + 4 < end; s += 12) {
      const p = on(s, 0, 0);
      if (height(s) < 0.4) continue;
      m.on(p[0], p[1]);
      m.bar(on(s, 0, height(s) + 0.08), on(s + 4, 0, height(s + 4) + 0.08), 0.18, 0.04, LINE);
    }
  }
}

function slips(m: Builder, b: Bridge) {
  const col = COLOURS[b.id];
  for (const { way, height, down } of b.slips) {
    const at = beside(way);
    const z = (s: number) => height(s) + 0.04;
    stretches(0, Math.min(way.length, down), 6, (a, c) => {
      const p = at((a + c) / 2, 0, 0);
      m.on(p[0], p[1]);
      const h = height((a + c) / 2);
      slab(
        m,
        at,
        [a, c],
        [3.2, -3.2],
        z,
        h < SOLID_M ? () => 0 : (s) => z(s) - 0.9,
        col.deck,
        ROAD,
      );
      // No rail where it still runs beside the deck.
      if (a > 30 && h > 0.3) for (const off of [3.1, -3.1]) railing(m, at, a, c, off, z, col.rail);
    });
    for (const s of [55, 80]) {
      const p = at(s, 0, 0);
      m.on(p[0], p[1]);
      if (height(s) > SOLID_M) m.bar(at(s, 0, 0), at(s, 0, z(s) - 0.9), 1.2, 1.2, col.pier);
    }
  }
}

function piers(m: Builder, b: Bridge) {
  const at = beside(b.axis);
  const col = COLOURS[b.id];
  const depth = depthOf(b);
  for (const s of b.piers) {
    const h = b.height(s);
    if (h < SOLID_M) continue;
    const p = at(s, 0, 0);
    m.on(p[0], p[1]);
    const low = b.railHeight?.(s) ?? 0;
    if (b.railHeight && s >= HARBOUR_TRUSS[0] && s <= HARBOUR_TRUSS[1])
      pier(m, at, s, 10, low - 1, col.pier, 3.5);
    else if (b.railHeight || h - depth(s) < 3)
      for (const side of [1, -1])
        m.bar(
          at(s, side * (b.road - 1), 0),
          at(s, side * (b.road - 1), h - depth(s)),
          1.8,
          1.8,
          col.pier,
        );
    else pier(m, at, s, b.id === "stary" ? 6 : b.road - 1.5, h - depth(s), col.pier);
  }
}

function rails(m: Builder, b: Bridge) {
  for (const { way, height } of b.rails) {
    const at = beside(way);
    stretches(0, way.length, STEP_M, (a, c) => {
      const p = at((a + c) / 2, 0, 0);
      m.on(p[0], p[1]);
      for (const off of [0.72, -0.72])
        m.bar(at(a, off, height(a) + 0.13), at(c, off, height(c) + 0.13), 0.12, 0.14, TRACK);
    });
  }
}

/** The lower deck of the harbour bridge, and the trusses that carry the road above it. */
function harbour(m: Builder, b: Bridge) {
  const { railHeight: low, railSpan } = b;
  if (!low || !railSpan) return;
  const at = beside(b.axis);
  const col = COLOURS[b.id];
  const z = (s: number) => low(s) + 0.05;
  stretches(railSpan[0], railSpan[1], STEP_M, (a, c) => {
    const p = at((a + c) / 2, 0, 0);
    m.on(p[0], p[1]);
    const solid = low((a + c) / 2) < SOLID_M;
    // The tracks swing across under the road at the ends, so the deck there is as wide as the road.
    slab(m, at, [a, c], [10.4, -10.4], z, solid ? () => 0 : (s) => z(s) - 1, col.deck);
  });
  for (const off of [9.8, -9.8])
    truss(
      m,
      at,
      HARBOUR_TRUSS,
      off,
      (s) => z(s) - 0.4,
      (s) => b.height(s) - 1.5,
      11.5,
      0.9,
      col.steel,
    );
}

/** The new Starý most runs between two trusses, with places to look out from at three piers. */
function oldBridge(m: Builder, b: Bridge) {
  const at = beside(b.axis);
  const col = COLOURS[b.id];
  for (const off of [5.1, -5.1])
    truss(
      m,
      at,
      OLD_TRUSS,
      off,
      (s) => b.height(s) - 1.6,
      (s) => b.height(s) + 2,
      7.5,
      0.45,
      col.steel,
    );
  for (const s of b.piers.slice(1, 4))
    for (const side of [1, -1]) {
      const p = at(s, side * 12, 0);
      m.on(p[0], p[1]);
      const z = (x: number) => b.height(x) + 0.05;
      slab(
        m,
        at,
        [s - 9, s + 9],
        [side * 15.5, side * (b.half - 0.2)],
        z,
        (x) => z(x) - 0.5,
        col.deck,
        PATH,
      );
      railing(m, at, s - 9, s + 9, side * 15.4, z, col.rail);
      for (const e of [-9, 9])
        m.bar(
          at(s + e, side * 15.4, z(s + e) + 1.15),
          at(s + e, side * b.half, z(s + e) + 1.15),
          0.1,
          0.12,
          col.rail,
        );
      m.bar(at(s, side * 5.5, z(s) - 4), at(s, side * 14.5, z(s) - 0.6), 0.5, 0.5, col.steel);
    }
}

function arches(m: Builder, b: Bridge) {
  const at = beside(b.axis);
  const col = COLOURS[b.id];
  const [s0, s1] = [b.piers.at(-4) ?? 0, b.piers.at(-3) ?? 0];
  const place = (t: number, side: number): V3 => {
    const up = 4 * t * (1 - t);
    const s = s0 + (s1 - s0) * t;
    return at(s, side * (ARCH.foot + (ARCH.crown - ARCH.foot) * up), b.height(s) + ARCH.rise * up);
  };
  const N = 28;
  for (let i = 0; i < N; i++) {
    const [t, u] = [i / N, (i + 1) / N];
    const mid = b.axis.point(s0 + ((s1 - s0) * (t + u)) / 2);
    m.on(mid.x, mid.y);
    for (const side of [1, -1]) {
      // A little overlap closes the wedges between one straight piece and the next.
      m.bar(
        place(t, side),
        place(Math.min(1, u + 0.004), side),
        ARCH.tube * 0.8,
        ARCH.tube,
        col.steel,
      );
      if (i > 1 && i < N - 1) {
        const s = s0 + (s1 - s0) * t;
        const edge = at(s, side * (b.road + 0.4), b.height(s) + 1.6);
        m.bar(place(t, side), edge, 0.16, 0.16, col.steel);
        m.bar(at(s, side * (b.road + 0.5), b.height(s)), edge, 0.45, 0.45, col.rail);
      }
    }
    if (i > 7 && i < N - 6 && i % 2 === 0) m.bar(place(t, 1), place(t, -1), 1, 1, col.steel);
  }
}

/** The leaning legs of Most SNP and the stays its deck hangs from. The saucer is a landmark to build. */
function pylon(m: Builder, b: Bridge) {
  const foot = PYLON.c.map((v, i) => (v - (BRIDGE_ORIGIN[i] ?? 0)) * [KX, KY][i]!) as [
    number,
    number,
  ];
  const { s, ux, uy } = b.axis.nearest(foot);
  const col = COLOURS[b.id];
  m.on(foot[0], foot[1]);
  const up = (off: number, z: number, wide: number): [V3, V3, V3, V3] =>
    [
      [1, 1],
      [1, -1],
      [-1, -1],
      [-1, 1],
    ].map(([i = 0, j = 0]): V3 => [
      foot[0] + uy * off + (ux * i + uy * j) * wide,
      foot[1] - ux * off + (uy * i - ux * j) * wide,
      z,
    ]) as [V3, V3, V3, V3];
  for (const off of PYLON.feet)
    m.solid(up(Math.sign(off) * 4.6, PYLON.top, 1.5), up(off, 0, 2), col.steel);
  m.solid(
    up(0, 76.6, 1.3).map((p, i) => [
      p[0] + uy * (i % 3 ? -5 : 5),
      p[1] - ux * (i % 3 ? -5 : 5),
      p[2],
    ]) as [V3, V3, V3, V3],
    up(0, 74, 1.3).map((p, i) => [
      p[0] + uy * (i % 3 ? -5 : 5),
      p[1] - ux * (i % 3 ? -5 : 5),
      p[2],
    ]) as [V3, V3, V3, V3],
    col.steel,
  );
  const at = beside(b.axis);
  for (const d of PYLON.stays)
    for (const off of [-1.1, 1.1]) {
      const to = at(s + d, off * 0.6, b.height(s + d) + 0.6);
      m.bar([foot[0] + uy * off, foot[1] - ux * off, 80], to, 0.4, 0.4, col.rail);
    }
}

/** Every bridge of the city, by map tile. */
export function buildBridges(): Map<TileId, TilePart> {
  const m = new Builder();
  for (const b of BRIDGES) {
    deck(m, b);
    slips(m, b);
    piers(m, b);
    rails(m, b);
    if (b.id === "pristavny") harbour(m, b);
    if (b.id === "stary") oldBridge(m, b);
    if (b.id === "apollo") arches(m, b);
    if (b.id === "snp") pylon(m, b);
  }
  return m.tiles;
}
