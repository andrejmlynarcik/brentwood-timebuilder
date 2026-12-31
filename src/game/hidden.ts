// The hidden houses: twelve surprises that each nod to a kind of film or show. Every one is an
// original design with a name of its own, because the game is public. Each town hides them in
// other places, picked from its seed. Pure TypeScript: no React, no map imports.
import { CITY, ofCity } from "./city";
import brentwood from "./hiddenSpots.json";
import bratislava from "./bratislava/hiddenSpots.json";
import london from "./london/hiddenSpots.json";
import { KX, KY, mulberry } from "./traffic";

/** Longitude, latitude, and degrees clockwise that the house is turned to face its road. */
export type Spot = [number, number, number];

/** No model reaches further than this from its middle; build_hidden.py checks it. */
export const HOUSE_RADIUS_M = 10;

export interface HiddenHouse {
  id: string; // also the name of its model file
  name: string;
  genre: string;
  story: string;
}

export const HIDDEN_HOUSES: HiddenHouse[] = [
  {
    id: "tinsel",
    name: "Tinsel Towers",
    genre: "The family Christmas film",
    story:
      "It is always 24 December here. The lights use more electricity than the station, the snow never melts, and somebody is sure they have forgotten something important.",
  },
  {
    id: "wobbly",
    name: "Wobbly Lodge",
    genre: "The cartoon",
    story:
      "The builder threw away the ruler on the first morning. Anything that breaks here is mended by the next episode, and the family has not had a birthday in thirty years.",
  },
  {
    id: "crookwood",
    name: "Crookwood Hall",
    genre: "The haunted house",
    story:
      "Empty since 1897, according to the estate agent, who would not come inside. The light in the tower goes on by itself, and the rent is suspiciously low.",
  },
  {
    id: "studio",
    name: "Studio Cottage",
    genre: "The sitcom",
    story:
      "It has a lovely front room and no front wall. Nobody ever locks the door, everyone sits on the same side of the table, and strangers laugh whenever you drop something.",
  },
  {
    id: "workshop",
    name: "Professor Fizzlewick's Workshop",
    genre: "The mad inventor",
    story:
      "The telescope was meant to go in the garden. The professor says the machine is perfectly safe, from behind the crate, wearing goggles.",
  },
  {
    id: "teapot",
    name: "Teapot Cottage",
    genre: "The fairy tale",
    story:
      "Warm all year round and always smelling faintly of Earl Grey. The path is short in the morning and long after dark, and you should be polite to the mushrooms.",
  },
  {
    id: "bungalow",
    name: "The Perfectly Ordinary Bungalow",
    genre: "The spy film",
    story:
      "A retired couple, two hedges and a garage. They tell the neighbours that the thing in the back garden is a greenhouse, and the neighbours have learned not to ask.",
  },
  {
    id: "saucer",
    name: "Saucer's Rest",
    genre: "The alien visit",
    story:
      "The visitor crossed forty light years without a scratch and then missed the drive. It is waving because it would like to swap insurance details.",
  },
  {
    id: "topsy",
    name: "Topsy House",
    genre: "Children's television",
    story:
      "Everything is the right way up as far as the people inside are concerned. They think the rest of Essex looks silly. Mind the ladder.",
  },
  {
    id: "foxglove",
    name: "Foxglove Cottage",
    genre: "The village mystery",
    story:
      "Such a quiet village, everybody says, for the ninth time this year. The vicar saw nothing, the bicycle is a clue, and the tea has gone cold.",
  },
  {
    id: "saloon",
    name: "The Dusty Boot",
    genre: "The western",
    story:
      "The piano stops when you walk in. Most of the building is front, the cactus has no business growing in this climate, and the horses are parked outside.",
  },
  {
    id: "keep",
    name: "Ember Keep",
    genre: "The fantasy epic",
    story:
      "Three towers, one moat and a tenant who has outgrown the place. The heating is free, but the last two people who came to read the meter are still being looked for.",
  },
];

export interface HiddenPlace {
  house: HiddenHouse;
  at: [number, number];
  rotation: number;
  key: number; // no two spots or houses share one
}

const HIGH_STREET = CITY.centre;
/** So many houses within so many metres of the High Street. The first can be found early on. */
export const RINGS: { within: number; houses: number }[] = [
  { within: 1000, houses: 2 },
  { within: 3500, houses: 4 },
  { within: Infinity, houses: 6 },
];
const APART_M = [300, 900, 2500];

const metres = (a: readonly number[], b: readonly number[]) =>
  Math.hypot(((a[0] ?? 0) - (b[0] ?? 0)) * KX, ((a[1] ?? 0) - (b[1] ?? 0)) * KY);

function shuffled<T>(items: readonly T[], roll: () => number): T[] {
  const out = [...items];
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(roll() * (i + 1));
    [out[i], out[j]] = [out[j] as T, out[i] as T];
  }
  return out;
}

const spots = ofCity<unknown>({ brentwood, bratislava, london });

/** Where this town's twelve houses are hidden. */
export function hidingPlaces(seed: number, from: Spot[] = spots as Spot[]): HiddenPlace[] {
  const roll = mulberry(seed + 0x5eed);
  const order = shuffled(
    from.map((spot, i) => ({ spot, i })),
    roll,
  );
  const houses = shuffled(HIDDEN_HOUSES, roll);
  const out: HiddenPlace[] = [];
  RINGS.forEach(({ within, houses: n }, ring) => {
    const inner = RINGS[ring - 1]?.within ?? 0;
    let left = n;
    for (const { spot, i } of order) {
      const house = houses[out.length];
      if (!left || !house) break;
      const far = metres(spot, HIGH_STREET);
      if (far < inner || far >= within) continue;
      if (out.some((p) => metres(p.at, spot) < (APART_M[ring] ?? 0))) continue;
      const key = i * HIDDEN_HOUSES.length + HIDDEN_HOUSES.indexOf(house);
      out.push({ house, at: [spot[0], spot[1]], rotation: spot[2], key });
      left--;
    }
  });
  return out;
}

export const isHiddenId = (id: unknown): id is string => HIDDEN_HOUSES.some((h) => h.id === id);
