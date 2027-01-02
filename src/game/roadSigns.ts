// The road signs of each tile, read from roadsigns.json. roadSignPlanner.ts places them ahead of
// time, and streetLayer.ts draws them. Pure TypeScript: no React, no map imports.
import { CITY } from "./city";
import { tileBounds, tileIdAt, type TileId } from "./grid";
import type { LL } from "./traffic";

/** The objects in public/models/roadsigns.glb. Files hold places in this list, so only add to it. */
export const SIGN_KINDS = [
  "stop",
  "noEntry",
  "roundaboutRight",
  "roundaboutLeft",
  "buses",
  "speed30",
  "speed50",
  "speed60",
  "speed70",
  "speed90",
  "turnLeft",
  "turnRight",
  "ahead",
  "noWaiting",
] as const;
export type SignKind = (typeof SIGN_KINDS)[number];

export const SIGN_CREDIT =
  'Road signs cut down from "<a href="https://sketchfab.com/3d-models/traffic-sign-boards-collection-0a22c7fd4ee44f8dada844d1ca48af30">Traffic Sign Boards collection</a>" by <a href="https://sketchfab.com/grapxly">Grapxly</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>';

export interface RoadSign {
  kind: SignKind;
  c: LL;
  /** The way the traffic that reads it is heading, in degrees from north. */
  heading: number;
}

/** Four numbers a sign: millionths of a degree east and north of the tile's corner, heading, kind. */
export type PackedSigns = Record<TileId, number[]>;

export function packSigns(signs: RoadSign[]): PackedSigns {
  const out: PackedSigns = {};
  for (const { kind, c, heading } of signs) {
    const id = tileIdAt(c);
    if (!id) continue;
    const { w, s } = tileBounds(id);
    (out[id] ??= []).push(
      Math.round((c[0] - w) * 1e6),
      Math.round((c[1] - s) * 1e6),
      (Math.round(heading) + 360) % 360,
      SIGN_KINDS.indexOf(kind),
    );
  }
  return out;
}

export function signsIn(packed: PackedSigns, id: TileId): RoadSign[] {
  const all = packed[id] ?? [];
  const { w, s } = tileBounds(id);
  const out: RoadSign[] = [];
  for (let i = 0; i + 3 < all.length; i += 4) {
    const [x = 0, y = 0, heading = 0, kind = 0] = all.slice(i, i + 4);
    out.push({ kind: SIGN_KINDS[kind] ?? "stop", c: [w + x / 1e6, s + y / 1e6], heading });
  }
  return out;
}

/** Without the file the streets only lack their signs. */
export async function loadSigns(): Promise<PackedSigns> {
  try {
    const res = await fetch(`/${CITY.data}/roadsigns.json`);
    return res.ok ? ((await res.json()) as PackedSigns) : {};
  } catch {
    return {};
  }
}
