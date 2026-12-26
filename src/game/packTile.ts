// Keeps a loaded tile small. A player can own over a thousand tiles, and their outlines as ordinary
// arrays would take more memory than a phone has to spare, so they are held as whole numbers in
// one typed array and only turned back into points while the tile is drawn.
// No React, no map imports.
import type { Plot } from "./rules";
import type { TileData } from "./tileLoader";
import type { LL } from "./traffic";

export interface PackedTile {
  /** The plots without their outlines, for the game's sums. */
  plots: Plot[];
  area: string;
  roads: [cls: number, name?: string][];
  rails: number;
  street?: TileData["street"];
  /** Millionths of a degree, x then y: the plots' lines, then roads, rail and water. */
  xy: Int32Array;
  /** How many points each line has. */
  sizes: Uint16Array;
}

export function packTile(t: TileData): PackedTile {
  const lines = [...t.plots.map((p) => p.g), ...t.roads.map((r) => r[1]), ...t.rail, ...t.water];
  const xy = new Int32Array(lines.reduce((n, l) => n + l.length, 0) * 2);
  let i = 0;
  for (const l of lines)
    for (const [x, y] of l) {
      xy[i++] = Math.round(x * 1e6);
      xy[i++] = Math.round(y * 1e6);
    }
  return {
    plots: t.plots.map(({ g: _, ...plot }) => plot),
    area: t.area,
    roads: t.roads.map(([cls, , name]) => (name ? [cls, name] : [cls])),
    rails: t.rail.length,
    ...(t.street && { street: t.street }),
    xy,
    sizes: Uint16Array.from(lines, (l) => l.length),
  };
}

/** Only the roads of a tile, without the work of unpacking its buildings. */
export function packedRoads(p: PackedTile): { cls: number; line: LL[]; name?: string }[] {
  let i = p.sizes.slice(0, p.plots.length).reduce((n, size) => n + size * 2, 0);
  return p.roads.map(([cls, name], k) => {
    const line = Array.from({ length: p.sizes[p.plots.length + k] ?? 0 }, (): LL => [
      (p.xy[i++] ?? 0) / 1e6,
      (p.xy[i++] ?? 0) / 1e6,
    ]);
    return name ? { cls, line, name } : { cls, line };
  });
}

export function unpackTile(p: PackedTile): TileData {
  let i = 0;
  const lines = Array.from(p.sizes, (n) =>
    Array.from({ length: n }, (): LL => [(p.xy[i++] ?? 0) / 1e6, (p.xy[i++] ?? 0) / 1e6]),
  );
  let at = 0;
  const next = () => lines[at++] ?? [];
  return {
    area: p.area,
    plots: p.plots.map((plot) => ({ ...plot, g: next() })),
    roads: p.roads.map(([cls, name]) => (name ? [cls, next(), name] : [cls, next()])),
    rail: Array.from({ length: p.rails }, next),
    water: lines.slice(at),
    ...(p.street && { street: p.street }),
  };
}
