// The people on the pavements: 14 characters from public/models/people.glb (made by
// tools/people/build_people.py), which the file holds standing with their arms held out. The
// game bends each of them into every frame of the walk once, as the streets load, so that
// walking costs no more than drawing a parked car. Metres, Y up, facing +X, right hand at +Z.
import * as THREE from "three";
import { STRIDE_FRAMES } from "@/game/people";

const PEOPLE_URL = "/models/people.glb";
/** Who wears a skirt: it has to stretch between the legs where trousers part. */
const SKIRTS = new Set([1, 4, 6, 8, 12]);
const HEM = 0.5;
const PEOPLE_SCALE = 1.2; // a little larger than life, as the cars are (CAR_SCALE)

/** One leg through the stride, from its heel landing: hip forward, knee bent, toe up (radians). */
const LEG: [number, number, number][] = [
  [0.42, 0.08, 0.28],
  [0.3, 0.18, 0],
  [0.05, 0.08, 0],
  [-0.17, 0.06, 0],
  [-0.36, 0.12, -0.35],
  [-0.3, 0.65, -0.75],
  [0.12, 0.95, -0.45],
  [0.42, 0.5, 0],
];
const HIP_Y = 0.92;
const KNEE_Y = 0.49;
const ANKLE_Y = 0.09;
const ARMS_OUT = 0.13; // how far from straight down the arms hang

const smooth = (x: number, from: number, to: number) => THREE.MathUtils.smoothstep(x, from, to);
const mix = THREE.MathUtils.lerp;

/** Where an arm starts and which way it points, measured from the hands and lower sleeves. */
function findArm(points: THREE.Vector3[]) {
  const reach = Math.max(...points.map((p) => Math.abs(p.z)));
  const arm = points.filter((p) => Math.abs(p.z) > reach * 0.6);
  const mean = (f: (p: THREE.Vector3) => number) => arm.reduce((n, p) => n + f(p), 0) / arm.length;
  const [x, y, z] = [mean((p) => p.x), mean((p) => p.y), mean((p) => Math.abs(p.z))];
  const spread = mean((p) => (Math.abs(p.z) - z) ** 2);
  const slope = mean((p) => (Math.abs(p.z) - z) * (p.y - y)) / spread;
  const out = 0.088 * Math.max(...points.map((p) => p.y));
  const shoulder = new THREE.Vector3(x, y + slope * (out - z), out);
  return { shoulder, dir: new THREE.Vector3(0, slope, 1).normalize(), reach };
}

/** Bends one standing person into a frame of the walk; frame STRIDE_FRAMES is standing still. */
export function poseWalker(rest: THREE.BufferGeometry, who: number, frame: number) {
  const at = rest.getAttribute("position");
  const facing = rest.getAttribute("normal");
  const points = Array.from({ length: at.count }, (_, i) =>
    new THREE.Vector3().fromBufferAttribute(at, i),
  );
  const { shoulder, dir, reach } = findArm(points);
  const armLength = (reach - shoulder.z) / dir.z;
  const drop = Math.atan2(dir.z, -dir.y) - ARMS_OUT;
  const elbowY = shoulder.y - armLength * 0.5;

  const feet = points.filter((p) => p.y < 0.14).map((p) => p.z);
  const between = (Math.min(...feet) + Math.max(...feet)) / 2; // not everyone stands dead centre

  const walking = frame < STRIDE_FRAMES;
  const half = STRIDE_FRAMES / 2;
  const leg = (k: number) => (walking ? LEG[k % STRIDE_FRAMES]! : [0, 0, 0]);
  const [left, right] = [leg(frame), leg(frame + half)];
  const swing = walking ? 0.36 * Math.cos((2 * Math.PI * frame) / STRIDE_FRAMES) : 0;

  const position = new Float32Array(at.count * 3);
  const normal = new Float32Array(at.count * 3);
  const n = new THREE.Vector3();
  let lowest = Infinity;
  points.forEach((p, i) => {
    n.fromBufferAttribute(facing, i);
    /** Turns the point towards +X about a joint, positive for a hanging limb swinging forward. */
    const turn = (x: number, y: number, angle: number) => {
      const [c, s] = [Math.cos(angle), Math.sin(angle)];
      [p.x, p.y] = [x + (p.x - x) * c - (p.y - y) * s, y + (p.x - x) * s + (p.y - y) * c];
      [n.x, n.y] = [n.x * c - n.y * s, n.x * s + n.y * c];
    };
    const side = Math.sign(p.z) || 1;
    const [dy, dz] = [p.y - shoulder.y, Math.abs(p.z) - shoulder.z];
    const along = dy * dir.y + dz * dir.z;
    const off = Math.hypot(p.x - shoulder.x, dy * dir.z - dz * dir.y);
    const sleeve = mix(0.1, 0.16, smooth(reach, 0.57, 0.64)); // the men's jackets have wide ones
    const arm =
      Math.abs(p.z) > reach * 0.65
        ? 1
        : smooth(along, -0.05, 0.08) * (1 - smooth(off, sleeve, sleeve + 0.04));

    // Legs: how much of the left and right one a point follows, and then joint by joint.
    const skirt = SKIRTS.has(who);
    const apart = skirt
      ? mix(0.02, 0.14, smooth(p.y, HEM - 0.1, HEM))
      : mix(0.02, 0.12, smooth(p.y, 0.74, 0.95));
    const r = smooth(p.z - between, -apart, apart);
    const [hip, knee, foot] = [0, 1, 2].map((k) => mix(left[k]!, right[k]!, r)) as [
      number,
      number,
      number,
    ];
    const { y } = p;
    const body = 1 - arm; // a hand beside the hip is no part of the leg
    turn(-0.02, ANKLE_Y, (foot - hip + knee) * (1 - smooth(y, 0.05, 0.14)) * body);
    turn(0, KNEE_Y, -knee * (1 - smooth(y, KNEE_Y - 0.07, KNEE_Y + 0.07)) * body);
    turn(0, HIP_Y, hip * (1 - smooth(y, HIP_Y - 0.12, HIP_Y + 0.1)) * body);

    if (arm > 0) {
      const a = side * drop * arm;
      const [c, s] = [Math.cos(a), Math.sin(a)];
      const [py, pz] = [p.y - shoulder.y, p.z - side * shoulder.z];
      p.y = shoulder.y + py * c - pz * s;
      p.z = side * shoulder.z + py * s + pz * c;
      [n.y, n.z] = [n.y * c - n.z * s, n.y * s + n.z * c];
      const bend = walking ? 0.35 : 0.12;
      turn(shoulder.x, elbowY, bend * smooth(-p.y, -elbowY - 0.07, -elbowY + 0.07) * arm);
      turn(shoulder.x, shoulder.y, side * swing * arm);
    }
    p.toArray(position, i * 3);
    n.toArray(normal, i * 3);
    lowest = Math.min(lowest, p.y);
  });
  for (let i = 1; i < position.length; i += 3) position[i]! -= lowest; // the lower foot on the ground

  const out = new THREE.BufferGeometry();
  out.setIndex(rest.index);
  out.setAttribute("uv", rest.getAttribute("uv"));
  out.setAttribute("position", new THREE.BufferAttribute(position, 3));
  out.setAttribute("normal", new THREE.BufferAttribute(normal, 3));
  return out;
}

/** Every person in every frame, as [person][frame], and the picture they all share. */
export async function loadWalkers() {
  const { GLTFLoader } = await import("three/examples/jsm/loaders/GLTFLoader.js");
  const { MeshoptDecoder } = await import("three/examples/jsm/libs/meshopt_decoder.module.js");
  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(PEOPLE_URL);
  gltf.scene.updateMatrixWorld(true);
  const meshes: THREE.Mesh[] = [];
  gltf.scene.traverse((o) => {
    if ((o as THREE.Mesh).isMesh) meshes.push(o as THREE.Mesh);
  });
  const people = meshes.map((mesh, who) => {
    // The file packs positions into small whole numbers, which cannot hold metres.
    const rest = new THREE.BufferGeometry().setIndex(mesh.geometry.index);
    rest.setAttribute("uv", mesh.geometry.getAttribute("uv"));
    for (const name of ["position", "normal"]) {
      const from = mesh.geometry.getAttribute(name);
      const to = new THREE.BufferAttribute(new Float32Array(from.count * 3), 3);
      for (let i = 0; i < from.count; i++) to.setXYZ(i, from.getX(i), from.getY(i), from.getZ(i));
      rest.setAttribute(name, to);
    }
    rest.applyMatrix4(mesh.matrixWorld);
    return Array.from({ length: STRIDE_FRAMES + 1 }, (_, f) =>
      poseWalker(rest, who, f).scale(PEOPLE_SCALE, PEOPLE_SCALE, PEOPLE_SCALE),
    );
  });
  return { people, picture: (meshes[0]!.material as THREE.MeshStandardMaterial).map! };
}
