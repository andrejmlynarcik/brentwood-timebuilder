// Covers the roads on the ground near the view with the surfaces of the road pack, in three.js,
// sharing MapLibre's WebGL context. The map's own road lines stay underneath in the same colours:
// they are what is seen from far away, and until this has loaded. Shapes come from roadModel.ts.
import type { CustomLayerInterface, Map as MlMap } from "maplibre-gl";
import * as THREE from "three";
import { onGround } from "@/game/bridges";
import { FLYOVER_ORIGIN } from "@/game/flyovers";
import { tileIdAt, type TileId } from "@/game/grid";
import { networkFrom, type LL, type RawNetwork, type RoadIn } from "@/game/traffic";
import { MAX_TILES, pickTiles } from "@/game/tileLoader";
import { metresOnMap, type MercatorCtor } from "./metresOnMap";
import { buildRoads, metresAt } from "./roadModel";

const MIN_ZOOM = 14.5;
const MOST_TILES = MAX_TILES; // covered at once: more is too much for a phone, and too far to see
/** What the pack's pictures are multiplied with at night. */
const NIGHT_TINT = new THREE.Color("#a9b2d2");
const DAY_TINT = new THREE.Color("#ffffff");
/** The paint of the pack's lines, for those that are not in its pictures. */
export const ROAD_PAINT = "#cfc8b6";

/** The pictures of the pack. Each layer has a renderer of its own, so each needs its own copy. */
export function roadPictures(onLoad: () => void) {
  const loader = new THREE.TextureLoader();
  const get = (name: string) => {
    const t = loader.load(`/textures/roads/${name}.webp`, onLoad);
    t.colorSpace = THREE.SRGBColorSpace;
    // Mirrored, because the pictures were not made to repeat.
    t.wrapS = t.wrapT = THREE.MirroredRepeatWrapping;
    t.anisotropy = 8;
    return t;
  };
  return { road: get("road"), asphalt: get("asphalt") };
}
export const roadTint = (d: number) => DAY_TINT.clone().lerp(NIGHT_TINT, d);

export interface RoadLayer extends CustomLayerInterface {
  /** Covers the roads on those of these tiles that are nearest the view. */
  show: (tiles: ReadonlySet<TileId>, afresh?: boolean) => void;
  /** 0 by day, 1 at night. */
  setDarkness: (d: number) => void;
}

export function createRoadLayer(
  map: MlMap,
  Mercator: MercatorCtor,
  raw: RawNetwork,
  /** The roads that the map draws on these tiles. */
  roadsOn: (tiles: ReadonlySet<TileId>) => { cls: number; line: LL[] }[],
): RoadLayer {
  const scene = new THREE.Scene();
  const { road, asphalt } = roadPictures(() => map.triggerRepaint());
  // The ground is flat, so what is drawn later lies on top, as with the map's own layers.
  const paint = (more: THREE.MeshBasicMaterialParameters) =>
    new THREE.MeshBasicMaterial({
      depthTest: false,
      depthWrite: false,
      side: THREE.DoubleSide,
      ...more,
    });
  const materials = {
    pavement: paint({ map: road }),
    asphalt: paint({ map: asphalt }),
    lined: paint({ map: road }),
    stops: paint({ color: ROAD_PAINT }),
  };
  const { base, meshOf } = metresOnMap(Mercator, FLYOVER_ORIGIN);

  // Traffic's main and named roads, filed by the tiles they have points on.
  const byTile = new Map<TileId, Set<RoadIn>>();
  for (const r of networkFrom(raw).roads) {
    if (r.tram || r.cls > 1) continue;
    for (const c of r.line) {
      const id = tileIdAt(c);
      if (!id) continue;
      const held = byTile.get(id);
      if (held) held.add(r);
      else byTile.set(id, new Set([r]));
    }
  }
  const lights = raw.signals.map(metresAt);

  let meshes: THREE.Mesh[] = [];
  const clear = () => {
    for (const m of meshes) {
      scene.remove(m);
      m.geometry.dispose();
    }
    meshes = [];
  };
  let covered: ReadonlySet<TileId> = new Set();

  const camera = new THREE.Camera();
  const mvp = new THREE.Matrix4();
  let renderer: THREE.WebGLRenderer | null = null;

  return {
    id: "road-surfaces",
    type: "custom",
    renderingMode: "2d",
    onAdd(_map, gl) {
      renderer = new THREE.WebGLRenderer({ canvas: map.getCanvas(), context: gl, antialias: true });
      renderer.autoClear = false;
    },
    onRemove() {
      clear();
      for (const m of Object.values(materials)) m.dispose();
      road.dispose();
      asphalt.dispose();
      renderer?.dispose();
      renderer = null;
    },
    render(_gl, args) {
      if (!renderer || !meshes.length || map.getZoom() < MIN_ZOOM) return;
      mvp.fromArray(args.defaultProjectionData.mainMatrix as unknown as number[]);
      camera.projectionMatrix.copy(mvp).multiply(base);
      renderer.resetState();
      renderer.render(scene, camera);
    },
    show(tiles, afresh = false) {
      if (map.getZoom() < MIN_ZOOM) {
        if (afresh) covered = new Set(); // made again once the view is near enough
        return;
      }
      const { lng, lat } = map.getCenter();
      const now = new Set(pickTiles(tiles, [lng, lat], covered, MOST_TILES));
      if (!afresh && now.size === covered.size && [...now].every((id) => covered.has(id))) return;
      covered = now;
      const ground = <T extends { cls: number; line: LL[] }>(roads: Iterable<T>): T[] =>
        [...roads].flatMap((r) => onGround(r.line, r.cls).map((line) => ({ ...r, line })));
      const net = new Set([...now].flatMap((id) => [...(byTile.get(id) ?? [])]));
      const shapes = buildRoads(ground(roadsOn(now)), ground(net), lights);
      clear();
      (["pavement", "asphalt", "lined", "stops"] as const).forEach((part, order) => {
        if (!shapes[part].at.length) return;
        const mesh = meshOf(shapes[part], materials[part]);
        mesh.renderOrder = order;
        scene.add(mesh);
        meshes.push(mesh);
      });
      map.triggerRepaint();
    },
    setDarkness(d) {
      const tint = roadTint(d);
      for (const m of [materials.pavement, materials.asphalt, materials.lined]) m.color.copy(tint);
      materials.stops.color.set(ROAD_PAINT).multiply(tint);
      map.triggerRepaint();
    },
  };
}
