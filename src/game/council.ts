// The council: tax, public services, how attractive the town is, and elections.
// Pure TypeScript: no React, no map imports. Parties and programmes are invented.
import { CITY } from "./city";
import { mulberry } from "./traffic";

export const COUNCIL = {
  opensAt: 500, // residents needed before there is a council
  electionsAt: 3000, // residents needed before there are elections
  firstElectionDays: 2, // game days from then to the first vote
  termDays: 7,
  tax: { start: 12, max: 30, step: 3 }, // pounds a day from each resident
  /** Attractiveness runs from 0 to 100. At this value homes are exactly full. */
  neutral: 60,
  base: 22,
  taxPoints: 1.6, // points lost for each pound of tax above the usual, or won below it
  shopsPoints: 8, // for having enough shops
  shopM2PerPerson: 4,
  parkPoints: 6, // for having enough green space
  parkM2PerPerson: 25,
  fullest: 1.5, // residents per place in the homes, at best
  emptiest: 0.2,
  movePerDay: 0.6, // share of the gap between now and that number closed in a day
  backing: 12, // poll points for the party you back
  donation: 5, // poll points for each donation
  maxDonations: 3,
  donationShare: 0.25, // of a day's income
  /** Garbage left in the streets runs from 0 (none) to 1 (everywhere). */
  garbage: {
    pilePerDay: 0.4, // share of the gap to the uncollected share closed in a day, getting worse
    clearPerDay: 1.5, // and getting better
    smellFrom: 0.2, // garbage below this does not smell
    smellPoints: 20, // town score lost when the smell is at its worst
    smellShoppers: 0.25, // share of shoppers who then stay away
  },
  pledgeTrust: 6, // points won or lost when a pledge is judged
  maxTrust: 15,
};

export type ServiceId = "school" | "police" | "ambulance" | "fire" | "garbage";
export const SERVICE_IDS: ServiceId[] = ["school", "police", "ambulance", "fire", "garbage"];
export interface Service {
  label: string;
  team: string; // what one unit is called
  serves: number; // residents a team can look after
  cost: number; // pounds a day for a team
  points: number; // attractiveness when everyone is looked after
  building: RegExp;
}
/** A real building of the service that the player has built houses one team for free. */
export const SERVICES: Record<ServiceId, Service> = {
  school: {
    label: "Schools",
    team: "class",
    serves: 500,
    cost: 2000,
    points: 18,
    building:
      /\b(primary|junior|infants?|high|preparatory|grove house|johnstone c of e|barking abbey|mead) .*school|the billericay school|st martin's school|royal liberty school|redden court school|ingrebourne school|dycorts school|hare park school|pyrgo priory school|lime academy|drapers' academy|marshalls park academy|college\b/i,
  },
  police: {
    label: "Police",
    team: "patrol",
    serves: 800,
    cost: 1600,
    points: 14,
    building: /police station/i,
  },
  ambulance: {
    label: "Ambulance",
    team: "crew",
    serves: 800,
    cost: 1600,
    points: 12,
    building: /ambulance station|hospital|surgery|medical centre|polyclinic/i,
  },
  fire: {
    label: "Firefighters",
    team: "crew",
    serves: 1000,
    cost: 1500,
    points: 8,
    building: /fire station/i,
  },
  // Clean streets win no points, because people expect them. Garbage costs points: see COUNCIL.
  garbage: {
    label: "Garbage collectors",
    team: "crew",
    serves: 1000,
    cost: 1200,
    points: 0,
    building: /council depot/i,
  },
};
const NOT_PUBLIC = /dental|driving|motoring|hair|beauty/i;
/** Which service a building of this name belongs to, if any. */
export const serviceOf = (name: string | undefined): ServiceId | null =>
  name && !NOT_PUBLIC.test(name)
    ? (SERVICE_IDS.find((s) => SERVICES[s].building.test(name)) ?? null)
    : null;
export type Counts = Record<ServiceId, number>;
export const noTeams = (): Counts => ({ school: 0, police: 0, ambulance: 0, fire: 0, garbage: 0 });

/** What a policy changes: points of attractiveness, or a share added to an amount of money. */
export interface Effects {
  appeal: number;
  rent: number;
  shoppers: number;
  services: number; // cost of public services
  fares: number;
}
const none = (): Effects => ({ appeal: 0, rent: 0, shoppers: 0, services: 0, fares: 0 });

export interface Policy extends Partial<Effects> {
  text: string;
}
type Lean = "trade" | "green" | "care" | "thrift";
const POLICIES: Record<Lean, Policy[]> = {
  trade: [
    { text: "Free parking behind the High Street", shoppers: 0.2, fares: -0.1 },
    { text: "Late-night shopping every Thursday", shoppers: 0.15, appeal: -2 },
    { text: "Let landlords set any rent they like", rent: 0.12, appeal: -8 },
    { text: "A business festival each summer", shoppers: 0.12, services: 0.05 },
  ],
  green: [
    { text: "Plant a tree for every home", appeal: 6, rent: -0.04 },
    { text: "Close the High Street to cars", appeal: 5, shoppers: -0.1, fares: 0.15 },
    { text: "Cheaper bus and train tickets", appeal: 7, fares: -0.2 },
    { text: "Turn empty yards into gardens", appeal: 4, services: 0.05 },
  ],
  care: [
    { text: "Raise pay for teachers and nurses", appeal: 8, services: 0.2 },
    { text: "Cap what landlords may charge", appeal: 9, rent: -0.1 },
    { text: "Open a youth club on every estate", appeal: 5, services: 0.1 },
    { text: "Free school meals", appeal: 6, services: 0.12 },
  ],
  thrift: [
    { text: "Merge the back offices of all services", services: -0.15, appeal: -2 },
    { text: "Switch off half the street lamps", services: -0.12, appeal: -5 },
    { text: "Sell council buildings to landlords", rent: 0.08, appeal: -6 },
    { text: "One service centre instead of five", services: -0.2, appeal: -6 },
  ],
};

export interface Pledge {
  text: string;
  kept: (t: Standing) => boolean;
}
/** How the town stands, for judging pledges and polls. */
export interface Standing {
  coverage: Counts; // share of residents each service looks after, 0 to 1
  tax: number;
  appeal: number;
  parks: number; // share of the green space the town needs
  shops: number; // share of the shops it needs
}
const covered = (s: ServiceId, share: number): Pledge => ({
  text: `${SERVICES[s].label} that reach ${Math.round(share * 100)}% of residents`,
  kept: (t) => t.coverage[s] >= share,
});
const taxAtMost = (tax: number): Pledge => ({
  text: `Council tax of ${CITY.currency}${tax} a day or less`,
  kept: (t) => t.tax <= tax,
});
const PLEDGES: Record<Lean, Pledge[]> = {
  trade: [
    { text: "Enough shops for 80% of residents", kept: (t) => t.shops >= 0.8 },
    covered("police", 0.7),
    taxAtMost(12),
  ],
  green: [
    { text: "Enough green space for 80% of residents", kept: (t) => t.parks >= 0.8 },
    { text: "A town that scores 65 or more", kept: (t) => t.appeal >= 65 },
    covered("fire", 0.8),
  ],
  care: [covered("school", 0.9), covered("ambulance", 0.9), covered("police", 0.9)],
  thrift: [taxAtMost(6), taxAtMost(9), covered("fire", 0.6)],
};

export interface Party {
  name: string;
  colour: string;
  slogan: string;
  leans: [Lean, Lean]; // one policy from each
}
export const PARTIES: Party[] = [
  {
    name: "High Street League",
    colour: "#b9402a",
    slogan: "Good for trade, good for town",
    leans: ["trade", "thrift"],
  },
  {
    name: "Acorn Party",
    colour: "#4f7d3a",
    slogan: "Room to breathe",
    leans: ["green", "care"],
  },
  {
    name: "Lantern Party",
    colour: "#3b5c9a",
    slogan: "Nobody left in the dark",
    leans: ["care", "green"],
  },
  {
    name: "Ledger Party",
    colour: "#7a5a9c",
    slogan: "Every penny counted",
    leans: ["thrift", "trade"],
  },
];

export interface Programme {
  policies: Policy[];
  pledge: Pledge;
}
const pick = <T>(from: T[], rand: () => number) => from[Math.floor(rand() * from.length)] as T;
/** What a party promises at an election. The same town and election always give the same one. */
export function programme(seed: number, election: number, party: number): Programme {
  const rand = mulberry(seed + election * 7919 + party * 104729);
  const leans = PARTIES[party]?.leans ?? ["trade", "thrift"];
  return {
    policies: leans.map((l) => pick(POLICIES[l], rand)),
    pledge: pick(PLEDGES[leans[0]], rand),
  };
}

export interface CouncilState {
  open: boolean;
  tax: number;
  teams: Counts;
  seed: number;
  /** Number of the next election, from 1. */
  election: number;
  electionDay: number | null; // null until the town is big enough
  ruling: { election: number; party: number } | null;
  backing: number | null; // party the player will vote for
  donations: number;
  trust: number; // points, from pledges kept or broken
  litter: number; // garbage in the streets, 0 to 1
}
export const freshCouncil = (seed: number): CouncilState => ({
  open: false,
  tax: COUNCIL.tax.start,
  teams: noTeams(),
  seed,
  election: 1,
  electionDay: null,
  ruling: null,
  backing: null,
  donations: 0,
  trust: 0,
  litter: 0,
});

/** How bad the smell of garbage is, 0 to 1. */
export function smellOf(c: Pick<CouncilState, "open" | "litter">): number {
  const from = COUNCIL.garbage.smellFrom;
  return c.open ? Math.min(1, Math.max(0, (c.litter - from) / (1 - from))) : 0;
}

/** Garbage in the streets after some days in which this share of it was collected. */
export function litterAfter(litter: number, collected: number, days: number): number {
  const gap = 1 - collected - litter;
  const { pilePerDay, clearPerDay } = COUNCIL.garbage;
  return litter + gap * (1 - Math.exp(-(gap > 0 ? pilePerDay : clearPerDay) * days));
}

/** Collectors stop work when there is no money left and the town loses more every day. */
export const canPay = (money: number, incomeDay: number) => money > 0 || incomeDay >= 0;

/** The policies in force. */
export function effectsOf(c: CouncilState): Effects {
  const sum = none();
  if (!c.ruling) return sum;
  for (const p of programme(c.seed, c.ruling.election, c.ruling.party).policies)
    for (const k of Object.keys(sum) as (keyof Effects)[]) sum[k] += p[k] ?? 0;
  return sum;
}

export interface Part {
  label: string;
  points: number;
}
/** How attractive the town is, 0 to 100, and what that is made of. */
export function appealOf(
  c: CouncilState,
  t: Omit<Standing, "appeal" | "tax">,
  football: number,
  cycling: number,
): { total: number; parts: Part[] } {
  if (!c.open) return { total: COUNCIL.neutral, parts: [] };
  const parts: Part[] = [
    { label: "The town itself", points: COUNCIL.base },
    ...SERVICE_IDS.filter((s) => SERVICES[s].points > 0).map((s) => ({
      label: SERVICES[s].label,
      points: SERVICES[s].points * t.coverage[s],
    })),
    { label: "Smell of garbage", points: -COUNCIL.garbage.smellPoints * smellOf(c) },
    { label: "Shops", points: COUNCIL.shopsPoints * t.shops },
    { label: "Green space", points: COUNCIL.parkPoints * t.parks },
    { label: "Cycle lanes", points: cycling },
    { label: "Football", points: football },
    { label: "Council tax", points: (COUNCIL.tax.start - c.tax) * COUNCIL.taxPoints },
    { label: "Policies", points: effectsOf(c).appeal },
    { label: "Trust in the council", points: c.trust },
  ];
  const sum = parts.reduce((n, p) => n + p.points, 0);
  return { total: Math.min(100, Math.max(0, sum)), parts };
}

/** Residents per place in the homes that a town this attractive ends up with. */
export const fullness = (appeal: number) =>
  Math.min(COUNCIL.fullest, Math.max(COUNCIL.emptiest, appeal / COUNCIL.neutral));

/** Each party's share of the vote if the election were today, in party order; they add up to 1. */
export function polls(c: CouncilState, t: Standing): number[] {
  const rand = mulberry(c.seed + c.election * 31337);
  const need = 1 - SERVICE_IDS.reduce((n, s) => n + t.coverage[s], 0) / SERVICE_IDS.length;
  const wants = [18 + 12 * (1 - t.shops), 18 + 12 * (1 - t.parks), 12 + 22 * need, 8 + t.tax * 1.1];
  const scores = wants.map(
    (w, i) =>
      w +
      rand() * 14 +
      (c.ruling?.party === i ? c.trust : 0) +
      (c.backing === i ? COUNCIL.backing + c.donations * COUNCIL.donation : 0),
  );
  const safe = scores.map((x) => Math.max(1, x));
  const sum = safe.reduce((a, b) => a + b, 0);
  return safe.map((x) => x / sum);
}

/** The vote: judges the old council's pledge, then brings in the winner. */
export function holdElection(
  c: CouncilState,
  t: Standing,
  today: number,
): { council: CouncilState; winner: number; kept: boolean | null } {
  const share = polls(c, t);
  const winner = share.indexOf(Math.max(...share));
  const kept = c.ruling
    ? programme(c.seed, c.ruling.election, c.ruling.party).pledge.kept(t)
    : null;
  const move = kept === null ? 0 : kept ? COUNCIL.pledgeTrust : -COUNCIL.pledgeTrust;
  return {
    winner,
    kept,
    council: {
      ...c,
      ruling: { election: c.election, party: winner },
      election: c.election + 1,
      electionDay: today + COUNCIL.termDays,
      backing: null,
      donations: 0,
      trust: Math.min(COUNCIL.maxTrust, Math.max(-COUNCIL.maxTrust, c.trust + move)),
    },
  };
}
