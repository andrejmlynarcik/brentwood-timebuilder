// Makes public/models/cars.glb out of the downloaded car packs: see README.md.
// node tools/cars/build.mjs <folder with the packs>
import { Document, NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS, EXTTextureWebP } from "@gltf-transform/extensions";
import { meshopt } from "@gltf-transform/functions";
import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";
import sharp from "sharp";
import { CAR_KINDS } from "../../src/game/carFleet.ts";
import { ATLAS, bake, lighter } from "./atlas.mjs";
import { carsIn, soup, straighten } from "./packs.mjs";
import { SOURCES } from "./sources.mjs";

const NEAR = 2400; // triangles of a car on the road
const LOT = 700; // and of one in a car park, where hundreds stand

const folder = process.argv[2];
const packs = new Map();
const pack = async (file) => {
  if (!packs.has(file)) packs.set(file, await carsIn(`${folder}/${file}`, /Cylinder001/));
  return packs.get(file);
};

/** How far forward (dir 1) or back (-1) the body reaches at a height and a distance from the middle. */
function reach({ p, index }, dir, y, z) {
  let far = -Infinity;
  for (let i = 0; i < index.length; i += 3) {
    const [a, b, c] = [0, 1, 2].map((k) => p.subarray(index[i + k] * 3, index[i + k] * 3 + 3));
    const d = (b[2] - a[2]) * (c[1] - a[1]) - (c[2] - a[2]) * (b[1] - a[1]);
    if (!d) continue;
    const v = ((z - a[2]) * (c[1] - a[1]) - (c[2] - a[2]) * (y - a[1])) / d;
    const w = ((b[2] - a[2]) * (y - a[1]) - (z - a[2]) * (b[1] - a[1])) / d;
    if (v >= 0 && w >= 0 && v + w <= 1)
      far = Math.max(far, dir * (a[0] + v * (b[0] - a[0]) + w * (c[0] - a[0])));
  }
  return dir * far;
}

const doc = new Document();
const buffer = doc.createBuffer();
const scene = doc.createScene();
doc.createExtension(EXTTextureWebP).setRequired(true);
const accessor = (array, type) =>
  doc.createAccessor().setType(type).setArray(array).setBuffer(buffer);

for (const kind of CAR_KINDS) {
  const src = SOURCES[kind.id];
  const cars = await pack(src.file);
  let parts = soup(cars[src.car ?? 0]).filter((q) => !/int_mat/.test(q.mat.getName()));
  if (src.only) parts = parts.filter((q) => src.only.test(q.mat.getName()));
  straighten(parts, kind.length, src.turn ?? true);
  const mesh = await bake(parts, { id: kind.id, ...src });
  const image = await sharp(mesh.atlas, { raw: { width: ATLAS[0], height: ATLAS[1], channels: 4 } })
    .webp({ quality: 78, alphaQuality: 80, exact: true })
    .toBuffer();
  const material = doc
    .createMaterial(kind.id)
    .setRoughnessFactor(1)
    .setMetallicFactor(0)
    .setBaseColorTexture(doc.createTexture(kind.id).setMimeType("image/webp").setImage(image));
  const node = (name, m) => {
    const prim = doc
      .createPrimitive()
      .setAttribute("POSITION", accessor(m.p, "VEC3"))
      .setAttribute("NORMAL", accessor(m.n, "VEC3"))
      .setAttribute("TEXCOORD_0", accessor(m.uv, "VEC2"))
      .setIndices(accessor(m.index, "SCALAR"))
      .setMaterial(material);
    const made = doc.createNode(name).setMesh(doc.createMesh(name).addPrimitive(prim));
    scene.addChild(made);
    return made;
  };
  const near = await lighter(mesh, src.near ?? NEAR);
  // Where the number plates and lamps go: height, and for lamps the distance from the middle.
  const at = (dir, y, z) => [+reach(mesh, dir, y, z).toFixed(3), y, z];
  const { plates = [0.42, 0.85], head = [0.66, 0.62], tail = [0.85, 0.66] } = src;
  node(kind.id, near).setExtras({
    front: at(1, plates[0], 0.01),
    rear: at(-1, plates[1], 0.01),
    head: at(1, ...head),
    tail: at(-1, ...tail),
  });
  let lot = null;
  if (!kind.roadOnly) node(`${kind.id}-lot`, (lot = await lighter(mesh, src.lot ?? LOT)));
  console.log(
    kind.id,
    mesh.index.length / 3,
    near.index.length / 3,
    lot && lot.index.length / 3,
    image.length,
  );
}

await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]);
await doc.transform(meshopt({ encoder: MeshoptEncoder, level: "medium" }));
const io = new NodeIO()
  .registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ "meshopt.encoder": MeshoptEncoder, "meshopt.decoder": MeshoptDecoder });
const out = new URL("../../public/models/cars.glb", import.meta.url).pathname;
await io.write(out, doc);
