// Collects the triangles of many buildings into compact typed arrays, one set per map tile.
// Pure TypeScript: no three.js and no map imports. Coordinates are metres: x east, y north, z up.

export type P2 = [number, number];
export type P3 = [number, number, number];

/** What a surface is made of. The numbers are read by the shader in houseLayer.ts. */
export const MAT = {
  plain: 0,
  brick: 1,
  render: 2,
  boards: 3,
  brickRender: 4, // brick below, render in the second colour above
  brickTile: 5, // brick below, hanging tiles in the second colour above
  brickTudor: 6, // brick below, black timbers on the second colour above
  stone: 7,
  cladding: 8,
  tile: 10,
  slate: 11,
  flat: 12,
  metal: 13,
  panel: 14, // concrete panels, with bands and loggias in the second colour
} as const;
export type Mat = (typeof MAT)[keyof typeof MAT];

/** The windows and doors drawn on a wall. */
export const WIN = {
  none: 0,
  sash: 1,
  casement: 2, // three lights
  small: 3, // two lights
  bay: 4, // glass right across, for the faces of a bay window
  lancet: 5, // tall and pointed, one row
  grid: 6, // big metal-framed windows of schools and offices
  shopSash: 7,
  shopCasement: 8,
  roller: 9, // loading doors, nothing above
  garage: 10,
  shopfront: 11, // glass below, blank above
  tudorFront: 12, // blank, for gables that carry only their timbers
  // Bratislava, from here on: see slovak.ts.
  tall: 13, // of a town house, in a moulded frame of the second colour
  panel: 14, // three lights, and a loggia in every fourth bay
  curtain: 15, // glass from floor to floor, tinted with the second colour
  flats: 16, // down to the floor, with balconies
  plainWide: 17, // two lights
  shopTall: 18, // shops under tall windows
  shopWide: 19, // shops under plain ones
  balcony: 20, // two lights, and rows of balconies with rails in the second colour
  ribbon: 21, // continuous bands of metal-framed windows across each floor, for campus and public slabs
} as const;
export type Win = (typeof WIN)[keyof typeof WIN];

export interface Skin {
  col: string;
  col2?: string;
  mat: Mat;
  win?: Win;
  /** Width of one window bay in metres. */
  bay?: number;
  storeys?: number;
  /** Which bay has the door, counted from 0, repeating every `period` bays. */
  door?: number;
  period?: number;
}

/** Whole units per metre in the packed positions: 2 cm steps reach 655 m either way. */
export const UNIT = 50;

const known = new Map<string, number>();
const rgb = (hex: string): number => {
  let n = known.get(hex);
  if (n === undefined) known.set(hex, (n = parseInt(hex.slice(1), 16) || 0));
  return n;
};

export interface HouseArrays {
  pos: Int16Array; // x, y, z, door and its period
  nor: Int8Array; // x, y, z, seed
  uv: Int16Array; // along and up the surface
  col: Uint8Array; // rgb, and when the lights go on
  col2: Uint8Array; // rgb
  fac: Uint8Array; // bay width, material, windows, storeys
  index: Uint32Array;
  /** Plot id, first index, number of indices. */
  ranges: [id: number, start: number, count: number][];
}

/** Cuts an anticlockwise outline into triangles by clipping its ears. */
function triangles(ring: P2[]): P2[][] {
  const left = [...ring];
  const out: P2[][] = [];
  const turn = (a: P2, b: P2, c: P2) =>
    (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  while (left.length > 3) {
    const n = left.length;
    const i = left.findIndex((b, j) => {
      const a = left[(j + n - 1) % n] as P2;
      const c = left[(j + 1) % n] as P2;
      return (
        turn(a, b, c) > 0 &&
        !left.some(
          (p) =>
            p !== a &&
            p !== b &&
            p !== c &&
            turn(a, b, p) >= 0 &&
            turn(b, c, p) >= 0 &&
            turn(c, a, p) >= 0,
        )
      );
    });
    const j = Math.max(0, i); // an outline that crosses itself has no ear: cut anywhere
    out.push([left[(j + n - 1) % n] as P2, left[j] as P2, left[(j + 1) % n] as P2]);
    left.splice(j, 1);
  }
  out.push(left);
  return out;
}

export class Mesh {
  // Typed arrays that double as they fill: plain arrays took longer than the building itself.
  private room = 4096;
  private pos = new Int16Array(this.room * 4);
  private nor = new Int8Array(this.room * 4);
  private uv = new Int16Array(this.room * 2);
  private col = new Uint8Array(this.room * 4);
  private col2 = new Uint8Array(this.room * 4);
  private fac = new Uint8Array(this.room * 4);
  private index = new Uint32Array(this.room * 2);
  private points = 0;
  private corners = 0;
  private ranges: HouseArrays["ranges"] = [];
  private seed = 0;
  private order = 0;
  private from = 0;

  private grow(): void {
    this.room *= 2;
    const bigger = <T extends Int16Array | Int8Array | Uint8Array | Uint32Array>(old: T): T => {
      const next = new (old.constructor as new (n: number) => T)(old.length * 2);
      next.set(old);
      return next;
    };
    this.pos = bigger(this.pos);
    this.nor = bigger(this.nor);
    this.uv = bigger(this.uv);
    this.col = bigger(this.col);
    this.col2 = bigger(this.col2);
    this.fac = bigger(this.fac);
    this.index = bigger(this.index);
  }

  /** Starts a building. `order` (0 to 1) says how early its lights go on. */
  begin(seed: number, order: number): void {
    this.seed = seed & 127;
    this.order = Math.round(order * 255);
    this.from = this.corners;
  }
  end(id: number): void {
    this.ranges.push([id, this.from, this.corners - this.from]);
  }

  /** A flat convex shape, its corners anticlockwise from outside. */
  face(pts: P3[], uvs: P2[], n: P3, s: Skin): void {
    while (this.points + pts.length > this.room) this.grow();
    const first = this.points;
    const c = rgb(s.col);
    const d = s.col2 ? rgb(s.col2) : c;
    const door = s.door === undefined ? 0 : (s.door + 1) * 32 + Math.min(31, s.period ?? 0);
    const k = 127 / (Math.hypot(n[0], n[1], n[2]) || 1);
    const bay = Math.min(255, Math.round((s.bay ?? 0) * 20));
    for (let i = 0; i < pts.length; i++) {
      const p = pts[i] as P3;
      const t = uvs[i] as P2;
      const v = this.points++;
      const q = v * 4;
      this.pos[q] = Math.round(p[0] * UNIT);
      this.pos[q + 1] = Math.round(p[1] * UNIT);
      this.pos[q + 2] = Math.round(p[2] * UNIT);
      this.pos[q + 3] = door;
      this.nor[q] = n[0] * k;
      this.nor[q + 1] = n[1] * k;
      this.nor[q + 2] = n[2] * k;
      this.nor[q + 3] = this.seed;
      this.uv[v * 2] = Math.round(t[0] * UNIT);
      this.uv[v * 2 + 1] = Math.round(t[1] * UNIT);
      this.col[q] = c >> 16;
      this.col[q + 1] = c >> 8;
      this.col[q + 2] = c;
      this.col[q + 3] = this.order;
      this.col2[q] = d >> 16;
      this.col2[q + 1] = d >> 8;
      this.col2[q + 2] = d;
      this.fac[q] = bay;
      this.fac[q + 1] = s.mat;
      this.fac[q + 2] = s.win ?? 0;
      this.fac[q + 3] = s.storeys ?? 1;
    }
    for (let i = 2; i < pts.length; i++) {
      this.index[this.corners++] = first;
      this.index[this.corners++] = first + i - 1;
      this.index[this.corners++] = first + i;
    }
  }

  /** An upright wall from a to b, seen from its right-hand side. */
  wall(a: P2, b: P2, z0: number, z1: number, s: Skin): void {
    const w = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (w < 0.02 || z1 <= z0) return;
    this.face(
      [
        [...a, z0],
        [...b, z0],
        [...b, z1],
        [...a, z1],
      ],
      [
        [0, z0],
        [w, z0],
        [w, z1],
        [0, z1],
      ],
      [b[1] - a[1], a[0] - b[0], 0],
      s,
    );
  }

  /** A closed upright box on an anticlockwise convex outline, without its underside. */
  prism(ring: P2[], z0: number, z1: number, side: Skin, top: Skin = side): void {
    ring.forEach((a, i) => this.wall(a, ring[(i + 1) % ring.length] as P2, z0, z1, side));
    this.cap(ring, z1, top);
  }

  cap(ring: P2[], z: number, s: Skin): void {
    this.face(
      ring.map(([x, y]): P3 => [x, y, z]),
      ring,
      [0, 0, 1],
      { ...s, win: WIN.none },
    );
  }

  /** A flat top on an outline of any shape. */
  lid(ring: P2[], z: number, s: Skin): void {
    for (const t of triangles(ring)) this.cap(t, z, s);
  }

  /** A sloping face from the edge a-b up to c-d (which may be one point). */
  slope(a: P3, b: P3, c: P3, d: P3, s: Skin): void {
    const w = Math.hypot(b[0] - a[0], b[1] - a[1]) || 0.01;
    const [ux, uy] = [(b[0] - a[0]) / w, (b[1] - a[1]) / w];
    const along = (p: P3) => (p[0] - a[0]) * ux + (p[1] - a[1]) * uy;
    const up = (p: P3) => Math.hypot((p[0] - a[0]) * uy - (p[1] - a[1]) * ux, p[2] - a[2]);
    const pts = Math.hypot(c[0] - d[0], c[1] - d[1], c[2] - d[2]) < 0.03 ? [a, b, c] : [a, b, c, d];
    const e: P3 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
    const mid: P3 = [(c[0] + d[0]) / 2 - a[0], (c[1] + d[1]) / 2 - a[1], (c[2] + d[2]) / 2 - a[2]];
    const n: P3 = [
      e[1] * mid[2] - e[2] * mid[1],
      e[2] * mid[0] - e[0] * mid[2],
      e[0] * mid[1] - e[1] * mid[0],
    ];
    this.face(
      pts,
      pts.map((p): P2 => [along(p), up(p)]),
      n,
      s,
    );
  }

  done(): HouseArrays {
    const n = this.points;
    return {
      pos: this.pos.slice(0, n * 4),
      nor: this.nor.slice(0, n * 4),
      uv: this.uv.slice(0, n * 2),
      col: this.col.slice(0, n * 4),
      col2: this.col2.slice(0, n * 4),
      fac: this.fac.slice(0, n * 4),
      index: this.index.slice(0, this.corners),
      ranges: this.ranges,
    };
  }
}
