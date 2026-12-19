// Draws hand-made GLB models on the map with three.js, sharing MapLibre's WebGL context.
// Loaded lazily with the map; each model stays hidden until its plot is built.
import type { CustomLayerInterface, Map as MlMap, MercatorCoordinate as MC } from "maplibre-gl";
import type { GlbModel } from "@/game/glbModels";

type MercatorCtor = { fromLngLat: (ll: [number, number], alt?: number) => MC };

export interface GlbLayer extends CustomLayerInterface {
  setVisible: (plotId: number, on: boolean) => void;
  /** 0 by day, 1 at night. */
  setDarkness: (d: number) => void;
}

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

  const groups = new Map<number, InstanceType<typeof THREE.Group>>();
  const visible = new Set<number>();
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);

  for (const { plotId, model } of models) {
    const g = new THREE.Group();
    const p = Mercator.fromLngLat(model.at, 0);
    // Offset in metres from the shared origin (east +x, north -z in glTF space).
    g.position.set((p.x - o.x) / s, 0, (p.y - o.y) / s);
    g.rotation.y = (-model.rotation * Math.PI) / 180;
    g.visible = false;
    groups.set(plotId, g);
    scene.add(g);
    loader.load(
      model.url,
      (gltf) => {
        g.add(gltf.scene);
        map.triggerRepaint();
      },
      undefined,
      () => groups.delete(plotId), // a missing model falls back to the procedural one
    );
  }

  const camera = new THREE.Camera();
  let renderer: InstanceType<typeof THREE.WebGLRenderer> | null = null;
  const mvp = new THREE.Matrix4();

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
      if (!renderer || visible.size === 0) return;
      mvp.fromArray(args.defaultProjectionData.mainMatrix as unknown as number[]);
      camera.projectionMatrix.copy(mvp).multiply(base);
      renderer.resetState();
      renderer.render(scene, camera);
    },
    setDarkness(d) {
      skyLight.intensity = 2.2 * (1 - 0.72 * d);
      sun.intensity = 1.6 * (1 - d);
      map.triggerRepaint();
    },
    setVisible(plotId, on) {
      const g = groups.get(plotId);
      if (!g) return;
      g.visible = on;
      if (on) visible.add(plotId);
      else visible.delete(plotId);
      map.triggerRepaint();
    },
  };
}
