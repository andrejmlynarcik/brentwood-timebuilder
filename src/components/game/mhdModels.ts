// The trams, trolleybuses and buses of Bratislava, built in code from the table SPECS: see
// src/game/bratislava/fleet.ts for which there are and where they run. Shapes and colours follow
// photos of each type in Bratislava on Wikimedia Commons, or of the same type elsewhere.
// Same conventions as vehicleModels.ts: metres, Y up, +X forward, +Z to the right, the kerb side.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { STOCK, type StockId } from "@/game/bratislava/fleet";
import { createShell, level } from "./shell";
import { beam, block, coloured, plain, type Line, type Model } from "./vehicleModels";

export const DPB_RED = "#d0161f";
const BLACK = "#16181a";
const TYRE = "#1c1d1f";
const HUB = "#aeb4ba";
const FRAME = "#59636c";
const HEADLIGHT = "#f4f8ff";
const TAIL = "#e0141e";
const BLIND = "#ffc24a";
const WHITE = "#eceae4";
const GREY = "#9ea3a6";
const YELLOW = "#d9a51c";

interface Spec {
  wide: number; // half the width
  top: number;
  corner: number; // how round the front is, seen from above
  rake: Line; // height against how far the front leans back
  windows: [number, number]; // the dark band down the sides
  doors: number[][]; // for each part, metres from its front to the middle of each door
  doorWide?: number;
  axles: number[][]; // the same for its wheels
  /** The windscreen: its lower edge in the middle and at the sides, and its upper edge. */
  screen: [number, number, number];
  /** Headlights: height, length and thickness, and how much the outer end stands higher. */
  light: [number, number, number, number];
  /** What is below the windscreen: a colour, and from which height to which. */
  chin?: [string, number, number];
  /** Boxes on the roof: part, metres from its front, length, height, and any colour but red. */
  pods: [part: number, from: number, length: number, height: number, colour?: string][];
  bellows?: string;
  poles?: boolean; // a trolleybus, with its poles on the last part
  pantograph?: { part: number; colour: string; diamond?: boolean };
  tram?: boolean;
  /** Another cab at the rear, and doors on both sides. */
  twoWay?: boolean;
  /** Its parts are cars coupled together, each like the other. */
  coupled?: boolean;
  /** Another colour above a height. */
  upper?: [string, number];
}

const UPRIGHT: Line = [
  [0.3, 0.06],
  [0.7, 0],
  [1.2, 0.03],
  [2.7, 0.12],
  [3.2, 0.3],
];
const DOMED: Line = [
  [0.3, 0.16],
  [0.75, 0],
  [1.2, 0.05],
  [2.3, 0.25],
  [3.2, 0.75],
];
const NOSE: Line = [
  [0.3, 0.2],
  [0.8, 0],
  [1.3, 0.12],
  [2.7, 0.62],
  [3.4, 1.15],
];
const TATRA: Line = [
  [0.4, 0.1],
  [0.9, 0],
  [1.4, 0.06],
  [2.6, 0.42],
  [3.1, 0.6],
];

const SOLARIS: Omit<Spec, "doors" | "axles" | "pods"> = {
  wide: 1.275,
  top: 3.1,
  corner: 0.35,
  rake: UPRIGHT,
  windows: [1.12, 2.72],
  screen: [1.12, 1.3, 2.95],
  light: [0.78, 0.5, 0.17, 0.12],
  bellows: GREY,
};
const SOR_CITY: typeof SOLARIS = {
  ...SOLARIS,
  top: 3,
  corner: 0.25,
  windows: [1.05, 2.6],
  screen: [1.0, 1.0, 2.85],
  light: [0.72, 0.42, 0.2, 0],
};
const SOR_NS: typeof SOLARIS = {
  ...SOLARIS,
  top: 3.15,
  corner: 0.5,
  rake: DOMED,
  windows: [0.92, 2.8],
  screen: [0.86, 1.2, 3.1],
  light: [0.72, 0.62, 0.14, 0.34],
  chin: [BLACK, 0.34, 0.5],
};
const FORCITY: Spec = {
  wide: 1.24,
  top: 3.3,
  corner: 0.6,
  rake: NOSE,
  windows: [1.15, 2.75],
  doors: [[4.2], [2.95], [2.95], [2.95], [3.2]],
  axles: [[3.6], [], [2.95], [], [3.8]],
  screen: [1.28, 1.36, 3.24],
  light: [1.02, 0.5, 0.13, 0.12],
  pods: [
    [0, 3.2, 3.6, 0.26, GREY],
    [1, 0.7, 4.5, 0.26, GREY],
    [2, 0.7, 1.4, 0.26, GREY],
    [3, 0.7, 4.5, 0.26, GREY],
    [4, 0.6, 3.6, 0.26, GREY],
  ],
  bellows: BLACK,
  pantograph: { part: 2, colour: "#55585c" },
  tram: true,
};
const DOORS_12 = [[1.4, 5.7, 9.4]];
const AXLES_12 = [[2.75, 8.7]];
const DOORS_18 = [
  [1.4, 5.6, 9.4],
  [2.1, 5.4],
];
const AXLES_18 = [[2.75, 8.6], [3.7]];

const SPECS: Record<StockId, Spec> = {
  t29: FORCITY,
  // The two-way one has a flatter face, with a bright strip between its lights.
  t30: { ...FORCITY, corner: 0.42, chin: [HUB, 1.0, 1.06], twoWay: true },
  t6a5: {
    wide: 1.25,
    top: 3.05,
    corner: 0.22,
    rake: TATRA,
    windows: [1.5, 2.45],
    doors: [[1.75, 7.2, 12.7]],
    axles: [[3.7, 10.5]],
    screen: [1.45, 1.45, 2.95],
    light: [1.0, 0.24, 0.2, 0],
    chin: [BLACK, 0.4, 0.62],
    pods: [
      [0, 5.2, 2.2, 0.3, GREY],
      [0, 9, 3, 0.22, GREY],
    ],
    pantograph: { part: 0, colour: YELLOW },
    tram: true,
    coupled: true,
  },
  t3p: {
    wide: 1.25,
    top: 3.05,
    corner: 0.75,
    rake: TATRA,
    windows: [1.55, 2.4],
    doors: [[1.95, 7, 12]],
    axles: [[3.7, 10.1]],
    screen: [1.5, 1.6, 2.45],
    light: [1.02, 0.24, 0.24, 0],
    chin: [WHITE, 0.4, 0.68],
    pods: [[0, 8.5, 2.6, 0.2, GREY]],
    pantograph: { part: 0, colour: "#6a6d70", diamond: true },
    tram: true,
    coupled: true,
    upper: [WHITE, 1.42],
  },
  k2s: {
    wide: 1.25,
    top: 3.1,
    corner: 0.3,
    rake: TATRA,
    windows: [1.5, 2.45],
    doors: [
      [2.1, 7.4],
      [2.8, 8],
    ],
    axles: [[3.4, 9.6], [6.8]],
    screen: [1.5, 1.5, 3.0],
    light: [1.02, 0.36, 0.2, 0],
    pods: [
      [0, 1.1, 1.8, 0.4, WHITE],
      [1, 3, 3, 0.25, GREY],
    ],
    bellows: BLACK,
    pantograph: { part: 0, colour: YELLOW },
    tram: true,
  },
  tr27: {
    ...SOLARIS,
    doors: DOORS_18,
    axles: AXLES_18,
    pods: [
      [0, 1.6, 7.6, 0.42],
      [1, 0.8, 3.4, 0.3],
    ],
    poles: true,
  },
  tr30: {
    ...SOR_CITY,
    doors: DOORS_12,
    axles: AXLES_12,
    pods: [
      [0, 1.6, 4.4, 0.45],
      [0, 6.6, 1.6, 0.3, WHITE],
      [0, 8.6, 2.4, 0.42],
    ],
    poles: true,
  },
  tr31: {
    ...SOR_CITY,
    doors: DOORS_18,
    axles: AXLES_18,
    pods: [
      [0, 1.8, 3.6, 0.4],
      [0, 6.2, 3.2, 0.3],
      [1, 0.9, 2.6, 0.35],
    ],
    poles: true,
  },
  tns12: {
    ...SOR_NS,
    doors: DOORS_12,
    axles: AXLES_12,
    pods: [
      [0, 1.3, 1.5, 0.32],
      [0, 3.2, 6.8, 0.42],
    ],
    poles: true,
  },
  trollino24: {
    ...SOLARIS,
    doors: [
      [1.4, 5.2, 8.6],
      [2, 5.2],
      [2.1, 5.4],
    ],
    axles: [[2.75, 7.9], [3.6], [3.7]],
    pods: [
      [0, 1.6, 7, 0.42],
      [1, 0.8, 5.4, 0.36],
      [2, 0.8, 3.2, 0.3],
    ],
    poles: true,
  },
  ns12: {
    ...SOR_NS,
    doors: DOORS_12,
    axles: AXLES_12,
    pods: [
      [0, 1.3, 1.5, 0.32],
      [0, 5, 2, 0.16],
    ],
  },
  ns18: {
    ...SOR_NS,
    doors: DOORS_18,
    axles: AXLES_18,
    pods: [
      [0, 1.3, 1.5, 0.32],
      [0, 5, 3.6, 0.4],
      [1, 2, 2, 0.16],
    ],
  },
  nb18: {
    ...SOR_CITY,
    doors: DOORS_18,
    axles: AXLES_18,
    pods: [
      [0, 3.5, 1.8, 0.16],
      [0, 7.6, 1.6, 0.16],
      [1, 2.4, 1.8, 0.16],
    ],
  },
  kent18: {
    ...SOLARIS,
    top: 3.05,
    windows: [0.92, 2.85],
    screen: [0.82, 0.82, 2.95],
    light: [0.6, 0.5, 0.2, 0.2],
    doors: DOORS_18,
    axles: AXLES_18,
    pods: [
      [0, 2.6, 2.4, 0.22],
      [0, 7, 2.2, 0.22],
      [1, 2, 2.2, 0.22],
    ],
  },
  capacity: {
    ...SOLARIS,
    corner: 0.5,
    windows: [1.2, 2.55],
    screen: [1.05, 1.3, 2.9],
    light: [0.8, 0.44, 0.24, 0.06],
    doors: [
      [1.4, 5.8, 9.8],
      [2.1, 5.4],
    ],
    axles: [
      [2.8, 8.9],
      [3.3, 4.6],
    ],
    pods: [
      [0, 2.6, 2.2, 0.24],
      [1, 2, 2.2, 0.24],
    ],
  },
  urbino18: {
    ...SOLARIS,
    doors: DOORS_18,
    axles: AXLES_18,
    pods: [
      [0, 2.8, 2.4, 0.2],
      [1, 2, 2, 0.2],
    ],
  },
  urbanway: {
    ...SOLARIS,
    windows: [1.15, 2.55],
    screen: [1.15, 1.15, 2.95],
    light: [0.76, 0.42, 0.24, 0.04],
    chin: [GREY, 0.86, 1.02],
    doors: DOORS_12,
    axles: AXLES_12,
    pods: [
      [0, 1.2, 8.6, 0.14],
      [0, 5, 2.4, 0.26],
    ],
  },
  rosero: {
    wide: 1.12,
    top: 2.85,
    corner: 0.4,
    // The bonnet of the van it is built on.
    rake: [
      [0.3, 0.1],
      [0.7, 0],
      [1.15, 0.12],
      [1.35, 0.55],
      [2.6, 1.2],
      [2.85, 1.35],
    ],
    windows: [1.25, 2.35],
    doors: [[2.1, 5]],
    doorWide: 0.95,
    axles: [[1.2, 5.9]],
    screen: [1.4, 1.4, 2.55],
    light: [0.85, 0.34, 0.2, 0.06],
    chin: [BLACK, 0.6, 0.78],
    pods: [[0, 3.6, 1.6, 0.18]],
  },
};

const FLOOR = 0.3;

function buildPart(s: Spec, length: number, part: number, last: number): Model {
  const front = part === 0;
  const back = part === last;
  const cabBehind = back && !!s.twoWay;
  const half = (length - (s.coupled ? 0.7 : 0)) / 2;
  const bend = 0.35; // half the bellows between two parts
  // Between two parts the body stops short of the bend; the shell stays centred on what is left.
  const nose = front ? half : half - bend;
  const tail = back ? -half : -half + bend;
  const mid = (nose + tail) / 2;
  const FLAT: Line = level(FLOOR, s.top, 0);
  const levels = [
    ...new Set([
      FLOOR,
      0.5,
      0.8,
      s.top - 0.4,
      s.top - 0.14,
      s.top,
      ...(front || cabBehind ? s.rake.map(([y]) => y).filter((y) => y > FLOOR && y < s.top) : []),
      ...(s.upper ? [s.upper[1]] : []),
    ]),
  ].sort((a, b) => a - b);
  const shell = createShell({
    heights: levels,
    half: (nose - tail) / 2,
    wide: s.wide,
    corner: {
      front: front ? s.corner : 0.05,
      back: cabBehind ? s.corner : back ? 0.25 : 0.05,
    },
    inset: [
      [FLOOR, 0.04],
      [0.5, 0],
      [s.top - 0.4, 0.02],
      [s.top - 0.14, 0.1],
      [s.top, 0.32],
    ],
    frontRake: front ? s.rake : FLAT,
    backRake: cabBehind
      ? s.rake
      : back
        ? [
            [FLOOR, 0.05],
            [1, 0],
            [s.top, s.tram ? 0.3 : 0.08],
          ]
        : FLAT,
  });
  const { ROUND, offside: right, nearside: left, across } = shell;
  // The shell is centred on itself, the model on the whole part.
  const move = (g: THREE.BufferGeometry) => g.translate(mid, 0, 0);
  const patch = (...a: Parameters<typeof shell.patch>) => move(shell.patch(...a));
  const strip = (...a: Parameters<typeof shell.strip>) => move(shell.strip(...a));
  const hull = (heights: number[]) => move(shell.hull(heights));
  const cap = () => move(shell.cap(s.top));
  const paint: THREE.BufferGeometry[] = [];
  const glass: THREE.BufferGeometry[] = [];
  const trim: THREE.BufferGeometry[] = [];
  const lamps: THREE.BufferGeometry[] = [];
  const sides = [right, left];
  /** A patch on one side, between two distances from the front of the part. */
  const flank = (side: number, d0: number, d1: number, lo: number, hi: number, out?: number) => {
    const at = sides[side] as (d: number) => number;
    const [a, b] = [at(d0 + nose - length / 2), at(d1 + nose - length / 2)];
    return strip(Math.min(a, b), Math.max(a, b), lo, hi, out);
  };

  if (s.upper) {
    const [colour, from] = s.upper;
    paint.push(hull(levels.filter((y) => y <= from)));
    trim.push(coloured(hull(levels.filter((y) => y >= from)), colour), coloured(cap(), GREY));
  } else {
    paint.push(hull(levels));
    if (s.tram) trim.push(coloured(cap(), "#7e8386"));
    else paint.push(cap());
  }

  // The sides: a dark band of windows with pillars in it, and doors on the kerb side.
  const [lo, hi] = s.windows;
  const from = front ? s.corner + 0.45 : 0.45;
  const to = length - (back ? (cabBehind ? s.corner + 0.45 : 0.5) : 0.45);
  const doors = s.doors[part % s.doors.length] ?? [];
  const wide = (s.doorWide ?? 1.25) / 2;
  for (const side of [0, 1]) {
    const mine = side === 0 || s.twoWay ? doors : [];
    glass.push(flank(side, from, to, lo, hi));
    for (let d = from + 1.45; d < to - 0.5; d += 1.45)
      if (!mine.some((m) => Math.abs(m - d) < wide + 0.1))
        trim.push(coloured(flank(side, d - 0.03, d + 0.03, lo, hi, 0.022), FRAME));
    for (const d of mine) {
      glass.push(flank(side, d - wide, d + wide, 0.4, hi, 0.024));
      for (const edge of [-wide, 0, wide])
        trim.push(coloured(flank(side, d + edge - 0.025, d + edge + 0.025, 0.4, hi, 0.034), FRAME));
    }
  }

  // The face, and for a tram that drives both ways another one behind.
  const reach = s.wide - s.corner + (s.corner * Math.PI) / 2; // round to where the side begins
  const face = (lights: string, centre: number, blind: boolean) => {
    const pair = (low: Line, high: Line, out: number) => {
      const across = (line: Line, k: number): Line =>
        line.map(([u, y]): [number, number] => [centre + k * u, y]).sort((a, b) => a[0] - b[0]);
      // Halfway round the outline a face is one piece; at its start it has to be two.
      return centre
        ? [
            patch(across(low, 1), across(high, 1), out),
            patch(across(low, -1), across(high, -1), out),
          ]
        : [
            patch(low, high, out),
            patch(
              low.map(([u, y]): [number, number] => [ROUND - u, y]).reverse(),
              high.map(([u, y]): [number, number] => [ROUND - u, y]).reverse(),
              out,
            ),
          ];
    };
    const [middle, edge, head] = s.screen;
    const brow = Math.min(head, s.top - 0.08);
    glass.push(
      ...pair(
        [
          [0, middle],
          [reach - 0.1, edge],
        ],
        level(0, reach - 0.1, brow),
        0.03,
      ),
    );
    if (s.chin) {
      const [colour, y0, y1] = s.chin;
      trim.push(
        ...pair(level(0, reach - 0.2, y0), level(0, reach - 0.2, y1), 0.018).map((g) =>
          coloured(g, colour),
        ),
      );
    }
    const [y, long, thick, rise] = s.light;
    const outer = reach - 0.06;
    lamps.push(
      ...pair(
        [
          [outer - long, y - thick / 2],
          [outer, y - thick / 2 + rise],
        ],
        [
          [outer - long, y + thick / 2],
          [outer, y + thick / 2 + rise],
        ],
        0.03,
      ).map((g) => coloured(g, lights)),
    );
    if (blind)
      lamps.push(
        ...pair(level(0, 0.72, brow - 0.4), level(0, 0.72, brow - 0.18), 0.045).map((g) =>
          coloured(g, BLIND),
        ),
      );
  };
  if (front) {
    face(HEADLIGHT, 0, true);
    for (const u of [reach, ROUND - reach]) {
      const [x, y, z] = shell.skin(u, 2.15, 0.13);
      trim.push(coloured(block([x + mid, y, z], [0.1, 0.4, 0.2]), BLACK));
    }
  }
  if (cabBehind) face(TAIL, ROUND / 2, true);
  else if (back) {
    glass.push(strip(across(0.85), across(-0.85), Math.max(1.5, lo), hi));
    for (const z of [0.95, -0.95])
      lamps.push(coloured(strip(across(z) - 0.09, across(z) + 0.09, 0.85, 1.25, 0.03), TAIL));
  }

  // The bend to the next part, seen from outside as folds.
  if (!s.coupled && last > 0)
    for (const x of [...(front ? [] : [half - bend / 2]), ...(back ? [] : [-half + bend / 2])]) {
      const high = s.top - 0.1 - 0.45;
      trim.push(
        coloured(block([x, 0.45 + high / 2, 0], [bend, high, s.wide * 1.9]), s.bellows ?? BLACK),
        coloured(block([x, 0.44 + high / 2, 0], [0.05, high, s.wide * 1.94]), FRAME),
      );
    }

  // Wheels, which a tram hides in its bogies.
  for (const d of s.axles[part % s.axles.length] ?? []) {
    const x = length / 2 - d;
    for (const z of [-1, 1]) {
      if (s.tram) {
        trim.push(coloured(block([x, 0.34, z * (s.wide - 0.1)], [2.3, 0.42, 0.22]), BLACK));
        continue;
      }
      for (const [r, out, colour] of [
        [0.56, 0.012, BLACK],
        [0.48, 0.026, TYRE],
        [0.27, 0.04, HUB],
      ] as const)
        trim.push(
          coloured(
            new THREE.CylinderGeometry(r, r, 0.3, 14)
              .rotateX(Math.PI / 2)
              .translate(x, 0.48, z * (s.wide + out - 0.15)),
            colour,
          ),
        );
    }
  }
  trim.push(coloured(block([mid, 0.3, 0], [nose - tail - 0.9, 0.2, s.wide * 1.7]), BLACK));
  if (s.coupled) trim.push(coloured(block([0, 0.5, 0], [length, 0.12, 0.2]), BLACK));

  // What stands on the roof.
  for (const [at, d, long, high, colour] of s.pods) {
    if (at !== part) continue;
    const x = length / 2 - d - long / 2;
    const y = s.top - 0.02;
    const pod = [
      block([x, y + high / 2, 0], [long - 0.5, high, s.wide * 1.45]),
      ...[-1, 1].map((k) =>
        block([x + k * (long / 2 - 0.3), y + high * 0.36, 0], [0.6, high * 0.72, s.wide * 1.35]),
      ),
    ];
    if (colour) trim.push(...pod.map((g) => coloured(g, colour)));
    else paint.push(...pod.map(plain));
  }
  const roof = s.top + 0.25;
  if (s.pantograph?.part === part) {
    const { colour, diamond } = s.pantograph;
    const x = s.tram && last === 4 ? -1 : length / 2 - 3.6;
    for (const k of diamond ? [1, -1] : [1])
      for (const z of [-0.3, 0.3])
        for (const [dx, y, long, pitch] of [
          [0.5, 0.45, 1.5, 0.72],
          [0.5, 1.3, 1.45, -0.72],
        ] as const)
          trim.push(
            coloured(block([x + k * dx, roof + y, z], [long, 0.06, 0.06], 0, k * pitch), colour),
          );
    trim.push(coloured(block([x, roof + 1.8, 0], [0.26, 0.06, 1.7]), "#3a3c40"));
  }
  if (s.poles && back) {
    // Up to the wires, 5.5 m above the street.
    const long = 5.9;
    const pitch = -Math.asin((5.5 - roof - 0.2) / long);
    const x = length / 2 - (last ? 2.4 : 5);
    trim.push(coloured(block([x, roof + 0.1, 0], [0.9, 0.3, 1.1]), "#4b4f53"));
    for (const z of [-0.32, 0.32])
      trim.push(
        coloured(
          block(
            [x - (Math.cos(pitch) * long) / 2, roof + 0.2 - (Math.sin(pitch) * long) / 2, z],
            [long, 0.05, 0.05],
            0,
            pitch,
          ),
          "#3f4347",
        ),
      );
  }

  return {
    paint: mergeGeometries(paint),
    glass: mergeGeometries(glass),
    trim: mergeGeometries(trim),
    ...(lamps.length ? { lamps: mergeGeometries(lamps) } : {}),
    ...(front ? { beams: beam(half) } : {}),
  };
}

/** A model for each part of a vehicle, front first. */
export const buildStock = (id: StockId): Model[] => {
  const { parts } = STOCK[id];
  const spec = SPECS[id];
  return parts.map((length, i) =>
    // Coupled cars are all alike, each with a front and a back.
    spec.coupled ? buildPart(spec, length, 0, 0) : buildPart(spec, length, i, parts.length - 1),
  );
};
