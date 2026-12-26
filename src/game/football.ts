// Football clubs the player can own: squads, grounds, one match a day and a league to climb.
// Pure TypeScript: no React, no map imports. Leagues and results are invented.
import type { TileId } from "./grid";
import type { Plot } from "./rules";
import { mulberry } from "./traffic";

export const FOOTBALL = {
  price: 30_000,
  /** By squad level: the price of moving up to it, and its wages a day. */
  squads: [
    { price: 0, wages: 600 },
    { price: 40_000, wages: 1800 },
    { price: 160_000, wages: 6000 },
    { price: 700_000, wages: 20_000 },
    { price: 3_000_000, wages: 60_000 },
  ],
  grounds: [
    { price: 0, seats: 300 },
    { price: 60_000, seats: 1200 },
    { price: 400_000, seats: 5000 },
    { price: 2_500_000, seats: 15_000 },
  ],
  spend: 18, // pounds from each fan: ticket, pie and programme
  fanShare: 0.05, // of residents, in the lowest division
  fanRise: 0.6, // more of them for each division climbed
  divisions: 5,
  season: 10, // matches
  upAt: 18, // points for promotion
  downAt: 8,
  points: 1.6, // attractiveness for the best club, for each division it has climbed to
};

export interface Club {
  name: string;
  squad: number;
  ground: number;
  division: number; // 5 is the lowest, 1 the highest
  played: number;
  points: number;
  last: string | null;
}

/** The club a plot belongs to. Its ground and its clubhouse can be separate plots. */
export function clubOf(p: Pick<Plot, "n">): string | null {
  const name = p.n?.replace(/F\.C\./, "FC").replace(/Football Club/, "FC") ?? "";
  return /\bFC$/.test(name) ? name : null;
}
export const newClub = (name: string): Club => ({
  name,
  squad: 0,
  ground: 0,
  division: FOOTBALL.divisions,
  played: 0,
  points: 0,
  last: null,
});

export const squadUpgrade = (c: Club) => FOOTBALL.squads[c.squad + 1]?.price ?? null;
export const groundUpgrade = (c: Club) => FOOTBALL.grounds[c.ground + 1]?.price ?? null;
export function clubInvested(c: Club): number {
  const upTo = (steps: { price: number }[], level: number) =>
    steps.slice(0, level + 1).reduce((n, s) => n + s.price, 0);
  return FOOTBALL.price + upTo(FOOTBALL.squads, c.squad) + upTo(FOOTBALL.grounds, c.ground);
}

export interface ClubReport {
  club: Club;
  fans: number; // who want to come
  crowd: number;
  gate: number;
  wages: number;
  profit: number;
}
export function runClub(club: Club, people: number): ClubReport {
  const climbed = FOOTBALL.divisions - club.division;
  const fans = people * FOOTBALL.fanShare * (1 + climbed * FOOTBALL.fanRise);
  const crowd = Math.min(fans, FOOTBALL.grounds[club.ground]?.seats ?? 0);
  const gate = crowd * FOOTBALL.spend;
  const wages = FOOTBALL.squads[club.squad]?.wages ?? 0;
  return { club, fans, crowd, gate, wages, profit: gate - wages };
}
export const footballPoints = (clubs: Club[]) =>
  Math.max(0, ...clubs.map((c) => (FOOTBALL.divisions + 1 - c.division) * FOOTBALL.points));

/** The chance of winning a match: even when the squad fits the division. */
export const winChance = (c: Club) =>
  Math.min(0.9, Math.max(0.08, 0.42 + 0.2 * (c.squad - (FOOTBALL.divisions - c.division))));

/** One match. `day` and the club's name decide the result, so it cannot be replayed. */
export function playMatch(
  c: Club,
  day: number,
  seed: number,
): { club: Club; season: "up" | "down" | null } {
  const rand = mulberry(
    seed + day * 613 + [...c.name].reduce((n, x) => n * 31 + x.charCodeAt(0), 7),
  );
  const win = winChance(c);
  const roll = rand();
  const low = Math.floor(rand() * 3);
  const margin = 1 + Math.floor(rand() * 2.5);
  const drew = roll >= win && roll < win + (1 - win) * 0.35;
  const won = roll < win;
  const last = won
    ? `Won ${low + margin}–${low}`
    : drew
      ? `Drew ${low}–${low}`
      : `Lost ${low}–${low + margin}`;
  const next = {
    ...c,
    last,
    played: c.played + 1,
    points: c.points + (won ? 3 : drew ? 1 : 0),
  };
  if (next.played < FOOTBALL.season) return { club: next, season: null };
  const up = next.points >= FOOTBALL.upAt && c.division > 1;
  const down = next.points <= FOOTBALL.downAt && c.division < FOOTBALL.divisions;
  return {
    club: {
      ...next,
      played: 0,
      points: 0,
      division: c.division + (up ? -1 : down ? 1 : 0),
    },
    season: up ? "up" : down ? "down" : null,
  };
}

/** The clubs on the map, and a tile each one has a ground or clubhouse in. */
export const CLUBS: { name: string; area: string; tile: TileId }[] = [
  { name: "Brentwood Town FC", area: "Pilgrims Hatch", tile: "13_12" },
  { name: "Harold Wood Athletic FC", area: "Harold Wood", tile: "5_2" },
  { name: "Hutton FC", area: "Hutton", tile: "21_10" },
  { name: "Herongate Athletic FC", area: "Herongate", tile: "22_3" },
  { name: "Billericay Town FC", area: "Billericay", tile: "28_9" },
];
