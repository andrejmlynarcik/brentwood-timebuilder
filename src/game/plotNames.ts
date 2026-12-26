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
  // High streets of Chipping Ongar, Ingatestone and Upminster: the name now on the shop front
  // (seen April 2024 to October 2026), where the map data has an earlier one.
  100700: "The Royal Oak", // the real Cock Tavern is at 218 High Street
  123971: "The Ginger Tree",
  124028: "Upsticks",
  102233: "Rise & Reform",
  102231: "Magic Nails & Beauty",
  102228: "GOAT",
  102223: "Fête Lounge",
  102227: "Brow",
  102229: "Beresfords",
  102246: "Welcome",
  102245: "Runactive",
  102244: "James Read Opticians",
  102253: "Brads Barbers",
  102262: "Skin care clinic",
  102268: "Station Shop",
  102271: "Govani Chemist",
  102237: "The Station Pantry",
  102212: "Elbi's",
  102210: "Pieno Lleno",
  102209: "Jack Bunneys",
  102206: "Essex House",
  102202: "Gadgets Outlet",
  102199: "Gadgets Clinic",
  102215: "Superdrug",
  101880: "ODA",
  101871: "The Nail",
  101867: "Glow Beauty",
  101862: "Vintage 51",
  101861: "Nalla Patisserie",
  101855: "Click Hearing",
  101852: "Sushi Handroll",
  101845: "Hays Travel",
  101841: "Johnson Crilly",
  101839: "Brick Lane Bagel Co.",
  101833: "Crazy Beat Records",
  101813: "Chagar Clouds",
  101811: "Alaia's",
  101810: "Korat",
  101812: "MT Nails",
  101808: "Roots",
  101799: "Miahs",
  101804: "Salon 52",
  // The football pitch in Harold Wood Park, where the club plays (midessex.com).
  19857: "Harold Wood Athletic FC",
  // Grounds of other local clubs, from the clubs' and leagues' own pages (December 2026).
  // Hornchurch Stadium, Bridge Avenue, by its map reference on sports-facilities.co.uk.
  99044: "Hornchurch FC",
  20436: "Harold Hill FC", // beside its clubhouse in Kenilworth Avenue
  38935: "Shenfield Association FC", // a pitch at St Martin's School
  104943: "Emerson & Upminster FC", // Upminster Hall Playing Fields
  103193: "Ongar Town FC", // the old ground in Love Lane; the first team plays in Harlow
  56979: "Romford FC", // King George's Playing Fields: the real club shares a ground in Dagenham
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
  21314: "", // the Londis is inside the petrol station
  78920: "",
  83886: "",
  83931: "",
  // Buildings beside petrol stations that carried the name of the station, or of the one before it.
  64626: "Texaco Shop",
  82252: "SPAR",
  91481: "Asda Express",
  36138: "",
  36284: "",
  47498: "",
  71141: "",
  82227: "",
  // Hornchurch, December 2026
  87582: "Harrow Dental Practice",
  91164: "Santander",
  91262: "Sue Ryder",
  91266: "Specsavers",
  91268: "Sukhothai",
  91335: "Umberto's",
  91263: "Luxe Nail Studio",
  91283: "Simply Wafflez",
  91293: "T. Cribb & Sons",
  91330: "Taste of Bengal",
  91332: "Rienna's",
  91338: "Stephensons",
  // Romford, December 2026
  64218: "Papa Johns",
  64226: "Kenlee",
  64233: "Fades and Blades",
  64264: "Andrews",
  67882: "NatWest",
  67884: "The Lamb",
};

/** Gives a plot its corrected name, if it has one. An empty name takes a wrong one away. */
export function withName<P extends Plot>(p: P): P {
  const name = PLOT_NAMES[p.id];
  if (name === undefined) return p;
  const { n: _, ...rest } = p;
  return (name ? { ...rest, n: name } : rest) as P;
}
export const NAMED_PLOTS = Object.keys(PLOT_NAMES).map(Number);
