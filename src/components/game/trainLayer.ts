// Draws the Elizabeth line trains with three.js, sharing MapLibre's WebGL context. The model is
// public/models/class345.glb (tools/blender/build_class345.py); movement is src/game/trains.ts.
import type { CustomLayerInterface, Map as MlMap, MercatorCoordinate as MC } from "maplibre-gl";
import type { InstancedMesh, Matrix4, Mesh, MeshStandardMaterial, WebGLRenderer } from "three";
import { hourOf } from "@/game/daylight";
import type { LL } from "@/game/traffic";
import {
  carPoses,
  createRailway,
  parkTrains,
  setTrainLand,
  setTrains,
  stepRailway,
  type CarPose,
  type RailwayData,
} from "@/game/trains";

type MercatorCtor = { fromLngLat: (ll: [number, number], alt?: number) => MC };

const MODEL_URL = "/models/class345.glb";
const FRAME_MS = 33;
const MAX_CARS = 60; // of one kind; four trains need 28 middle cars

export interface TrainLife {
  stop: () => void;
  /** 0 by day, 1 at night: carriage windows light up. */
  setDarkness: (d: number) => void;
  /** How many trains the player runs. */
  setFleet: (n: number) => void;
  /** Lets the trains run on land that has just been opened. */
  refresh: () => void;
}

/** Resolves to null when the map was closed while the model was loading. */
export async function addTrains(
  map: MlMap,
  Mercator: MercatorCtor,
  data: RailwayData,
  before: string,
  getClock: () => number,
  cancelled: () => boolean,
  /** Only the parts of a train on open land are drawn. */
  isOpen: (c: LL) => boolean,
): Promise<TrainLife | null> {
  const hour = () => hourOf(getClock());
  const rail = createRailway(data);
  setTrainLand(rail, isOpen);
  const THREE = await import("three");
  const { GLTFLoader } = await import("three/examples/jsm/loaders/GLTFLoader.js");
  const { MeshoptDecoder } = await import("three/examples/jsm/libs/meshopt_decoder.module.js");
  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(MODEL_URL);
  if (cancelled()) return null;

  const scene = new THREE.Scene();
  // Same light as the hand-made buildings, so trains sit in the same scene.
  const skyLight = new THREE.HemisphereLight(0xfff8ec, 0x8a8170, 2.2);
  const sun = new THREE.DirectionalLight(0xffffff, 1.6);
  sun.position.set(-0.6, 1, 0.8);
  scene.add(skyLight, sun);

  const origin = data.stations[1]?.down[0] ?? data.down[0] ?? [0, 0];
  const o = Mercator.fromLngLat(origin, 0);
  const s = o.meterInMercatorCoordinateUnits();
  // glTF is Y-up with -Z north; mercator is Z-up with +Y south.
  const base = new THREE.Matrix4()
    .makeTranslation(o.x, o.y, o.z ?? 0)
    .scale(new THREE.Vector3(s, -s, s))
    .multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2));

  // One instanced mesh per car kind and material, however many trains are out. The two cabs
  // share a shape but not their lamps: white and a lit display in front, red behind.
  const kinds: Record<CarPose["kind"], { mesh: InstancedMesh; local: Matrix4 }[]> = {
    front: [],
    rear: [],
    mid: [],
    panto: [],
  };
  const windows: MeshStandardMaterial[] = [];
  gltf.scene.updateMatrixWorld(true);
  for (const [kind, name] of [
    ["front", "cab"],
    ["rear", "cab"],
    ["mid", "mid"],
    ["panto", "panto"],
  ] as const) {
    gltf.scene.getObjectByName(name)?.traverse((node) => {
      const part = node as Mesh;
      if (!part.isMesh) return;
      const mat = (part.material as MeshStandardMaterial).clone();
      if (mat.name === "Lamp") {
        mat.color.set(kind === "rear" ? "#7a1410" : "#fff6cf");
        mat.emissive.set(kind === "rear" ? "#ff2a1f" : "#fff6cf");
      } else if (mat.name === "Display") {
        if (kind === "front") mat.emissive.set("#ff9a1f");
        else mat.color.set("#141416");
      } else if (mat.name === "Glass") {
        mat.emissive.set("#ffe9b0");
        mat.emissiveIntensity = 0;
        windows.push(mat);
      }
      const mesh = new THREE.InstancedMesh(part.geometry, mat, MAX_CARS);
      mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      mesh.frustumCulled = false;
      mesh.count = 0;
      scene.add(mesh);
      kinds[kind].push({ mesh, local: part.matrixWorld.clone() });
    });
  }

  const at = new THREE.Matrix4();
  const full = new THREE.Matrix4();
  /** Places every car and says whether any of them is in view. */
  const place = (): boolean => {
    const counts = { front: 0, rear: 0, mid: 0, panto: 0 };
    const view = map.getBounds();
    let seen = false;
    for (const tr of rail.trains)
      for (const p of carPoses(rail, tr)) {
        const i = counts[p.kind];
        if (i >= MAX_CARS || !isOpen(p.c)) continue;
        counts[p.kind]++;
        seen ||= view.contains(p.c);
        const m = Mercator.fromLngLat(p.c, 0);
        // The model faces east; the rear cab looks back down the train.
        const turn = Math.atan2(p.uy, p.ux) + (p.kind === "rear" ? Math.PI : 0);
        at.makeRotationY(turn).setPosition((m.x - o.x) / s, 0, (m.y - o.y) / s);
        for (const { mesh, local } of kinds[p.kind])
          mesh.setMatrixAt(i, full.multiplyMatrices(at, local));
      }
    for (const kind of Object.keys(kinds) as CarPose["kind"][])
      for (const { mesh } of kinds[kind]) {
        mesh.count = counts[kind];
        mesh.instanceMatrix.needsUpdate = true;
      }
    return seen;
  };

  const camera = new THREE.Camera();
  const mvp = new THREE.Matrix4();
  let renderer: WebGLRenderer | null = null;
  const layer: CustomLayerInterface = {
    id: "trains",
    type: "custom",
    renderingMode: "3d",
    onAdd(_map, gl) {
      renderer = new THREE.WebGLRenderer({ canvas: map.getCanvas(), context: gl, antialias: true });
      renderer.autoClear = false;
    },
    onRemove() {
      renderer?.dispose();
      renderer = null;
    },
    render(_gl, args) {
      if (!renderer || !rail.trains.length) return;
      mvp.fromArray(args.defaultProjectionData.mainMatrix as unknown as number[]);
      camera.projectionMatrix.copy(mvp).multiply(base);
      renderer.resetState();
      renderer.render(scene, camera);
    },
  };

  let raf = 0;
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  // People who ask for reduced motion see trains standing at the platforms.
  if (!still) {
    let last = performance.now();
    let drawn = 0;
    let seen = false;
    const tick = (now: number) => {
      raf = requestAnimationFrame(tick);
      const dt = Math.min(0.1, (now - last) / 1000);
      last = now;
      if (document.hidden) return;
      stepRailway(rail, dt, hour());
      if (now - drawn < FRAME_MS) return;
      drawn = now;
      // One more repaint after the last car leaves the view, so none is left behind.
      const was = seen;
      seen = place();
      if (seen || was) map.triggerRepaint();
    };
    raf = requestAnimationFrame(tick);
  }
  map.addLayer(layer, before);

  return {
    stop: () => cancelAnimationFrame(raf),
    setFleet(n) {
      setTrains(rail, n, hour());
      if (still) parkTrains(rail);
      place();
      map.triggerRepaint();
    },
    refresh() {
      setTrainLand(rail, isOpen);
      if (still) parkTrains(rail);
    },
    setDarkness(d) {
      skyLight.intensity = 2.2 * (1 - 0.72 * d);
      sun.intensity = 1.6 * (1 - d);
      for (const w of windows) w.emissiveIntensity = 0.9 * d;
      map.triggerRepaint();
    },
  };
}
