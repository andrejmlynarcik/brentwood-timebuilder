// Landmark and town-story content. Pure data: no React, no map imports.
import type { Plot } from "./rules";
import { BRATISLAVA_FACTS } from "./bratislava/facts";
import { BRATISLAVA_LANDMARKS } from "./bratislava/landmarks";
import { LONDON_FACTS } from "./london/facts";
import { LONDON_LANDMARKS } from "./london/landmarks";
import { ofCity } from "./city";
import { WIDER_LANDMARKS } from "./widerLandmarks";

export interface Landmark {
  id: string;
  name: string;
  place: string; // town or village, for the History book
  at: [number, number]; // lng, lat
  era: string;
  cost: number;
  height?: number; // the plot's own height when left out
  fact: string;
}

const TOWN_LANDMARKS: Landmark[] = [
  {
    id: "chapel",
    name: "Chapel of St Thomas à Becket",
    place: "Brentwood",
    at: [0.302177, 51.62009],
    era: "c. 1221",
    cost: 300,
    height: 5,
    fact: "The town began here. Around 1221 the canons of St Osyth's Abbey built a chapel for pilgrims on their way to Thomas Becket's shrine at Canterbury. Most of it was taken down in the 19th century, and its ruins still stand beside the High Street.",
  },
  {
    id: "whitehart",
    name: "The White Hart",
    place: "Brentwood",
    at: [0.300306, 51.620154],
    era: "Medieval inn",
    cost: 900,
    height: 10,
    fact: "One of the oldest buildings in Brentwood, a coaching inn built around a galleried courtyard. Tradition says Richard II stayed here in 1392, and the white hart was his badge. Today it is the Sugar Hut nightclub, known from the TV show The Only Way Is Essex.",
  },
  {
    id: "swan",
    name: "The Swan",
    place: "Brentwood",
    at: [0.298787, 51.619681],
    era: "1555",
    cost: 600,
    height: 10,
    fact: "William Hunter is said to have spent his last night at the Swan Inn in March 1555, before he was burned at the stake for his Protestant faith. The pub standing here today is a later rebuild that keeps the old name.",
  },
  {
    id: "hunter",
    name: "William Hunter Memorial",
    place: "Brentwood",
    at: [0.30611, 51.62138],
    era: "1861",
    cost: 400,
    height: 9,
    fact: "William Hunter was a 19-year-old apprentice who refused to give up his Protestant beliefs under Queen Mary I. He was burned at the stake in Brentwood on 26 March 1555. This monument to him was put up in 1861.",
  },
  {
    id: "school",
    name: "Brentwood School",
    place: "Brentwood",
    at: [0.307503, 51.619966],
    era: "1557",
    cost: 2500,
    height: 14,
    fact: "Founded by Sir Antony Browne, who was granted a licence for a grammar school in 1557. Its oldest schoolroom, Old Big School, dates from 1568 and is still used by the school today.",
  },
  {
    id: "station",
    name: "Brentwood Railway Station",
    place: "Brentwood",
    at: [0.29948, 51.613805],
    era: "1840",
    cost: 1800,
    height: 8,
    fact: "The Eastern Counties Railway opened the station on 1 July 1840. For a few years Brentwood was the end of the line from London, until the route was pushed on to Colchester in 1843. Elizabeth line trains now call here.",
  },
  {
    id: "stthomas",
    name: "St Thomas of Canterbury Church",
    place: "Brentwood",
    at: [0.30467, 51.619674],
    era: "1880s",
    cost: 3000,
    height: 24,
    fact: "Built in the 1880s to a design by the architect E. C. Lee, this church took over from the old chapel on the High Street as the town's parish church. Its tall spire is one of Brentwood's best-known landmarks, and the building is Grade II* listed.",
  },
  {
    id: "cathedral",
    name: "Brentwood Cathedral",
    place: "Brentwood",
    at: [0.30652, 51.619674],
    era: "1861 / 1991",
    cost: 5000,
    height: 20,
    fact: "A Catholic parish church was built here in 1861 and became a cathedral in 1917, when the Diocese of Brentwood was created. Between 1989 and 1991 the architect Quinlan Terry rebuilt it in a classical style, joined on to part of the Victorian church.",
  },
  {
    id: "townhall",
    name: "Brentwood Town Hall",
    place: "Brentwood",
    at: [0.307817, 51.618336],
    era: "1957",
    cost: 3500,
    height: 14,
    fact: "The Town Hall on Ingrave Road opened in 1957 as the home of the local council. It has since been refurbished and is still where the borough is run from.",
  },
  {
    id: "baytree",
    name: "The Baytree Centre",
    place: "Brentwood",
    at: [0.302346, 51.619506],
    era: "1970s",
    cost: 6000,
    height: 12,
    fact: "This shopping centre opened in the 1970s under the name Chapel High, after the medieval chapel ruins next door. It was later remodelled and renamed The Baytree Centre.",
  },
  {
    id: "theatre",
    name: "Brentwood Theatre",
    place: "Brentwood",
    at: [0.306537, 51.622215],
    era: "1993",
    cost: 1500,
    height: 11,
    fact: "A small community theatre that opened in 1993 after years of local fundraising. It is run as a charity and hosts local drama groups as well as touring shows.",
  },
];

/** Those that take the place of a plot in the tile files, given by its id. */
export const PLACED_LANDMARKS = ofCity({
  brentwood: WIDER_LANDMARKS,
  bratislava: BRATISLAVA_LANDMARKS,
  london: LONDON_LANDMARKS,
});
export const LANDMARKS: Landmark[] = [
  ...ofCity({ brentwood: TOWN_LANDMARKS, bratislava: [], london: [] }),
  ...PLACED_LANDMARKS,
];

export interface TownFact {
  at: number; // buildings needed
  title: string;
  era: string;
  fact: string;
}

const BRENTWOOD_FACTS: TownFact[] = [
  {
    at: 5,
    title: "A burnt wood",
    era: "12th century",
    fact: "Brentwood's name is thought to come from 'burnt wood': a clearing made by fire in the great Forest of Essex, where a small settlement grew up.",
  },
  {
    at: 40,
    title: "The Roman road",
    era: "Roman Britain",
    fact: "The High Street follows the line of the Roman road from London to Colchester. For centuries almost everyone travelling between London and East Anglia passed through here.",
  },
  {
    at: 120,
    title: "Market town",
    era: "1227",
    fact: "In 1227 the abbot of St Osyth was granted a royal charter to hold a weekly market in Brentwood, turning the roadside hamlet into a trading town.",
  },
  {
    at: 300,
    title: "The Peasants' Revolt",
    era: "1381",
    fact: "On 30 May 1381 a royal official came to Brentwood to collect unpaid poll tax. Villagers from Fobbing and nearby refused, and drove him out of town. It was the spark that set off the Peasants' Revolt.",
  },
  {
    at: 600,
    title: "Coaching days",
    era: "18th century",
    fact: "In the age of the stagecoach Brentwood was a busy stop on the London road. Its High Street was lined with inns where horses were changed and travellers fed.",
  },
  {
    at: 1000,
    title: "The palace on the hill",
    era: "1066 to 1638",
    fact: "For almost 600 years Havering-atte-Bower was a royal manor with a palace. For much of that time it belonged to the queen, and two queens died there: Joan of Scotland in 1238 and Joan of Navarre in 1437. By 1816 not one wall could be seen above the ground.",
  },
  {
    at: 1600,
    title: "Romford market",
    era: "1247",
    fact: "Romford has held a market since 1247. In 1465 a royal charter made the area the Liberty of Havering, which ran its own affairs from a court house in the market place. The Liberty lasted until 1892.",
  },
  {
    at: 2400,
    title: "The Battle of Billericay",
    era: "1381",
    fact: "The Peasants' Revolt that began in Brentwood ended near Billericay. On 28 June 1381 the king's soldiers defeated the last Essex rebels at Norsey Wood. About 500 of them are thought to have been killed.",
  },
  {
    at: 3500,
    title: "Beer from Romford",
    era: "1708 to 1993",
    fact: "A brewery opened beside Romford's Star Inn in 1708. Edward Ind bought it in 1799, and as Ind Coope it became one of the best-known names in British beer. It closed in 1993, and The Brewery shopping centre kept one of its tall chimneys.",
  },
  {
    at: 5000,
    title: "Airships in the night",
    era: "1916",
    fact: "In September 1916 Lieutenant William Leefe Robinson took off from Sutton's Farm in Hornchurch and shot down a German airship raiding London. He was given the Victoria Cross. That same year another airship came down in flames at Billericay.",
  },
  // wikipedia Gallows_Corner
  {
    at: 6000,
    title: "The gallows on the corner",
    era: "Before 1465 to 2026",
    fact: "The manor of Havering once hanged its criminals where Gallows Corner is now. The road to Southend opened through the spot in 1925, and a flyover, meant as a quick fix, was put together over three days in February 1970. It was finally rebuilt, and the junction fully reopened in September 2026.",
  },
  {
    at: 7500,
    title: "A new town for Londoners",
    era: "1948 to 1958",
    fact: "After the Second World War the London County Council bought the Dagnams estate to house families from the crowded city. Between 1948 and 1958 it built more than 7,600 homes there for about 25,000 people, and Harold Hill was born.",
  },
  // romfordrecorder.co.uk on Romford in the 1950s
  {
    at: 9000,
    title: "First the homes, then the shops",
    era: "1950 to 1955",
    fact: "The first families on Harold Hill had no shops at all. A small parade opened in Camborne Avenue by July 1950, and the shops in Farnham Road, now the centre of the estate, were finished by 1955.",
  },
];

export const TOWN_FACTS = ofCity({ brentwood: BRENTWOOD_FACTS, bratislava: BRATISLAVA_FACTS, london: LONDON_FACTS });

const byId = new Map(LANDMARKS.map((l) => [l.id, l]));
export const landmarkById = (id: string | undefined) => (id ? byId.get(id) : undefined);

const byPlot = new Map(PLACED_LANDMARKS.map((l) => [l.plot, l]));
/** Turns a plot of the tile files into the landmark that stands on it, if there is one. */
export function withLandmark<P extends Plot>(p: P): P {
  const lm = byPlot.get(p.id);
  return lm ? { ...p, k: "landmark" as const, lm: lm.id, h: lm.height ?? p.h } : p;
}
