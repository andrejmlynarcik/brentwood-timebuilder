// Bays that are kept for reserved parking only: no other car parks in them, the tarmac is marked
// in yellow and the spot stays empty when the car park is full. A bay is named by its tile, its row
// in that tile's carparks.json and its place in the row (0 is the row's first bay).
// Pure data: no React, no map imports.
import { ofCity } from "./city";
import type { TileId } from "./grid";

export interface ReservedBay {
  tile: TileId;
  row: number;
  bay: number;
  /** Painted on the tarmac, in capitals. */
  label: string;
}

const BRATISLAVA: ReservedBay[] = [
  // The car park in front of Strečnianska 18: the bay in the top left corner, first bay
  // of the kerb row along the building. Kept for the red Toyota Yaris Cross in parked.ts.
  { tile: "8_5", row: 3, bay: 0, label: "RESERVED" },
];

/** Tile names repeat from city to city, so each city has a list of its own. */
export const RESERVED_BAYS = ofCity({ brentwood: [], bratislava: BRATISLAVA, london: [] });
