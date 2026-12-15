// Landmark and town-story content. Pure data: no React, no map imports.
export interface Landmark {
  id: string;
  name: string;
  era: string;
  cost: number;
  height: number;
  fact: string;
}

export const LANDMARKS: Landmark[] = [
  {
    id: "chapel",
    name: "Chapel of St Thomas à Becket",
    era: "c. 1221",
    cost: 300,
    height: 5,
    fact: "The town began here. Around 1221 the canons of St Osyth's Abbey built a chapel for pilgrims on their way to Thomas Becket's shrine at Canterbury. Most of it was taken down in the 19th century, and its ruins still stand beside the High Street.",
  },
  {
    id: "whitehart",
    name: "The White Hart",
    era: "Medieval inn",
    cost: 900,
    height: 10,
    fact: "One of the oldest buildings in Brentwood, a coaching inn built around a galleried courtyard. Tradition says Richard II stayed here in 1392, and the white hart was his badge. Today it is the Sugar Hut nightclub, known from the TV show The Only Way Is Essex.",
  },
  {
    id: "swan",
    name: "The Swan",
    era: "1555",
    cost: 600,
    height: 10,
    fact: "William Hunter is said to have spent his last night at the Swan Inn in March 1555, before he was burned at the stake for his Protestant faith. The pub standing here today is a later rebuild that keeps the old name.",
  },
  {
    id: "hunter",
    name: "William Hunter Memorial",
    era: "1861",
    cost: 400,
    height: 9,
    fact: "William Hunter was a 19-year-old apprentice who refused to give up his Protestant beliefs under Queen Mary I. He was burned at the stake in Brentwood on 26 March 1555. This monument to him was put up in 1861.",
  },
  {
    id: "school",
    name: "Brentwood School",
    era: "1557",
    cost: 2500,
    height: 14,
    fact: "Founded by Sir Antony Browne, who was granted a licence for a grammar school in 1557. Its oldest schoolroom, Old Big School, dates from 1568 and is still used by the school today.",
  },
  {
    id: "station",
    name: "Brentwood Railway Station",
    era: "1840",
    cost: 1800,
    height: 8,
    fact: "The Eastern Counties Railway opened the station on 1 July 1840. For a few years Brentwood was the end of the line from London, until the route was pushed on to Colchester in 1843. Elizabeth line trains now call here.",
  },
  {
    id: "stthomas",
    name: "St Thomas of Canterbury Church",
    era: "1880s",
    cost: 3000,
    height: 24,
    fact: "Built in the 1880s to a design by the architect E. C. Lee, this church took over from the old chapel on the High Street as the town's parish church. Its tall spire is one of Brentwood's best-known landmarks, and the building is Grade II* listed.",
  },
  {
    id: "cathedral",
    name: "Brentwood Cathedral",
    era: "1861 / 1991",
    cost: 5000,
    height: 20,
    fact: "A Catholic parish church was built here in 1861 and became a cathedral in 1917, when the Diocese of Brentwood was created. Between 1989 and 1991 the architect Quinlan Terry rebuilt it in a classical style, joined on to part of the Victorian church.",
  },
  {
    id: "townhall",
    name: "Brentwood Town Hall",
    era: "1957",
    cost: 3500,
    height: 14,
    fact: "The Town Hall on Ingrave Road opened in 1957 as the home of the local council. It has since been refurbished and is still where the borough is run from.",
  },
  {
    id: "baytree",
    name: "The Baytree Centre",
    era: "1970s",
    cost: 6000,
    height: 12,
    fact: "This shopping centre opened in the 1970s under the name Chapel High, after the medieval chapel ruins next door. It was later remodelled and renamed The Baytree Centre.",
  },
  {
    id: "theatre",
    name: "Brentwood Theatre",
    era: "1993",
    cost: 1500,
    height: 11,
    fact: "A small community theatre that opened in 1993 after years of local fundraising. It is run as a charity and hosts local drama groups as well as touring shows.",
  },
];

export interface TownFact {
  at: number; // buildings needed
  title: string;
  era: string;
  fact: string;
}

export const TOWN_FACTS: TownFact[] = [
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
];

export const landmarkById = (id: string | undefined) =>
  id ? LANDMARKS.find((l) => l.id === id) : undefined;
