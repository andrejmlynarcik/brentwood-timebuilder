// The story of London, told as the city grows. Pure data: no React, no map imports.
// Checked in December 2026 against en.wikipedia.org (Londinium, St Paul's Cathedral, Tower of
// London, Great Fire of London, Palace of Westminster, Metropolitan Railway, The Blitz, Festival
// of Britain, Routemaster, Tower 42, London Eye, 2012 Summer Olympics, Elizabeth line).
import type { TownFact } from "../landmarks";

export const LONDON_FACTS: TownFact[] = [
  {
    at: 5,
    title: "Londinium",
    era: "from AD 47",
    fact: "The Romans founded Londinium soon after their invasion of AD 43. By about AD 100 it was the largest town in Roman Britain, and the wall they built around AD 200 still traces the western edge of the City of London.",
  },
  {
    at: 40,
    title: "The first St Paul's",
    era: "604",
    fact: "King Æthelberht of Kent built a church on Ludgate Hill in 604 for Mellitus, the first bishop of London. A cathedral has stood on the hill ever since; the present St Paul's, designed by Christopher Wren, was completed in 1710.",
  },
  {
    at: 120,
    title: "The Tower and the Norman city",
    era: "1075 to 1100",
    fact: "After the Norman Conquest, William the Conqueror granted London a charter in 1075 and began the White Tower about 1078. By 1100 the city had grown to around 18,000 people.",
  },
  {
    at: 300,
    title: "The Great Fire",
    era: "1666",
    fact: "The fire began in Pudding Lane on 2 September 1666 and burned for four days, destroying 13,200 houses, 87 parish churches and old St Paul's. Officially only a handful of deaths were recorded, and the Monument still marks the spot where the fire started.",
  },
  {
    at: 600,
    title: "A new palace at Westminster",
    era: "1834 to 1859",
    fact: "The old Palace of Westminster burned down on 16 October 1834. Charles Barry and Augustus Pugin designed the Gothic Revival palace that replaced it, the Commons moved into their new chamber in 1852, and the clock tower followed in 1859.",
  },
  {
    at: 1000,
    title: "The first underground railway",
    era: "1863",
    fact: "The Metropolitan Railway opened on 10 January 1863 between Paddington and Farringdon Street, the first underground passenger railway in the world. Steam locomotives hauled its trains at first.",
  },
  {
    at: 1600,
    title: "The Blitz",
    era: "1940 to 1941",
    fact: "From 7 September 1940 London was bombed for 57 nights in a row. By the time the Blitz eased in May 1941 more than 20,000 Londoners had been killed, and on 10 May 1941 the House of Commons chamber was destroyed.",
  },
  {
    at: 2400,
    title: "The Festival of Britain",
    era: "1951",
    fact: "The Festival of Britain opened on the South Bank in May 1951 on a stretch of bombed riverside. Its Royal Festival Hall was the only permanent building, and it helped turn the South Bank into a home for the arts.",
  },
  {
    at: 3500,
    title: "The Routemaster",
    era: "1956 to 2005",
    fact: "The first Routemaster bus entered service in February 1956. Almost 2,900 were built before production ended in 1968, and the last ones ran in regular service on route 159 in December 2005.",
  },
  {
    at: 5000,
    title: "The City's first skyscraper",
    era: "1981",
    fact: "Tower 42, built as the NatWest Tower, opened in 1981 and was the first skyscraper in the City of London. At 183 metres it was the tallest building in Britain until the towers at Canary Wharf rose in 1990.",
  },
  {
    at: 6500,
    title: "A thousand years in 2000",
    era: "2000",
    fact: "The London Eye opened to the public in March 2000, a 135 metre wheel built on the South Bank for the Millennium. The Millennium Bridge opened that June, then closed for two years while engineers stopped it wobbling.",
  },
  {
    at: 8000,
    title: "The Olympic summer",
    era: "2012",
    fact: "London hosted the Summer Olympics for the third time in 2012, after 1908 and 1948, becoming the first city to do so. The Shard was completed the same year, at 310 metres the tallest building in the United Kingdom.",
  },
  {
    at: 10000,
    title: "The Elizabeth line",
    era: "2022",
    fact: "The Elizabeth line opened on 24 May 2022, adding 42 kilometres of new tunnels and new central stations beneath London. It is named in honour of Queen Elizabeth II.",
  },
];
