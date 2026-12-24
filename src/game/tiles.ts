// What is inside each map tile, for its price and the preview before buying. The numbers are in
// public/data/tiles/index.json, worked out by tools/osm/index.ts. No React, no map imports.
import type { TileId } from "./grid";

export interface TileInfo {
  id: TileId;
  name: string; // its main road, or a side street when another tile has that one
  area: string;
  plots: number;
  homes: number;
  shops: number;
  landmarks: number;
  people: number;
  value: number; // cost of building everything in it
  rentPerDay: number; // once everything in it is built
  shopArea: number; // m²
  stops: number;
  station: string | null;
}
