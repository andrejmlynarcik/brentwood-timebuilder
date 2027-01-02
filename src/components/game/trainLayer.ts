// Draws the trains with three.js, sharing MapLibre's WebGL context: the Elizabeth line with
// public/models/class345.glb (tools/blender/build_class345.py) and every Underground line with
// public/models/s7.glb (tools/blender/s7/); movement is src/game/trains.ts.
import type { CustomLayerInterface, Map as MlMap, MercatorCoordinate as MC } from "maplibre-gl";
import type {
  Group,
  InstancedMesh,
  Matrix4,
  Mesh,
  MeshStandardMaterial,
  WebGLRenderer,
} from "three";
import { hourOf } from "@/game/daylight";
import type { LL } from "@/game/traffic";
import { landInView } from "./groundView";
import { CITY } from "@/game/city";
import {
  S7,
  carPoses,
  createRailway,
  parkTrains,
  setTrainLand,
  setTrains,
  stepRailway,
  undergroundTrains,
  type CarPose,
  type Railway,
  type RailwayData,
} from "@/game/trains";

type MercatorCtor = { fromLngLat: (ll: [number, number], alt?: number) => MC };

/** Which mesh of the model each kind of car is, and which one stands in for it from far away. */
type Names = Record<CarPose["kind"], [near: string, far?: string]>;
const CLASS_345_MODEL: [url: string, names: Names] = [
  "/models/class345.glb",
  { front: ["cab"], rear: ["cab"], mid: ["mid"], panto: ["panto"] },
];
const S7_MODEL: [url: string, names: Names] = [
  "/models/s7.glb",
  {
    front: ["cab", "cabFar"],
    rear: ["cab", "cabFar"],
    mid: ["mid", "midFar"],
    panto: ["mid", "midFar"],
  },
];
const FAR_ZOOM = 16.3; // further out than this a whole car is a few dozen pixels long
const FRAME_MS = 33;
const MAX_CARS = 160; // of one kind; all of London's Underground trains have 140 middle cars
const VIEW_EDGE = 0.0006; // degrees past the edge of the view where cars are still drawn

export interface TrainLife {
  stop: () => void;
  /** 0 by day, 1 at night: carriage windows light up. */
  setDarkness: (d: number) => void;
  /** How many trains the player has bought. */
  setFleet: (n: number) => void;
  /** Lets the trains run on land that has just been opened. */
  refresh: () => void;
}

/** Resolves to null when the map was closed while the model was loading. */
export async function addTrains(
  map: MlMap,
  Mercator: MercatorCtor,
  data: RailwayData | undefined,
  underground: RailwayData[],
  before: string,
  getClock: () => number,
  cancelled: () => boolean,
  /** Only the parts of a train on open land are drawn. */
  isOpen: (c: LL) => boolean,
): Promise<TrainLife | null> {
  const hour = () => hourOf(getClock());
  const elizabeth = data && createRailway(data);
  const tubes = underground.map((line) => createRailway(line, S7));
  const rails = elizabeth ? [elizabeth, ...tubes] : tubes;
  for (const rail of rails) setTrainLand(rail, isOpen);
  const THREE = await import("three");
  const { GLTFLoader } = await import("three/examples/jsm/loaders/GLTFLoader.js");
  const { MeshoptDecoder } = await import("three/examples/jsm/libs/meshopt_decoder.module.js");
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const load = async (trains: Railway[], [url, names]: [string, Names]) =>
    trains.length ? [{ trains, names, root: (await loader.loadAsync(url)).scene }] : [];
  const models = (
    await Promise.all([load(elizabeth ? [elizabeth] : [], CLASS_345_MODEL), load(tubes, S7_MODEL)])
  ).flat();
  if (cancelled()) return null;

  const scene = new THREE.Scene();
  // Same light as the hand-made buildings, so trains sit in the same scene.
  const skyLight = new THREE.HemisphereLight(0xfff8ec, 0x8a8170, 2.2);
  const sun = new THREE.DirectionalLight(0xffffff, 1.6);
  sun.position.set(-0.6, 1, 0.8);
  scene.add(skyLight, sun);

  const first = data ?? underground[0];
  const origin = first?.stations[1]?.down[0] ?? first?.down[0] ?? [0, 0];
  const o = Mercator.fromLngLat(origin, 0);
  const s = o.meterInMercatorCoordinateUnits();
  // glTF is Y-up with -Z north; mercator is Z-up with +Y south.
  const base = new THREE.Matrix4()
    .makeTranslation(o.x, o.y, o.z ?? 0)
    .scale(new THREE.Vector3(s, -s, s))
    .multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2));

  // One instanced mesh per car kind and material, however many trains are out. The two cabs
  // share a shape but not their lamps: white and a lit display in front, red behind.
  type Kinds = Record<CarPose["kind"], { mesh: InstancedMesh; local: Matrix4 }[]>;
  const windows: MeshStandardMaterial[] = [];
  const kindsOf = (root: Group, names: Names, which: 0 | 1): Kinds => {
    const kinds: Kinds = { front: [], rear: [], mid: [], panto: [] };
    for (const kind of Object.keys(kinds) as CarPose["kind"][]) {
      const name = names[kind][which];
      const car = name && root.getObjectByName(name);
      if (!car) continue;
      car.traverse((node) => {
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
    return kinds;
  };
  const fleets = models.map(({ trains, names, root }) => {
    root.updateMatrixWorld(true);
    return {
      trains,
      near: kindsOf(root, names, 0),
      far: names.front[1] ? kindsOf(root, names, 1) : null,
    };
  });

  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const at = new THREE.Matrix4();
  const full = new THREE.Matrix4();
  /** Places every car and says whether any of them is in view. */
  const place = (): boolean => {
    const view = landInView(map);
    const [w, s_, e, n] = [view.getWest(), view.getSouth(), view.getEast(), view.getNorth()];
    const inView = ([x, y]: LL) =>
      x > w - VIEW_EDGE && x < e + VIEW_EDGE && y > s_ - VIEW_EDGE && y < n + VIEW_EDGE;
    const isFar = map.getZoom() < FAR_ZOOM;
    let seen = false;
    for (const { trains, near, far } of fleets) {
      const kinds = isFar && far ? far : near;
      const counts = { front: 0, rear: 0, mid: 0, panto: 0 };
      for (const rail of trains)
        for (const tr of rail.trains)
          for (const p of carPoses(rail, tr)) {
            const i = counts[p.kind];
            const shown = inView(p.c);
            // Trains that stand still are placed once, for wherever the view goes next.
            if (i >= MAX_CARS || !(shown || still) || !isOpen(p.c)) continue;
            counts[p.kind]++;
            seen ||= shown;
            const m = Mercator.fromLngLat(p.c, 0);
            // The model faces east; the rear cab looks back down the train.
            const turn = Math.atan2(p.uy, p.ux) + (p.kind === "rear" ? Math.PI : 0);
            at.makeRotationY(turn).setPosition((m.x - o.x) / s, 0, (m.y - o.y) / s);
            for (const { mesh, local } of kinds[p.kind])
              mesh.setMatrixAt(i, full.multiplyMatrices(at, local));
          }
      for (const set of [near, far])
        for (const kind of Object.keys(counts) as CarPose["kind"][])
          for (const { mesh } of set?.[kind] ?? []) {
            mesh.count = set === kinds ? counts[kind] : 0;
            mesh.instanceMatrix.needsUpdate = true;
          }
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
      if (!renderer || !rails.some((rail) => rail.trains.length)) return;
      mvp.fromArray(args.defaultProjectionData.mainMatrix as unknown as number[]);
      camera.projectionMatrix.copy(mvp).multiply(base);
      renderer.resetState();
      renderer.render(scene, camera);
    },
  };

  let raf = 0;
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
      for (const rail of rails) stepRailway(rail, dt, hour());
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
      if (elizabeth) setTrains(elizabeth, n, hour());
      // The Underground runs from the first day. What the player buys in London comes on top, one
      // train to a line.
      tubes.forEach((rail, i) => {
        const bought = CITY.id === "london" && i < n ? 1 : 0;
        setTrains(rail, undergroundTrains(rail) + bought, hour());
      });
      if (still) rails.forEach(parkTrains);
      place();
      map.triggerRepaint();
    },
    refresh() {
      for (const rail of rails) setTrainLand(rail, isOpen);
      if (still) {
        rails.forEach(parkTrains);
        place();
      }
    },
    setDarkness(d) {
      skyLight.intensity = 2.2 * (1 - 0.72 * d);
      sun.intensity = 1.6 * (1 - d);
      for (const w of windows) w.emissiveIntensity = 0.9 * d;
      map.triggerRepaint();
    },
  };
}
