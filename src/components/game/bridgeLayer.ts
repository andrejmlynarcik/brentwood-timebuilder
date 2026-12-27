// Draws the bridges over the Danube with three.js, sharing MapLibre's WebGL context. Like roads they
// are there from the start, but only on the tiles that are drawn. Loaded lazily, and only in a city
// that has bridges; the shapes come from bridgeModel.ts.
import type { CustomLayerInterface, Map as MlMap } from "maplibre-gl";
import * as THREE from "three";
import { BRIDGE_ORIGIN } from "@/game/bridges";
import { tileCentre } from "@/game/grid";
import type { LL } from "@/game/traffic";
import { buildBridges } from "./bridgeModel";
import { metresOnMap, type MercatorCtor } from "./metresOnMap";

export interface BridgeLayer extends CustomLayerInterface {
  /** Shows the parts on the tiles that are drawn now. */
  refresh: () => void;
  /** 0 by day, 1 at night. */
  setDarkness: (d: number) => void;
}

const LAMP_OFF = 0.55; // how bright the lamp heads are by day

export function createBridgeLayer(
  map: MlMap,
  Mercator: MercatorCtor,
  isShown: (c: LL) => boolean,
): BridgeLayer {
  const scene = new THREE.Scene();
  const sky = new THREE.HemisphereLight(0xfff8ec, 0x8a8170, 2.2);
  const sun = new THREE.DirectionalLight(0xffffff, 1.6);
  sun.position.set(-0.6, 1, 0.8); // the same light as glbLayer.ts
  scene.add(sky, sun);
  const paint = new THREE.MeshLambertMaterial({ vertexColors: true });
  const lamps = new THREE.MeshBasicMaterial({ vertexColors: true });
  lamps.color.setScalar(LAMP_OFF);

  const { base, meshOf } = metresOnMap(Mercator, BRIDGE_ORIGIN);
  const tiles = [...buildBridges()].map(([id, part]) => {
    const group = new THREE.Group();
    group.add(meshOf(part.solid, paint), meshOf(part.lamps, lamps));
    scene.add(group);
    return { id, group };
  });

  const camera = new THREE.Camera();
  const mvp = new THREE.Matrix4();
  let renderer: THREE.WebGLRenderer | null = null;
  const refresh = () => {
    for (const { id, group } of tiles) group.visible = id !== "" && isShown(tileCentre(id));
    map.triggerRepaint();
  };
  refresh();

  return {
    id: "bridges",
    type: "custom",
    renderingMode: "3d",
    onAdd(_map, gl) {
      renderer = new THREE.WebGLRenderer({ canvas: map.getCanvas(), context: gl, antialias: true });
      renderer.autoClear = false;
    },
    onRemove() {
      scene.traverse((x) => x instanceof THREE.Mesh && x.geometry.dispose());
      paint.dispose();
      lamps.dispose();
      renderer?.dispose();
      renderer = null;
    },
    render(_gl, args) {
      if (!renderer || !tiles.some((t) => t.group.visible)) return;
      mvp.fromArray(args.defaultProjectionData.mainMatrix as unknown as number[]);
      camera.projectionMatrix.copy(mvp).multiply(base);
      renderer.resetState();
      renderer.render(scene, camera);
    },
    refresh,
    setDarkness(d) {
      sky.intensity = 2.2 * (1 - 0.84 * d);
      sun.intensity = 1.6 * (1 - d);
      lamps.color.setScalar(LAMP_OFF + (1 - LAMP_OFF) * d);
      map.triggerRepaint();
    },
  };
}
