// A light-up ribbon bow: gold mesh loops and tails covered in warm white bulbs, with a glow
// round it after dark. Built one metre wide, its back at z = 0 and facing +z.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";

type P2 = [number, number];

export interface Bow {
  object: THREE.Group;
  /** 0 by day, 1 at night: the bulbs come on. */
  setDarkness: (d: number) => void;
}

/** Outlines of the right-hand half; the left is its mirror image. Drawn anticlockwise. */
const LOOP: P2[] = [
  [0.03, -0.05],
  [0.2, -0.12],
  [0.46, -0.17],
  [0.5, -0.12],
  [0.48, 0.12],
  [0.5, 0.33],
  [0.45, 0.38],
  [0.2, 0.2],
  [0.03, 0.05],
];
const TAIL: P2[] = [
  [0, 0],
  [0.12, -0.24],
  [0.17, -0.43],
  [0.27, -0.38],
  [0.4, -0.4],
  [0.26, -0.18],
  [0.08, 0.02],
];
const LOOP_DEEP = 0.1;
const TAIL_DEEP = 0.04;
const BULB = 0.013;

const shapeOf = (ring: P2[]) => new THREE.Shape(ring.map(([x, y]) => new THREE.Vector2(x, y)));

const slab = (ring: P2[], deep: number) =>
  new THREE.ExtrudeGeometry(shapeOf(ring), {
    depth: deep - 0.03,
    bevelThickness: 0.015,
    bevelSize: 0.012,
    bevelSegments: 1,
  }).translate(0, 0, 0.015);

function isInside([x, y]: P2, ring: P2[]): boolean {
  let inside = false;
  ring.forEach(([ax, ay], i) => {
    const [bx, by] = ring[(i + 1) % ring.length] as P2;
    if (ay > y !== by > y && x < ((bx - ax) * (y - ay)) / (by - ay) + ax) inside = !inside;
  });
  return inside;
}

/** Bulbs along the edge of a ribbon and in staggered rows across it. */
function bulbsOn(ring: P2[], gap: number): P2[] {
  const out: P2[] = [];
  ring.forEach(([ax, ay], i) => {
    const [bx, by] = ring[(i + 1) % ring.length] as P2;
    const n = Math.max(1, Math.round(Math.hypot(bx - ax, by - ay) / gap));
    for (let k = 0; k < n; k++) out.push([ax + ((bx - ax) * k) / n, ay + ((by - ay) * k) / n]);
  });
  const edge = [...out];
  for (let row = 0, y = -0.45; y < 0.4; y += gap, row++)
    for (let x = row % 2 ? gap / 2 : 0; x < 0.5; x += gap)
      if (
        isInside([x, y], ring) &&
        edge.every(([ex, ey]) => Math.hypot(ex - x, ey - y) > gap * 0.6)
      )
        out.push([x, y]);
  return out;
}

/** A disc of light, bright in the middle and fading softly to black, which adds nothing. */
function lightDisc(
  radius: number,
  power: number,
  steps: number,
  rings: number,
): THREE.BufferGeometry {
  const g = new THREE.RingGeometry(0, radius, steps, rings);
  const at = g.getAttribute("position");
  const colours = new Float32Array(at.count * 3);
  for (let i = 0; i < at.count; i++) {
    const v = power * Math.max(0, 1 - Math.hypot(at.getX(i), at.getY(i)) / radius) ** 2;
    colours.set([v, v * 0.6, v * 0.2], i * 3);
  }
  g.setAttribute("color", new THREE.BufferAttribute(colours, 3));
  return g;
}

const DAY_BULB = new THREE.Color("#ffedbd");
const NIGHT_BULB = new THREE.Color("#fff4cc");

export function buildBow(): Bow {
  const right = [slab(LOOP, LOOP_DEEP), slab(TAIL, TAIL_DEEP)];
  // Turning a part round its upright axis mirrors it; it is then moved back in front of the wall.
  const left = [LOOP_DEEP, TAIL_DEEP].map((deep, i) =>
    (right[i] as THREE.BufferGeometry).clone().rotateY(Math.PI).translate(0, 0, deep),
  );
  const knot = new THREE.SphereGeometry(0.075, 10, 7).scale(1, 1.15, 0.8).translate(0, 0, 0.08);
  const flat = [...right, ...left, knot].map((g) => (g.index ? g.toNonIndexed() : g));

  const bulbs: [number, number, number][] = [
    [0, 0.04, 0.145],
    [0, -0.04, 0.145],
  ];
  for (const [ring, deep] of [
    [LOOP, LOOP_DEEP],
    [TAIL, TAIL_DEEP],
  ] as [P2[], number][])
    for (const [x, y] of bulbsOn(ring, 0.062)) bulbs.push([x, y, deep], [-x, y, deep]);

  const ribbon = new THREE.MeshLambertMaterial({ color: 0xc79a4b, emissive: 0xc87418 });
  const bulb = new THREE.MeshBasicMaterial();
  const glow = new THREE.MeshBasicMaterial({
    vertexColors: true,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });
  const halo = new THREE.Mesh(
    mergeGeometries([
      lightDisc(1.3, 0.42, 28, 6).translate(0, 0, 0.135), // clear of the door beside it, or it shows in patches
      ...bulbs.map((at) => lightDisc(0.045, 0.2, 8, 1).translate(at[0], at[1], at[2] + 0.02)),
    ]),
    glow,
  );
  const object = new THREE.Group();
  object.add(
    new THREE.Mesh(mergeGeometries(flat), ribbon),
    new THREE.Mesh(
      mergeGeometries(bulbs.map((at) => new THREE.OctahedronGeometry(BULB).translate(...at))),
      bulb,
    ),
    halo,
  );
  return {
    object,
    setDarkness(d) {
      ribbon.emissiveIntensity = 0.05 * d;
      bulb.color.lerpColors(DAY_BULB, NIGHT_BULB, d);
      glow.opacity = d;
      halo.visible = d > 0;
    },
  };
}
