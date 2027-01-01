// Small 3D models built in code: four cars shaped after ones common on Essex roads, five
// that only park, two cabs, a UK traffic light, and a heap of garbage bags. Metres, Y up, +X forward, +Z to the right, standing on Y = 0.
import * as THREE from "three";
import { CITY } from "@/game/city";
import { mergeGeometries, toCreasedNormals } from "three/examples/jsm/utils/BufferGeometryUtils.js";

/** Geometry by material: see vehicleLayer.ts. Paint takes the colour of each copy. */
export interface Model {
  paint?: THREE.BufferGeometry;
  glass?: THREE.BufferGeometry;
  trim?: THREE.BufferGeometry;
  lamps?: THREE.BufferGeometry;
  glow?: THREE.BufferGeometry;
  /** Like glow, but only after dark. */
  beams?: THREE.BufferGeometry;
  /** Colours every part of a copy, not only the paint. */
  tintAll?: boolean;
}

type V3 = [number, number, number];
export type Line = [number, number][]; // x (from the nose, going back) against a value

const BLACK = "#16181a";
const TYRE = "#1c1d1f";
const ALLOY = "#b9bec4";
const CHROME = "#cfd4d8";
const HEADLIGHT = "#f4f8ff";
const TAIL = "#d3121b";
const PLATE_FRONT = "#f7f7f2";
const PLATE_REAR = "#f5c518";

// Drawn a little larger than life, so that shapes and lights read from above.
const CAR_SCALE = 1.2;
const SIGNAL_SCALE = 1.4;

function grown(model: Model, by: number): Model {
  for (const part of [model.paint, model.glass, model.trim, model.lamps, model.glow, model.beams])
    part?.scale(by, by, by);
  return model;
}

export function valueAt(line: Line, x: number): number {
  for (let i = 1; i < line.length; i++) {
    const a = line[i - 1] as [number, number];
    const b = line[i] as [number, number];
    if (x <= b[0]) return a[1] + ((b[1] - a[1]) * (x - a[0])) / (b[0] - a[0] || 1);
  }
  return line[line.length - 1]?.[1] ?? 0;
}

export function coloured(g: THREE.BufferGeometry, colour: string): THREE.BufferGeometry {
  const out = g.index ? g.toNonIndexed() : g;
  out.deleteAttribute("uv");
  const c = new THREE.Color(colour);
  const n = out.getAttribute("position").count;
  const data = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) data.set([c.r, c.g, c.b], i * 3);
  out.setAttribute("color", new THREE.BufferAttribute(data, 3));
  return out;
}

export const plain = (g: THREE.BufferGeometry) => {
  const out = g.index ? g.toNonIndexed() : g;
  out.deleteAttribute("uv");
  return out;
};

export function block(at: V3, size: V3, yaw = 0, pitch = 0): THREE.BufferGeometry {
  return new THREE.BoxGeometry(...size)
    .rotateZ(pitch)
    .rotateY(yaw)
    .translate(...at);
}

interface CarShape {
  length: number;
  width: number;
  /** Distances back from the nose. */
  axles: [number, number];
  wheel: number; // radius
  /** The outline along the middle: bonnet, windscreen, roof, tail. */
  top: Line;
  /** The bottom edge of the side windows. */
  belt: Line;
  screen: [number, number]; // foot and head of the windscreen
  rear: [number, number]; // head and foot of the back window
  windows: [number, number][];
  sill: number; // ground clearance
  noseRound: number; // how much the nose narrows, 0 to 1
  roofHalf: number; // half width of the roof against the body
  glassRoof?: boolean;
  blackRoof?: boolean;
  cladding?: boolean; // black plastic round the bottom
  face: (add: Adders) => void;
}

interface Adders {
  trim: (colour: string, ...g: THREE.BufferGeometry[]) => void;
  lamp: (colour: string, ...g: THREE.BufferGeometry[]) => void;
  paint: (...g: THREE.BufferGeometry[]) => void;
  /** Mirrors a block onto both sides of the car. x is measured back from the nose. */
  pair: (at: V3, size: V3, yaw?: number, pitch?: number) => THREE.BufferGeometry[];
  one: (at: V3, size: V3, pitch?: number) => THREE.BufferGeometry;
  /** A lamp lying on both flanks from x0 to x1, given its lower and upper edge at each end. */
  wrap: (
    x0: number,
    edge0: [number, number],
    x1: number,
    edge1: [number, number],
  ) => THREE.BufferGeometry[];
}

/** `plainly` leaves out what cannot be seen from a car park away: see buildLotCars. */
function buildCar(c: CarShape, plainly = false): Model {
  const half = c.length / 2;
  const w = c.width / 2;
  const tris = { paint: [] as number[], glass: [] as number[], dark: [] as number[] };
  const quad = (to: number[], p: V3, q: V3, r: V3, s: V3) =>
    to.push(...p, ...q, ...r, ...p, ...r, ...s);

  // The body is a skin stretched over cross-sections, from the nose to the tail.
  const cuts = new Set<number>([
    0,
    0.05,
    0.14,
    0.3,
    c.length - 0.3,
    c.length - 0.14,
    c.length - 0.05,
    c.length,
  ]);
  for (const line of [c.top, c.belt]) for (const [x] of line) cuts.add(x);
  for (const x of [...c.screen, ...c.rear, ...c.windows.flat()]) cuts.add(x);
  let xs = [...cuts].sort((a, b) => a - b);
  if (plainly) {
    // Slices closer together than this are smoothed into one, but not where glass begins or ends.
    const kept = new Set([0, c.length, ...c.screen, ...c.rear, ...c.windows.flat()]);
    xs = xs.filter(
      (x, i) => kept.has(x) || (i % 2 === 0 && ![...kept].some((k) => Math.abs(k - x) < 0.2)),
    );
  }
  const narrow: Line = [
    [0, 1 - c.noseRound],
    [0.05, 1 - c.noseRound * 0.62],
    [0.14, 1 - c.noseRound * 0.32],
    [0.3, 1 - c.noseRound * 0.1],
    [0.7, 1],
    [c.length - 0.5, 1],
    [c.length - 0.3, 0.98],
    [c.length - 0.14, 0.95],
    [c.length - 0.05, 0.91],
    [c.length, 0.86],
  ];
  const ring = (x: number): V3[] => {
    const top = valueAt(c.top, x);
    const cabin = Math.min(1, Math.max(0, (top - valueAt(c.belt, x)) / 0.4));
    const belt = Math.min(valueAt(c.belt, x), top - 0.05);
    const k = valueAt(narrow, x) * w;
    const lift = x < 0.14 || x > c.length - 0.14 ? 0.06 : 0;
    const roof = k * (0.9 + (c.roofHalf - 0.9) * cabin);
    const X = half - x;
    return [
      [X, c.sill + lift, k * 0.88],
      [X, c.sill + 0.1 + lift, k * 0.97],
      [X, (c.sill + belt) / 2 + 0.08, k],
      [X, belt - 0.07, k * 0.985],
      [X, belt, k * 0.945],
      [X, top - 0.03 - 0.05 * cabin, roof],
      [X, top - 0.008, roof * 0.78],
      [X, top, 0],
    ];
  };
  const inside = (x: number, r: [number, number]) => x > r[0] && x < r[1];
  for (let i = 1; i < xs.length; i++) {
    const a = ring(xs[i - 1] as number);
    const b = ring(xs[i] as number);
    const mid = ((xs[i - 1] as number) + (xs[i] as number)) / 2;
    const sideGlass = c.windows.some((r) => inside(mid, r));
    const first = c.windows[0] as [number, number];
    const last = c.windows[c.windows.length - 1] as [number, number];
    const pillar = !sideGlass && mid > first[0] && mid < last[1];
    const roof = mid > c.screen[1] && mid < c.rear[0];
    for (let j = 1; j < a.length; j++) {
      let to = tris.paint;
      if (j === 5) to = sideGlass ? tris.glass : pillar ? tris.dark : tris.paint;
      if (j >= 6) {
        if (inside(mid, c.screen) || inside(mid, c.rear) || (roof && c.glassRoof)) to = tris.glass;
        else if (roof && c.blackRoof) to = tris.dark;
      }
      if (j <= 1 && c.cladding) to = tris.dark;
      const [p, q, r, s] = [a[j - 1], b[j - 1], b[j], a[j]] as [V3, V3, V3, V3];
      const flip = (v: V3): V3 => [v[0], v[1], -v[2]];
      quad(to, p, s, r, q);
      quad(to, flip(p), flip(q), flip(r), flip(s));
    }
  }
  for (const [x, dir] of [
    [0, 1],
    [c.length, -1],
  ] as const) {
    const e = ring(x);
    for (let j = 1; j < e.length; j++) {
      const p = e[j - 1] as V3;
      const q = e[j] as V3;
      const pm: V3 = [p[0], p[1], -p[2]];
      const qm: V3 = [q[0], q[1], -q[2]];
      if (dir > 0) quad(tris.paint, p, pm, qm, q);
      else quad(tris.paint, p, q, qm, pm);
    }
  }
  const skin = (list: number[]) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(list), 3));
    g.computeVertexNormals();
    return toCreasedNormals(g, 0.6);
  };

  const paint = [skin(tris.paint)];
  const trim: THREE.BufferGeometry[] = [];
  const lamps: THREE.BufferGeometry[] = [];
  if (tris.dark.length) trim.push(coloured(skin(tris.dark), BLACK));
  // Underside, so the car does not look hollow from low angles.
  trim.push(coloured(block([0, c.sill + 0.06, 0], [c.length - 0.5, 0.08, c.width * 0.84]), BLACK));

  for (const axle of c.axles)
    for (const side of [1, -1]) {
      const X = half - axle;
      const r = c.wheel;
      const face = side * (w + 0.012);
      const disc = (radius: number, depth: number, out: number, seg = 22) =>
        new THREE.CylinderGeometry(radius, radius, depth, seg)
          .rotateX(Math.PI / 2)
          .translate(X, r, face + side * (out - depth / 2));
      const arch = new THREE.CylinderGeometry(r * 1.2, r * 1.2, 0.3, 22, 1, false, 0, Math.PI)
        .rotateX(Math.PI / 2)
        .rotateZ(Math.PI / 2)
        .translate(X, r * 0.94, face - side * 0.156);
      // The half disc must bulge upwards whichever way the rotation leaves it.
      arch.computeBoundingBox();
      if ((arch.boundingBox?.max.y ?? 0) < r * 1.2)
        arch
          .translate(-X, -r * 0.94, 0)
          .rotateZ(Math.PI)
          .translate(X, r * 0.94, 0);
      if (plainly) {
        trim.push(
          coloured(disc(r, 0.2, 0.012, 10), TYRE),
          coloured(
            new THREE.CircleGeometry(r * 0.68, 8)
              .rotateY(side > 0 ? 0 : Math.PI)
              .translate(X, r, face + side * 0.026),
            "#8d9398",
          ),
        );
        continue;
      }
      trim.push(
        coloured(arch, c.cladding ? "#2a2c2e" : BLACK),
        coloured(disc(r, 0.2, 0.012), TYRE),
        coloured(disc(r * 0.7, 0.02, 0.018), "#33363a"),
        coloured(disc(r * 0.17, 0.02, 0.032, 10), ALLOY),
      );
      for (let k = 0; k < 5; k++) {
        const spoke = new THREE.BoxGeometry(r * 0.17, r * 0.62, 0.02)
          .translate(0, r * 0.38, 0)
          .rotateZ((k * Math.PI * 2) / 5)
          .translate(X, r, face + side * 0.018);
        trim.push(coloured(spoke, ALLOY));
      }
      const rim = new THREE.TorusGeometry(r * 0.68, r * 0.045, 4, 22).translate(
        X,
        r,
        face + side * 0.014,
      );
      trim.push(coloured(rim, ALLOY));
    }

  const flank = (x: number, y: number): number => {
    const r = ring(x);
    for (let j = 1; j < r.length; j++) {
      const [p, q] = [r[j - 1] as V3, r[j] as V3];
      if (y <= q[1]) return p[2] + ((q[2] - p[2]) * Math.max(0, y - p[1])) / (q[1] - p[1] || 1);
    }
    return 0;
  };
  const wrap: Adders["wrap"] = (x0, e0, x1, e1) => {
    const out: number[] = [];
    const lie = (x: number, k: 0 | 1): V3 => {
      const f = (x - x0) / (x1 - x0);

      // A lamp reaches at most to the top corner of the flank: above that the body ring turns over
      // the roof to the centre line, and a lamp edge there would smear across the tailgate.
      const y = Math.min(e0[k] + (e1[k] - e0[k]) * f, valueAt(c.top, x) - 0.035);

      const nose = x < 0.3 ? 0.014 : x > c.length - 0.3 ? -0.014 : 0;
      return [half - x + nose, y, flank(x, y) + 0.014];
    };
    const stops = [x0, ...xs.filter((x) => x > x0 && x < x1), x1];
    for (let i = 1; i < stops.length; i++) {
      const [a, b] = [stops[i - 1] as number, stops[i] as number];
      const [p, q, r, t] = [lie(a, 0), lie(b, 0), lie(b, 1), lie(a, 1)];
      const flip = (v: V3): V3 => [v[0], v[1], -v[2]];
      quad(out, p, t, r, q);
      quad(out, flip(p), flip(q), flip(r), flip(t));
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(out), 3));
    g.computeVertexNormals();
    return [g];
  };

  const add: Adders = {
    wrap,
    trim: (colour, ...g) => trim.push(...g.map((x) => coloured(x, colour))),
    lamp: (colour, ...g) => lamps.push(...g.map((x) => coloured(x, colour))),
    paint: (...g) => paint.push(...g.map(plain)),
    pair: ([x, y, z], size, yaw = 0, pitch = 0) => [
      block([half - x, y, z], size, yaw, pitch),
      block([half - x, y, -z], size, -yaw, pitch),
    ],
    one: ([x, y, z], size, pitch = 0) => block([half - x, y, z], size, 0, pitch),
  };
  c.face(add);
  const mirrorAt = (c.windows[0] as [number, number])[0] + 0.12;
  add.paint(
    ...add.pair([mirrorAt, valueAt(c.belt, mirrorAt) + 0.05, w + 0.015], [0.12, 0.13, 0.26]),
  );
  if (CITY.id === "bratislava") {
    // Slovak plates: white at both ends, a blue band on the left and black characters, BA 123XY.
    const white = "#f4f5f1",
      blue = "#1a4fa3",
      ink = "#16181a";
    for (const [x, nx, z0] of [
      [-0.012, 1, c.sill + 0.24],
      [c.length + 0.012, -1, c.sill + 0.42],
    ] as const) {
      add.trim(white, add.one([x, z0, 0], [0.02, 0.11, 0.52]));
      const X = half - x + nx * 0.013; // just proud of the plate face
      const z = (s: number) => (nx > 0 ? 0.26 - s : -0.26 + s); // the plate's left edge as seen from outside
      add.trim(blue, block([X, z0, z(0.03)], [0.008, 0.098, 0.045]));
      for (let i = 0; i < 7; i++) {
        const s = 0.09 + i * 0.054 + (i >= 2 ? 0.014 : 0) + (i >= 5 ? 0.014 : 0);
        add.trim(ink, block([X + nx * 0.003, z0, z(s)], [0.01, 0.066, 0.03]));
      }
    }
  } else {
    add.trim(PLATE_FRONT, add.one([-0.012, c.sill + 0.24, 0], [0.02, 0.11, 0.52]));
    add.trim(PLATE_REAR, add.one([c.length + 0.012, c.sill + 0.42, 0], [0.02, 0.11, 0.52]));
  }

  return grown(
    {
      paint: mergeGeometries(paint),
      glass: skin(tris.glass),
      trim: mergeGeometries(plainly ? [...trim, ...lamps] : trim),
      ...(lamps.length && !plainly ? { lamps: mergeGeometries(lamps), beams: beam(half) } : {}), // else parked
    },
    CAR_SCALE,
  );
}

/** Fades from the first vertex, the middle of a round shape, to nothing at its edge. */
function fade(g: THREE.BufferGeometry, r: number, green: number, b: number): THREE.BufferGeometry {
  const shade = new Float32Array(g.getAttribute("position").count * 3);
  shade.set([r, green, b], 0);
  g.deleteAttribute("uv");
  g.setAttribute("color", new THREE.BufferAttribute(shade, 3));
  return g;
}

/** The pool of light on the road in front of a car whose nose is at this x. */
export function beam(nose: number): THREE.BufferGeometry {
  const pool = new THREE.CircleGeometry(1, 20).rotateX(-Math.PI / 2).scale(4.2, 1, 1.5);
  return fade(pool.translate(nose + 3.6, 0.05, 0), 0.3, 0.27, 0.18);
}

/** A small hatchback in the manner of a Ford Fiesta. */
const FORD: CarShape = {
  length: 4.05,
  width: 1.74,
  axles: [0.8, 3.29],
  wheel: 0.31,
  top: [
    [0, 0.7],
    [0.14, 0.78],
    [0.45, 0.88],
    [1.02, 1.0],
    [1.78, 1.42],
    [2.15, 1.47],
    [2.8, 1.46],
    [3.45, 1.38],
    [3.88, 1.0],
    [4.0, 0.92],
    [4.05, 0.8],
  ],
  belt: [
    [0, 0.8],
    [1.0, 0.9],
    [3.6, 1.02],
    [4.05, 0.9],
  ],
  screen: [1.02, 1.78],
  rear: [3.45, 3.88],
  windows: [
    [1.42, 2.28],
    [2.36, 3.2],
  ],
  sill: 0.17,
  noseRound: 0.3,
  roofHalf: 0.72,
  face: ({ trim, lamp, wrap, pair, one }) => {
    trim(BLACK, one([-0.004, 0.55, 0], [0.03, 0.17, 0.92]), one([0.0, 0.3, 0], [0.03, 0.12, 1.1]));
    trim(
      CHROME,
      one([-0.018, 0.63, 0], [0.02, 0.018, 0.9]),
      one([-0.018, 0.55, 0], [0.02, 0.014, 0.88]),
    );
    lamp(HEADLIGHT, ...wrap(0, [0.56, 0.67], 0.5, [0.72, 0.78]));
    lamp(TAIL, ...wrap(3.8, [0.68, 0.88], 4.05, [0.54, 0.74]));
    trim(BLACK, one([4.045, 0.33, 0], [0.03, 0.14, 1.1]));
  },
};

/** A long estate in the manner of a Skoda Octavia. */
const SKODA: CarShape = {
  length: 4.69,
  width: 1.83,
  axles: [0.88, 3.57],
  wheel: 0.33,
  top: [
    [0, 0.74],
    [0.1, 0.83],
    [0.45, 0.91],
    [1.25, 1.0],
    [2.02, 1.42],
    [2.45, 1.47],
    [3.4, 1.47],
    [4.2, 1.42],
    [4.55, 1.02],
    [4.64, 0.94],
    [4.69, 0.8],
  ],
  belt: [
    [0, 0.84],
    [1.2, 0.92],
    [4.3, 0.98],
    [4.69, 0.9],
  ],
  screen: [1.25, 2.02],
  rear: [4.2, 4.55],
  windows: [
    [1.62, 2.5],
    [2.57, 3.4],
    [3.5, 4.12],
  ],
  sill: 0.16,
  noseRound: 0.2,
  roofHalf: 0.75,
  face: ({ trim, lamp, wrap, pair, one }) => {
    trim(BLACK, one([-0.004, 0.62, 0], [0.03, 0.22, 0.86]), one([0.0, 0.29, 0], [0.03, 0.12, 1.2]));
    trim(CHROME, one([-0.016, 0.735, 0], [0.03, 0.025, 0.9]));
    for (let k = -4; k <= 4; k++)
      trim("#8d9398", one([-0.016, 0.62, k * 0.09], [0.02, 0.19, 0.012]));
    lamp(
      HEADLIGHT,
      ...wrap(0, [0.6, 0.71], 0.4, [0.69, 0.77]),
      ...pair([-0.004, 0.66, 0.54], [0.03, 0.09, 0.22]),
    );
    lamp(
      TAIL,
      ...wrap(4.4, [0.8, 0.9], 4.69, [0.66, 0.78]),
      ...pair([4.692, 0.72, 0.62], [0.03, 0.1, 0.26]),
    );
    trim(CHROME, ...pair([3.1, 1.46, 0.6], [2.0, 0.05, 0.04]));
  },
};

/** A smooth electric saloon in the manner of a Tesla Model 3: no grille, all-glass roof. */
const TESLA: CarShape = {
  length: 4.69,
  width: 1.85,
  axles: [0.84, 3.72],
  wheel: 0.335,
  top: [
    [0, 0.58],
    [0.1, 0.68],
    [0.4, 0.79],
    [1.0, 0.9],
    [1.25, 0.95],
    [2.1, 1.38],
    [2.5, 1.44],
    [3.0, 1.4],
    [3.6, 1.24],
    [4.1, 1.05],
    [4.5, 1.0],
    [4.65, 0.94],
    [4.69, 0.8],
  ],
  belt: [
    [0, 0.7],
    [1.2, 0.88],
    [4.0, 0.98],
    [4.69, 0.92],
  ],
  screen: [1.25, 2.1],
  rear: [2.95, 4.1],
  windows: [
    [1.6, 2.6],
    [2.66, 3.5],
  ],
  sill: 0.14,
  noseRound: 0.34,
  roofHalf: 0.7,
  glassRoof: true,
  face: ({ trim, lamp, wrap, pair, one }) => {
    trim(BLACK, one([0.0, 0.27, 0], [0.03, 0.09, 1.0]), one([4.68, 0.27, 0], [0.04, 0.14, 1.3]));
    lamp(HEADLIGHT, ...wrap(0.04, [0.49, 0.55], 0.55, [0.66, 0.73]));
    lamp(
      TAIL,
      ...wrap(4.35, [0.8, 0.88], 4.69, [0.64, 0.76]),
      ...pair([4.692, 0.73, 0.62], [0.03, 0.06, 0.28]),
    );
  },
};

/** A square-shouldered SUV in the manner of a Toyota RAV4. */
const TOYOTA: CarShape = {
  length: 4.6,
  width: 1.86,
  axles: [0.92, 3.61],
  wheel: 0.37,
  top: [
    [0, 0.92],
    [0.08, 1.0],
    [0.4, 1.07],
    [1.15, 1.14],
    [1.78, 1.6],
    [2.1, 1.68],
    [3.3, 1.68],
    [4.0, 1.62],
    [4.42, 1.18],
    [4.55, 1.08],
    [4.6, 0.95],
  ],
  belt: [
    [0, 0.98],
    [1.1, 1.06],
    [4.2, 1.14],
    [4.6, 1.05],
  ],
  screen: [1.15, 1.78],
  rear: [4.0, 4.42],
  windows: [
    [1.48, 2.4],
    [2.47, 3.3],
    [3.42, 3.8],
  ],
  sill: 0.24,
  noseRound: 0.16,
  roofHalf: 0.78,
  blackRoof: true,
  cladding: true,
  face: ({ trim, lamp, wrap, pair, one }) => {
    trim(
      BLACK,
      one([-0.004, 0.76, 0], [0.03, 0.2, 1.0]),
      one([-0.004, 0.5, 0], [0.03, 0.22, 1.24]),
    );
    trim(
      "#8d9398",
      one([-0.012, 0.34, 0], [0.03, 0.06, 1.0]),
      one([4.61, 0.4, 0], [0.03, 0.08, 0.9]),
    );
    lamp(
      HEADLIGHT,
      ...wrap(0, [0.77, 0.88], 0.4, [0.86, 0.96]),
      ...pair([-0.004, 0.82, 0.64], [0.03, 0.09, 0.2]),
    );
    lamp(
      TAIL,
      ...wrap(4.3, [0.93, 1.05], 4.6, [0.8, 0.92]),
      ...pair([4.602, 0.86, 0.6], [0.03, 0.09, 0.34]),
    );
    trim("#8d9398", ...pair([2.8, 1.67, 0.64], [1.9, 0.05, 0.04]));
  },
};

/**
 * A small hybrid crossover in the manner of the Toyota Yaris Cross (XP210, from 2020): a rounded
 * nose with slim swept-back headlights under a black upper grille, a large trapezoid lower grille,
 * dark wheel-arch cladding and sills, a rising beltline and slim tail lamps joined by a black strip.
 */
const YARIS_CROSS: CarShape = {
  length: 4.18,
  width: 1.765,
  axles: [0.86, 3.42],
  wheel: 0.335,
  top: [
    [0, 0.8],
    [0.07, 0.9],
    [0.28, 0.99],
    [0.82, 1.06],
    [1.28, 1.22],
    [1.72, 1.5],
    [2.02, 1.56],
    [2.9, 1.58],
    [3.42, 1.55],
    [3.82, 1.32],
    [4.06, 1.04],
    [4.14, 0.98],
    [4.18, 0.9],
  ],
  belt: [
    [0, 0.86],
    [0.8, 0.99],
    [1.3, 1.04],
    [3.1, 1.12],
    [4.0, 1.08],
    [4.18, 1.0],
  ],
  screen: [0.82, 1.72],
  rear: [3.42, 3.86],
  windows: [
    [1.15, 1.95],
    [2.03, 2.88],
    [2.96, 3.4],
  ],
  sill: 0.21,
  noseRound: 0.22,
  roofHalf: 0.76,
  cladding: true,
  face: ({ trim, wrap, pair, one, paint }) => {
    // A slim black upper grille with a chrome bar and the badge, above a wide trapezoid lower grille.
    trim(BLACK, one([-0.004, 0.735, 0], [0.03, 0.09, 0.86]));
    trim("#8d9398", one([-0.012, 0.735, 0], [0.03, 0.03, 0.9]));
    trim("#c7ccd0", one([-0.022, 0.74, 0], [0.03, 0.06, 0.075]));
    trim(
      BLACK,
      one([-0.004, 0.6, 0], [0.03, 0.2, 0.72]),
      one([-0.004, 0.4, 0], [0.03, 0.14, 0.52]),
    );
    trim("#3b4046", one([-0.014, 0.3, 0], [0.03, 0.035, 0.58]));
    // Slim headlights sweeping back into the wings, with a pale daytime strip under them.
    trim(
      HEADLIGHT,
      ...wrap(0.02, [0.7, 0.78], 0.34, [0.84, 0.9]),
      ...pair([-0.004, 0.72, 0.56], [0.035, 0.085, 0.16]),
    );
    trim("#cfe2ee", ...wrap(0.04, [0.64, 0.665], 0.34, [0.72, 0.75]));
    // Dark lamp housings low on the corners of the bumper, and the dark lower lip.
    trim("#4b5157", ...wrap(0.06, [0.34, 0.46], 0.24, [0.32, 0.42]));
    trim("#2a2c2e", ...pair([0.0, 0.3, 0.5], [0.05, 0.1, 0.2]));
    // Tail lamps, the black strip between them, the tailgate handle and the dark rear bumper.
    trim(
      TAIL,
      ...wrap(3.92, [0.95, 1.06], 4.18, [0.86, 0.97]),
      ...pair([4.182, 0.95, 0.6], [0.035, 0.085, 0.26]),
    );
    trim(BLACK, one([4.184, 0.99, 0], [0.035, 0.045, 1.1]));
    trim("#7d0f16", ...pair([4.192, 0.95, 0.6], [0.012, 0.03, 0.2]));
    trim(
      "#2a2c2e",
      one([4.16, 0.38, 0], [0.05, 0.2, 1.42]),
      ...pair([4.17, 0.28, 0.44], [0.04, 0.07, 0.2]),
    );
    trim("#8d9398", one([4.19, 0.5, 0], [0.025, 0.04, 0.5]));
    // Roof rails in silver, a small roof spoiler, chrome door handles, a crease along the flank.
    trim("#a9afb5", ...pair([2.55, 1.545, 0.62], [1.5, 0.04, 0.035]));
    paint(one([3.58, 1.505, 0], [0.24, 0.035, 1.18], 0.12));
    trim(
      CHROME,
      ...wrap(1.95, [0.93, 0.955], 2.15, [0.935, 0.96]),
      ...wrap(2.95, [0.95, 0.975], 3.15, [0.955, 0.98]),
    );
    trim("#8d9398", ...wrap(0.9, [0.6, 0.62], 3.6, [0.63, 0.65]));
  },
};

export const buildYarisCross = () => buildCar(YARIS_CROSS);

/**
 * A people carrier in the manner of the third Toyota Estima (2006-2019) after its 2008 facelift: one
 * line from the nose over a long windscreen, black pillars all round, a slim V of a grille between
 * swept-back headlights, and clear lamps across the tail. It only parks, so its lights are plain trim.
 */
const ESTIMA: CarShape = {
  length: 4.8,
  width: 1.82,
  axles: [0.94, 3.89],
  wheel: 0.345,
  top: [
    [0, 0.76],
    [0.08, 0.86],
    [0.3, 0.95],
    [0.65, 1.05],
    [1.0, 1.14],
    [1.55, 1.44],
    [2.05, 1.65],
    [2.45, 1.72],
    [3.1, 1.74],
    [3.8, 1.72],
    [4.42, 1.66],
    [4.66, 1.14],
    [4.75, 1.09],
    [4.8, 1.02],
  ],
  belt: [
    [0, 0.8],
    [0.65, 0.97],
    [1.2, 1.02],
    [4.5, 1.12],
    [4.8, 1.06],
  ],
  screen: [1.0, 2.05],
  rear: [4.42, 4.66],
  windows: [
    [1.3, 1.62],
    [1.68, 2.52],
    [2.6, 3.52],
    [3.6, 4.5],
  ],
  sill: 0.17,
  noseRound: 0.26,
  roofHalf: 0.74,
  face: ({ trim, wrap, paint, pair, one }) => {
    // The grille is a shallow V: each half climbs from the middle to its headlight.
    for (const side of [1, -1])
      for (const [colour, y, thick, out] of [
        [BLACK, 0.63, 0.1, 0],
        [CHROME, 0.692, 0.016, -0.012],
      ] as const)
        trim(
          colour,
          new THREE.BoxGeometry(0.04, thick, 0.46)
            .rotateX(-side * 0.13)
            .translate(2.4 - out, y, side * 0.22),
        );
    trim(HEADLIGHT, ...wrap(0, [0.63, 0.74], 0.72, [0.86, 0.94]));
    trim("#4b5157", ...wrap(0.1, [0.655, 0.69], 0.42, [0.74, 0.77]));
    // The wide lower intake, and a fog lamp in a dark pocket at each corner.
    trim(
      BLACK,
      one([0, 0.36, 0], [0.04, 0.2, 0.96]),
      ...wrap(0.06, [0.3, 0.52], 0.26, [0.34, 0.5]),
    );
    for (const y of [0.31, 0.36, 0.41]) trim("#3b4046", one([-0.014, y, 0], [0.03, 0.012, 0.92]));
    trim(CHROME, ...pair([0.05, 0.4, 0.7], [0.05, 0.09, 0.09]));
    // The tail: clear lamps joined by a clear band under the window, and red only low down.
    const clear = "#c6cdd2";
    trim(
      clear,
      ...wrap(4.36, [1.0, 1.08], 4.8, [0.84, 0.96]),
      one([4.79, 0.955, 0], [0.04, 0.035, 1.4]),
    );
    trim(clear, ...pair([4.795, 0.9, 0.6], [0.04, 0.13, 0.3]));
    trim("#7d868d", ...pair([4.8, 0.87, 0.6], [0.04, 0.03, 0.26]));
    trim(TAIL, ...pair([4.79, 0.3, 0.58], [0.04, 0.05, 0.26]));
    paint(one([4.46, 1.645, 0], [0.34, 0.035, 1.12], 0.1)); // roof spoiler
    trim(TAIL, one([4.632, 1.628, 0], [0.012, 0.022, 0.4]));
    // The rail of the sliding doors, and the handles.
    trim("#34383d", ...wrap(3.55, [0.975, 0.99], 4.3, [0.985, 1.0]));
    trim("#5a6067", ...wrap(2.36, [0.9, 0.925], 2.52, [0.905, 0.93]));
    trim("#5a6067", ...wrap(2.62, [0.905, 0.93], 2.78, [0.91, 0.935]));
  },
};

export const buildEstima = () => buildCar(ESTIMA);

/** A big van in the manner of the Lancia Voyager (2011-2015): long, flat-sided and square-cut. */
const VOYAGER: CarShape = {
  length: 5.22,
  width: 2,
  axles: [0.98, 4.06],
  wheel: 0.355,
  top: [
    [0, 0.88],
    [0.06, 0.98],
    [0.3, 1.04],
    [0.7, 1.1],
    [1.12, 1.16],
    [1.6, 1.46],
    [2.02, 1.68],
    [2.4, 1.74],
    [3.2, 1.75],
    [4.2, 1.74],
    [4.86, 1.7],
    [5.06, 1.2],
    [5.16, 1.1],
    [5.22, 1.02],
  ],
  belt: [
    [0, 0.9],
    [0.7, 1.02],
    [1.3, 1.07],
    [5.0, 1.1],
    [5.22, 1.05],
  ],
  screen: [1.12, 2.02],
  rear: [4.86, 5.06],
  windows: [
    [1.5, 1.74],
    [1.8, 2.62],
    [2.7, 3.72],
    [3.8, 4.84],
  ],
  sill: 0.17,
  noseRound: 0.16,
  roofHalf: 0.79,
  face: ({ trim, wrap, paint, pair, one }) => {
    // The grille: chrome bars across a dark opening in a chrome frame, the badge above it.
    trim(CHROME, one([-0.012, 0.76, 0], [0.04, 0.27, 0.92]));
    trim(BLACK, one([-0.02, 0.755, 0], [0.04, 0.22, 0.86]));
    for (const y of [0.68, 0.73, 0.78, 0.83])
      trim(CHROME, one([-0.032, y, 0], [0.03, 0.016, 0.86]));
    trim("#27407c", one([-0.03, 0.915, 0], [0.03, 0.07, 0.07]));
    // Square headlights that turn the corner, and a low intake with a fog lamp at each side.
    trim(HEADLIGHT, ...pair([0.0, 0.78, 0.65], [0.05, 0.19, 0.32]));
    trim(HEADLIGHT, ...wrap(0.03, [0.69, 0.88], 0.42, [0.76, 0.92]));
    trim("#4b5157", ...pair([-0.024, 0.78, 0.63], [0.02, 0.11, 0.12]));
    trim(BLACK, one([0, 0.42, 0], [0.04, 0.15, 1.16]));
    trim(CHROME, one([-0.018, 0.51, 0], [0.03, 0.018, 1.2]));
    trim("#d7dcdf", ...pair([-0.005, 0.42, 0.7], [0.04, 0.09, 0.12]));
    // Tall tail lamps beside the back window, a chrome strip between them over the plate.
    trim(TAIL, ...wrap(5.02, [0.86, 1.2], 5.22, [0.86, 1.02]));
    trim(TAIL, ...pair([5.215, 0.93, 0.76], [0.04, 0.2, 0.16]));
    trim(CHROME, one([5.222, 0.94, 0], [0.04, 0.03, 0.9]));
    trim("#eef0ef", one([5.225, 0.82, 0], [0.02, 0.11, 0.5]));
    // The rail the sliding door runs on, a chrome line along the flank, and rails on the roof.
    trim(BLACK, ...wrap(3.74, [0.985, 1.0], 4.9, [0.995, 1.01]));
    trim(CHROME, ...wrap(1.4, [0.5, 0.52], 3.7, [0.5, 0.52]));
    trim("#a9afb5", ...pair([3.4, 1.765, 0.68], [2.4, 0.04, 0.04]));
    paint(one([4.92, 1.7, 0], [0.24, 0.035, 1.3], 0.12)); // roof spoiler
  },
};

export const buildVoyager = () => buildCar(VOYAGER);

/** A small SUV in the manner of the second Honda HR-V (2015-2021): a coupe roof on black cladding. */
const HRV: CarShape = {
  length: 4.3,
  width: 1.78,
  axles: [0.86, 3.47],
  wheel: 0.345,
  top: [
    [0, 0.84],
    [0.08, 0.94],
    [0.4, 1.01],
    [1.0, 1.1],
    [1.8, 1.5],
    [2.2, 1.59],
    [2.75, 1.6],
    [3.3, 1.55],
    [3.76, 1.46],
    [4.12, 1.12],
    [4.22, 1.07],
    [4.3, 1.0],
  ],
  belt: [
    [0, 0.88],
    [1.0, 1.0],
    [2.4, 1.05],
    [3.4, 1.17],
    [4.3, 1.02],
  ],
  screen: [1.0, 1.8],
  rear: [3.76, 4.12],
  windows: [
    [1.42, 2.2],
    [2.28, 3.02],
    [3.08, 3.4],
  ],
  sill: 0.22,
  noseRound: 0.28,
  roofHalf: 0.74,
  cladding: true,
  face: ({ trim, wrap, paint, pair, one }) => {
    // A dark chrome bar across the nose runs into the headlights; the grille is below it.
    trim("#8d9398", one([-0.006, 0.76, 0], [0.04, 0.09, 1.02]));
    trim(
      BLACK,
      one([-0.004, 0.63, 0], [0.04, 0.15, 0.94]),
      one([-0.004, 0.36, 0], [0.04, 0.1, 1.1]),
    );
    trim(HEADLIGHT, ...wrap(0, [0.7, 0.82], 0.62, [0.86, 0.95]));
    trim("#4b5157", ...wrap(0.04, [0.72, 0.755], 0.4, [0.79, 0.82]));
    trim(BLACK, ...wrap(0.06, [0.42, 0.53], 0.32, [0.44, 0.52]));
    trim(CHROME, ...pair([0.05, 0.475, 0.66], [0.05, 0.06, 0.06]));
    // Tail lamps come to a point on the flank; a dark strip joins them over the number plate.
    trim(
      TAIL,
      ...wrap(3.82, [1.03, 1.06], 4.3, [0.76, 0.94]),
      ...pair([4.292, 0.91, 0.54], [0.04, 0.1, 0.36]),
    );
    trim("#5c6369", one([4.292, 0.88, 0], [0.05, 0.035, 0.8]));
    trim(
      "#2a2c2e",
      one([4.28, 0.36, 0], [0.05, 0.22, 1.4]),
      ...wrap(4.0, [0.32, 0.48], 4.3, [0.3, 0.47]),
    );
    trim(TAIL, ...pair([4.302, 0.36, 0.55], [0.03, 0.05, 0.22]));
    paint(one([3.8, 1.462, 0], [0.26, 0.035, 1.1], 0.16)); // roof spoiler
    trim(TAIL, one([3.932, 1.438, 0], [0.012, 0.022, 0.36]));
    trim("#a9afb5", ...pair([2.55, 1.555, 0.62], [1.4, 0.04, 0.035])); // roof rails
    trim(CHROME, ...wrap(2.02, [0.92, 0.945], 2.18, [0.925, 0.95]));
  },
};

export const buildHrv = () => buildCar(HRV);

/** A short hatchback in the manner of the first Audi A1 (2010-2018): one tall framed grille. */
const A1: CarShape = {
  length: 3.95,
  width: 1.74,
  axles: [0.79, 3.26],
  wheel: 0.325,
  top: [
    [0, 0.7],
    [0.08, 0.79],
    [0.45, 0.88],
    [1.05, 0.97],
    [1.75, 1.34],
    [2.1, 1.41],
    [2.65, 1.41],
    [3.38, 1.33],
    [3.72, 1.0],
    [3.86, 0.95],
    [3.95, 0.86],
  ],
  belt: [
    [0, 0.76],
    [1.0, 0.9],
    [3.5, 0.98],
    [3.95, 0.88],
  ],
  screen: [1.05, 1.75],
  rear: [3.38, 3.72],
  windows: [
    [1.4, 2.12],
    [2.18, 2.8],
    [2.86, 3.12],
  ],
  sill: 0.15,
  noseRound: 0.26,
  roofHalf: 0.74,
  face: ({ trim, wrap, paint, pair, one }) => {
    const LENS = "#9fadb9"; // darker than usual, to stand out on white paint
    trim(CHROME, one([0.002, 0.47, 0], [0.03, 0.48, 0.84]));
    trim(BLACK, one([-0.004, 0.47, 0], [0.03, 0.43, 0.78]));
    for (const y of [0.31, 0.55, 0.61]) trim("#4b5157", one([-0.009, y, 0], [0.024, 0.014, 0.74]));
    trim(
      LENS,
      ...wrap(0, [0.57, 0.71], 0.5, [0.7, 0.8]),
      ...pair([-0.002, 0.64, 0.54], [0.03, 0.1, 0.16]),
    );
    trim("#4b5157", ...wrap(0.04, [0.6, 0.63], 0.34, [0.67, 0.7]));
    trim(BLACK, ...wrap(0.04, [0.27, 0.41], 0.3, [0.3, 0.4]));
    trim(CHROME, ...pair([0.05, 0.34, 0.64], [0.05, 0.07, 0.07]));
    trim(
      TAIL,
      ...wrap(3.6, [0.79, 0.87], 3.95, [0.62, 0.8]),
      ...pair([3.945, 0.72, 0.54], [0.03, 0.13, 0.32]),
    );
    trim("#e3a8a8", ...pair([3.956, 0.69, 0.54], [0.02, 0.025, 0.26]));
    trim(BLACK, one([3.94, 0.25, 0], [0.04, 0.12, 1.1]));
    trim(
      CHROME,
      one([3.965, 0.24, 0.36], [0.05, 0.06, 0.07]),
      one([3.965, 0.24, 0.46], [0.05, 0.06, 0.07]),
    );
    trim(TAIL, ...pair([3.955, 0.33, 0.54], [0.02, 0.035, 0.2]));
    paint(one([3.42, 1.325, 0], [0.24, 0.03, 1.04], 0.16)); // roof spoiler
    trim(TAIL, one([3.54, 1.303, 0], [0.012, 0.02, 0.34]));
    trim(
      "#8d9398",
      ...wrap(1.98, [0.8, 0.82], 2.12, [0.805, 0.825]),
      ...wrap(2.66, [0.82, 0.84], 2.8, [0.825, 0.845]),
    );
  },
};

export const buildA1 = () => buildCar(A1);

/** A small SUV in the manner of the first Volkswagen T-Roc: a wide grille and a bright strip over the side windows. */
const TROC: CarShape = {
  length: 4.24,
  width: 1.82,
  axles: [0.84, 3.43],
  wheel: 0.345,
  top: [
    [0, 0.86],
    [0.06, 0.94],
    [0.35, 1.02],
    [1.05, 1.11],
    [1.75, 1.48],
    [2.1, 1.555],
    [2.6, 1.57],
    [3.3, 1.54],
    [3.72, 1.48],
    [4.08, 1.12],
    [4.18, 1.07],
    [4.24, 0.98],
  ],
  belt: [
    [0, 0.9],
    [1.0, 1.02],
    [2.6, 1.06],
    [3.5, 1.11],
    [4.24, 1.02],
  ],
  screen: [1.05, 1.75],
  rear: [3.72, 4.08],
  windows: [
    [1.42, 2.16],
    [2.24, 2.98],
    [3.04, 3.36],
  ],
  sill: 0.2,
  noseRound: 0.22,
  roofHalf: 0.76,
  cladding: true,
  face: ({ trim, wrap, paint, pair, one }) => {
    const LENS = "#eef3f8";
    // One wide grille joins the headlights, with a bright line along its foot.
    trim(BLACK, one([-0.004, 0.76, 0], [0.04, 0.15, 1.16]));
    for (const y of [0.73, 0.785]) trim("#5c6369", one([-0.012, y, 0], [0.036, 0.012, 1.1]));
    trim(CHROME, one([-0.012, 0.678, 0], [0.036, 0.018, 1.2]));
    trim(
      LENS,
      ...wrap(0, [0.7, 0.83], 0.46, [0.8, 0.92]),
      ...pair([-0.002, 0.765, 0.61], [0.04, 0.12, 0.08]),
    );
    trim("#4b5157", ...wrap(0.06, [0.73, 0.76], 0.34, [0.8, 0.83]));
    // Running lamps in square pockets, and the lower intake.
    trim(BLACK, ...wrap(0.03, [0.46, 0.6], 0.26, [0.48, 0.6]));
    trim(LENS, ...wrap(0.02, [0.505, 0.55], 0.2, [0.52, 0.56]));
    trim(BLACK, one([-0.004, 0.36, 0], [0.04, 0.13, 1.2]));
    trim("#a9afb5", one([-0.01, 0.275, 0], [0.04, 0.03, 0.9]));
    // Tail lamps are broad on the tail and wrap a little way round the flank.
    trim(
      TAIL,
      ...wrap(3.94, [0.88, 1.0], 4.24, [0.8, 0.95]),
      ...pair([4.232, 0.88, 0.57], [0.04, 0.14, 0.4]),
    );
    trim("#7d0f16", ...pair([4.25, 0.85, 0.54], [0.02, 0.03, 0.3]));
    trim("#2a2c2e", one([4.225, 0.4, 0], [0.05, 0.24, 1.42]));
    trim(TAIL, ...pair([4.25, 0.47, 0.6], [0.02, 0.05, 0.18]));
    trim("#a9afb5", one([4.25, 0.3, 0], [0.03, 0.03, 1.1]));
    paint(one([3.78, 1.475, 0], [0.26, 0.035, 1.16], 0.14)); // roof spoiler
    trim(TAIL, one([3.912, 1.455, 0], [0.012, 0.022, 0.36]));
    trim("#3b4046", ...pair([2.6, 1.535, 0.64], [1.5, 0.04, 0.035])); // roof rails
    trim(
      "#5a6067",
      ...wrap(1.98, [0.9, 0.925], 2.14, [0.905, 0.93]),
      ...wrap(2.8, [0.92, 0.945], 2.96, [0.925, 0.95]),
    );
  },
};

export const buildTroc = () => buildCar(TROC);

/** A low three-door coupe in the manner of the Vauxhall Astra GTC (2011-2018): one long door, a falling roof. */
const ASTRA_GTC: CarShape = {
  length: 4.47,
  width: 1.84,
  axles: [0.94, 3.635],
  wheel: 0.355,
  top: [
    [0, 0.7],
    [0.08, 0.8],
    [0.45, 0.91],
    [1.1, 1.03],
    [1.6, 1.26],
    [2.05, 1.43],
    [2.5, 1.48],
    [3.0, 1.46],
    [3.72, 1.35],
    [4.2, 1.06],
    [4.36, 1.02],
    [4.47, 0.92],
  ],
  belt: [
    [0, 0.76],
    [1.1, 0.94],
    [2.6, 1.0],
    [3.5, 1.12],
    [4.47, 0.98],
  ],
  screen: [1.1, 2.05],
  rear: [3.72, 4.2],
  windows: [
    [1.62, 2.72],
    [2.79, 3.5],
  ],
  sill: 0.15,
  noseRound: 0.3,
  roofHalf: 0.72,
  face: ({ trim, wrap, paint, pair, one }) => {
    const LENS = "#9fadb9"; // darker than usual, to stand out on white paint
    // A slim upper grille with a bright bar, over a wide lower mouth.
    trim(BLACK, one([-0.004, 0.62, 0], [0.04, 0.09, 0.66]));
    trim(CHROME, one([-0.014, 0.63, 0], [0.036, 0.025, 0.62]));
    trim(BLACK, one([-0.004, 0.33, 0], [0.04, 0.2, 0.92]));
    for (const y of [0.29, 0.35]) trim("#3b4046", one([-0.014, y, 0], [0.036, 0.012, 0.86]));
    trim(LENS, ...wrap(0.02, [0.57, 0.68], 0.72, [0.77, 0.86]));
    trim("#4b5157", ...wrap(0.1, [0.61, 0.645], 0.5, [0.71, 0.745]));
    trim(BLACK, ...wrap(0.06, [0.27, 0.38], 0.34, [0.29, 0.37]));
    trim(CHROME, ...pair([0.07, 0.33, 0.66], [0.05, 0.06, 0.06]));
    // Pointed tail lamps, a black spoiler over the back window, a dark valance.
    trim(
      TAIL,
      ...wrap(3.98, [0.93, 0.97], 4.47, [0.7, 0.86]),
      ...pair([4.462, 0.79, 0.55], [0.04, 0.13, 0.34]),
    );
    trim("#7d0f16", ...pair([4.48, 0.76, 0.54], [0.02, 0.03, 0.26]));
    trim(BLACK, one([4.46, 0.3, 0], [0.04, 0.14, 1.16]));
    trim(CHROME, one([4.48, 0.25, 0.44], [0.05, 0.06, 0.1]));
    trim(BLACK, one([3.82, 1.352, 0], [0.34, 0.035, 1.06], 0.12)); // roof spoiler
    trim(TAIL, one([3.992, 1.332, 0], [0.012, 0.02, 0.34]));
    paint(...pair([1.98, 0.3, 0.9], [1.7, 0.07, 0.05])); // side skirts
    trim("#8d9398", ...wrap(2.5, [0.86, 0.885], 2.68, [0.868, 0.893]));
  },
};

export const buildAstraGtc = () => buildCar(ASTRA_GTC);

/** A lit TAXI sign, readable from in front and behind. at: the middle of its foot. */
function taxiSign([x, y, z]: V3): { box: THREE.BufferGeometry; letters: THREE.BufferGeometry[] } {
  const LETTERS = ["111010010010010", "010101111101101", "101101010101101", "111010010010111"];
  const dot = 0.036;
  const width = 0.64;
  const letters: THREE.BufferGeometry[] = [];
  LETTERS.forEach((bits, k) =>
    [...bits].forEach((bit, i) => {
      if (bit === "0") return;
      const across = (k * 4 + (i % 3) - 7) * dot;
      const up = y + 0.045 + (4.5 - Math.floor(i / 3)) * dot;
      // Seen from in front of the car, left is the side its left-hand passenger sits on: +Z.
      letters.push(
        block([x + 0.081, up, z - across], [0.01, dot, dot]),
        block([x - 0.081, up, z + across], [0.01, dot, dot]),
      );
    }),
  );
  return { box: block([x, y + 0.135, z], [0.15, 0.27, width]), letters };
}

/** A tall, upright cab in the manner of the LEVC TX. */
const BLACK_CAB: CarShape = {
  length: 4.86,
  width: 1.92,
  axles: [0.82, 3.8],
  wheel: 0.36,
  top: [
    [0, 0.98],
    [0.1, 1.08],
    [0.4, 1.14],
    [1.2, 1.2],
    [1.85, 1.74],
    [2.2, 1.86],
    [3.9, 1.86],
    [4.45, 1.76],
    [4.7, 1.2],
    [4.82, 1.1],
    [4.86, 0.95],
  ],
  belt: [
    [0, 1.02],
    [1.1, 1.1],
    [4.4, 1.12],
    [4.86, 1.05],
  ],
  screen: [1.2, 1.85],
  rear: [4.45, 4.7],
  windows: [
    [1.55, 2.4],
    [2.48, 3.55],
    [3.65, 4.25],
  ],
  sill: 0.18,
  noseRound: 0.2,
  roofHalf: 0.8,
  face: ({ trim, lamp, wrap, pair, one }) => {
    // An upright chrome grille between round headlights.
    trim(CHROME, one([-0.006, 0.76, 0], [0.03, 0.42, 0.7]));
    trim(BLACK, one([-0.016, 0.76, 0], [0.03, 0.36, 0.62]));
    for (let k = -4; k <= 4; k++) trim(CHROME, one([-0.028, 0.76, k * 0.066], [0.02, 0.36, 0.014]));
    trim("#2a2c2e", one([-0.006, 0.36, 0], [0.04, 0.16, 1.36]));
    const round = (r: number, x: number) =>
      [1, -1].map((side) =>
        new THREE.CylinderGeometry(r, r, 0.06, 18)
          .rotateZ(Math.PI / 2)
          .translate(4.86 / 2 - x, 0.8, side * 0.6),
      );
    trim(CHROME, ...round(0.15, 0.01));
    lamp(HEADLIGHT, ...round(0.115, -0.01));
    lamp(TAIL, ...pair([4.86, 0.82, 0.7], [0.04, 0.3, 0.16]));
    trim("#2a2c2e", one([4.86, 0.36, 0], [0.04, 0.16, 1.36]));
    trim(CHROME, ...pair([2.42, 0.86, 0.965], [0.18, 0.03, 0.02]));
    trim(CHROME, ...pair([2.66, 0.86, 0.965], [0.18, 0.03, 0.02]));
    const sign = taxiSign([4.86 / 2 - 2.15, 1.84, 0]);
    lamp("#ffab1f", sign.box);
    trim(BLACK, ...sign.letters);
  },
};

/** An ordinary estate with a sign on its roof, as many Essex towns license. */
const REGULAR_CAB: CarShape = {
  ...SKODA,
  face: (add) => {
    SKODA.face(add);
    const sign = taxiSign([SKODA.length / 2 - 2.6, 1.46, 0]);
    add.lamp("#ffd84a", sign.box);
    add.trim(BLACK, ...sign.letters);
    // A council plate on each front door.
    add.trim("#f5c518", ...add.pair([2.05, 0.66, 0.925], [0.3, 0.22, 0.02]));
  },
};

/** Swing angles of the limbs in the four frames of the stride: [left leg, right leg, left arm, right arm]. */
const WALK_FRAMES: [number, number, number, number][] = [
  [0.52, -0.42, -0.5, 0.42],
  [0.08, -0.08, -0.1, 0.1],
  [-0.42, 0.52, 0.42, -0.5],
  [-0.08, 0.08, 0.1, -0.1],
];
const SKIN = "#d9a17a";
const HAIR = "#3b2d22";
const TROUSERS = "#27313d";
const SHOE = "#1c1d1f";

/** A box hanging from a pivot at `at` and swung about it (positive swings the foot or hand forward). */
function limb(at: V3, size: V3, angle: number, drop = 0): THREE.BufferGeometry {
  return new THREE.BoxGeometry(size[0], size[1], size[2])
    .translate(0, -size[1] / 2, 0)
    .rotateZ(angle)
    .translate(at[0], at[1] - drop, at[2]);
}

/**
 * A person walking, in one of the four frames of the stride (0: left leg forward, 1: passing,
 * 2: right leg forward, 3: passing). Legs and arms swing from the hips and shoulders, the shoe
 * and hand follow the end of each limb, and the body rises a little on the passing frames.
 * The coat, shoulders and sleeves take the walker's colour (paint); trousers, shoes, hands, head
 * and hair are trim. About 1.72 m tall, facing +X.
 */
export function buildWalker(frame = 0): Model {
  const [legL, legR, armL, armR] = WALK_FRAMES[((frame % 4) + 4) % 4]!;
  const hip = 0.9;
  const shoulder = 1.43;
  const bob = frame % 2 === 1 ? 0.025 : 0;
  const leg = (z: number, a: number) => limb([0, hip, z], [0.17, 0.84, 0.16], a);
  const shoe = (z: number, a: number) => limb([0.055, hip - 0.76, z], [0.27, 0.1, 0.155], a, 0.05);
  const sleeve = (z: number, a: number) =>
    limb([0, shoulder + bob, z], [0.115, 0.54, 0.115], a, 0.2);
  const hand = (z: number, a: number) =>
    limb([0, shoulder + bob, z], [0.075, 0.11, 0.075], a, 0.72);
  const coat = [
    block([0, 1.06 + bob, 0], [0.25, 0.34, 0.38]), // coat skirt
    block([0, 1.31 + bob, 0], [0.27, 0.22, 0.43]), // chest
    block([0, 1.44 + bob, 0], [0.25, 0.06, 0.46]), // shoulders
    sleeve(0.275, armL),
    sleeve(-0.275, armR),
  ];
  const trim = [
    coloured(leg(0.105, legL), TROUSERS),
    coloured(leg(-0.105, legR), TROUSERS),
    coloured(shoe(0.105, legL), SHOE),
    coloured(shoe(-0.105, legR), SHOE),
    coloured(hand(0.275, armL), SKIN),
    coloured(hand(-0.275, armR), SKIN),
    coloured(new THREE.CylinderGeometry(0.05, 0.055, 0.1, 8).translate(0, 1.5 + bob, 0), SKIN),
    coloured(
      new THREE.SphereGeometry(0.112, 10, 8).scale(1.06, 1, 0.95).translate(0.012, 1.615 + bob, 0),
      SKIN,
    ),
    coloured(
      new THREE.SphereGeometry(0.12, 10, 6, 0, Math.PI * 2, 0, Math.PI * 0.55)
        .scale(1.04, 1.02, 1)
        .translate(0, 1.62 + bob, 0),
      HAIR,
    ),
  ];
  return {
    paint: mergeGeometries(coat.map((g) => coloured(g, "#ffffff"))),
    trim: mergeGeometries(trim),
  };
}

export const CAB_MODELS = [
  {
    id: "cab-black",
    black: true,
    // Only Britain has the black cab: elsewhere the dearer taxi is a saloon painted black.

    build: () => buildCar(CITY.id !== "bratislava" ? BLACK_CAB : REGULAR_CAB),

    colours: ["#101113"],
  },
  {
    id: "cab-regular",
    black: false,
    build: () => buildCar(REGULAR_CAB),
    colours: ["#eef0ef", "#b9c0c6"],
  },
];

export interface CarType {
  id: string;
  build: () => Model;
  /** Paint colours, commonest first. */
  colours: string[];
}

export const CAR_TYPES: CarType[] = [
  {
    id: "ford",
    build: () => buildCar(FORD),
    colours: ["#1f56a8", "#b3202a", "#eef0ef", "#2a2d31", "#8c949b"],
  },
  {
    id: "skoda",
    build: () => buildCar(SKODA),
    colours: ["#7d868d", "#eef0ef", "#23364f", "#2f5b45", "#202224"],
  },
  {
    id: "tesla",
    build: () => buildCar(TESLA),
    colours: ["#f3f4f4", "#a8141f", "#3a3f45", "#1b1d20", "#27456f"],
  },
  {
    id: "toyota",
    build: () => buildCar(TOYOTA),
    colours: ["#d9dcdc", "#7e2a2c", "#5d6a5b", "#2f4a66", "#3a3d40"],
  },
];

/** The same cars with their lights off and far fewer triangles, to fill the car parks with. */
const PALE = "#eef0ef";
export const LOT_CARS: CarType[] = [
  ...[FORD, SKODA, TESLA, TOYOTA].map((shape, i) => ({
    id: `lot-${CAR_TYPES[i]?.id}`,
    build: () => buildCar(shape, true),
    colours: CAR_TYPES[i]?.colours ?? [],
  })),
  {
    id: "lot-a1",
    build: () => buildCar(A1, true),
    colours: [PALE, "#16181a", "#a3a9ae", "#b3202a", "#3f6fa8"],
  },
  {
    id: "lot-troc",
    build: () => buildCar(TROC, true),
    colours: ["#6d757b", PALE, "#1f3f66", "#202224", "#b7bcbf"],
  },
];

const LENS_R = 0.16;
const LENS_Y = [3.02, 2.62, 2.22]; // red, amber, green
const FACE_X = -0.13;

/** Post and head of a UK traffic light. It faces -X, towards the traffic coming at it. */
export function buildSignalPost(): Model {
  const parts: THREE.BufferGeometry[] = [
    coloured(new THREE.CylinderGeometry(0.06, 0.07, 3.3, 10).translate(0.08, 1.65, 0), "#8b9094"),
    coloured(block([0, 2.62, 0], [0.04, 1.44, 0.68]), "#f2f2ee"), // white border
    coloured(block([-0.012, 2.62, 0], [0.04, 1.34, 0.58]), BLACK),
    coloured(block([-0.05, 2.62, 0], [0.13, 1.24, 0.42]), "#1d1f21"),
    coloured(block([-0.02, 0.9, 0], [0.12, 0.3, 0.2]), "#e2b714"), // push button box
  ];
  for (const y of LENS_Y) {
    // A hood over each lens, open underneath.
    const hood: number[] = [];
    const rim = (k: number, x: number): V3 => {
      const a = (k * Math.PI) / 8;
      return [x, y + Math.sin(a) * (LENS_R + 0.02), Math.cos(a) * (LENS_R + 0.02)];
    };
    for (let k = 0; k < 8; k++) {
      const [p, q, r, t] = [
        rim(k, FACE_X),
        rim(k + 1, FACE_X),
        rim(k + 1, FACE_X - 0.2),
        rim(k, FACE_X - 0.2),
      ];
      hood.push(...p, ...q, ...r, ...p, ...r, ...t, ...p, ...r, ...q, ...p, ...t, ...r); // both sides
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(hood), 3));
    g.computeVertexNormals();
    parts.push(coloured(g, "#1d1f21"));
  }
  return grown({ trim: mergeGeometries(parts) }, SIGNAL_SCALE);
}

/** One lens, lit or dark depending on the colour each copy is given: 0 red, 1 amber, 2 green. */
export function buildLens(which: number): Model {
  const y = LENS_Y[which] as number;
  const disc = new THREE.CircleGeometry(LENS_R, 18)
    .rotateY(-Math.PI / 2)
    .translate(FACE_X - 0.012, y, 0);
  return grown({ lamps: coloured(disc, "#ffffff"), tintAll: true }, SIGNAL_SCALE);
}

/** The soft glow round a lens that is lit: bright in the middle, fading to nothing. */
export function buildHalo(which: number): Model {
  const y = LENS_Y[which] as number;
  const halo = new THREE.CircleGeometry(0.7, 20)
    .rotateY(-Math.PI / 2)
    .translate(FACE_X - 0.21, y, 0);
  return grown({ glow: fade(halo, 0.6, 0.6, 0.6), tintAll: true }, SIGNAL_SCALE);
}

/** A tall feather flag, as car dealers stand along their forecourts. Paint takes its colour. */
export function buildFlag(): Model {
  const cloth = new THREE.Shape();
  cloth.moveTo(0, 1.1);
  cloth.lineTo(0, 4.6);
  cloth.quadraticCurveTo(0.75, 4.7, 0.85, 3.7);
  cloth.lineTo(0.7, 1.5);
  cloth.lineTo(0, 1.1);
  return {
    paint: plain(new THREE.ExtrudeGeometry(cloth, { depth: 0.05, bevelEnabled: false })),
    trim: mergeGeometries([
      coloured(new THREE.CylinderGeometry(0.03, 0.04, 4.7, 6).translate(0, 2.35, 0), "#5b6066"),
      coloured(block([0, 0.05, 0], [0.7, 0.1, 0.7]), "#2b2e32"),
    ]),
  };
}

/** A heap of tied bin bags and a split box, about two metres across. */
export function buildGarbage(): Model {
  const bags: [V3, number, string][] = [
    [[0, 0.36, 0], 0.5, "#23262b"],
    [[0.62, 0.3, 0.28], 0.42, "#2d3138"],
    [[-0.5, 0.32, 0.42], 0.44, "#1b1e22"],
    [[-0.3, 0.28, -0.6], 0.4, "#3d5a3a"],
    [[0.4, 0.3, -0.48], 0.42, "#23262b"],
    [[0.05, 0.86, 0.05], 0.4, "#2d3138"],
  ];
  const parts = bags.flatMap(([at, r, colour], i) => [
    coloured(
      new THREE.IcosahedronGeometry(r, 1)
        .scale(1, 0.82, 1)
        .rotateY(i)
        .translate(...at),
      colour,
    ),
    coloured(new THREE.ConeGeometry(0.1, 0.2, 5).translate(at[0], at[1] + r * 0.88, at[2]), colour),
  ]);
  parts.push(
    coloured(block([0.95, 0.2, -0.35], [0.55, 0.4, 0.45], 0.5), "#b08a55"),
    coloured(block([-1, 0.03, -0.1], [0.4, 0.05, 0.3], 0.9), "#e6e0cf"),
    coloured(block([0.5, 0.03, 0.95], [0.3, 0.05, 0.22], 0.3), "#c8452f"),
  );
  return grown({ trim: mergeGeometries(parts) }, 1.3);
}

/**
 * The generic public transport stop used in every city for bus, trolleybus and tram stops: a small
 * glass shelter 2.7 m long with a dark flat roof, steel posts, a timber bench, a route board, a bin
 * and a tall stop pole with a blue sign (paint, tinted per copy). +X runs along the road; the open
 * front faces +Z.
 */
export function buildStop(): Model {
  const STEEL = "#4e555a";
  const CONCRETE = "#b8b5ac";
  const ROOF = "#3c4449";
  const WOOD = "#8a6a4f";
  const WHITE = "#f1f1ea";
  const DARK = "#22272b";
  const NAVY = "#22364a";

  const paint = mergeGeometries([
    block([0, 2.47, 0.72], [2.74, 0.16, 0.08]), // blue strip along the front gutter
    block([1.42, 2.94, 0.35], [0.68, 0.56, 0.08]), // blue stop sign board
  ]);

  const glass = mergeGeometries([
    plain(block([0, 1.34, -0.48], [2.16, 1.86, 0.035])), // back wall
    plain(block([-1.17, 1.34, -0.03], [0.035, 1.86, 0.84])), // left end
    plain(block([1.17, 1.34, -0.03], [0.035, 1.86, 0.84])), // right end
  ]);

  const trimParts: THREE.BufferGeometry[] = [
    coloured(block([0, 0.07, 0], [2.75, 0.14, 1.32]), CONCRETE),
    coloured(block([0, 2.58, 0], [3.0, 0.12, 1.52]), ROOF),
    coloured(block([0, 2.5, -0.7], [2.9, 0.14, 0.1]), ROOF),
  ];
  for (const x of [-1.23, 1.23])
    for (const z of [-0.5, 0.43])
      trimParts.push(coloured(block([x, 1.32, z], [0.09, 2.38, 0.09]), STEEL));
  // bench on the right half
  trimParts.push(
    coloured(block([0.36, 0.5, -0.18], [1.4, 0.08, 0.44]), WOOD),
    coloured(block([0.36, 0.83, -0.4], [1.4, 0.44, 0.07]), WOOD),
    coloured(block([-0.26, 0.34, -0.2], [0.07, 0.34, 0.38]), STEEL),
    coloured(block([0.98, 0.34, -0.2], [0.07, 0.34, 0.38]), STEEL),
  );
  // route and advert board on the left of the back wall
  trimParts.push(
    coloured(block([-0.78, 1.36, -0.42], [0.72, 1.18, 0.06]), NAVY),
    coloured(block([-0.78, 1.74, -0.385], [0.56, 0.12, 0.02]), WHITE),
    coloured(block([-0.78, 1.5, -0.385], [0.56, 0.06, 0.02]), WHITE),
    coloured(block([-0.78, 1.3, -0.385], [0.44, 0.06, 0.02]), WHITE),
    coloured(block([-0.78, 0.98, -0.385], [0.56, 0.3, 0.02]), "#7b9aa6"), // map panel
  );
  // stop pole, sign and timetable
  trimParts.push(
    coloured(new THREE.CylinderGeometry(0.045, 0.05, 3.1, 8).translate(1.42, 1.69, 0.35), STEEL),
    coloured(block([1.42, 2.94, 0.35], [0.82, 0.7, 0.055]), WHITE),
    coloured(block([1.42, 2.95, 0.35], [0.39, 0.25, 0.09]), WHITE), // bus/tram pictogram body
    coloured(block([1.42, 3.0, 0.35], [0.3, 0.09, 0.1]), DARK), // windscreen
    coloured(block([1.3, 2.87, 0.35], [0.07, 0.05, 0.1]), DARK),
    coloured(block([1.54, 2.87, 0.35], [0.07, 0.05, 0.1]), DARK),
    coloured(block([1.42, 2.28, 0.35], [0.38, 0.48, 0.06]), WHITE), // timetable case
    coloured(block([1.42, 2.43, 0.315], [0.28, 0.05, 0.02]), DARK),
    coloured(block([1.42, 2.32, 0.315], [0.28, 0.04, 0.02]), DARK),
    coloured(block([1.42, 2.21, 0.315], [0.24, 0.04, 0.02]), "#b03a3a"),
    coloured(new THREE.CylinderGeometry(0.16, 0.14, 0.72, 8).translate(-1.44, 0.5, 0.3), DARK),
    coloured(new THREE.CylinderGeometry(0.18, 0.18, 0.05, 8).translate(-1.44, 0.86, 0.3), STEEL),
  );
  return { paint, glass, trim: mergeGeometries(trimParts) };
}
