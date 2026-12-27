// Draws the bridges over the Danube with three.js, sharing MapLibre's WebGL context. Like roads they
// are there from the start, but only on the tiles that are drawn. Loaded lazily, and only in a city
// that has bridges; the shapes come from bridgeModel.ts.
import type { CustomLayerInterface, Map as MlMap, MercatorCoordinate as MC } from "maplibre-gl";
import * as THREE from "three";
import { BRIDGE_ORIGIN } from "@/game/bridges";
import { tileCentre } from "@/game/grid";
import { KX, KY, type LL } from "@/game/traffic";
import { buildBridges, type Part } from "./bridgeModel";

type MercatorCtor = { fromLngLat: (ll: [number, number], alt?: number) => MC };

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

  const o = Mercator.fromLngLat(BRIDGE_ORIGIN, 0);
  const unit = o.meterInMercatorCoordinateUnits();
  // Shapes are Y-up with -Z north; mercator is Z-up with +Y south.
  const base = new THREE.Matrix4()
    .makeTranslation(o.x, o.y, o.z ?? 0)
    .scale(new THREE.Vector3(unit, -unit, unit))
    .multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2));

  // A metre of the map data is not quite a metre of the map's projection, so go through lon and lat.
  const meshOf = ({ at, colours }: Part, material: THREE.Material) => {
    const position = new Float32Array(at.length);
    for (let i = 0; i < at.length; i += 3) {
      const lon = BRIDGE_ORIGIN[0] + (at[i] ?? 0) / KX;
      const lat = BRIDGE_ORIGIN[1] + (at[i + 1] ?? 0) / KY;
      const p = Mercator.fromLngLat([lon, lat], 0);
      position.set([(p.x - o.x) / unit, at[i + 2] ?? 0, (p.y - o.y) / unit], i);
    }
    const paints = new Map<string, THREE.Color>();
    const colour = new Float32Array(at.length);
    colours.forEach((hex, i) => {
      let c = paints.get(hex);
      if (!c) paints.set(hex, (c = new THREE.Color(hex)));
      for (let k = 0; k < 3; k++) colour.set([c.r, c.g, c.b], i * 9 + k * 3);
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(position, 3));
    g.setAttribute("color", new THREE.BufferAttribute(colour, 3));
    g.computeVertexNormals();
    const mesh = new THREE.Mesh(g, material);
    mesh.frustumCulled = false; // the camera matrix holds everything, so culling cannot work
    return mesh;
  };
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
