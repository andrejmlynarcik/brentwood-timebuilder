// Reads the street lamps from lamps.json. They are placed by lampPlanner.ts, ahead of time.
import { tileBounds, tileIdAt, type TileId } from "./grid";
import type { LL } from "./traffic";

/** The lamps of each tile: millionths of a degree east and north of its corner, one after another. */
export type PackedLamps = Record<TileId, number[]>;

export function packLamps(lamps: LL[]): PackedLamps {
  const out: PackedLamps = {};
  for (const c of lamps) {
    const id = tileIdAt(c);
    if (!id) continue;
    const b = tileBounds(id);
    (out[id] ??= []).push(Math.round((c[0] - b.w) * 1e6), Math.round((c[1] - b.s) * 1e6));
  }
  return out;
}

export function lampsIn(packed: PackedLamps, id: TileId): LL[] {
  const xy = packed[id] ?? [];
  const b = tileBounds(id);
  const out: LL[] = [];
  for (let i = 0; i + 1 < xy.length; i += 2)
    out.push([b.w + (xy[i] ?? 0) / 1e6, b.s + (xy[i + 1] ?? 0) / 1e6]);
  return out;
}
