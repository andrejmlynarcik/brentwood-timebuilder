// Puts three.js shapes given in metres from a place (x east, y north, z up) onto MapLibre's map.
import type { MercatorCoordinate as MC } from "maplibre-gl";
import * as THREE from "three";
import { KX, KY, type LL } from "@/game/traffic";
import type { Part } from "./bridgeModel";

export type MercatorCtor = { fromLngLat: (ll: [number, number], alt?: number) => MC };

export function metresOnMap(Mercator: MercatorCtor, origin: LL) {
  const o = Mercator.fromLngLat(origin, 0);
  const unit = o.meterInMercatorCoordinateUnits();
  // Shapes are Y-up with -Z north; mercator is Z-up with +Y south.
  const base = new THREE.Matrix4()
    .makeTranslation(o.x, o.y, o.z ?? 0)
    .scale(new THREE.Vector3(unit, -unit, unit))
    .multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2));

  // A metre of the map data is not quite a metre of the map's projection, so go through lon and lat.
  const meshOf = (
    { at, colours, uv }: Pick<Part, "at"> & Partial<Part> & { uv?: number[] },
    material: THREE.Material,
  ) => {
    const position = new Float32Array(at.length);
    for (let i = 0; i < at.length; i += 3) {
      const lon = origin[0] + (at[i] ?? 0) / KX;
      const lat = origin[1] + (at[i + 1] ?? 0) / KY;
      const p = Mercator.fromLngLat([lon, lat], 0);
      position.set([(p.x - o.x) / unit, at[i + 2] ?? 0, (p.y - o.y) / unit], i);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(position, 3));
    if (uv) g.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(uv), 2));
    if (colours) {
      const paints = new Map<string, THREE.Color>();
      const colour = new Float32Array(at.length);
      colours.forEach((hex, i) => {
        let c = paints.get(hex);
        if (!c) paints.set(hex, (c = new THREE.Color(hex)));
        for (let k = 0; k < 3; k++) colour.set([c.r, c.g, c.b], i * 9 + k * 3);
      });
      g.setAttribute("color", new THREE.BufferAttribute(colour, 3));
      g.computeVertexNormals();
    }
    const mesh = new THREE.Mesh(g, material);
    mesh.frustumCulled = false; // the camera matrix holds everything, so culling cannot work
    return mesh;
  };
  return { base, meshOf };
}
