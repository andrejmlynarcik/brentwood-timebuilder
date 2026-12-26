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
  // The football pitch in Harold Wood Park, where the club plays (midessex.com).
  19857: "Harold Wood Athletic FC",
  // The Deer's Rest is the landmark at plot 14965. These are houses near its postcode.
  14931: "",
  74457: "",
  // Harold Hill, Harold Wood and Gidea Park shop fronts as seen in 2024-2026 street imagery
  // while modelling them (tools/blender/harold/STATUS.md). Empty: no shop there now.
  14238: "Anderson's Bakery",
  14314: "The Drinks Seller",
  14316: "Omar Halal Meats",
  14319: "Robert Parish",
  14330: "Imperial",
  14338: "Ladbrokes",
  14374: "Saint Francis Hospice",
  18452: "Nisa Local",
  18513: "Williams Bakery",
  78981: "Core Club",
  79184: "Highwood Opticians",
  79187: "Harvester Gidea Park",
  79193: "VA Clinic",
  79199: "Co-op Food",
  83675: "Incoo Kebab & Chicken",
  83722: "C.Do Sushi",
  83847: "Elysium",
  83871: "Gentle Touch",
  83873: "SunShine Co.",
  83884: "Hawkins & Sons",
  83933: "Sushi Park",
  83942: "Yebaba",
  84437: "Jennings Bet",
  14104: "",
  14337: "",
  14344: "",
  14350: "",
  21291: "",
  21314: "",
  78920: "",
  83886: "",
  83931: "",
};

/** Gives a plot its corrected name, if it has one. An empty name takes a wrong one away. */
export function withName<P extends Plot>(p: P): P {
  const name = PLOT_NAMES[p.id];
  if (name === undefined) return p;
  const { n: _, ...rest } = p;
  return (name ? { ...rest, n: name } : rest) as P;
}
export const NAMED_PLOTS = Object.keys(PLOT_NAMES).map(Number);
