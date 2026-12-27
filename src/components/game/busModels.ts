// Two buses built in code: a New Routemaster for the London double-deckers and a single-decker for
// the local routes. Same conventions as vehicleModels.ts: metres, Y up, +X forward, +Z to the right.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { mergeGeometries, toCreasedNormals } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { CITY } from "@/game/city";
import { TRAM_SECTION_M, VEHICLE_LEN_M } from "@/game/traffic";
import { beam, block, coloured, plain, valueAt, type Line, type Model } from "./vehicleModels";

const LENGTH = VEHICLE_LEN_M.bus;
const HALF = LENGTH / 2;
const WIDE = 1.35; // half the width
const FLOOR = 0.32;
const WHEEL = 0.5;
const AXLES = [HALF - 2.6, -HALF + 2.9];

const BLACK = "#16181a";
const TYRE = "#1c1d1f";
const HUB = "#b9bec4";
const ROOF = "#e9e9e4";
const HEADLIGHT = "#f4f8ff";
const TAIL = "#d3121b";
const BLIND = "#ffb52e";
const BUS_RED = "#c8102e";

function wheel(x: number, side: number, wide: number): THREE.BufferGeometry[] {
  const disc = (r: number, depth: number, out: number) =>
    new THREE.CylinderGeometry(r, r, depth, 20)
      .rotateX(Math.PI / 2)
      .translate(x, WHEEL, side * (wide + out - depth / 2));
  return [
    coloured(disc(WHEEL * 1.2, 0.3, 0.012), BLACK),
    coloured(disc(WHEEL, 0.3, 0.03), TYRE),
    coloured(disc(WHEEL * 0.55, 0.3, 0.045), HUB),
  ];
}

/** The single-decker of the local routes. */
export function buildSingleDecker(): Model {
  const height = 3.1;
  const paint: THREE.BufferGeometry[] = [];
  const glass: THREE.BufferGeometry[] = [];
  const trim: THREE.BufferGeometry[] = [];
  const lamps: THREE.BufferGeometry[] = [];

  paint.push(
    plain(
      new RoundedBoxGeometry(LENGTH, height - FLOOR, WIDE * 2, 3, 0.22).translate(
        0,
        (height + FLOOR) / 2,
        0,
      ),
    ),
  );
  trim.push(coloured(block([0, height, 0], [LENGTH - 0.9, 0.06, WIDE * 1.6]), ROOF));

  // Windows down both sides, starting behind the door, and one at each end.
  const y = 1.35;
  const h = 1.05;
  const from = 1.75;
  const PANES = 6;
  const pitch = (LENGTH - from - 0.4) / PANES;
  for (let i = 0; i < PANES; i++) {
    const x = HALF - from - pitch * (i + 0.5);
    for (const side of [-1, 1])
      glass.push(plain(block([x, y + h / 2, side * WIDE], [pitch - 0.1, h, 0.04])));
  }
  glass.push(
    plain(block([HALF, y + h / 2 - 0.12, 0], [0.04, h + 0.25, WIDE * 1.72])),
    plain(block([-HALF, y + h / 2, 0], [0.04, h * 0.8, WIDE * 1.5])),
  );
  // Passenger door by the front on the kerb side, and the driver's window opposite.
  const kerb = -WIDE * CITY.hand;
  glass.push(
    plain(block([HALF - 0.95, 1.4, kerb], [1.15, 1.85, 0.04])),
    plain(block([HALF - 0.95, 1.8, -kerb], [1.1, 0.9, 0.04])),
  );
  trim.push(coloured(block([HALF - 0.95, 1.4, kerb * 1.016], [0.06, 1.85, 0.02]), BLACK));

  // Destination blind above the windscreen, dark with a lit panel.
  const blindY = 2.72;
  trim.push(coloured(block([HALF, blindY, 0], [0.05, 0.42, WIDE * 1.6]), BLACK));
  lamps.push(coloured(block([HALF + 0.02, blindY, 0], [0.03, 0.22, WIDE * 1.25]), BLIND));

  for (const x of AXLES) for (const side of [-1, 1]) trim.push(...wheel(x, side, WIDE));
  trim.push(coloured(block([0, FLOOR, 0], [LENGTH - 0.7, 0.16, WIDE * 1.8]), BLACK));

  for (const side of [-1, 1]) {
    lamps.push(
      coloured(block([HALF, 0.78, side * WIDE * 0.72], [0.05, 0.2, 0.42]), HEADLIGHT),
      coloured(block([-HALF, 1.0, side * WIDE * 0.82], [0.05, 0.42, 0.2]), TAIL),
    );
    trim.push(coloured(block([HALF + 0.12, 2.1, side * (WIDE + 0.12)], [0.1, 0.42, 0.18]), BLACK)); // mirrors
  }
  return {
    paint: mergeGeometries(paint),
    glass: mergeGeometries(glass),
    trim: mergeGeometries(trim),
    lamps: mergeGeometries(lamps),
    beams: beam(HALF),
  };
}

/**
 * A section of a low-floor tram in the manner of the Škoda 30 T of Bratislava: the two ends have a
 * driver's cab with a raked nose at +X, the middle one carries the pantograph. Trams with a cab at
 * each end have doors on both sides.
 */
export function buildTram(end: boolean): Model {
  const half = TRAM_SECTION_M / 2;
  const wide = 1.24;
  const floor = 0.3;
  const top = 3.35;
  const paint: THREE.BufferGeometry[] = [];
  const glass: THREE.BufferGeometry[] = [];
  const trim: THREE.BufferGeometry[] = [];
  const lamps: THREE.BufferGeometry[] = [];

  // The side view of the body, drawn out across the width.
  const nose = end ? half : half - 0.3;
  const side = new THREE.Shape();
  side.moveTo(-half + 0.3, floor);
  side.lineTo(nose, floor);
  if (end) {
    side.lineTo(nose, 1.15);
    side.quadraticCurveTo(nose - 0.15, 2.5, nose - 1.1, top);
  } else side.lineTo(nose, top);
  side.lineTo(-half + 0.3, top);
  side.closePath();
  paint.push(
    plain(
      new THREE.ExtrudeGeometry(side, {
        depth: wide * 2 - 0.16,
        bevelThickness: 0.08,
        bevelSize: 0.06,
        bevelSegments: 2,
        curveSegments: 8,
      }).translate(0, 0, -wide + 0.08),
    ),
  );

  // The bellows to the next section, on whichever ends have one.
  for (const x of end ? [-half + 0.15] : [-half + 0.15, half - 0.15])
    trim.push(
      coloured(block([x, (top + floor) / 2, 0], [0.34, top - floor - 0.3, 2.1]), "#26282b"),
    );

  const from = -half + 0.5;
  const to = end ? half - 1.9 : half - 0.5;
  const doors = end ? [from + 1.6, to - 1.2] : [-1.7, 1.7];
  for (const z of [-1, 1]) {
    // One dark band of windows with the doors in it, and a white line below.
    glass.push(plain(block([(from + to) / 2, 1.95, z * wide], [to - from, 1.25, 0.05])));
    trim.push(coloured(block([(from + to) / 2, 0.72, z * wide], [to - from, 0.1, 0.045]), ROOF));
    for (const x of doors) {
      glass.push(plain(block([x, 1.45, z * (wide + 0.012)], [1.3, 2.15, 0.05])));
      trim.push(coloured(block([x, 1.45, z * (wide + 0.03)], [0.05, 2.15, 0.03]), BLACK));
    }
    if (end) glass.push(plain(block([half - 1.25, 1.85, z * wide], [0.8, 0.9, 0.05])));
  }
  trim.push(coloured(block([0, 0.3, 0], [TRAM_SECTION_M - 2, 0.35, 1.9]), BLACK));

  // What a low-floor tram has to carry on its roof.
  trim.push(coloured(block([-0.6, top + 0.17, 0], [5.6, 0.34, 1.7]), "#c9ccca"));
  if (end) {
    const windscreen = new THREE.PlaneGeometry(1.95, 1.75)
      .rotateY(Math.PI / 2)
      .rotateZ(0.42)
      .translate(half - 0.33, 2.2, 0);
    glass.push(plain(windscreen));
    trim.push(coloured(block([half - 0.72, 3.12, 0], [0.5, 0.3, 1.5], 0, -0.7), BLACK));
    lamps.push(coloured(block([half - 0.5, 3.16, 0], [0.4, 0.17, 1.2], 0, -0.7), BLIND));
    for (const z of [-1, 1])
      lamps.push(coloured(block([half + 0.03, 0.95, z * 0.85], [0.06, 0.16, 0.42]), HEADLIGHT));
  } else {
    for (const [x, y, len, pitch] of [
      [0.35, top + 0.75, 1.5, 0.75],
      [0.35, top + 1.55, 1.3, -0.6],
    ] as const)
      for (const z of [-0.3, 0.3])
        trim.push(coloured(block([x, y, z], [len, 0.06, 0.06], 0, pitch), "#55585c"));
    trim.push(coloured(block([-0.15, top + 1.92, 0], [0.24, 0.06, 1.7]), "#3a3c40"));
  }
  return {
    paint: mergeGeometries(paint),
    glass: mergeGeometries(glass),
    trim: mergeGeometries(trim),
    ...(end ? { lamps: mergeGeometries(lamps), beams: beam(half) } : {}),
  };
}

// The New Routemaster. Its glass runs round the corners and slants up with the two staircases, so
// the body is a skin over a rounded outline, and glass and trim are patches laid on that skin.
// Shapes and proportions follow photos of LT-class buses on Wikimedia Commons.
const RM = { length: 11.2, half: 5.6, wide: 1.3, top: 4.39, axles: [2.6, 8.3] };
const CORNER = { front: 0.55, back: 0.7 };

/** The outline seen from above, from the middle of the front round by the driver's side. */
const outline = (() => {
  const points: { x: number; z: number; nx: number; nz: number; u: number }[] = [];
  const add = (x: number, z: number, nx: number, nz: number) => {
    const last = points[points.length - 1];
    // The front and back are cut into short stretches, so that patches bend where the shell does.
    const gap = last ? Math.abs(z - last.z) : 0;
    if (last && Math.abs(nx) > 0.99 && gap > 0.2) {
      const step = (z - last.z) / Math.ceil(gap / 0.15);
      add(last.x, last.z + step, nx, nz);
      if (gap - Math.abs(step) > 1e-6) add(x, z, nx, nz);
      return;
    }
    const u = last ? last.u + Math.hypot(x - last.x, z - last.z) : 0;
    if (!last || u - last.u > 1e-6) points.push({ x, z, nx, nz, u });
  };
  const arc = (x: number, z: number, r: number, from: number) => {
    for (let k = 0; k <= 8; k++) {
      const a = from + (k / 8) * (Math.PI / 2);
      add(x + Math.cos(a) * r, z + Math.sin(a) * r, Math.cos(a), Math.sin(a));
    }
  };
  const { half, wide } = RM;
  const { front, back } = CORNER;
  add(half, 0, 1, 0);
  arc(half - front, wide - front, front, 0);
  arc(-half + back, wide - back, back, Math.PI / 2);
  arc(-half + back, -wide + back, back, Math.PI);
  arc(half - front, -wide + front, front, Math.PI * 1.5);
  add(half, 0, 1, 0);
  return points;
})();
const ROUND = outline[outline.length - 1]?.u ?? 0;
/** Where on the outline a point is, d metres behind the nose on the driver's side... */
const offside = (d: number) => {
  const flat = RM.wide - CORNER.front + (CORNER.front * Math.PI) / 2;
  return flat + d - CORNER.front;
};
/** ...and on the kerb side, counted on past the back. */
const nearside = (d: number) => ROUND - offside(d);
/** Across the back, from +1 at the driver's side to -1 at the kerb. */
const across = (side: number) => ROUND / 2 - side * (RM.wide - CORNER.back);

/** How far the skin draws in at each height, all round and further at the front and the back. */
const INSET: Line = [
  [0.28, 0.05],
  [0.5, 0],
  [2.9, 0],
  [3.95, 0.05],
  [4.14, 0.14],
  [4.28, 0.36],
  [4.36, 0.7],
  [RM.top, 1.1],
];
const FRONT_RAKE: Line = [
  [0.28, 0.04],
  [0.8, 0],
  [2.4, 0.08],
  [2.95, 0.1],
  [3.95, 0.38],
  [RM.top, 0.75],
];
const BACK_RAKE: Line = [
  [0.28, 0],
  [2.4, 0.04],
  [3.2, 0.22],
  [3.95, 0.62],
  [RM.top, 1],
];

function skin(u: number, y: number, out: number): [number, number, number] {
  const at = Math.min(ROUND, Math.max(0, u));
  let i = 1;
  while (i < outline.length - 1 && (outline[i]?.u ?? 0) < at) i++;
  const a = outline[i - 1] as (typeof outline)[number];
  const b = outline[i] as (typeof outline)[number];
  const f = (at - a.u) / (b.u - a.u);
  const mix = (p: number, q: number) => p + (q - p) * f;
  const draw = out - valueAt(INSET, y);
  let x = mix(a.x, b.x);
  const near = (d: number) => Math.min(1, Math.max(0, 1 - d / 1.6));
  x -= valueAt(FRONT_RAKE, y) * near(RM.half - x) - valueAt(BACK_RAKE, y) * near(RM.half + x);
  return [x + mix(a.nx, b.nx) * draw, y, mix(a.z, b.z) + mix(a.nz, b.nz) * draw];
}

/** A patch of the skin between two lines, each giving a height for every place on the outline. */
function patch(low: Line, high: Line, out = 0.015): THREE.BufferGeometry {
  const ends = [low[0], low[low.length - 1]].map((p) => p?.[0] ?? 0) as [number, number];
  const stops = new Set(ends);
  for (const [u] of [...low, ...high]) stops.add(u);
  for (const { u } of outline) stops.add(u);
  const us = [...stops].filter((u) => u >= ends[0] && u <= ends[1]).sort((a, b) => a - b);
  const levels = (u: number) => {
    const [lo, hi] = [valueAt(low, u), valueAt(high, u)];
    return Array.from({ length: 13 }, (_, k) => skin(u, lo + ((hi - lo) * k) / 12, out));
  };
  const list: number[] = [];
  for (let i = 1; i < us.length; i++) {
    const a = levels(us[i - 1] as number);
    const b = levels(us[i] as number);
    for (let k = 1; k < a.length; k++) {
      const [p, q, r, s] = [a[k - 1], b[k - 1], b[k], a[k]] as [
        number[],
        number[],
        number[],
        number[],
      ];
      list.push(...p, ...r, ...q, ...p, ...s, ...r);
    }
  }
  return faces(list);
}
function faces(list: number[]): THREE.BufferGeometry {
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(list), 3));
  return toCreasedNormals(g, 0.7);
}
const level = (from: number, to: number, y: number): Line => [
  [from, y],
  [to, y],
];
const strip = (from: number, to: number, lo: number, hi: number, out?: number) =>
  patch(level(from, to, lo), level(from, to, hi), out);

export function buildRoutemaster(): Model {
  const glass: THREE.BufferGeometry[] = [];
  const trim: THREE.BufferGeometry[] = [];
  const lamps: THREE.BufferGeometry[] = [];

  // The red shell, closed by a flat cap on top.
  const heights = [
    0.28,
    0.5,
    0.8,
    1.6,
    2.4,
    2.65,
    2.95,
    3.2,
    3.45,
    3.7,
    3.95,
    4.05,
    4.14,
    4.21,
    4.28,
    4.33,
    4.36,
    RM.top,
  ];
  const shell: number[] = [];
  for (let i = 1; i < outline.length; i++) {
    const [u, v] = [outline[i - 1]?.u ?? 0, outline[i]?.u ?? 0];
    for (let k = 1; k < heights.length; k++) {
      const [lo, hi] = [heights[k - 1] as number, heights[k] as number];
      const [p, q, r, s] = [skin(u, lo, 0), skin(v, lo, 0), skin(v, hi, 0), skin(u, hi, 0)];
      shell.push(...p, ...r, ...q, ...p, ...s, ...r);
    }
    shell.push(0, RM.top, 0, ...skin(v, RM.top, 0), ...skin(u, RM.top, 0));
  }
  const paint = [faces(shell)];

  // Driver's side: upper front window, the slanted glass of the front stairs, and both decks.
  glass.push(
    patch(level(0, offside(2.9), 3.02), [
      [0, 3.92],
      [offside(1.9), 3.92],
      [offside(2.4), 3.65],
      [offside(2.9), 3.03],
    ]),
    patch(
      [
        [offside(1.9), 3.01],
        [offside(3.75), 1.3],
        [offside(9.8), 1.3],
      ],
      [
        [offside(1.9), 3.02],
        [offside(2.9), 3.02],
        [offside(3.75), 2.25],
        [offside(9.8), 2.25],
      ],
    ),
    patch(
      [
        [offside(3.2), 3.9],
        [offside(3.95), 3.08],
        [offside(10.5), 3.08],
      ],
      level(offside(3.2), offside(10.5), 3.92),
    ),
    patch(
      [
        [offside(0.62), 1.24],
        [offside(2.3), 1.24],
      ],
      [
        [offside(0.62), 2.32],
        [offside(1.45), 2.32],
        [offside(2.3), 1.25],
      ],
    ),
    // Round the back, the glass of the rear stairs climbs from the platform to the top deck.
    patch(
      [
        [offside(10.5), 3.08],
        [across(1), 2.55],
        [across(-0.7), 0.45],
        [nearside(10.5), 0.4],
      ],
      [
        [offside(10.5), 3.92],
        [across(1), 3.86],
        [across(-1), 2.42],
        [nearside(10.5), 2.36],
      ],
    ),
    strip(across(-0.15), across(-1), 2.95, 3.62),
    // Kerb side: three doors, the windows between them, and the top deck round to the front.
    strip(nearside(10.5), nearside(9.35), 0.4, 2.36),
    strip(nearside(9.2), nearside(6.45), 1.3, 2.25),
    strip(nearside(6.3), nearside(5.0), 0.4, 2.36),
    strip(nearside(4.85), nearside(2.1), 1.3, 2.25),
    strip(nearside(1.95), nearside(0.7), 0.4, 2.36),
    patch(
      [
        [nearside(9.6), 3.08],
        [nearside(1.0), 3.08],
        [ROUND, 3.02],
      ],
      level(nearside(9.6), ROUND, 3.92),
    ),
    // The windscreen dips towards the kerb.
    patch(
      [
        [0, 0.98],
        [offside(0.58), 1.24],
      ],
      level(0, offside(0.58), 2.36),
    ),
    patch(
      [
        [nearside(0.66), 0.55],
        [ROUND, 0.98],
      ],
      level(nearside(0.66), ROUND, 2.36),
    ),
  );

  // Window pillars and door edges, just lighter than the glass.
  const PILLAR = "#46525c";
  const bar = (u: number, lo: number, hi: number) =>
    trim.push(coloured(strip(u - 0.025, u + 0.025, lo, hi, 0.024), PILLAR));
  for (const d of [5.2, 6.6, 8.0, 9.4]) bar(offside(d), 3.08, 3.92);
  for (const d of [5.2, 6.6, 8.0]) bar(offside(d), 1.3, 2.25);
  for (const d of [1.0, 2.4, 3.8, 5.2, 6.6, 8.0]) bar(nearside(d), 3.08, 3.92);
  for (const d of [3.5, 7.8]) bar(nearside(d), 1.3, 2.25);
  for (const d of [1.32, 5.65, 9.95]) bar(nearside(d), 0.4, 2.36);

  // Destination blinds: the front one, and a small one beside the front door.
  const blind = (from: number, to: number, lo: number, hi: number) => {
    trim.push(coloured(strip(from, to, lo, hi, 0.02), BLACK));
    lamps.push(coloured(strip(from + 0.12, to - 0.12, lo + 0.1, hi - 0.1, 0.03), BLIND));
  };
  blind(0, 0.9, 2.48, 2.92);
  blind(ROUND - 0.9, ROUND, 2.48, 2.92);
  lamps.push(coloured(strip(0, 0.12, 2.58, 2.82, 0.03), BLIND));
  lamps.push(coloured(strip(ROUND - 0.12, ROUND, 2.58, 2.82, 0.03), BLIND));
  blind(nearside(3.2), nearside(2.2), 2.42, 2.8);

  const disc = (u: number, y: number, r: number, colour: string, out: number) => {
    const [x, , z] = skin(u, y, out);
    const [px, , pz] = skin(u, y, out + 1);
    const g = new THREE.CircleGeometry(r, 18)
      .rotateY(Math.atan2(px - x, pz - z))
      .translate(x, y, z);
    return coloured(g, colour);
  };
  for (const u of [offside(0.35), nearside(0.35)]) {
    trim.push(disc(u, 0.78, 0.17, HUB, 0.045));
    lamps.push(disc(u, 0.78, 0.12, HEADLIGHT, 0.055));
  }
  for (const side of [1, -1])
    for (const y of [0.75, 1.0]) lamps.push(disc(across(side), y, 0.075, TAIL, 0.05));
  trim.push(
    coloured(strip(0, 0.26, 0.42, 0.54, 0.02), "#f7f7f2"),
    coloured(strip(ROUND - 0.26, ROUND, 0.42, 0.54, 0.02), "#f7f7f2"),
    coloured(strip(across(0.85), across(0.2), 0.62, 0.76, 0.02), "#f5c518"),
  );
  // A white roundel amidships, and the pods on the roof.
  for (const u of [offside(5.6), nearside(4.0)]) {
    trim.push(disc(u, 0.85, 0.24, "#f4f4f1", 0.012), disc(u, 0.85, 0.15, BUS_RED, 0.02));
    trim.push(coloured(strip(u - 0.32, u + 0.32, 0.8, 0.9, 0.028), "#f4f4f1"));
  }
  trim.push(
    coloured(block([-1.6, RM.top + 0.02, 0], [3.4, 0.1, 1.5]), ROOF),
    coloured(block([1.6, RM.top + 0.01, 0], [1.4, 0.07, 1.2]), ROOF),
  );
  for (const d of RM.axles)
    for (const side of [-1, 1]) trim.push(...wheel(RM.half - d, side, RM.wide));
  trim.push(coloured(block([0, FLOOR, 0], [RM.length - 1.2, 0.16, RM.wide * 1.7]), BLACK));
  for (const side of [-1, 1])
    trim.push(
      coloured(block([RM.half - 0.28, 2.15, side * (RM.wide + 0.08)], [0.1, 0.42, 0.18]), BLACK),
    );
  return {
    paint: mergeGeometries(paint),
    glass: mergeGeometries(glass),
    trim: mergeGeometries(trim),
    lamps: mergeGeometries(lamps),
    beams: beam(RM.half),
  };
}
