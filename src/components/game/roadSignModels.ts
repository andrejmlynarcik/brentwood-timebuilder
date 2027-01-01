// Loads the road signs of public/models/roadsigns.glb (tools/blender/roadsigns/build_roadsigns.py),
// one mesh for each kind, ready to be copied by vehicleLayer.ts.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";

/** The file keeps its numbers as small whole ones, which cannot be moved or scaled as they are. */
function asFloats(a: THREE.BufferAttribute | THREE.InterleavedBufferAttribute) {
  const out = new THREE.Float32BufferAttribute(new Float32Array(a.count * 3), 3);
  for (let i = 0; i < a.count; i++) out.setXYZ(i, a.getX(i), a.getY(i), a.getZ(i));
  return out;
}

export async function loadRoadSigns(scale: number): Promise<THREE.Mesh[]> {
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const { scene } = await loader.loadAsync("/models/roadsigns.glb");
  scene.scale.setScalar(scale);
  scene.updateMatrixWorld(true);
  const out: THREE.Mesh[] = [];
  scene.traverse((o) => {
    if (!(o instanceof THREE.Mesh)) return;
    const g = o.geometry as THREE.BufferGeometry;
    for (const name of ["position", "normal"]) g.setAttribute(name, asFloats(g.getAttribute(name)));
    g.applyMatrix4(o.matrixWorld);
    out.push(o);
  });
  return out;
}
