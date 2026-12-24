// The square tiles the map is sold in. One fixed grid over the whole area, from Harold Hill to
// Billericay, counted from the south-west. Pure TypeScript: no React, no map imports.
export type TileId = string; // "col_row"
type LL = [number, number];

// Millionths of a degree, so tile edges are exact whole numbers.
const WEST = 201_600;
const SOUTH = 51_577_500; // chosen so that the High Street lies inside one row
const STEP_LON = 7_200;
const STEP_LAT = 4_500;
export const GRID_COLS = 35;
export const GRID_ROWS = 19;

const idOf = (col: number, row: number): TileId | null =>
  col >= 0 && col < GRID_COLS && row >= 0 && row < GRID_ROWS ? `${col}_${row}` : null;

export function tileColRow(id: TileId): [number, number] {
  const [col = 0, row = 0] = id.split("_").map(Number);
  return [col, row];
}

/** The tile a point is in, or null outside the grid. */
export function tileIdAt(p: LL): TileId | null {
  return idOf(
    Math.floor((Math.round(p[0] * 1e6) - WEST) / STEP_LON),
    Math.floor((Math.round(p[1] * 1e6) - SOUTH) / STEP_LAT),
  );
}

export interface Bounds {
  w: number;
  s: number;
  e: number;
  n: number;
}

export function tileBounds(id: TileId): Bounds {
  const [col, row] = tileColRow(id);
  return {
    w: (WEST + col * STEP_LON) / 1e6,
    s: (SOUTH + row * STEP_LAT) / 1e6,
    e: (WEST + (col + 1) * STEP_LON) / 1e6,
    n: (SOUTH + (row + 1) * STEP_LAT) / 1e6,
  };
}

export function tileCentre(id: TileId): LL {
  const b = tileBounds(id);
  return [(b.w + b.e) / 2, (b.s + b.n) / 2];
}

/** The tiles that share a side with this one. */
export function neighbours(id: TileId): TileId[] {
  const [c, r] = tileColRow(id);
  return [idOf(c, r + 1), idOf(c + 1, r), idOf(c, r - 1), idOf(c - 1, r)].filter(
    (t): t is TileId => t !== null,
  );
}
