// The skin of a bus or tram: a rounded outline seen from above, drawn in towards the roof and
// leaning back at the front and the rear. Glass and trim are patches laid on it.
// Metres, Y up, +X forward, +Z to the right.
import * as THREE from "three";
import { toCreasedNormals } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { valueAt, type Line } from "./vehicleModels";

interface Shape {
  half: number; // half the length
  wide: number; // half the width
  corner: { front: number; back: number };
  /** How far the skin draws in at each height, all round and further at the front and the back. */
  inset: Line;
  frontRake: Line;
  backRake: Line;
  /** Where the body bends, if patches only have to follow it there. Without it they are finer. */
  heights?: number[];
}

function faces(list: number[]): THREE.BufferGeometry {
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(list), 3));
  return toCreasedNormals(g, 0.7);
}
export const level = (from: number, to: number, y: number): Line => [
  [from, y],
  [to, y],
];

export function createShell({ half, wide, corner, inset, frontRake, backRake, heights }: Shape) {
  /** The outline seen from above, from the middle of the front round by the driver's side. */
  const cut = heights ? 0.4 : 0.15;
  const outline = (() => {
    const points: { x: number; z: number; nx: number; nz: number; u: number }[] = [];
    const add = (x: number, z: number, nx: number, nz: number) => {
      const last = points[points.length - 1];
      // The front and back are cut into short stretches, so that patches bend where the shell does.
      const gap = last ? Math.abs(z - last.z) : 0;
      if (last && Math.abs(nx) > 0.99 && gap > cut + 0.05) {
        const step = (z - last.z) / Math.ceil(gap / cut);
        add(last.x, last.z + step, nx, nz);
        if (gap - Math.abs(step) > 1e-6) add(x, z, nx, nz);
        return;
      }
      const u = last ? last.u + Math.hypot(x - last.x, z - last.z) : 0;
      if (!last || u - last.u > 1e-6) points.push({ x, z, nx, nz, u });
    };
    const arc = (x: number, z: number, r: number, from: number) => {
      const steps = heights ? 4 : 8;
      for (let k = 0; k <= steps; k++) {
        const a = from + (k / steps) * (Math.PI / 2);
        add(x + Math.cos(a) * r, z + Math.sin(a) * r, Math.cos(a), Math.sin(a));
      }
    };
    const { front, back } = corner;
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
    const flat = wide - corner.front + (corner.front * Math.PI) / 2;
    return flat + d - corner.front;
  };
  /** ...and on the kerb side, counted on past the back. */
  const nearside = (d: number) => ROUND - offside(d);
  /** Across the back, from +1 at the driver's side to -1 at the kerb. */
  const across = (side: number) => ROUND / 2 - side * (wide - corner.back);

  function skin(u: number, y: number, out: number): [number, number, number] {
    const at = Math.min(ROUND, Math.max(0, u));
    let i = 1;
    while (i < outline.length - 1 && (outline[i]?.u ?? 0) < at) i++;
    const a = outline[i - 1] as (typeof outline)[number];
    const b = outline[i] as (typeof outline)[number];
    const f = (at - a.u) / (b.u - a.u);
    const mix = (p: number, q: number) => p + (q - p) * f;
    const draw = out - valueAt(inset, y);
    let x = mix(a.x, b.x);
    const near = (d: number) => Math.min(1, Math.max(0, 1 - d / 1.6));
    x -= valueAt(frontRake, y) * near(half - x) - valueAt(backRake, y) * near(half + x);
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
      const ys = heights
        ? [lo, ...heights.map((y) => Math.min(hi, Math.max(lo, y))), hi]
        : Array.from({ length: 13 }, (_, k) => lo + ((hi - lo) * k) / 12);
      return ys.map((y) => skin(u, y, out));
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
  const strip = (from: number, to: number, lo: number, hi: number, out?: number) =>
    patch(level(from, to, lo), level(from, to, hi), out);
  /** The body itself between these heights, all round. */
  const hull = (levels: number[]): THREE.BufferGeometry => {
    const list: number[] = [];
    for (let i = 1; i < outline.length; i++) {
      const [u, v] = [outline[i - 1]?.u ?? 0, outline[i]?.u ?? 0];
      for (let k = 1; k < levels.length; k++) {
        const [lo, hi] = [levels[k - 1] as number, levels[k] as number];
        const [p, q, r, s] = [skin(u, lo, 0), skin(v, lo, 0), skin(v, hi, 0), skin(u, hi, 0)];
        list.push(...p, ...r, ...q, ...p, ...s, ...r);
      }
    }
    return faces(list);
  };
  /** The flat cap on top of it. */
  const cap = (y: number): THREE.BufferGeometry =>
    faces(
      outline
        .slice(1)
        .flatMap(({ u }, i) => [0, y, 0, ...skin(u, y, 0), ...skin(outline[i]?.u ?? 0, y, 0)]),
    );
  return { ROUND, offside, nearside, across, skin, patch, strip, hull, cap };
}
