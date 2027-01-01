// Reads the downloaded car packs and cuts them into single cars, each lying along +X, in metres.
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { getBounds } from "@gltf-transform/functions";

const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);

/** Groups of meshes whose footprints overlap: one group is one car. */
export async function carsIn(file, skip) {
  const doc = await io.read(file);
  const nodes = doc
    .getRoot()
    .listNodes()
    .filter((n) => n.getMesh() && !skip?.test(n.getName()));
  const boxes = nodes.map(getBounds);
  const parent = nodes.map((_, i) => i);
  const find = (i) => (parent[i] === i ? i : (parent[i] = find(parent[i])));
  const GAP = 0.03;
  for (let i = 0; i < nodes.length; i++)
    for (let j = 0; j < i; j++)
      if (
        [0, 2].every(
          (k) => boxes[i].min[k] + GAP < boxes[j].max[k] && boxes[j].min[k] + GAP < boxes[i].max[k],
        )
      )
        parent[find(i)] = find(j);
  const groups = new Map();
  nodes.forEach((n, i) => groups.set(find(i), [...(groups.get(find(i)) ?? []), n]));
  return [...groups.values()];
}

/** Triangle soup of one car by material, in world space. */
export function soup(nodes) {
  const parts = new Map();
  for (const node of nodes) {
    const m = node.getWorldMatrix();
    for (const prim of node.getMesh().listPrimitives()) {
      const [pos, nor, uv] = ["POSITION", "NORMAL", "TEXCOORD_0"].map((a) => prim.getAttribute(a));
      const idx = prim.getIndices();
      const n = idx ? idx.getCount() : pos.getCount();
      const mat = prim.getMaterial();
      let part = parts.get(mat);
      if (!part) parts.set(mat, (part = { mat, p: [], n: [], uv: [] }));
      for (let i = 0; i < n; i++) {
        const k = idx ? idx.getScalar(i) : i;
        const [x, y, z] = pos.getElement(k, []);
        part.p.push(
          m[0] * x + m[4] * y + m[8] * z + m[12],
          m[1] * x + m[5] * y + m[9] * z + m[13],
          m[2] * x + m[6] * y + m[10] * z + m[14],
        );
        const [a, b, c] = nor.getElement(k, []);
        const v = [
          m[0] * a + m[4] * b + m[8] * c,
          m[1] * a + m[5] * b + m[9] * c,
          m[2] * a + m[6] * b + m[10] * c,
        ];
        const l = Math.hypot(...v) || 1;
        part.n.push(v[0] / l, v[1] / l, v[2] / l);
        part.uv.push(...(uv ? uv.getElement(k, []) : [0, 0]));
      }
    }
  }
  return [...parts.values()];
}

/** Turns a car to lie along X with its nose at +X, centred, on the ground, at its real length. */
export function straighten(parts, length, flip) {
  const pts = parts.flatMap((s) => {
    const out = [];
    for (let i = 0; i < s.p.length; i += 3) out.push([s.p[i], s.p[i + 2]]);
    return out;
  });
  const span = (a) => {
    const [c, s] = [Math.cos(a), Math.sin(a)];
    let [x0, x1, z0, z1] = [Infinity, -Infinity, Infinity, -Infinity];
    for (const [x, z] of pts) {
      const [u, w] = [c * x - s * z, s * x + c * z];
      x0 = Math.min(x0, u);
      x1 = Math.max(x1, u);
      z0 = Math.min(z0, w);
      z1 = Math.max(z1, w);
    }
    return { x0, x1, z0, z1, area: (x1 - x0) * (z1 - z0) };
  };
  let best = 0;
  for (let d = 0; d < 90; d += 0.5)
    if (span((d * Math.PI) / 180).area < span(best).area - 1e-6) best = (d * Math.PI) / 180;
  let box = span(best);
  if (box.x1 - box.x0 < box.z1 - box.z0) best += Math.PI / 2;
  if (flip) best += Math.PI;
  box = span(best);
  const [c, s] = [Math.cos(best), Math.sin(best)];
  let floor = Infinity;
  for (const q of parts) for (let i = 1; i < q.p.length; i += 3) floor = Math.min(floor, q.p[i]);
  const k = length ? length / (box.x1 - box.x0) : 1;
  for (const q of parts)
    for (let i = 0; i < q.p.length; i += 3) {
      const [x, z, a, b] = [q.p[i], q.p[i + 2], q.n[i], q.n[i + 2]];
      q.p[i] = (c * x - s * z - (box.x0 + box.x1) / 2) * k;
      q.p[i + 1] = (q.p[i + 1] - floor) * k;
      q.p[i + 2] = (s * x + c * z - (box.z0 + box.z1) / 2) * k;
      q.n[i] = c * a - s * b;
      q.n[i + 2] = s * a + c * b;
    }
}
