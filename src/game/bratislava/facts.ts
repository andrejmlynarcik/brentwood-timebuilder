// The story of Bratislava, told as the city grows. Pure data: no React, no map imports.
// Checked in December 2026 against en.wikipedia.org (Petržalka, Timeline_of_Bratislava, Bratislava_Castle).
import type { TownFact } from "../landmarks";

export const BRATISLAVA_FACTS: TownFact[] = [
  {
    at: 5,
    title: "A name in the chronicles",
    era: "907",
    fact: "Bratislava is first mentioned in 907, when the Hungarians beat a Bavarian army near the castle.",
  },
  {
    at: 40,
    title: "The first university",
    era: "1465",
    fact: "King Matthias Corvinus founded the Universitas Istropolitana here, the first university in what is now Slovakia. It closed about 1490. Its house still stands in Ventúrska Street.",
  },
  {
    at: 120,
    title: "City of coronations",
    era: "1563 to 1830",
    fact: "After the Turks took Buda, the Hungarian kings were crowned in St Martin's Cathedral. The town had three names: Pressburg in German, Pozsony in Hungarian and Prešporok in Slovak.",
  },
  {
    at: 300,
    title: "The first trams",
    era: "1895",
    fact: "Electric trams began to run in 1895. Many of today's lines still pass through the Old Town.",
  },
  {
    at: 600,
    title: "Pressburg becomes Bratislava",
    era: "1919",
    fact: "The town became part of the new Czechoslovakia after the First World War, and took the name Bratislava in 1919. Petržalka, across the river, was still a village of about 3,600 people.",
  },
  {
    at: 1000,
    title: "Engerau",
    era: "1938 to 1945",
    fact: "Nazi Germany took Petržalka in October 1938 and called it Engerau. In the last winter of the war at least 497 Hungarian Jewish prisoners died in a labour camp there. Petržalka became part of Bratislava in 1946.",
  },
  {
    at: 1600,
    title: "The panel city",
    era: "1970s and 80s",
    fact: "Petržalka's villages made way for blocks of flats put together from concrete panels. Well over 100,000 people live there today, and it is often called the most densely populated housing estate in Central Europe.",
  },
  {
    at: 2400,
    title: "A capital again",
    era: "1993",
    fact: "On 1 January 1993 Slovakia became independent, with Bratislava as its capital.",
  },
  {
    at: 3500,
    title: "The tram crosses the Danube",
    era: "2016 and 2025",
    fact: "Regular trams began to cross the Old Bridge to Petržalka on 8 July 2016. On 27 July 2025 the line was opened all the way south to Južné mesto.",
  },
];
