// Everything on the ground of the whole map, for the scripts that place things on it.
import { existsSync, readFileSync, readdirSync } from "node:fs";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { GLB_MODELS } from "../../src/game/glbModels";
import type { LampGround } from "../../src/game/lampPlanner";
import { bridgeGround } from "../../src/game/bridges";
import { CITY } from "../../src/game/city";
import { NO_OLD_TOWN, type Raw, type RawStreet } from "../../src/game/data";
import { flyoverGround, setFlyovers, unpackFlyovers } from "../../src/game/flyovers";
import type { TileData } from "../../src/game/tileLoader";
import { KX, KY, buildGraph, networkFrom, type LL } from "../../src/game/traffic";

export const DIR = `public/${CITY.data}`;
export const read = <T>(f: string) => JSON.parse(readFileSync(`${DIR}/${f}`, "utf8")) as T;
if (existsSync(`${DIR}/flyovers.json`)) setFlyovers(unpackFlyovers(read("flyovers.json")));
// Only Brentwood has an old town outside its tiles.
export const oldTown = CITY.id === "brentwood" ? read<Raw>("brentwood.json") : NO_OLD_TOWN;
const base = oldTown;
const street: Pick<RawStreet, "stops" | "lamps" | "platforms" | "tracks"> =
  CITY.id === "brentwood"
    ? read<RawStreet>("brentwood-street.json")
    : { stops: [], lamps: [], platforms: [], tracks: [] };
const tiles = readdirSync(`${DIR}/tiles`)
  .filter((f) => f !== "index.json")
  .sort()
  .map((f) => read<TileData>(`tiles/${f}`));

/** What the hand-made models cover on the ground: some have steps, walls or yards past their plot. */
async function modelShapes(): Promise<LL[][]> {
  const LOW_M = 0.3; // paving and kerbs may have a lamp on them
  const CELL_M = 0.5;
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  // Only the shapes matter here, and pictures cannot be decoded outside a browser.
  loader.register(() => ({ name: "no-pictures", loadTexture: async () => new THREE.Texture() }));
  const out: LL[][] = [];
  for (const { url, at, rotation } of Object.values(GLB_MODELS)) {
    const file = readFileSync(`public${url}`);
    const bytes = file.buffer.slice(file.byteOffset, file.byteOffset + file.byteLength);
    const { scene } = await loader.parseAsync(bytes as ArrayBuffer, "");
    scene.rotation.y = (-rotation * Math.PI) / 180;
    scene.updateMatrixWorld(true);
    const seen = new Set<string>();
    scene.traverse((o) => {
      const mesh = o as THREE.Mesh;
      if (!mesh.isMesh) return;
      for (let up: THREE.Object3D | null = o; up; up = up.parent)
        if (/Interior$/i.test(up.name)) return;
      const pos = mesh.geometry.getAttribute("position");
      const index = mesh.geometry.index;
      const corner = (i: number) =>
        new THREE.Vector3()
          .fromBufferAttribute(pos, index ? index.getX(i) : i)
          .applyMatrix4(mesh.matrixWorld);
      for (let i = 0; i + 2 < (index?.count ?? pos.count); i += 3) {
        const t = [corner(i), corner(i + 1), corner(i + 2)] as const;
        if (Math.max(...t.map((v) => v.y)) < LOW_M) continue;
        const key = t.map((v) => `${Math.round(v.x / CELL_M)},${Math.round(v.z / CELL_M)}`);
        const id = [...new Set(key)].sort().join(" ");
        if (seen.has(id)) continue; // the detail of a wall adds nothing to its outline
        seen.add(id);
        out.push(t.map((v): LL => [at[0] + v.x / KX, at[1] - v.z / KY]));
      }
    });
  }
  return out;
}

const { signals, origin } = buildGraph(networkFrom(read("network.json")));
export const ground: LampGround = {
  roads: [...base.roads, ...tiles.flatMap((t) => t.roads)].map(([cls, line, name]) => ({
    cls,
    line,
    ...(name && { name }),
  })),
  plots: [...base.plots, ...tiles.flatMap((t) => t.plots)],
  water: [...base.water, ...tiles.flatMap((t) => t.water)],
  rail: [...base.rail, ...street.tracks, ...tiles.flatMap((t) => t.rail)],
  solid: [
    ...[...street.platforms, ...tiles.flatMap((t) => t.street?.platforms ?? [])].map((p) => p.g),
    ...(await modelShapes()),
    ...bridgeGround(),
    ...flyoverGround(),
  ],
  posts: [
    ...[...street.stops, ...tiles.flatMap((t) => t.street?.stops ?? [])].map((s): LL => [
      s[0],
      s[1],
    ]),
    ...signals.heads.flatMap((h) =>
      h.posts.map((p): LL => [origin[0] + p[0] / KX, origin[1] + p[1] / KY]),
    ),
  ],
  real: [...street.lamps, ...tiles.flatMap((t) => t.street?.lamps ?? [])],
};
