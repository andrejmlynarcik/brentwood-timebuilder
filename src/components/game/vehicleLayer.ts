// Draws many copies of small 3D models (vehicles, traffic lights) with three.js, sharing
// MapLibre's WebGL context. Each model is a handful of instanced meshes, so a town full of
// cars costs a few draw calls. Loaded lazily; models come from vehicleModels.ts.
import type { CustomLayerInterface, Map as MlMap, MercatorCoordinate as MC } from "maplibre-gl";
import * as THREE from "three";
import type { LL } from "@/game/traffic";
import type { Model } from "./vehicleModels";

type MercatorCtor = { fromLngLat: (ll: [number, number], alt?: number) => MC };

export interface Placed {
  c: LL; // lon, lat
  ux: number; // unit heading, east
  uy: number; // unit heading, north
  z?: number; // metres above the ground, on a bridge
  climb?: number; // metres up for each metre forward
  tint?: string; // colour of the painted parts
}

export interface VehicleLayer extends CustomLayerInterface {
  /** Registers a model and how many copies of it can be shown at once. */
  addModel: (id: string, model: Model, max: number) => void;
  /** Registers a finished mesh with a picture of its own, such as a road sign. */
  addMesh: (id: string, mesh: THREE.Mesh, max: number) => void;
  /** Places the copies of a model; any earlier copies are replaced. */
  place: (id: string, copies: Placed[]) => void;
  /** The picture that every model's `people` part is painted with. */
  setPeoplePicture: (picture: THREE.Texture) => void;
  /** 0 by day, 1 at night: paint dims and lamps come on. */
  setDarkness: (d: number) => void;
}

/** Shows a texture as it is, except where its alpha says paint, which takes the copy's colour. */
export function skinMaterial(map: THREE.Texture): THREE.Material {
  const material = new THREE.MeshPhongMaterial({ map, shininess: 70, specular: 0x333333 });
  material.onBeforeCompile = (shader) => {
    shader.fragmentShader = shader.fragmentShader.replace(
      "#include <color_fragment>",
      `float bare = clamp(diffuseColor.a * 2.0 - 1.0, 0.0, 1.0);
      diffuseColor = vec4(diffuseColor.rgb * mix(vColor.rgb, vec3(1.0), bare), 1.0);`,
    );
  };
  material.customProgramCacheKey = () => "vehicle-skin";
  return material;
}

export function createVehicleLayer(
  map: MlMap,
  Mercator: MercatorCtor,
  id: string,
  origin: LL,
  minZoom: number,
): VehicleLayer {
  const scene = new THREE.Scene();
  const sky = new THREE.HemisphereLight(0xfff8ec, 0x8a8170, 2.2);
  const sun = new THREE.DirectionalLight(0xffffff, 1.8);
  sun.position.set(-0.6, 1, 0.8); // the same sun as glbLayer.ts
  scene.add(sky, sun);

  const paint = new THREE.MeshPhongMaterial({ shininess: 70, specular: 0x555555 });
  const glass = new THREE.MeshPhongMaterial({
    color: 0x1d262e,
    shininess: 120,
    specular: 0xaab4bd,
  });
  const trim = new THREE.MeshLambertMaterial({ vertexColors: true });
  const lamps = new THREE.MeshBasicMaterial({ vertexColors: true });
  const glow = new THREE.MeshBasicMaterial({
    vertexColors: true,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    side: THREE.DoubleSide,
  });
  const beams = glow.clone(); // headlight pools, which daylight hides completely
  beams.opacity = 0;
  const people = new THREE.MeshLambertMaterial({
    side: THREE.DoubleSide,
    emissiveIntensity: 0,
  });
  const materials = { paint, glass, trim, lamps, glow, beams, people };

  const o = Mercator.fromLngLat(origin, 0);
  const s = o.meterInMercatorCoordinateUnits();
  // Models are Y-up with +X forward and -Z north; mercator is Z-up with +Y south.
  const base = new THREE.Matrix4()
    .makeTranslation(o.x, o.y, o.z ?? 0)
    .scale(new THREE.Vector3(s, -s, s))
    .multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2));

  const pictured = new Set<THREE.MeshLambertMaterial>();
  const models = new Map<string, { meshes: THREE.InstancedMesh[]; max: number }>();
  const skins = new Map<THREE.Texture, THREE.Material>();
  const camera = new THREE.Camera();
  const mvp = new THREE.Matrix4();
  const at = new THREE.Matrix4();
  const nose = new THREE.Matrix4();
  const colour = new THREE.Color();
  let renderer: THREE.WebGLRenderer | null = null;

  return {
    id,
    type: "custom",
    renderingMode: "3d",
    onAdd(_map, gl) {
      renderer = new THREE.WebGLRenderer({ canvas: map.getCanvas(), context: gl, antialias: true });
      renderer.autoClear = false;
    },
    onRemove() {
      for (const { meshes } of models.values())
        for (const m of meshes) {
          m.geometry.dispose();
          m.dispose();
        }
      for (const m of Object.values(materials)) m.dispose();
      for (const [map, m] of skins) {
        map.dispose();
        m.dispose();
      }
      for (const m of pictured) {
        m.map?.dispose();
        m.dispose();
      }
      people.map?.dispose();
      renderer?.dispose();
      renderer = null;
    },
    render(_gl, args) {
      if (!renderer || map.getZoom() < minZoom) return;
      mvp.fromArray(args.defaultProjectionData.mainMatrix as unknown as number[]);
      camera.projectionMatrix.copy(mvp).multiply(base);
      renderer.resetState();
      renderer.render(scene, camera);
    },
    addModel(modelId, model, max) {
      const meshes: THREE.InstancedMesh[] = [];
      const add = (geometry: THREE.BufferGeometry, material: THREE.Material, tinted: boolean) => {
        const mesh = new THREE.InstancedMesh(geometry, material, max);
        mesh.count = 0;
        mesh.visible = false; // until it is placed
        mesh.frustumCulled = false; // the camera matrix holds everything, so culling cannot work
        if (tinted)
          mesh.instanceColor = new THREE.InstancedBufferAttribute(
            new Float32Array(max * 3).fill(1),
            3,
          );
        scene.add(mesh);
        meshes.push(mesh);
      };
      for (const part of Object.keys(materials) as (keyof typeof materials)[]) {
        const geometry = model[part];
        if (geometry) add(geometry, materials[part], part === "paint" || !!model.tintAll);
      }
      if (model.skin) {
        const { geometry, map: image } = model.skin;
        let material = skins.get(image);
        if (!material) skins.set(image, (material = skinMaterial(image)));
        add(geometry, material, true);
      }
      models.set(modelId, { meshes, max });
    },
    addMesh(modelId, { geometry, material }, max) {
      const { map: picture } = material as THREE.MeshStandardMaterial;
      let paper = [...pictured].find((m) => m.map === picture);
      if (!paper) {
        // Signs throw the light of headlamps back, so their picture stays readable after dark.
        paper = new THREE.MeshLambertMaterial({
          map: picture,
          emissive: 0xffffff,
          emissiveMap: picture,
          emissiveIntensity: 0,
        });
        pictured.add(paper);
      }
      const mesh = new THREE.InstancedMesh(geometry, paper, max);
      mesh.count = 0;
      mesh.frustumCulled = false;
      scene.add(mesh);
      models.set(modelId, { meshes: [mesh], max });
    },
    place(modelId, copies) {
      const entry = models.get(modelId);
      if (!entry) return;
      const n = Math.min(copies.length, entry.max);
      for (let i = 0; i < n; i++) {
        const { c, ux, uy, z = 0, climb = 0, tint } = copies[i] as Placed;
        const p = Mercator.fromLngLat(c, 0);
        at.makeRotationY(Math.atan2(uy, ux));
        if (climb) at.multiply(nose.makeRotationZ(Math.atan(climb)));
        at.setPosition((p.x - o.x) / s, z, (p.y - o.y) / s);
        if (tint) colour.set(tint);
        for (const m of entry.meshes) {
          m.setMatrixAt(i, at);
          if (tint && m.instanceColor) m.setColorAt(i, colour);
        }
      }
      for (const m of entry.meshes) {
        m.count = n;
        m.visible = n > 0; // most kinds of tram and bus are not out at any one time
        m.instanceMatrix.needsUpdate = true;
        if (m.instanceColor) m.instanceColor.needsUpdate = true;
      }
      map.triggerRepaint();
    },
    setPeoplePicture(picture) {
      people.map = people.emissiveMap = picture;
      people.emissive.set(0xffffff);
      people.needsUpdate = true;
    },
    setDarkness(d) {
      sky.intensity = 2.2 * (1 - 0.72 * d);
      sun.intensity = 1.8 * (1 - d);
      people.emissiveIntensity = 0.3 * d; // or dark clothes cannot be seen on a dark street
      glow.opacity = 0.2 + 0.8 * d;
      beams.opacity = d;
      for (const m of pictured) m.emissiveIntensity = 0.55 * d;
      map.triggerRepaint();
    },
  };
}
