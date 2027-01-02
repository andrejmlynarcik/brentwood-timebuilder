// Turns one car's triangles into a light mesh with a single texture. The texture's alpha says how
// much of a spot takes the colour of each copy: 1 is none and 0.5 is all of it, never less, so that
// no image decoder drops what is under it.
import sharp from "sharp";
import { MeshoptSimplifier } from "meshoptimizer";

const MAIN = 384; // the biggest texture of a car; the others get a cell in the strip under it
const CELL = 96;
export const ATLAS = [MAIN, MAIN + CELL];
const DARK_GLASS = [29, 38, 46];
/** White, yellow, blue and black, in the order of SWATCHES in carModels.ts. */
const PLATES = [
  [247, 247, 242],
  [245, 197, 24],
  [26, 79, 163],
  [22, 24, 26],
];
const lin = (v) => ((v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
const srgb = (v) => 255 * (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055);

/** Hue in degrees, and saturation and brightness from 0 to 1. */
const hsv = (r, g, b) => {
  const max = Math.max(r, g, b);
  const c = max - Math.min(r, g, b);
  let h = 0;
  if (c) h = max === r ? (g - b) / c : max === g ? 2 + (b - r) / c : 4 + (r - g) / c;
  return [(h * 60 + 360) % 360, max ? c / max : 0, max / 255];
};
const smooth = (a, b, x) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

/**
 * Greys out what has the colour of the paint and marks it in alpha. Shiny panels are drawn paler
 * where they catch the light, so the hue decides and not the exact colour. White paint is whatever
 * is bright and has no colour.
 */
function markPaint(px, n, { hex, faint }) {
  const [want, colourful] = hsv(...[1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)));
  const marks = new Float32Array(n);
  const near = new Float32Array(n);
  const bright = [];
  for (let i = 0; i < n; i++) {
    const [h, s, v] = hsv(px[i * 4], px[i * 4 + 1], px[i * 4 + 2]);
    const off = Math.abs(((h - want + 540) % 360) - 180);
    const seen = smooth(0.06, 0.14, v);
    near[i] = colourful ? (1 - smooth(18, 30, off)) * seen : 1 - smooth(0.1, 0.2, s);
    marks[i] =
      near[i] *
      (colourful ? smooth(faint ? 0.02 : 0.1, faint ? 0.1 : 0.3, s) : smooth(0.2, 0.4, v));
    if (marks[i] > 0.8) bright.push(lin(v * 255));
  }
  // What most of the panels look like in full light shows the new paint as it is.
  const ref = bright.sort((a, b) => a - b)[Math.floor(bright.length * 0.7)] ?? 1;
  for (let i = 0; i < n; i++) {
    const v = lin(Math.max(px[i * 4], px[i * 4 + 1], px[i * 4 + 2]));
    const grey = srgb(Math.min(1, marks[i] > 0.01 ? v / ref : v));
    for (let k = 0; k < 3; k++)
      px[i * 4 + k] = Math.round(px[i * 4 + k] * (1 - near[i]) + grey * near[i]);
    px[i * 4 + 3] = Math.round(255 - 127 * marks[i]);
  }
}

export async function bake(parts, car) {
  const textured = new Map(); // texture: the parts that use it
  const flat = [];
  for (const q of parts) {
    const t = q.mat.getBaseColorTexture();
    if (t) textured.set(t, [...(textured.get(t) ?? []), q]);
    else flat.push(q);
  }
  const area = (q) => {
    let a = 0;
    for (let i = 0; i < q.p.length; i += 9) {
      const [u, v] = [0, 1, 2]
        .map((k) => q.p[i + 3 + k] - q.p[i + k])
        .reduce(
          (o, x, k) => [
            [...o[0], x],
            [...o[1], q.p[i + 6 + k] - q.p[i + k]],
          ],
          [[], []],
        );
      a += Math.hypot(
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
      );
    }
    return a;
  };
  const textures = [...textured].sort(
    (a, b) => b[1].reduce((s, q) => s + area(q), 0) - a[1].reduce((s, q) => s + area(q), 0),
  );
  const layers = [];
  const places = []; // part, and where its unit square lies in the atlas
  let cell = 0;
  const next = () => {
    if (cell >= MAIN / CELL - 1) throw new Error(`${car.id}: too many textures`);
    return [cell++ * CELL, MAIN];
  };
  for (const [k, [tex, users]] of textures.entries()) {
    const size = k === 0 ? MAIN : CELL;
    const [x, y] = k === 0 ? [0, 0] : next();
    // Windows are often holes in the texture: they become dark glass.
    // Windows are either holes in the texture or its only bare metal: both become dark glass.
    const img = sharp(tex.getImage()).flatten({
      background: { r: DARK_GLASS[0], g: DARK_GLASS[1], b: DARK_GLASS[2] },
    });
    const metal = users[0].mat.getMetallicRoughnessTexture();
    const px = await img.resize(size, size, { fit: "fill" }).ensureAlpha().raw().toBuffer();
    if (metal) {
      const m = await sharp(metal.getImage())
        .removeAlpha()
        .resize(size, size, { fit: "fill" })
        .raw()
        .toBuffer();
      for (let i = 0; i < size * size; i++)
        for (let c = 0; c < 3; c++)
          px[i * 4 + c] += ((DARK_GLASS[c] - px[i * 4 + c]) * m[i * 3 + 2]) / 255;
    }
    if (k === 0 && car.hide) {
      const [l, t, w, h] = car.hide.map((v) => Math.round(v * size));
      for (let r = t; r < t + h; r++)
        px.fill(Buffer.from([24, 26, 28, 255]), (r * size + l) * 4, (r * size + l + w) * 4);
    }
    if (k === 0 && car.paint?.hex) markPaint(px, size * size, car.paint);
    layers.push({ input: px, raw: { width: size, height: size, channels: 4 }, left: x, top: y });
    for (const q of users) places.push({ q, x, y, size });
  }
  {
    // The last cell holds plain colours, and in its bottom row those of the number plates.
    const [x0, y0] = [MAIN - CELL, MAIN];
    const SW = CELL / 4;
    PLATES.forEach((c, i) =>
      layers.push({
        input: Buffer.from(Array.from({ length: SW * SW }, () => [...c, 255]).flat()),
        raw: { width: SW, height: SW, channels: 4 },
        left: x0 + i * SW,
        top: y0 + 3 * SW,
      }),
    );
    flat.forEach((q, i) => {
      const f = q.mat.getBaseColorFactor();
      const glass = q.mat.getAlphaMode() === "BLEND";
      const rgb =
        glass || /glass/i.test(q.mat.getName())
          ? DARK_GLASS
          : f.slice(0, 3).map((v) => Math.round(srgb(v)));
      const painted = car.paint?.mat === q.mat.getName();
      const [x, y] = [x0 + (i % 4) * SW, y0 + Math.floor(i / 4) * SW];
      const c = painted ? [255, 255, 255, 128] : [...(car.swatch?.[q.mat.getName()] ?? rgb), 255];
      layers.push({
        input: Buffer.from(Array.from({ length: SW * SW }, () => c).flat()),
        raw: { width: SW, height: SW, channels: 4 },
        left: x,
        top: y,
      });
      places.push({ q, x, y, size: SW, flat: true });
    });
  }
  // Written straight into the atlas: sharp's own compositing would blend by alpha.
  const atlas = Buffer.alloc(ATLAS[0] * ATLAS[1] * 4, 60);
  for (const { input, raw, left, top } of layers)
    for (let r = 0; r < raw.height; r++)
      input.copy(
        atlas,
        ((top + r) * ATLAS[0] + left) * 4,
        r * raw.width * 4,
        (r + 1) * raw.width * 4,
      );

  const verts = new Map();
  const [p, n, uv, index] = [[], [], [], []];
  for (const { q, x, y, size, flat: isFlat } of places)
    for (let t = 0; t < q.uv.length; t += 6) {
      const shift = [0, 1].map((k) =>
        Math.floor(Math.min(q.uv[t + k], q.uv[t + 2 + k], q.uv[t + 4 + k]) + 1e-3),
      );
      for (let c = 0; c < 3; c++) {
        const edge = 0.75 / size;
        const at = (k) =>
          isFlat ? 0.5 : Math.min(1 - edge, Math.max(edge, q.uv[t + c * 2 + k] - shift[k]));
        const U = (x + at(0) * size) / ATLAS[0];
        const V = (y + at(1) * size) / ATLAS[1];
        const i = (t / 2 + c) * 3;
        const row = [...q.p.slice(i, i + 3), ...q.n.slice(i, i + 3), U, V];
        const key = row.map((v, k) => Math.round(v * (k < 3 ? 2000 : k < 6 ? 20 : 4000))).join();
        let id = verts.get(key);
        if (id === undefined) {
          verts.set(key, (id = verts.size));
          p.push(...row.slice(0, 3));
          n.push(...row.slice(3, 6));
          uv.push(U, V);
        }
        index.push(id);
      }
    }
  return {
    p: new Float32Array(p),
    n: new Float32Array(n),
    uv: new Float32Array(uv),
    index: new Uint32Array(index),
    atlas,
  };
}

/** The same mesh with about this many triangles. */
export async function lighter(mesh, triangles) {
  await MeshoptSimplifier.ready;
  MeshoptSimplifier.useExperimentalFeatures = true;
  const count = mesh.p.length / 3;
  const attrs = new Float32Array(count * 5);
  for (let i = 0; i < count; i++) {
    attrs.set(mesh.n.subarray(i * 3, i * 3 + 3), i * 5);
    attrs.set(mesh.uv.subarray(i * 2, i * 2 + 2), i * 5 + 3);
  }
  let index = mesh.index;
  if (index.length / 3 > triangles)
    [index] = MeshoptSimplifier.simplifyWithAttributes(
      index,
      mesh.p,
      3,
      attrs,
      5,
      [0.25, 0.25, 0.25, 1, 1],
      null,
      triangles * 3,
      0.2,
      ["Permissive", "Prune"],
    );
  const used = new Map();
  const out = new Uint32Array(index.length);
  index.forEach((v, i) => {
    if (!used.has(v)) used.set(v, used.size);
    out[i] = used.get(v);
  });
  const pick = (a, w) => {
    const o = new Float32Array(used.size * w);
    for (const [from, to] of used) o.set(a.subarray(from * w, from * w + w), to * w);
    return o;
  };
  return { p: pick(mesh.p, 3), n: pick(mesh.n, 3), uv: pick(mesh.uv, 2), index: out };
}
