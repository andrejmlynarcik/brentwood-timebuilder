// Draws flyovers and underpasses with three.js, sharing MapLibre's WebGL context, on the tiles that
// are drawn. A cutting is below the flat map, which has no depth of its own, so the ground round it
// is drawn first as a mask: nobody sees it, but it hides whatever is below it. That is also what
// covers a tunnel, and the cars in it. This layer therefore goes below every other 3D layer.
// Loaded lazily; the shapes come from flyoverModel.ts.
import type { CustomLayerInterface, Map as MlMap } from "maplibre-gl";
import * as THREE from "three";
import { FLYOVER_ORIGIN, type Flyovers } from "@/game/flyovers";
import type { TileId } from "@/game/grid";
import { buildFlyovers, type FlyoverPart } from "./flyoverModel";
import { metresOnMap, type MercatorCtor } from "./metresOnMap";
import { roadPictures, roadTint } from "./roadLayer";

export interface FlyoverLayer extends CustomLayerInterface {
  /** Shows the parts on these tiles. */
  show: (tiles: ReadonlySet<TileId>) => void;
  /** 0 by day, 1 at night. */
  setDarkness: (d: number) => void;
}

export function createFlyoverLayer(
  map: MlMap,
  Mercator: MercatorCtor,
  all: Flyovers,
): FlyoverLayer {
  const scene = new THREE.Scene();
  const sky = new THREE.HemisphereLight(0xfff8ec, 0x8a8170, 2.2);
  const sun = new THREE.DirectionalLight(0xffffff, 1.6);
  sun.position.set(-0.6, 1, 0.8); // the same light as glbLayer.ts
  scene.add(sky, sun);
  // Paint lies on the deck and the road on its edge, however far away the camera is.
  const over = (n: number) => ({
    polygonOffset: true,
    polygonOffsetFactor: -n,
    polygonOffsetUnits: -4 * n,
    side: THREE.DoubleSide,
  });
  const { road } = roadPictures(() => map.triggerRepaint());
  const materials = {
    mask: new THREE.MeshBasicMaterial({ colorWrite: false, side: THREE.DoubleSide }),
    solid: new THREE.MeshLambertMaterial({ vertexColors: true }),
    edge: new THREE.MeshBasicMaterial({ map: road, ...over(1) }),
    road: new THREE.MeshBasicMaterial({ map: road, ...over(2) }),
  };
  const { base, meshOf } = metresOnMap(Mercator, FLYOVER_ORIGIN);

  // Each tile's shapes are only made once it is first drawn.
  const parts = buildFlyovers(all);
  const made = new Map<TileId, THREE.Group>();
  const make = (part: FlyoverPart) => {
    const group = new THREE.Group();
    const add = (mesh: THREE.Mesh, order: number) => {
      mesh.renderOrder = order;
      group.add(mesh);
    };
    if (part.mask.length) add(meshOf({ at: part.mask }, materials.mask), -1);
    if (part.solid.at.length) add(meshOf(part.solid, materials.solid), 0);
    if (part.edge.at.length) add(meshOf(part.edge, materials.edge), 1);
    if (part.road.at.length) add(meshOf(part.road, materials.road), 2);
    scene.add(group);
    return group;
  };

  const camera = new THREE.Camera();
  const mvp = new THREE.Matrix4();
  let renderer: THREE.WebGLRenderer | null = null;
  const setDarkness = (d: number) => {
    sky.intensity = 2.2 * (1 - 0.84 * d);
    sun.intensity = 1.6 * (1 - d);
    materials.edge.color.copy(roadTint(d));
    materials.road.color.copy(roadTint(d));
    map.triggerRepaint();
  };
  setDarkness(0);

  return {
    id: "flyovers",
    type: "custom",
    renderingMode: "3d",
    onAdd(_map, gl) {
      renderer = new THREE.WebGLRenderer({ canvas: map.getCanvas(), context: gl, antialias: true });
      renderer.autoClear = false;
    },
    onRemove() {
      scene.traverse((x) => x instanceof THREE.Mesh && x.geometry.dispose());
      for (const m of Object.values(materials)) m.dispose();
      road.dispose();
      renderer?.dispose();
      renderer = null;
    },
    render(_gl, args) {
      if (!renderer || ![...made.values()].some((g) => g.visible)) return;
      mvp.fromArray(args.defaultProjectionData.mainMatrix as unknown as number[]);
      camera.projectionMatrix.copy(mvp).multiply(base);
      renderer.resetState();
      renderer.render(scene, camera);
    },
    show(tiles) {
      for (const [id, group] of made) group.visible = tiles.has(id);
      for (const id of tiles) {
        const part = parts.get(id);
        if (part && !made.has(id)) made.set(id, make(part));
      }
      map.triggerRepaint();
    },
    setDarkness,
  };
}
