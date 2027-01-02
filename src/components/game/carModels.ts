// The cars of src/game/carFleet.ts, read from public/models/cars.glb (tools/cars/build.mjs). Each is
// one mesh with one texture, which leaves the painted panels grey and marks them in its alpha. Number
// plates and lamps are added here, because plates differ by city and lamps only show after dark.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { CAR_KINDS, CAR_SCALE } from "@/game/carFleet";
import { PLATE, beam, fade, grown, numberPlates, type Model } from "./vehicleModels";

const MODEL_URL = "/models/cars.glb";

type V3 = [x: number, y: number, z: number];
/** Where the middles of the plates and the lamps on one side are; build.mjs finds them. */
interface Spots {
  front: V3;
  rear: V3;
  head: V3;
  tail: V3;
}

/** The plates take their colours from a row of plain squares in the corner of each texture. */
const SWATCHES = [[PLATE.front, PLATE.slovak], [PLATE.rear], [PLATE.blue], [PLATE.ink]];
const swatch = (colour: string): [number, number] => [
  (400 + 32 * SWATCHES.findIndex((c) => c.includes(colour))) / 512,
  624 / 640,
];

function plates({ front, rear }: Spots): THREE.BufferGeometry {
  const parts = numberPlates([front[0] + 0.012, front[1]], [rear[0] - 0.012, rear[1]]);
  return mergeGeometries(
    parts.map(([colour, g]) => {
      const uv = g.getAttribute("uv");
      for (let i = 0; i < uv.count; i++) uv.setXY(i, ...swatch(colour));
      return g;
    }),
  );
}

/** The light on the road ahead, and a glow on each lamp. */
function lights({ front, head, tail }: Spots): THREE.BufferGeometry {
  const lamp = ([x, y, z]: V3, out: number, r: number, colour: V3) =>
    [z, -z].map((side) =>
      fade(
        new THREE.CircleGeometry(r, 12)
          .rotateY(Math.PI / 2)
          .rotateZ(out * 0.5) // leant back, to be seen from above
          .translate(x + out * 0.08, y, side),
        ...colour,
      ),
    );
  return mergeGeometries([
    beam(front[0]),
    ...lamp(head, 1, 0.3, [1, 0.95, 0.8]),
    ...lamp(tail, -1, 0.22, [0.9, 0.05, 0.04]),
  ]);
}

/** The mesh of a node in plain metres: the file packs its numbers small. */
function unpacked(mesh: THREE.Mesh): THREE.BufferGeometry {
  const out = new THREE.BufferGeometry();
  for (const [name, size] of [
    ["position", 3],
    ["normal", 3],
    ["uv", 2],
  ] as const) {
    const from = mesh.geometry.getAttribute(name);
    const to = new THREE.BufferAttribute(new Float32Array(from.count * size), size);
    for (let i = 0; i < from.count; i++)
      for (let k = 0; k < size; k++) to.setComponent(i, k, from.getComponent(i, k));
    out.setAttribute(name, to);
  }
  out.setIndex(mesh.geometry.getIndex());
  return out.applyMatrix4(mesh.matrixWorld);
}

export interface CarModels {
  id: string;
  road: Model & Required<Pick<Model, "skin">>;
  /** The same with fewer triangles and no lights, for car parks; only for kinds that park. */
  lot: Model | null;
}

export async function loadCars(url = MODEL_URL): Promise<CarModels[]> {
  const { scene } = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(url);
  scene.updateMatrixWorld(true);
  return CAR_KINDS.map(({ id, roadOnly }) => {
    const near = scene.getObjectByName(id) as THREE.Mesh;
    const spots = near.userData as Spots;
    const { map } = near.material as THREE.MeshStandardMaterial;
    if (!map) throw new Error(`${id} has no texture`);
    const skin = (mesh: THREE.Mesh) => ({
      geometry: mergeGeometries([unpacked(mesh), plates(spots)]),
      map,
    });
    const far = roadOnly ? null : (scene.getObjectByName(`${id}-lot`) as THREE.Mesh);
    const road = { skin: skin(near), beams: lights(spots) };
    grown(road, CAR_SCALE);
    return { id, road, lot: far && grown({ skin: skin(far) }, CAR_SCALE) };
  });
}
