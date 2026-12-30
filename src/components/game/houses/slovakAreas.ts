// How the ordinary buildings of Ružinov, Nivy and Nové Mesto differ from those of Petržalka, and
// how the western districts (Karlova Ves, Dúbravka and Devín) get their own looks, by neighbourhood.
// The map data gives every building a letter (tools/osm/slovak.py); here some of them get another one
// from where they stand, so that the tiles stay as they are. Sources and guesses are in
// docs/build/east-looks.md and docs/build/west-looks.md. Pure TypeScript: no three.js and no map imports.
import type { DrawnPlot } from "@/game/rules";

/** w walk-up with a tiled roof, b block with rows of coloured balconies, k villa on the hill,
 * r old Karlova Ves flat-roofed walk-up, e 1980s-90s panel block of Dlhé diely, d Dúbravka block
 * with a hipped tiled roof, c campus/institutional slab with ribbon windows, n new flats with
 * glass balconies, h old village house of Devín. */
export type Look =
  NonNullable<DrawnPlot["y"]> | "w" | "b" | "k" | "r" | "e" | "d" | "c" | "n" | "h";

/** What a neighbourhood is made of. "other" keeps the letters of the map data. */
type Quarter =
  | "walkups"
  | "estate"
  | "village"
  | "offices"
  | "hill"
  | "mixed"
  | "other"
  // West of the Old Town.
  | "karloves"
  | "dlhediely"
  | "modern"
  | "campus"
  | "dubravka"
  | "devin";

// The middles of the eastern neighbourhoods, as in AREAS of tools/osm/slovak.py. A building belongs to the nearest.
const QUARTERS: [lng: number, lat: number, quarter: Quarter][] = [
  [17.1314, 48.15, "walkups"], // Nivy
  [17.1425, 48.1514, "walkups"], // Ružová dolina
  [17.1382, 48.1562, "walkups"], // Staré Ružinov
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
  // Neighbours, which keep their looks.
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

// The three western boroughs as Overture draws them, simplified to about 60 m. Only buildings inside
// them get the western looks, so the old town, Kramáre and Patrónka east of Karlova Ves keep theirs.
const WEST: [number, number][][] = [
  // Devín
  [
    [17.04203, 48.17397],
    [17.03381, 48.17425],
    [17.02976, 48.17569],
    [17.03077, 48.17324],
    [17.02979, 48.17301],
    [17.0257, 48.17712],
    [17.02064, 48.17295],
    [17.01775, 48.17758],
    [17.01439, 48.17969],
    [17.01062, 48.18378],
    [17.01459, 48.18446],
    [17.01345, 48.18562],
    [17.00908, 48.18554],
    [17.00398, 48.1876],
    [17.0014, 48.18893],
    [16.99834, 48.19286],
    [16.99622, 48.19133],
    [16.99673, 48.19046],
    [16.99348, 48.18853],
    [16.98964, 48.19159],
    [16.98284, 48.19308],
    [16.98141, 48.18827],
    [16.98031, 48.18737],
    [16.97653, 48.1871],
    [16.97745, 48.18231],
    [16.97549, 48.1766],
    [16.97623, 48.17216],
    [16.99525, 48.16083],
    [17.01259, 48.15333],
    [17.01836, 48.14846],
    [17.01982, 48.14922],
    [17.01377, 48.15417],
    [17.01603, 48.15564],
    [17.02414, 48.15139],
    [17.02937, 48.14976],
    [17.03314, 48.1511],
    [17.03532, 48.15064],
    [17.0366, 48.15299],
    [17.03809, 48.15282],
    [17.04069, 48.15437],
    [17.0407, 48.15571],
    [17.04194, 48.15561],
    [17.04272, 48.15789],
    [17.04158, 48.15894],
    [17.04435, 48.15818],
    [17.04354, 48.15934],
    [17.04538, 48.16114],
    [17.04043, 48.16381],
    [17.04074, 48.16521],
    [17.04292, 48.16438],
    [17.04294, 48.16599],
    [17.04456, 48.16681],
    [17.04137, 48.16808],
    [17.04199, 48.16905],
    [17.04626, 48.16797],
    [17.03979, 48.17182],
    [17.04289, 48.17267],
  ],
  // Bratislava-Karlova Ves
  [
    [17.06441, 48.17854],
    [17.06264, 48.17688],
    [17.06406, 48.17548],
    [17.06, 48.17506],
    [17.0594, 48.17322],
    [17.05412, 48.17544],
    [17.05327, 48.17466],
    [17.05296, 48.17067],
    [17.05121, 48.17114],
    [17.05027, 48.16997],
    [17.0444, 48.17037],
    [17.04618, 48.16745],
    [17.04224, 48.16912],
    [17.0415, 48.16862],
    [17.04456, 48.16681],
    [17.04294, 48.16599],
    [17.04292, 48.16438],
    [17.04074, 48.16521],
    [17.04043, 48.16381],
    [17.04538, 48.16114],
    [17.04354, 48.15934],
    [17.04435, 48.15818],
    [17.04158, 48.15894],
    [17.04272, 48.15789],
    [17.04194, 48.15561],
    [17.0407, 48.15571],
    [17.04069, 48.15437],
    [17.03809, 48.15282],
    [17.0366, 48.15299],
    [17.03532, 48.15064],
    [17.03314, 48.1511],
    [17.02836, 48.14989],
    [17.01661, 48.15571],
    [17.01377, 48.15417],
    [17.01842, 48.15096],
    [17.01982, 48.14922],
    [17.01836, 48.14846],
    [17.023, 48.14306],
    [17.02719, 48.14079],
    [17.03834, 48.13979],
    [17.0572, 48.14373],
    [17.05736, 48.14179],
    [17.06296, 48.14227],
    [17.07353, 48.14061],
    [17.07426, 48.14419],
    [17.07653, 48.14677],
    [17.07722, 48.15314],
    [17.07641, 48.16462],
    [17.07789, 48.16731],
    [17.07213, 48.17101],
    [17.0739, 48.17209],
    [17.07388, 48.17413],
    [17.07149, 48.17611],
  ],
  // Bratislava-Dúbravka
  [
    [17.03681, 48.20199],
    [17.03118, 48.20298],
    [17.0208, 48.2026],
    [17.00692, 48.20397],
    [17.00538, 48.20264],
    [17.00743, 48.20012],
    [17.01243, 48.19807],
    [17.01307, 48.19052],
    [17.01135, 48.18882],
    [17.01459, 48.18446],
    [17.01062, 48.18378],
    [17.01439, 48.17969],
    [17.01775, 48.17758],
    [17.02064, 48.17295],
    [17.0257, 48.17712],
    [17.02979, 48.17301],
    [17.03077, 48.17324],
    [17.02976, 48.17569],
    [17.03381, 48.17425],
    [17.04073, 48.17455],
    [17.04289, 48.17267],
    [17.03979, 48.17182],
    [17.04472, 48.16937],
    [17.0444, 48.17037],
    [17.05027, 48.16997],
    [17.05121, 48.17114],
    [17.05296, 48.17067],
    [17.05327, 48.17466],
    [17.05412, 48.17544],
    [17.05912, 48.17321],
    [17.06, 48.17506],
    [17.06406, 48.17548],
    [17.05897, 48.17906],
    [17.05374, 48.18022],
    [17.04743, 48.1846],
    [17.04518, 48.18841],
    [17.04191, 48.19922],
  ],
];

// The area of Dlhé diely (OSM boundary), which touches Karlova Ves and Kútiky and has its own 1980s-90s blocks.
const DLHE_DIELY: [number, number][] = [
  [17.03557, 48.15127],
  [17.0447, 48.14923],
  [17.04771, 48.14769],
  [17.05621, 48.14774],
  [17.05605, 48.14974],
  [17.05414, 48.15168],
  [17.05317, 48.15488],
  [17.04899, 48.15777],
  [17.04435, 48.15818],
  [17.04209, 48.15923],
  [17.04158, 48.15894],
  [17.04272, 48.15789],
  [17.04194, 48.15561],
  [17.0407, 48.15571],
  [17.04069, 48.15437],
  [17.03958, 48.15437],
  [17.03809, 48.15282],
  [17.0366, 48.15299],
];

// The western neighbourhoods, by their real centres (OSM quarters). Dlhé diely is the polygon above.
const WEST_QUARTERS: [lng: number, lat: number, quarter: Quarter][] = [
  [16.985, 48.1745, "devin"], // Devín
  [17.0505, 48.1615, "karloves"], // old Karlova Ves and Kútiky
  [17.068, 48.1585, "campus"], // Staré Grunty, Mlynská dolina and the SAV campus
  [17.063, 48.1498, "modern"], // Riviéra
  [17.073, 48.1463, "modern"], // Botanická záhrada
  [17.036, 48.1885, "dubravka"], // Dúbravka
  [17.045, 48.181, "modern"], // Záluhy and the new blocks above Dúbravka
];

function inside(p: readonly [number, number], ring: readonly [number, number][]): boolean {
  let hit = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, yi] = ring[i] as [number, number];
    const [xj, yj] = ring[j] as [number, number];
    if (yi > p[1] !== yj > p[1] && p[0] < ((xj - xi) * (p[1] - yi)) / (yj - yi) + xi) hit = !hit;
  }
  return hit;
}

const inWest = (p: readonly [number, number]) => WEST.some((ring) => inside(p, ring));

export function quarterAt([x, y]: readonly [number, number]): Quarter {
  if (inWest([x, y])) {
    if (inside([x, y], DLHE_DIELY)) return "dlhediely";
    let best: Quarter = "devin";
    let least = Infinity;
    for (const [lng, lat, quarter] of WEST_QUARTERS) {
      const d = ((x - lng) * 0.667) ** 2 + (y - lat) ** 2;
      if (d < least) [least, best] = [d, quarter];
    }
    return best;
  }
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
export function lookAt(p: Pick<DrawnPlot, "y" | "h" | "k" | "c" | "a">): Look {
  const y = p.y ?? "f";
  if (y !== "v" && y !== "f" && y !== "p") return y;
  const quarter = quarterAt(p.c);
  if (quarter === "other") return y;
  const n = floorsIn(p.h);
  // Four floors and more are never a villa: they are one stairway of a block.
  const flats = n >= 4 && (y !== "f" || p.k === "home");

  if (!flats) {
    if (quarter === "devin" && p.k === "home") return "h";
    if ((quarter === "karloves" || quarter === "dlhediely") && p.k === "home") return "k";
    if (quarter === "hill" && y === "v") return "k";
    // Large public buildings of the west are institutional slabs with bands of windows, not plain boxes.
    const west =
      quarter === "karloves" ||
      quarter === "dlhediely" ||
      quarter === "modern" ||
      quarter === "campus" ||
      quarter === "dubravka";
    if (
      west &&
      (p.k === "civic" || p.k === "generic") &&
      y === "f" &&
      (n >= 3 || p.a >= 700 || (quarter === "campus" && p.a >= 350))
    )
      return "c";
    if (quarter === "offices" && y === "f" && n >= 5 && p.k !== "civic") return "g";
    return y;
  }

  if (quarter === "offices") return n >= 5 ? "m" : "w";
  if (quarter === "karloves") return n >= 10 ? "n" : "r";
  if (quarter === "dlhediely") return "e";
  if (quarter === "modern") return "n";
  if (quarter === "campus") return p.a >= 600 ? "c" : "n";
  if (quarter === "dubravka") return n >= 9 ? "b" : n >= 6 ? "d" : "w";
  if (quarter === "village" || quarter === "devin") return n >= 6 ? "b" : "w";
  if (n >= 6 || quarter === "estate") return "b";
  return "w";
}
