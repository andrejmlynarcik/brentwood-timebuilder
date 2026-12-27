// The open-air car parks and their bays, read from carparks.json. carParkPlanner.ts marks the bays
// out ahead of time. How full they are follows the clock: `parkedShare` in daylight.ts.
// No React, no map imports.
import { CITY } from "./city";
import { tileBounds, type TileId } from "./grid";
import { KX, KY, type LL } from "./traffic";

/** Points are millionths of a degree east and north of the tile's corner. */
export interface PackedCarParks {
  /** The outline of each car park, x then y. */
  areas: number[][];
  /** Straight rows of bays: the middle of the first bay, the cars' heading, and how many bays. */
  rows: [x: number, y: number, heading: number, count: number, parallel?: 1][];
}
export type CarParkFile = Record<TileId, PackedCarParks>;

/** From one bay to the next: side by side, and nose to tail along a kerb. */
export const BAY_M = 2.7;
export const KERB_BAY_M = 6.4;
/** Half a car as drawn, along and across. */
export const HALF_CAR: LL = [2.8, 1.12];

export interface Bay {
  c: LL;
  heading: number; // degrees clockwise from north
  /** The bay is taken while the car parks are fuller than this, 0 to 1. */
  order: number;
  /** A whole number that settles which model and colour stands here. */
  pick: number;
}

export interface CarParks {
  areas: LL[][];
  bays: Bay[];
  /** The painted lines between the bays. */
  lines: [LL, LL][];
}

const NONE: CarParks = { areas: [], bays: [], lines: [] };

/** From one bay of a row to the next, in metres east and north. */
export function stepOf(heading: number, parallel: boolean): LL {
  const a = (heading * Math.PI) / 180;
  return parallel
    ? [Math.sin(a) * KERB_BAY_M, Math.cos(a) * KERB_BAY_M]
    : [Math.cos(a) * BAY_M, -Math.sin(a) * BAY_M];
}

const mixed = (n: number) => {
  let h = Math.imul(n ^ (n >>> 15), 2246822519);
  h = Math.imul(h ^ (h >>> 13), 3266489917);
  return (h ^ (h >>> 16)) >>> 0;
};

export function carParksIn(file: CarParkFile, id: TileId): CarParks {
  const packed = file[id];
  if (!packed) return NONE;
  const { w, s } = tileBounds(id);
  const at = (x: number, y: number): LL => [w + x / 1e6, s + y / 1e6];
  const bays: Bay[] = [];
  const lines: [LL, LL][] = [];
  for (const [x, y, heading, count, parallel] of packed.rows) {
    const first = at(x, y);
    const [dx, dy] = stepOf(heading, !!parallel);
    const place = (k: number, ex = 0, ey = 0): LL => [
      first[0] + (dx * k + ex) / KX,
      first[1] + (dy * k + ey) / KY,
    ];
    for (let k = 0; k < count; k++) {
      const seed = mixed(Math.imul(x + 7 * k, 73856093) ^ Math.imul(y + 13 * k, 19349663));
      // People park either way round.
      const turned = !parallel && seed % 3 === 0 ? 180 : 0;
      bays.push({
        c: place(k),
        heading: (heading + turned) % 360,
        order: ((seed >>> 4) % 1000) / 1000,
        pick: mixed(seed + 1) >>> 4,
      });
    }
    // Lines run along the cars, or across the kerb where they stand nose to tail.
    const a = (heading * Math.PI) / 180;
    const [ex, ey] = parallel
      ? [Math.cos(a) * 1.1, -Math.sin(a) * 1.1]
      : [Math.sin(a) * 2.5, Math.cos(a) * 2.5];
    for (let k = 0; k <= count; k++) lines.push([place(k - 0.5, ex, ey), place(k - 0.5, -ex, -ey)]);
  }
  return {
    areas: packed.areas.map((xy) =>
      Array.from({ length: xy.length / 2 }, (_, i) => at(xy[2 * i] ?? 0, xy[2 * i + 1] ?? 0)),
    ),
    bays,
    lines,
  };
}

/** Car parks are decoration: without their file the game runs the same. */
export async function loadCarParks(): Promise<CarParkFile> {
  try {
    const res = await fetch(`/${CITY.data}/carparks.json`);
    return res.ok ? ((await res.json()) as CarParkFile) : {};
  } catch {
    return {};
  }
}
