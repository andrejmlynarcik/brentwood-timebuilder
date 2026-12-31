// The cities the game can be played in, and which one is being played now. A page shows one city
// from start to finish: choosing another one reloads it, so everything else in src/game can read
// CITY while it loads and never has to change it. Each city has its own save.
// Pure TypeScript: no React, no map imports.

export type CityId = "brentwood" | "bratislava" | "london";

export interface City {
  id: CityId;
  name: string;
  /** The country, for the screen where a city is chosen. */
  country: string;
  blurb: string;
  /** Where trips to and from other cities take off and land. */
  airport: { name: string; code: string };
  /** The main railway station, used by train trips to and from Brentwood. */
  station: string;
  /** Folder of its map files, below public/. */
  data: string;
  /** Where its towns are saved in the browser. */
  saveKey: string;
  /** A save from before land had to be bought, read once and left alone. */
  oldSaveKey?: string;
  currency: string;
  startMoney: number;
  /** Which side of the road traffic keeps to: 1 for the left, -1 for the right. */
  hand: 1 | -1;
  /** Metres in a degree of longitude at its latitude. */
  kx: number;
  /** The tile grid, in millionths of a degree. `first` and `last` count columns and rows. */
  grid: {
    west: number;
    south: number;
    stepLon: number;
    stepLat: number;
    first: [col: number, row: number];
    last: [col: number, row: number];
  };
  startTiles: string[];
  /** Where a new game looks, and the middle of the town for the hidden houses. */
  centre: [number, number];
  startStreet: string;
  /** The middle of the taxi rank. */
  rank: [number, number];
  /** Tall blocks of flats hold more people, cost more and earn more than low ones. */
  countStoreys: boolean;
  /** What the ordinary buildings look like. */
  style: "british" | "slovak";
}

const BRENTWOOD: City = {
  id: "brentwood",
  name: "Brentwood",
  country: "Essex, England",
  blurb: "A market town on the Roman road, and everything from Romford to Billericay.",
  airport: { name: "London Stansted", code: "STN" },
  station: "Brentwood station",
  data: "data",
  saveKey: "build-brentwood-v2",
  oldSaveKey: "build-brentwood-v1",
  currency: "£",
  startMoney: 250,
  hand: 1,
  kx: 69200,
  grid: {
    west: 201_600,
    south: 51_577_500, // chosen so that the High Street lies inside one row
    stepLon: 7_200,
    stepLat: 4_500,
    first: [-9, -13],
    last: [36, 31],
  },
  startTiles: ["13_9", "14_9"], // the two halves of the High Street
  centre: [0.3032, 51.6201],
  startStreet: "Brentwood High Street",
  rank: [0.300304, 51.613792],
  countStoreys: false,
  style: "british",
};

const BRATISLAVA: City = {
  id: "bratislava",
  name: "Bratislava",
  country: "Slovakia",
  blurb: "The Old Town under the castle, the tower blocks of Petržalka across the Danube, and the western hills from Devín to Dúbravka.",
  airport: { name: "Bratislava Airport", code: "BTS" },
  station: "Bratislava hlavná stanica",
  data: "data/bratislava",
  saveKey: "build-bratislava-v1",
  currency: "€",
  startMoney: 400,
  hand: -1,
  kx: 74280,
  grid: {
    west: 17_047_400,
    south: 48_078_000, // chosen so that the walled town lies inside one row, on two tiles
    stepLon: 6_700,
    stepLat: 4_500,
    first: [-11, 0],
    last: [19, 28],
  },
  startTiles: ["8_14", "9_14"],
  centre: [17.1081, 48.1434],
  startStreet: "Hlavné námestie, the main square,",
  rank: [17.1069, 48.1579],
  countStoreys: true,
  style: "slovak",
};

const LONDON: City = {
  id: "london",
  name: "London",
  country: "England",
  blurb: "Central London and its inner boroughs, from the City and Westminster out to Camden, Islington, Hackney, Tower Hamlets, Southwark, Lambeth, Kensington & Chelsea and Hammersmith & Fulham, and east to Canary Wharf and the Isle of Dogs.",
  airport: { name: "London Heathrow", code: "LHR" },
  station: "London Liverpool Street",
  data: "data/london",
  saveKey: "build-london-v1",
  currency: "£",
  startMoney: 600,
  hand: 1,
  kx: 69300,
  grid: {
    west: -236_000,
    south: 51_462_000,
    stepLon: 8_000,
    stepLat: 5_000,
    first: [0, 0],
    last: [28, 19],
  },
  startTiles: ["13_9", "14_9"],
  centre: [-0.128, 51.508],
  startStreet: "The Strand, by Charing Cross",
  rank: [-0.127, 51.508],
  countStoreys: true,
  style: "british",
};

export const CITIES: City[] = [BRENTWOOD, BRATISLAVA, LONDON];

const CHOICE_KEY = "build-city";
const known = (id: unknown) => CITIES.find((c) => c.id === id);

/** The city in the address (?city=bratislava) wins, then the one played last. */
function chosen(): City {
  // Scripts and tests have no browser: they say which city they are for in the environment.
  const env = (globalThis as { process?: { env?: Record<string, string | undefined> } }).process
    ?.env?.["CITY"];
  if (env) return known(env) ?? BRENTWOOD;
  try {
    const asked = known(new URLSearchParams(window.location.search).get("city"));
    if (asked) localStorage.setItem(CHOICE_KEY, asked.id);
    return asked ?? known(localStorage.getItem(CHOICE_KEY)) ?? BRENTWOOD;
  } catch {
    return BRENTWOOD;
  }
}

export const CITY: City = chosen();

/** Picks what belongs to the city being played. */
export const ofCity = <T>(all: Record<CityId, T>): T => all[CITY.id];

/**
 * Opens another city, at the end of a trip there. The town left behind stays saved. It takes the
 * place of this page, so that the Back button never leads into a trip that is over.
 */
export function playCity(id: CityId): void {
  try {
    localStorage.setItem(CHOICE_KEY, id);
  } catch {
    // Without storage the address alone says which city it is.
  }
  window.location.replace(`${window.location.pathname}?city=${id}`);
}

/** What the screens call the railway, and the station with the taxi rank. */
export const TRAIN_LINE = ofCity({ brentwood: "Elizabeth line", bratislava: "Trains", london: "London Underground" });
export const RANK_STATION = ofCity({
  brentwood: "Brentwood station",
  bratislava: "Hlavná stanica",
  london: "Charing Cross station",
});
