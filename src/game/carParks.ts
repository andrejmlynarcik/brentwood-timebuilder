// The open-air car parks and their bays, read from carparks.json. carParkPlanner.ts marks the bays
// out ahead of time. How full they are follows the clock: `parkedShare` in daylight.ts.
// No React, no map imports.
import { CITY } from "./city";
import { tileBounds, type TileId } from "./grid";
import { RESERVED_BAYS, type ReservedBay } from "./reservedBays";
import { KX, KY, type LL } from "./traffic";
import { fetchWarm } from "./warmCity";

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

/** A bay kept for reserved parking only: painted yellow, lettered on the tarmac, never filled by chance. */
export interface Reserved {
  c: LL;
  heading: number;
  label: string;
  /** Its four corners. */
  box: LL[];
  /** The middle line the lettering runs along, west to east where it can. */
  line: [LL, LL];
}

export interface CarParks {
  areas: LL[][];
  bays: Bay[];
  /** The painted lines between the bays. */
  lines: [LL, LL][];
  /** Bays kept for reserved parking: not among `bays`, so no other car stands in them. */
  reserved: Reserved[];
}

const NONE: CarParks = { areas: [], bays: [], lines: [], reserved: [] };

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
  const reserved: Reserved[] = [];
  const kept = new Map<number, Map<number, ReservedBay>>();
  for (const r of RESERVED_BAYS)
    if (r.tile === id) {
      const row = kept.get(r.row) ?? new Map<number, ReservedBay>();
      row.set(r.bay, r);
      kept.set(r.row, row);
    }
  for (const [ri, [x, y, heading, count, parallel]] of packed.rows.entries()) {
    const first = at(x, y);
    const [dx, dy] = stepOf(heading, !!parallel);
    const place = (k: number, ex = 0, ey = 0): LL => [
      first[0] + (dx * k + ex) / KX,
      first[1] + (dy * k + ey) / KY,
    ];
    for (let k = 0; k < count; k++) {
      const keep = kept.get(ri)?.get(k);
      if (keep) {
        // Kept for reserved parking: marked out here, left out of `bays` so no other car stands in it.
        const a = (heading * Math.PI) / 180;
        const fw: LL = [Math.sin(a), Math.cos(a)]; // nose direction, east and north
        const side: LL = [Math.cos(a), -Math.sin(a)]; // to the right of the nose, east and north
        const c = place(k);
        const along = parallel ? KERB_BAY_M / 2 - 0.1 : HALF_CAR[0] + 0.25;
        const across = parallel ? HALF_CAR[1] + 0.24 : BAY_M / 2 - 0.05;
        const corner = (fa: number, fc: number): LL => [
          c[0] + (fw[0] * along * fa + side[0] * across * fc) / KX,
          c[1] + (fw[1] * along * fa + side[1] * across * fc) / KY,
        ];
        const road = (p: LL, q: LL): [LL, LL] =>
          // the line is written west to east, so the letters read upright with north at the top
          p[0] <= q[0] ? [p, q] : [q, p];
        reserved.push({
          c,
          heading,
          label: keep.label,
          box: [corner(1, 1), corner(1, -1), corner(-1, -1), corner(-1, 1)],
          line: road(corner(-1, 0), corner(1, 0)),
        });
        continue;
      }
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
    reserved,
  };
}

/** Car parks are decoration: without their file the game runs the same. */
export async function loadCarParks(): Promise<CarParkFile> {
  try {
    const res = await fetchWarm(`/${CITY.data}/carparks.json`);
    return res.ok ? ((await res.json()) as CarParkFile) : {};
  } catch {
    return {};
  }
}
