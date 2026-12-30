// How the ordinary buildings of Ružinov, Nivy and Nové Mesto differ from those of Petržalka, by
// neighbourhood. The map data gives every building a letter (tools/osm/slovak.py); here some of them
// get another one from where they stand, so that the tiles stay as they are. Sources and guesses are
// in docs/build/east-looks.md. Pure TypeScript: no three.js and no map imports.
import type { DrawnPlot } from "@/game/rules";

/** w walk-up with a tiled roof, b block with rows of coloured balconies, k villa on the hill. */
export type Look = NonNullable<DrawnPlot["y"]> | "w" | "b" | "k";

/** What a neighbourhood is made of. "other" keeps the letters of the map data. */
type Quarter = "walkups" | "estate" | "village" | "offices" | "hill" | "mixed" | "other";

// The middles of the neighbourhoods, as in AREAS of tools/osm/slovak.py. A building belongs to the nearest.
const QUARTERS: [lng: number, lat: number, quarter: Quarter][] = [
  [17.1314, 48.15, "walkups"], // Nivy
  [17.1425, 48.1514, "walkups"], // Ružová dolina
  [17.1382, 48.1562, "walkups"], // Starý Ružinov
  [17.1491, 48.1604, "walkups"], // Štrkovec
  [17.1576, 48.1535, "estate"], // Trávniky
  [17.1645, 48.1493, "estate"], // Ružinov
  [17.1686, 48.1603, "estate"], // Ostredky
  [17.1715, 48.153, "estate"], // Pošeň
  [17.1668, 48.1695, "village"], // Trnávka
  [17.1679, 48.143, "village"], // Prievoz
  [17.1413, 48.1445, "offices"], // Mlynské nivy
  [17.1064, 48.169, "hill"], // Koliba
  [17.115, 48.164, "hill"], // Vinohrady
  [17.118, 48.1683, "hill"], // Vtáčnik
  [17.1139, 48.1775, "hill"], // Ahoj
  [17.1299, 48.1729, "mixed"], // Slovany
  [17.1372, 48.1743, "mixed"], // Zátišie
  [17.1347, 48.1694, "mixed"], // Ľudová štvrť
  [17.1322, 48.1615, "mixed"], // Tehelné pole
  [17.1439, 48.1663, "mixed"], // Pasienky
  [17.1584, 48.1749, "mixed"], // Mierová kolónia
  // West of the Old Town: Karlova Ves, Dúbravka and Devín.
  [17.0385, 48.1635, "walkups"], // Karlova Ves
  [17.0465, 48.1565, "estate"], // Dlhé diely
  [17.0295, 48.1605, "hill"], // Kútiky
  [17.036, 48.156, "offices"], // Riviéra
  [17.041, 48.152, "hill"], // Botanická záhrada
  [17.0285, 48.167, "offices"], // Patrónka
  [17.008, 48.163, "hill"], // Staré Grunty
  [17.036, 48.1885, "estate"], // Dúbravka
  [17.024, 48.19, "hill"], // Záluhy
  [17.051, 48.1875, "estate"], // Bory
  [16.985, 48.1745, "village"], // Devín
  [17.0, 48.183, "village"], // Devínska Kobyla
  // Their neighbours, which keep their looks.
  [17.09, 48.1679, "other"], // Kramáre
  [17.0975, 48.1605, "other"], // Kalvária
  [17.1065, 48.1585, "other"], // Hlavná stanica
  [17.12, 48.1535, "other"], // Blumentál
  [17.119, 48.1455, "other"], // Dunajská
  [17.1275, 48.1435, "other"], // Downtown
  [17.123, 48.141, "other"], // Eurovea
  [17.1255, 48.1345, "other"], // Lido
  [17.13, 48.1217, "other"], // Ovsište
  [17.1542, 48.1348, "other"], // Pálenisko
  [17.1754, 48.129, "other"], // Vlčie hrdlo
  [17.158, 48.108, "other"], // Vlčie hrdlo
];

export function quarterAt([x, y]: readonly [number, number]): Quarter {
  let best: Quarter = "other";
  let least = Infinity;
  for (const [lng, lat, quarter] of QUARTERS) {
    const d = ((x - lng) * 0.667) ** 2 + (y - lat) ** 2;
    if (d < least) [least, best] = [d, quarter];
  }
  return best;
}

/** Floors by the map's height, before a look decides how high each one is. */
export const floorsIn = (h: number) => Math.max(1, Math.round((h - 1.4) / 3));

/** The look of a building where it stands. */
export function lookAt(p: Pick<DrawnPlot, "y" | "h" | "k" | "c">): Look {
  const y = p.y ?? "f";
  if (y !== "v" && y !== "f" && y !== "p") return y;
  const quarter = quarterAt(p.c);
  if (quarter === "other") return y;
  const n = floorsIn(p.h);
  // Four floors and more are never a villa: they are one stairway of a block.
  const flats = n >= 4 && (y !== "f" || p.k === "home");
  if (!flats) {
    if (quarter === "hill" && y === "v") return "k";
    return quarter === "offices" && y === "f" && n >= 5 && p.k !== "civic" ? "g" : y;
  }
  if (quarter === "offices") return n >= 5 ? "m" : "w";
  if (n >= 6 || quarter === "estate") return "b";
  return "w";
}
