// Names for plots of the tile files that the map data leaves blank or has wrong, by plot id.
// They are put on as a tile loads, so rebuilding the map with tiles.py cannot lose them.
// Pure data: no React, no map imports.
import type { Plot } from "./rules";

const PLOT_NAMES: Record<number, string> = {
  // Schools: the main building on each school site in OpenStreetMap, so each site counts once.
  10731: "Hilldene Primary School",
  10806: "St Ursula's Catholic Primary School",
  12797: "Ingrebourne School",
  13751: "Lime Academy Ravensbourne",
  17153: "Drapers' Brookside Primary School",
  17944: "Redden Court School",
  19534: "Drapers' Pyrgo Priory School",
  20043: "Harold Court Primary School",
  20746: "Dycorts School",
  20751: "Drapers' Academy",
  83307: "Squirrels Heath Infant School",
  84383: "St Mary's Hare Park School",
  84411: "The Royal Liberty School", // its oldest building, Hare Hall, is a landmark
  // Hilldene shops in Harold Hill: Overture places of December 2026, matched by address.
  14244: "TSB Bank",
  14291: "Co-op Food",
  14299: "Greggs",
  14309: "Inkd Tattoo Studio", // was Somerfield, a name that left the high street in 2011
  14315: "Sainsbury's Local",
  14324: "Barnardo's",
  14326: "Flowergirl",
  14340: "The Tea Cosy",
  14343: "Post Office",
  14355: "Sun City Tanning",
  14372: "L'dees Country Kitchen",
  // Station Road, Harold Wood: same source.
  18470: "Co-op Food",
  18490: "Post Office",
  18541: "Haart Estate Agents",
  // 1 Chelmsford Road, Shenfield: the cycle shop has closed (Overture places, December 2026).
  32590: "Del's Boutique",
  // The football pitch in Harold Wood Park, where the club plays (midessex.com).
  19857: "Harold Wood Athletic FC",
  // The Deer's Rest is the landmark at plot 14965. These are houses near its postcode.
  14931: "",
  74457: "",
};

/** Gives a plot its corrected name, if it has one. An empty name takes a wrong one away. */
export function withName<P extends Plot>(p: P): P {
  const name = PLOT_NAMES[p.id];
  if (name === undefined) return p;
  const { n: _, ...rest } = p;
  return (name ? { ...rest, n: name } : rest) as P;
}
export const NAMED_PLOTS = Object.keys(PLOT_NAMES).map(Number);
