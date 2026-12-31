// Draws hand-made GLB models on the map with three.js, sharing MapLibre's WebGL context.
// Loaded lazily with the map; each model stays hidden until its plot is built.
//
// Some models can also be entered: a GLB may carry a "*Interior" node and geometry
// whose materials are tagged Enter.../Exit... (e.g. SAI_EnterGlass, SAI_ExitGlow).
// Clicking the entrance swaps the map view for a full-screen three.js view of the
// interior cutaway, where clicking the exit portal brings the map back.
import type { CustomLayerInterface, Map as MlMap, MercatorCoordinate as MC } from "maplibre-gl";
import { DECORATIONS } from "@/game/decorations";
import type { GlbModel } from "@/game/glbModels";
import { buildBow, type Bow } from "./bowModel";

type MercatorCtor = { fromLngLat: (ll: [number, number], alt?: number) => MC };

export interface GlbInteraction {
  plotId: number;
  kind: "enter" | "exit";
}

export interface GlbLayer extends CustomLayerInterface {
  /** Adds models for plots that arrive later, such as those on newly loaded tiles. */
  add: (models: { plotId: number; model: GlbModel }[]) => void;
  setVisible: (plotId: number, on: boolean) => void;
  /** 0 by day, 1 at night. */
  setDarkness: (d: number) => void;
  /** What clickable entrance or exit sits under a map pixel, if any. */
  pick: (p: { x: number; y: number }) => GlbInteraction | null;
  /** Which of these models is under a map pixel, or within `slack` pixels of it. */
  pickModel: (p: { x: number; y: number }, ids: number[], slack: number) => number | null;
  /** Show a plot's interior. Returns false when the model has no interior. */
  enter: (plotId: number) => boolean;
  /** Return to the map view. */
  exit: () => void;
  /** Plot whose interior is shown, or null while on the map. */
  inside: () => number | null;
}

// Interior camera per plot. Eye and target are (u, v, height) in metres in the
// model's build frame, which is rotated `yaw` degrees anticlockwise from east. With `whole` the
// camera steps back on a narrow screen, so that a very wide interior still fits.
export const INTERIOR_VIEWS: Record<
  number,
  { eye: [number, number, number]; target: [number, number, number]; yaw: number; whole?: true }
> = {
  192: { eye: [36, -101, 58], target: [6, -9, 0], yaw: 30 },
  597: { eye: [0.5, -31.5, 15.2], target: [0, 0.8, 1.1], yaw: 22.34 },
  193: { eye: [-22, -13.2, 18.5], target: [1.1, 8.0, 2.2], yaw: 24.4 }, // St Thomas of Canterbury
  212: { eye: [0, 31.5, 21.5], target: [0, 0.8, 2.6], yaw: 30.2 }, // Brentwood Cathedral
  1006174: { eye: [0, -38, 16.5], target: [0, 6, 6.6], yaw: -4, whole: true }, // Bratislava Castle
  1008519: { eye: [-20, -50, 34], target: [7.5, -3, 1], yaw: 16, whole: true }, // St Martin's Cathedral
  1010794: { eye: [0, -27, 13.5], target: [0, 7.5, 5.2], yaw: -6, whole: true }, // Reduta
  1010813: { eye: [0, -35, 15.5], target: [0, 6, 5.7], yaw: 0, whole: true }, // Slovak National Museum
  1011146: { eye: [0.5, 17.5, 9.2], target: [0.5, -0.8, 2.15], yaw: -55.77, whole: true }, // Caffe 4U
  1053833: { eye: [0, 27, 11.5], target: [0, -1.5, 3.1], yaw: 155.299, whole: true }, // Botanical Garden glasshouse
  1000620: { eye: [0, 20, 9.6], target: [0, -1.2, 2.6], yaw: 101.943, whole: true }, // Bratislava Zoo entrance
  2165028: { eye: [0, 24.5, 8.6], target: [0, -1.5, 3.6], yaw: 80.342, whole: true }, // Sky Garden, 20 Fenchurch Street
  2158518: { eye: [19, -15, 12], target: [-1.2, 0.6, 2.6], yaw: 0, whole: true }, // 8-10 Moorgate, the reception lobby
  2126346: { eye: [0, -35, 17.5], target: [0, 3.5, 5.8], yaw: 0, whole: true }, // Royal Opera House auditorium
  2134123: { eye: [0, -40, 20], target: [0, 3.5, 5.5], yaw: 0, whole: true }, // National Theatre, Olivier auditorium
  2151768: { eye: [0, -27, 12.5], target: [0, 2.5, 4.5], yaw: 0, whole: true }, // Shakespeare's Globe yard
  2126479: { eye: [0, -35, 17], target: [0, 3.5, 5.8], yaw: 0, whole: true }, // Theatre Royal Drury Lane auditorium
  1014374: { eye: [0, -35, 17.5], target: [0, 3.5, 5.8], yaw: 0, whole: true }, // Slovak National Theatre, new building
};

const INTERIOR_BG = 0x232a30;
/** Click/hover tolerance in CSS pixels around a portal when the mesh itself misses. */
const PORTAL_RADIUS = 24;

export async function createGlbLayer(
  map: MlMap,
  Mercator: MercatorCtor,
  models: { plotId: number; model: GlbModel }[],
): Promise<GlbLayer> {
  const THREE = await import("three");
  const { GLTFLoader } = await import("three/examples/jsm/loaders/GLTFLoader.js");
  const { MeshoptDecoder } = await import("three/examples/jsm/libs/meshopt_decoder.module.js");

  const scene = new THREE.Scene();
  const skyLight = new THREE.HemisphereLight(0xfff8ec, 0x8a8170, 2.2);
  scene.add(skyLight);
  const sun = new THREE.DirectionalLight(0xffffff, 1.6);
  sun.position.set(-0.6, 1, 0.8); // from the south-west, matching the extrusion shading
  scene.add(sun);

  // All models are placed relative to the first one, so matrices stay in a small range.
  const origin = models[0]?.model.at ?? [0, 0];
  const o = Mercator.fromLngLat(origin, 0);
  const s = o.meterInMercatorCoordinateUnits();
  // glTF is Y-up with -Z north; mercator is Z-up with +Y south.
  const base = new THREE.Matrix4()
    .makeTranslation(o.x, o.y, o.z ?? 0)
    .scale(new THREE.Vector3(s, -s, s))
    .multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2));

  interface Slot {
    group: InstanceType<typeof THREE.Group>;
    shell: InstanceType<typeof THREE.Object3D> | null;
    interior: InstanceType<typeof THREE.Object3D> | null;
    /** Scene-space centre of the clickable entrance/exit geometry, once loaded. */
    enterAt: InstanceType<typeof THREE.Vector3> | null;
    exitAt: InstanceType<typeof THREE.Vector3> | null;
    ready: boolean;
  }
  const slots = new Map<number, Slot>();
  const visible = new Set<number>();
  const bows: Bow[] = [];
  let darkness = 0;
  /** Hangs up a building's ornaments. They stay out of `shell`, so a tap reaches the building. */
  const decorate = (plotId: number, group: InstanceType<typeof THREE.Group>) => {
    for (const d of DECORATIONS) {
      if (d.plotId !== plotId) continue;
      const bow = buildBow();
      bow.object.position.set(...d.at);
      bow.object.rotation.y = (d.facing * Math.PI) / 180;
      bow.object.scale.setScalar(d.width);
      bow.setDarkness(darkness);
      group.add(bow.object);
      bows.push(bow);
    }
  };
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);

  const addOne = (plotId: number, model: GlbModel) => {
    if (slots.has(plotId)) return;
    const g = new THREE.Group();
    const p = Mercator.fromLngLat(model.at, 0);
    // Offset in metres from the shared origin (east +x, north -z in glTF space).
    g.position.set((p.x - o.x) / s, 0, (p.y - o.y) / s);
    g.rotation.y = (-model.rotation * Math.PI) / 180;
    g.visible = false;
    const slot: Slot = {
      group: g,
      shell: null,
      interior: null,
      enterAt: null,
      exitAt: null,
      ready: false,
    };
    slots.set(plotId, slot);
    scene.add(g);
    loader.load(
      model.url,
      (gltf) => {
        // Split the loaded scene into the exterior shell and the optional interior.
        let interior: InstanceType<typeof THREE.Object3D> | null = null;
        gltf.scene.traverse((obj) => {
          if (!interior && /Interior$/i.test(obj.name)) interior = obj;
        });
        if (interior) {
          const inner = interior as InstanceType<typeof THREE.Object3D>;
          // Detach from the shell so hiding the shell never hides the interior.
          inner.removeFromParent();
          inner.visible = false;
          slot.interior = inner;
          slot.shell = gltf.scene;
          g.add(gltf.scene);
          g.add(inner);
          g.updateMatrixWorld(true);
          slot.enterAt = centreOf(gltf.scene, isEnter);
          slot.exitAt = centreOf(inner, isExit);
        } else {
          slot.shell = gltf.scene;
          g.add(gltf.scene);
        }
        decorate(plotId, g);
        slot.ready = true;
        map.triggerRepaint();
      },
      undefined,
      () => slots.delete(plotId), // a missing model falls back to the procedural one
    );
  };
  for (const { plotId, model } of models) addOne(plotId, model);

  const camera = new THREE.Camera();
  const interiorCam = new THREE.PerspectiveCamera(42, 1, 0.5, 900);
  const interiorEye = new THREE.Vector3();
  const interiorTarget = new THREE.Vector3();
  const raycaster = new THREE.Raycaster();
  const ndc = new THREE.Vector2();
  const tmpV = new THREE.Vector3();
  let renderer: InstanceType<typeof THREE.WebGLRenderer> | null = null;
  const mvp = new THREE.Matrix4();
  let insidePlot: number | null = null;

  /** Interior views are always day-lit; the map follows the game clock. */
  const applyLighting = () => {
    if (insidePlot !== null) {
      skyLight.intensity = 3.1;
      sun.intensity = 2.0;
    } else {
      skyLight.intensity = 2.2 * (1 - 0.72 * darkness);
      sun.intensity = 1.6 * (1 - darkness);
    }
  };

  const isEnter = (n: string) => /_(Enter)(Glass|Glow)?$/i.test(n);
  const isExit = (n: string) => /_Exit(Glass|Glow)?$/i.test(n);

  /** First hit on `root` whose material matches `test`, as an interaction. */
  const hitAction = (
    root: InstanceType<typeof THREE.Object3D>,
    plotId: number,
    test: (name: string) => boolean,
    kind: GlbInteraction["kind"],
  ): GlbInteraction | null => {
    const hits = raycaster.intersectObject(root, true);
    for (const h of hits) {
      const mesh = h.object as InstanceType<typeof THREE.Mesh>;
      if (!mesh.isMesh) continue;
      const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
      const idx = h.face?.materialIndex ?? 0;
      const m = mats[Math.min(idx, mats.length - 1)];
      if (m && test(m.name)) return { plotId, kind };
    }
    return null;
  };

  /** Scene-space centre of all meshes under `root` tagged with a matching material. */
  const centreOf = (
    root: InstanceType<typeof THREE.Object3D>,
    test: (name: string) => boolean,
  ): InstanceType<typeof THREE.Vector3> | null => {
    const box = new THREE.Box3();
    root.updateMatrixWorld(true);
    root.traverse((o) => {
      const mesh = o as InstanceType<typeof THREE.Mesh>;
      if (!mesh.isMesh) return;
      const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
      if (!mats.some((m) => m && test(m.name))) return;
      box.expandByObject(mesh);
    });
    return box.isEmpty() ? null : box.getCenter(new THREE.Vector3());
  };

  /** Local (u, v, height) in the model's build frame to three.js plot-group space. */
  const localPoint = (plotId: number, p: [number, number, number], yawDeg: number) => {
    const yaw = (yawDeg * Math.PI) / 180;
    const x = p[0] * Math.cos(yaw) - p[1] * Math.sin(yaw);
    const y = p[0] * Math.sin(yaw) + p[1] * Math.cos(yaw);
    return new THREE.Vector3(x, p[2], -y);
  };

  const setNdc = (p: { x: number; y: number }) => {
    const rect = map.getCanvas().getBoundingClientRect();
    ndc.set(
      ((p.x - rect.left) / Math.max(1, rect.width)) * 2 - 1,
      1 - ((p.y - rect.top) / Math.max(1, rect.height)) * 2,
    );
  };

  /** Points the raycaster at `ndc` from the map's camera. */
  const aimFromMap = () => {
    // The map camera stores clip = mvp * base * modelMetres, so unprojecting
    // through its inverse gives points in the scene's own metre space.
    const n = new THREE.Vector3(ndc.x, ndc.y, -1).applyMatrix4(camera.projectionMatrixInverse);
    const f = new THREE.Vector3(ndc.x, ndc.y, 1).applyMatrix4(camera.projectionMatrixInverse);
    raycaster.set(n, f.sub(n).normalize());
  };

  return {
    id: "glb-models",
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
      if (!renderer || (visible.size === 0 && insidePlot === null)) return;
      if (insidePlot !== null) {
        renderer.resetState();
        renderer.setClearColor(INTERIOR_BG, 1);
        renderer.clear(true, true, true);
        const cv = map.getCanvas();
        const rect = cv.getBoundingClientRect();
        const aspect = Math.max(0.1, rect.width / Math.max(1, rect.height));
        interiorCam.aspect = aspect;
        // Wider lens on narrow screens so the whole store still fits sideways.
        const design = 16 / 9;
        interiorCam.fov =
          aspect >= design
            ? 42
            : Math.min(
                78,
                (2 * Math.atan(Math.tan((21 * Math.PI) / 180) * (design / aspect)) * 180) / Math.PI,
              );
        const wanted = Math.tan((21 * Math.PI) / 180) * (design / aspect);
        const widest = Math.tan((39 * Math.PI) / 180);
        const back = INTERIOR_VIEWS[insidePlot]?.whole ? Math.max(1, wanted / widest) : 1;
        interiorCam.position.lerpVectors(interiorTarget, interiorEye, back);
        interiorCam.updateMatrixWorld(true);
        interiorCam.updateProjectionMatrix();
        renderer.render(scene, interiorCam);
        return;
      }
      mvp.fromArray(args.defaultProjectionData.mainMatrix as unknown as number[]);
      camera.projectionMatrix.copy(mvp).multiply(base);
      camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
      camera.matrixWorld.identity();
      camera.matrixWorldInverse.identity();
      renderer.resetState();
      renderer.render(scene, camera);
    },
    setDarkness(d) {
      darkness = d;
      for (const bow of bows) bow.setDarkness(d);
      applyLighting();
      map.triggerRepaint();
    },
    add(more) {
      for (const { plotId, model } of more) addOne(plotId, model);
    },
    setVisible(plotId, on) {
      const slot = slots.get(plotId);
      if (!slot) return;
      if (on) visible.add(plotId);
      else visible.delete(plotId);
      if (insidePlot === null) {
        slot.group.visible = on;
        if (slot.interior && slot.shell) {
          slot.shell.visible = true;
          slot.interior.visible = false;
        }
      }
      map.triggerRepaint();
    },
    pick(p) {
      if (!renderer) return null;
      setNdc(p);
      const rect = map.getCanvas().getBoundingClientRect();
      if (insidePlot !== null) {
        const slot = slots.get(insidePlot);
        if (!slot?.interior) return null;
        raycaster.setFromCamera(ndc, interiorCam);
        const hit = hitAction(slot.interior, insidePlot, isExit, "exit");
        if (hit) return hit;
        if (slot.exitAt) {
          tmpV.copy(slot.exitAt).project(interiorCam);
          const cx = rect.left + ((tmpV.x + 1) / 2) * rect.width;
          const cy = rect.top + ((1 - tmpV.y) / 2) * rect.height;
          const r = PORTAL_RADIUS;
          if (tmpV.z < 1 && (p.x - cx) ** 2 + (p.y - cy) ** 2 <= r * r) {
            return { plotId: insidePlot, kind: "exit" };
          }
        }
        return null;
      }
      aimFromMap();
      for (const [plotId, slot] of slots) {
        if (!slot.ready || !visible.has(plotId) || !slot.interior || !slot.shell) continue;
        const hit = hitAction(slot.shell, plotId, isEnter, "enter");
        if (hit) return hit;
      }
      // Small doors are hard to hit on a small screen; accept a click anywhere
      // within a finger-sized radius of the projected entrance portal.
      for (const [plotId, slot] of slots) {
        if (!slot.ready || !visible.has(plotId) || !slot.interior || !slot.enterAt) continue;
        tmpV.copy(slot.enterAt).applyMatrix4(camera.projectionMatrix);
        if (tmpV.z > 1) continue;
        const cx = rect.left + ((tmpV.x + 1) / 2) * rect.width;
        const cy = rect.top + ((1 - tmpV.y) / 2) * rect.height;
        const r = PORTAL_RADIUS;
        if ((p.x - cx) ** 2 + (p.y - cy) ** 2 <= r * r) return { plotId, kind: "enter" };
      }
      return null;
    },
    pickModel(p, ids, slack) {
      if (!renderer || insidePlot !== null) return null;
      const steps = slack
        ? [0, 1, 2, 3, 4, 5, 6, 7].map((i) => {
            const a = (i * Math.PI) / 4;
            return { x: p.x + slack * Math.cos(a), y: p.y + slack * Math.sin(a) };
          })
        : [];
      for (const at of [p, ...steps]) {
        setNdc(at);
        aimFromMap();
        let best: { id: number; d: number } | null = null;
        for (const id of ids) {
          const slot = slots.get(id);
          if (!slot?.ready || !slot.shell || !visible.has(id)) continue;
          const d = raycaster.intersectObject(slot.shell, true)[0]?.distance;
          if (d !== undefined && (!best || d < best.d)) best = { id, d };
        }
        if (best) return best.id;
      }
      return null;
    },
    enter(plotId) {
      const slot = slots.get(plotId);
      const view = INTERIOR_VIEWS[plotId];
      if (!slot?.ready || !slot.interior || !slot.shell || !view) return false;
      // Only this plot is shown; the exterior shell is swapped for the cutaway.
      for (const [id, s] of slots) s.group.visible = id === plotId;
      slot.shell.visible = false;
      slot.interior.visible = true;
      insidePlot = plotId;
      applyLighting();
      slot.group.updateMatrixWorld(true);
      const eye = localPoint(plotId, view.eye, view.yaw);
      const tgt = localPoint(plotId, view.target, view.yaw);
      slot.group.localToWorld(eye);
      slot.group.localToWorld(tgt);
      interiorEye.copy(eye);
      interiorTarget.copy(tgt);
      interiorCam.position.copy(eye);
      interiorCam.lookAt(tgt);
      interiorCam.updateProjectionMatrix();
      interiorCam.updateMatrixWorld(true);
      map.triggerRepaint();
      return true;
    },
    exit() {
      if (insidePlot === null) return;
      insidePlot = null;
      applyLighting();
      for (const [plotId, slot] of slots) {
        slot.group.visible = visible.has(plotId);
        if (slot.interior && slot.shell) {
          slot.shell.visible = true;
          slot.interior.visible = false;
        }
      }
      map.triggerRepaint();
    },
    inside() {
      return insidePlot;
    },
  };
}
