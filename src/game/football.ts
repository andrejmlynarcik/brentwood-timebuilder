// Football clubs the player can own: a manager, eleven players, a ground, and a season in a league
// with promotion and relegation. Pure TypeScript: no React, no map imports.
// The leagues, clubs and first fixtures are real (leagues.ts). Players, managers, how strong each
// club is and every result are invented.
import { CITY, ofCity } from "./city";
import type { TileId } from "./grid";
import { LEAGUES, REAL_FIXTURES } from "./leagues";
import type { Plot } from "./rules";
import { mulberry } from "./traffic";

/** The lowest level. Level 1 is the Premier League. */
export const LOWEST = LEAGUES.length;

export const FOOTBALL = {
  /** Price of a club in the lowest league, and how much more each level up costs. */
  price: { lowest: 20_000, rise: 1.45 },
  matchesPerDay: 4, // half of them at home
  /** How good players are: the average of a league, going up by `step` with each level. */
  rating: { lowest: 10, step: 10, spread: 7 },
  /** A player this good costs fee × e^(growth × rating). */
  player: { fee: 900, growth: 0.055, wageShare: 0.02, sellBack: 0.4 },
  /** What the players on offer have over the league's average. */
  offers: [3, 8, 14],
  ageing: 1.5, // rating every player loses at the end of a season
  manager: {
    perStar: 1.2, // rating a manager adds to the team, for each star
    training: 0.5, // rating each player gains a season, for each star
    fee: 0.2, // of an average player's fee, times stars squared
    wage: 0.03, // of an average player's fee a day, for each star
  },
  grounds: [
    { price: 0, seats: 300 },
    { price: 60_000, seats: 1200 },
    { price: 400_000, seats: 5000 },
    { price: 2_500_000, seats: 15_000 },
    { price: 12_000_000, seats: 40_000 },
  ],
  spend: 9, // pounds from each fan at a home match: ticket, pie and programme
  fanShare: 0.02, // of residents, in the lowest league
  fanRise: 1.22, // times as many for each level up
  fanForm: 0.25, // more of them at the top of the table, and fewer at the bottom
  prize: 8, // average players' fees the champions win; the others get less by place
  promoted: 2,
  relegated: 3,
  points: 0.7, // town score for each level of the best club
  goals: 1.35, // each side scores in an even match
  edge: 0.045, // how much a point of rating changes that
  home: 2.5, // rating the home side gains
};

export const LINES = ["Goalkeeper", "Defender", "Midfielder", "Forward"] as const;
const LINE_UP = [0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3];

export interface Player {
  name: string;
  line: number; // in LINES
  rating: number;
}
export type Style = "balanced" | "attacking" | "careful";
export interface Manager {
  name: string;
  stars: number; // 1 to 5
  style: Style;
  wage: number;
}
/** A club's season so far. */
export type Tally = [won: number, drawn: number, lost: number, scored: number, conceded: number];

export interface Club {
  name: string;
  paid: number; // what the player has put in, less the sales
  manager: Manager | null;
  squad: Player[]; // eleven, in the order of LINE_UP
  ground: number;
  level: number; // 1 is the top
  season: number; // counted from 0, the real one
  teams: string[]; // everyone in the league, this club included
  /** This club's matches in order: the place of the opponent in teams, and whether at home. */
  fixtures: [team: number, home: 0 | 1][];
  table: Tally[]; // in the order of teams
  scores: [us: number, them: number][]; // of the matches played
  signed: number[]; // the offers already taken since the last match
}

// ---- The clubs on the map

interface Ground {
  name: string;
  area: string;
  tile: TileId;
  note?: string;
}
const BRENTWOOD_CLUBS: Ground[] = [
  { name: "Brentwood Town FC", area: "Pilgrims Hatch", tile: "13_12" },
  {
    name: "Hutton FC",
    area: "Hutton",
    tile: "21_10",
    note: "Its first team really plays at Billericay Town's ground.",
  },
  { name: "Shenfield Association FC", area: "Hutton Mount", tile: "20_9" },
  { name: "Herongate Athletic FC", area: "Herongate", tile: "22_3" },
  { name: "Billericay Town FC", area: "Billericay", tile: "28_9" },
  { name: "Harold Wood Athletic FC", area: "Harold Wood", tile: "5_2" },
  { name: "Harold Hill FC", area: "Harold Hill", tile: "5_6" },
  {
    name: "Romford FC",
    area: "Romford",
    tile: "-6_2",
    note: "It really plays in Dagenham, off this map, so the game gives it a pitch in Romford.",
  },
  { name: "Hornchurch FC", area: "Upminster Bridge", tile: "5_-5" },
  { name: "Emerson & Upminster FC", area: "Upminster", tile: "7_-3" },
  {
    name: "Ongar Town FC",
    area: "Ongar",
    tile: "6_29",
    note: "Love Lane is its old ground.",
  },
];

// ŠK Slovan and Inter play in other districts, off this map.
const BRATISLAVA_CLUBS: Ground[] = [
  { name: "FC Petržalka", area: "Petržalka", tile: "12_9" },
  { name: "MŠK Iskra Petržalka", area: "Petržalka", tile: "7_5" },
];
/** A tile that each club has its ground or clubhouse in. */
export const CLUBS = ofCity({ brentwood: BRENTWOOD_CLUBS, bratislava: BRATISLAVA_CLUBS, london: [] });

/** The club a plot belongs to. Its ground and its clubhouse can be separate plots. */
export function clubOf(p: Pick<Plot, "n">): string | null {
  if (CITY.id !== "brentwood") return CLUBS.find((c) => c.name === p.n)?.name ?? null;
  const name = p.n?.replace(/F\.C\./, "FC").replace(/Football Club/, "FC") ?? "";
  return /\bFC$/.test(name) ? name : null;
}
/** The name as it stands in a league table. */
export const shortName = (name: string) => name.replace(/ FC$/, "");

/** The level a club really plays at. */
export function realLevel(name: string): number {
  const at = LEAGUES.findIndex((l) => l.clubs.includes(shortName(name)));
  return at < 0 ? LOWEST : at + 1;
}
export const leagueName = (level: number) => LEAGUES[level - 1]?.name ?? "";

// ---- Chance: everything is worked out from words and numbers, so it cannot be played again

const chance = (...keys: (string | number)[]) =>
  mulberry([...keys.join("|")].reduce((n, x) => (Math.imul(n, 31) + x.charCodeAt(0)) | 0, 7) >>> 0);
const pick = <T>(rand: () => number, from: readonly T[]): T =>
  from[Math.floor(rand() * from.length)] as T;
function shuffled<T>(rand: () => number, from: readonly T[]): T[] {
  const out = [...from];
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    [out[i], out[j]] = [out[j] as T, out[i] as T];
  }
  return out;
}

const FIRST = ofCity({
  brentwood:
    "Alfie Ben Callum Danny Eddie Femi George Harry Ibrahim Jack Kai Leon Mason Nathan Oscar Pavel Reece Sam Tariq Will Yusuf Zak Luca Archie Kofi Jay",
  london:
    "Oliver George Harry Jack Charlie Thomas Jacob Alfie Freddie Oscar Archie Theo Henry Leo Arthur Noah",
  bratislava:
    "Adam Andrej Boris Dávid Dominik Erik Filip Jakub Ján Juraj Kristián Lukáš Marek Martin Matej Matúš Michal Oliver Patrik Peter Roman Samuel Šimon Tomáš Viktor Zoltán",
}).split(" ");
const LAST = ofCity({
  brentwood:
    "Abbott Barlow Chandler Dawes Ekwueme Farrow Gosling Hollis Iqbal Jessop Kerridge Lamming Marlowe Nwosu Oakden Pettit Quilter Rayner Sibley Thorogood Underhill Vickers Wickens Yeldham Achebe Mascall",
  london:
    "Smith Jones Williams Taylor Brown Davies Evans Wilson Thomas Roberts Johnson Lewis Walker Robinson Thompson Wright Hughes Edwards Green Hall Wood Harris Clarke Patel Khan Ali Ahmed Ali",
  bratislava:
    "Baláž Bartoš Blaho Černák Dudáš Ďurica Farkaš Gajdoš Halás Hudec Jurčo Kollár Kováč Krajčír Lipták Machala Mlynár Novotný Oravec Polák Rybár Sedlák Šimko Tkáč Urban Zeman",
}).split(" ");
const named = (rand: () => number) => `${pick(rand, FIRST)} ${pick(rand, LAST)}`;

// ---- Prices

export const averageRating = (level: number) =>
  FOOTBALL.rating.lowest + (LOWEST - level) * FOOTBALL.rating.step;
/** Two figures and noughts, as prices are quoted. */
const round = (n: number) => {
  const unit = 10 ** Math.max(0, Math.floor(Math.log10(Math.max(1, n))) - 1);
  return Math.round(n / unit) * unit;
};
export const playerFee = (rating: number) =>
  round(FOOTBALL.player.fee * Math.exp(FOOTBALL.player.growth * rating));
export const salePrice = (p: Player) => Math.round(playerFee(p.rating) * FOOTBALL.player.sellBack);
export const clubPrice = (name: string) =>
  round(FOOTBALL.price.lowest * FOOTBALL.price.rise ** (LOWEST - realLevel(name)));
export const groundUpgrade = (c: Club) => FOOTBALL.grounds[c.ground + 1]?.price ?? null;

// ---- A season

/** The clubs in a league, with the player's own clubs where they have climbed or dropped to. */
function teamsFor(
  name: string,
  level: number,
  owned: readonly Club[],
  seed: number,
  season: number,
) {
  const mine = new Map(owned.map((c) => [shortName(c.name), c.level]));
  mine.set(name, level);
  const real = LEAGUES[level - 1]?.clubs ?? [];
  const here = [...mine].filter(([, l]) => l === level).map(([n]) => n);
  const others = shuffled(
    chance(seed, "teams", level, season),
    real.filter((n) => !mine.has(n)),
  );
  // A club of the player's that has left makes room for one of the league below, or above.
  const spare = (LEAGUES[level] ?? LEAGUES[level - 2])?.clubs.filter((n) => !mine.has(n)) ?? [];
  return [...here, ...others, ...spare].slice(0, real.length);
}

/** Everyone home and away. Real matches come first, then what they leave to play. */
function fixturesFor(name: string, level: number, season: number, teams: string[], seed: number) {
  const real = season === 0 && level === realLevel(name) ? (REAL_FIXTURES[name] ?? []) : [];
  const out: Club["fixtures"] = real.flatMap((f) => {
    const at = teams.indexOf(f.against);
    return at < 0 ? [] : [[at, f.home ? 1 : 0] as [number, 0 | 1]];
  });
  const done = new Set(out.map(([t, h]) => t * 2 + h));
  const order = shuffled(
    chance(seed, "fixtures", name, season),
    teams.flatMap((t, i) => (t === name ? [] : [i])),
  );
  for (const leg of [0, 1])
    order.forEach((t, i) => {
      const home = ((i + leg) % 2) as 0 | 1;
      if (!done.has(t * 2 + home)) out.push([t, home]);
    });
  return out;
}

/** Puts a club at the start of a season. */
export function startSeason(c: Club, owned: readonly Club[], seed: number): Club {
  const name = shortName(c.name);
  const teams = teamsFor(name, c.level, owned, seed, c.season);
  return {
    ...c,
    teams,
    fixtures: fixturesFor(name, c.level, c.season, teams, seed),
    table: teams.map((): Tally => [0, 0, 0, 0, 0]),
    scores: [],
    signed: [],
  };
}

const groundAt = (level: number) => (level > 9 ? 0 : level > 6 ? 1 : 2);

export function newClub(name: string, seed: number, owned: readonly Club[] = []): Club {
  const level = realLevel(name);
  const rand = chance("squad", name);
  const { spread } = FOOTBALL.rating;
  const names = new Set<string>();
  while (names.size < LINE_UP.length) names.add(named(rand));
  const squad = LINE_UP.map((line, i) => ({
    name: [...names][i] as string,
    line,
    rating: Math.max(1, Math.round(averageRating(level) + (rand() - 0.9) * spread)),
  }));
  const club: Club = {
    name,
    paid: clubPrice(name),
    manager: null,
    squad,
    ground: groundAt(level),
    level,
    season: 0,
    teams: [],
    fixtures: [],
    table: [],
    scores: [],
    signed: [],
  };
  return startSeason(club, owned, seed);
}

export const teamRating = (c: Club) => c.squad.reduce((n, p) => n + p.rating, 0) / c.squad.length;
/** How strong the club is on the pitch: its players, and what the manager makes of them. */
export const strength = (c: Club) =>
  teamRating(c) + (c.manager?.stars ?? 0) * FOOTBALL.manager.perStar;

/** The strength of any club in this one's league. The player's own clubs count as they are. */
function rivalStrength(name: string, c: Club, owned: readonly Club[], seed: number): number {
  if (name === shortName(c.name)) return strength(c);
  const mine = owned.find((o) => shortName(o.name) === name && o.level === c.level);
  if (mine) return strength(mine);
  const roll = chance(seed, "strength", name, c.season)();
  return averageRating(c.level) + (roll * 2 - 1) * FOOTBALL.rating.spread;
}

const PLAY: Record<Style, number> = { balanced: 1, attacking: 1.25, careful: 0.75 };
/** Goals each side can expect, given how much stronger the first one is. */
const expected = (lead: number, style: Style = "balanced"): [number, number] => {
  const g = FOOTBALL.goals * PLAY[style];
  return [g * Math.exp(lead * FOOTBALL.edge), g * Math.exp(-lead * FOOTBALL.edge)];
};
function goals(rand: () => number, mean: number): number {
  let n = 0;
  for (let p = rand(); p > Math.exp(-mean) && n < 12; p *= rand()) n++;
  return n;
}

/** The chances of a win, a draw and a defeat in the next match. */
export function odds(c: Club, owned: readonly Club[], seed: number): [number, number, number] {
  const next = c.fixtures[c.scores.length];
  if (!next) return [0, 0, 0];
  const them = rivalStrength(c.teams[next[0]] ?? "", c, owned, seed);
  const lead = strength(c) - them + (next[1] ? 1 : -1) * FOOTBALL.home;
  const [us, other] = expected(lead, c.manager?.style);
  const poisson = (mean: number) => {
    let p = Math.exp(-mean);
    return Array.from({ length: 13 }, (_, i) => (i ? (p *= mean / i) : p));
  };
  const a = poisson(us);
  const b = poisson(other);
  let win = 0;
  let draw = 0;
  a.forEach((x, i) =>
    b.forEach((y, j) => {
      if (i > j) win += x * y;
      else if (i === j) draw += x * y;
    }),
  );
  return [win, draw, Math.max(0, 1 - win - draw)];
}

const entered = ([w, d, l, f, a]: Tally, us: number, them: number): Tally => [
  w + (us > them ? 1 : 0),
  d + (us === them ? 1 : 0),
  l + (us < them ? 1 : 0),
  f + us,
  a + them,
];
export const pointsOf = ([w, d]: Tally) => w * 3 + d;
export const playedOf = ([w, d, l]: Tally) => w + d + l;

export interface Standing {
  team: string;
  tally: Tally;
  mine: boolean;
}
/** The league table, best first: by points, then goal difference, then goals. */
export function standings(c: Club): Standing[] {
  const name = shortName(c.name);
  return c.teams
    .map((team, i) => ({ team, tally: c.table[i] as Tally, mine: team === name }))
    .sort(
      (x, y) =>
        pointsOf(y.tally) - pointsOf(x.tally) ||
        y.tally[3] - y.tally[4] - (x.tally[3] - x.tally[4]) ||
        y.tally[3] - x.tally[3] ||
        (x.team < y.team ? -1 : 1),
    );
}
export const placeOf = (c: Club) => standings(c).findIndex((s) => s.mine) + 1;
export const goesUp = (level: number, place: number) =>
  level > 1 && place > 0 && place <= FOOTBALL.promoted;
export const goesDown = (level: number, place: number, teams: number) =>
  level < LOWEST && place > teams - FOOTBALL.relegated;

export interface SeasonEnd {
  place: number;
  level: number; // the one just played in
  move: "up" | "down" | null;
  prize: number;
}

/** Plays a club's next match and the rest of that round. `owned` is all clubs before the round. */
export function playMatch(
  c: Club,
  owned: readonly Club[],
  seed: number,
): { club: Club; end: SeasonEnd | null } {
  const at = c.scores.length;
  const next = c.fixtures[at];
  if (!next) return { club: startSeason(c, owned, seed), end: null };
  const [other, home] = next;
  const me = c.teams.indexOf(shortName(c.name));
  const table = [...c.table];
  const play = (h: number, a: number, style?: Style): [number, number] => {
    const [hn = "", an = ""] = [c.teams[h], c.teams[a]];
    // Two clubs of the player's that meet get the same score, whichever of them is asked.
    const rand = chance(seed, c.season, c.level, hn, an, h === me || a === me ? "" : at);
    const lead =
      rivalStrength(hn, c, owned, seed) - rivalStrength(an, c, owned, seed) + FOOTBALL.home;
    const [x, y] = expected(lead, style);
    const score: [number, number] = [goals(rand, x), goals(rand, y)];
    table[h] = entered(table[h] as Tally, score[0], score[1]);
    table[a] = entered(table[a] as Tally, score[1], score[0]);
    return score;
  };
  const rival = owned.some((o) => shortName(o.name) === c.teams[other] && o.level === c.level);
  const style = rival ? undefined : c.manager?.style;
  const [h, a] = home ? play(me, other, style) : play(other, me, style);
  const rest = shuffled(
    chance(seed, "round", c.name, c.season, at),
    c.teams.flatMap((_, i) => (i === me || i === other ? [] : [i])),
  );
  for (let i = 0; i + 1 < rest.length; i += 2) play(rest[i] as number, rest[i + 1] as number);

  const club: Club = {
    ...c,
    table,
    scores: [...c.scores, home ? [h, a] : [a, h]],
    signed: [],
  };
  if (at + 1 < c.fixtures.length) return { club, end: null };

  const place = placeOf(club);
  const move = goesUp(c.level, place)
    ? "up"
    : goesDown(c.level, place, c.teams.length)
      ? "down"
      : null;
  const share = (c.teams.length + 1 - place) / c.teams.length;
  const prize = round(FOOTBALL.prize * playerFee(averageRating(c.level)) * share);
  const change = (c.manager?.stars ?? 0) * FOOTBALL.manager.training - FOOTBALL.ageing;
  const older: Club = {
    ...club,
    level: c.level + (move === "up" ? -1 : move === "down" ? 1 : 0),
    season: c.season + 1,
    squad: c.squad.map((p) => ({ ...p, rating: Math.max(1, p.rating + change) })),
  };
  return {
    club: startSeason(
      older,
      owned.filter((o) => o.name !== c.name),
      seed,
    ),
    end: { place, level: c.level, move, prize },
  };
}

// ---- Players and managers on offer

export interface Offer {
  id: number;
  player: Player;
  fee: number;
  /** The one who makes way, and what the club gets for them. */
  out: Player;
  back: number;
}
const weakest = (c: Club, line: number) =>
  c.squad.filter((p) => p.line === line).reduce((a, b) => (b.rating < a.rating ? b : a));

/** The players who would join before the next match. */
export function offers(c: Club, seed: number): Offer[] {
  const rand = chance(seed, "offers", c.name, c.season, c.scores.length);
  const lines = shuffled(rand, [0, 1, 2, 3]);
  const found = FOOTBALL.offers.map((better, id) => {
    const player = {
      name: named(rand),
      line: lines[id] as number,
      rating: Math.round(averageRating(c.level) + better + (rand() - 0.5) * 4),
    };
    const out = weakest(c, player.line);
    return { id, player, fee: playerFee(player.rating), out, back: salePrice(out) };
  });
  return found.filter((o) => !c.signed.includes(o.id));
}
export function sign(c: Club, o: Offer): Club {
  // Looked up again, because a season may have ended since the offer was drawn on screen.
  const at = c.squad.indexOf(weakest(c, o.player.line));
  return {
    ...c,
    paid: Math.max(0, c.paid + o.fee - o.back),
    squad: c.squad.map((p, i) => (i === at ? o.player : p)),
    signed: [...c.signed, o.id],
  };
}

export interface Candidate {
  manager: Manager;
  fee: number;
}
const MANAGERS_STAY = 8; // matches before others apply
/** Three managers who would take the job: a cheap one, a solid one and a star. */
export function candidates(c: Club, seed: number): Candidate[] {
  const rand = chance(
    seed,
    "managers",
    c.name,
    c.season,
    Math.floor(c.scores.length / MANAGERS_STAY),
  );
  const typical = playerFee(averageRating(c.level));
  const styles = shuffled(rand, ["balanced", "attacking", "careful"] as const);
  return [1, 3, 4].map((least, i) => {
    const stars = least + (least === 3 ? 0 : Math.floor(rand() * 2));
    const manager = {
      name: named(rand),
      stars,
      style: styles[i] as Style,
      wage: round(typical * FOOTBALL.manager.wage * stars),
    };
    return { manager, fee: round(typical * FOOTBALL.manager.fee * stars * stars) };
  });
}

// ---- Money

export interface ClubReport {
  club: Club;
  fans: number; // who want to come
  crowd: number;
  gate: number; // all in a day
  wages: number; // of the players
  managerWage: number;
  profit: number;
}
export function runClub(club: Club, people: number): ClubReport {
  const n = club.teams.length;
  const played = club.scores.length;
  // Early tables say little, so form counts in full only after ten matches.
  const form =
    n > 1 && played ? (1 - (2 * (placeOf(club) - 1)) / (n - 1)) * Math.min(1, played / 10) : 0;
  const share = FOOTBALL.fanShare * FOOTBALL.fanRise ** (LOWEST - club.level);
  const fans = people * share * (1 + FOOTBALL.fanForm * form);
  const crowd = Math.min(fans, FOOTBALL.grounds[club.ground]?.seats ?? 0);
  const gate = (crowd * FOOTBALL.spend * FOOTBALL.matchesPerDay) / 2;
  const wages = club.squad.reduce(
    (sum, p) => sum + playerFee(p.rating) * FOOTBALL.player.wageShare,
    0,
  );
  const managerWage = club.manager?.wage ?? 0;
  return { club, fans, crowd, gate, wages, managerWage, profit: gate - wages - managerWage };
}
export const footballPoints = (clubs: readonly Club[]) =>
  Math.max(0, ...clubs.map((c) => (LOWEST + 1 - c.level) * FOOTBALL.points));

// ---- Reading a save

const number = (n: unknown, least: number, most: number) =>
  typeof n === "number" && Number.isFinite(n) ? Math.min(most, Math.max(least, n)) : least;

/** What a squad cost up to each level in saves from before clubs had players. */
const OLD_SQUADS = [0, 40_000, 200_000, 900_000, 3_900_000];
interface OldClub {
  squad: number;
  ground: number;
  division: number; // 5 to 1
}

/** Reads a club of any age. One from before there were players keeps what was paid for it. */
export function readClub(raw: Partial<Club> & { name: string }, seed: number): Club {
  const fresh = newClub(raw.name, seed);
  if (!Array.isArray(raw.squad)) {
    const old = raw as unknown as Partial<OldClub>;
    const level = Math.floor(number(old.squad, 0, OLD_SQUADS.length - 1));
    const built = Math.floor(number(old.ground, 0, 3));
    const climbed = 5 - Math.floor(number(old.division ?? 5, 1, 5));
    const grounds = FOOTBALL.grounds.slice(0, built + 1).reduce((n, g) => n + g.price, 0);
    const club = {
      ...fresh,
      paid: 30_000 + (OLD_SQUADS[level] ?? 0) + grounds,
      ground: Math.max(built, fresh.ground),
      level: Math.max(1, fresh.level - climbed),
      squad: fresh.squad.map((p) => ({ ...p, rating: p.rating + level * FOOTBALL.rating.step })),
    };
    return startSeason(club, [], seed);
  }
  const m = raw.manager;
  const club: Club = {
    ...fresh,
    paid: number(raw.paid, 0, Infinity),
    manager:
      m && typeof m.name === "string" && m.style in PLAY
        ? {
            name: m.name,
            stars: Math.floor(number(m.stars, 1, 5)),
            style: m.style,
            wage: number(m.wage, 0, Infinity),
          }
        : null,
    squad: fresh.squad.map((p, i) => {
      const x = raw.squad?.[i];
      return x && typeof x.name === "string" && Number.isFinite(x.rating)
        ? { name: x.name, line: p.line, rating: Math.max(1, x.rating) }
        : p;
    }),
    ground: Math.floor(number(raw.ground, 0, FOOTBALL.grounds.length - 1)),
    level: Math.floor(number(raw.level, 1, LOWEST)),
    season: Math.floor(number(raw.season, 0, 1e6)),
  };
  const { teams, fixtures, table, scores } = raw;
  const whole =
    Array.isArray(teams) &&
    teams.includes(shortName(raw.name)) &&
    Array.isArray(table) &&
    table.length === teams.length &&
    table.every((t) => Array.isArray(t) && t.length === 5 && t.every(Number.isFinite)) &&
    Array.isArray(fixtures) &&
    fixtures.every((f) => Array.isArray(f) && typeof teams[f[0]] === "string") &&
    Array.isArray(scores) &&
    scores.length < fixtures.length;
  // A season that cannot be read starts again.
  if (!whole) return startSeason(club, [], seed);
  const signed = Array.isArray(raw.signed) ? raw.signed : [];
  return { ...club, teams, fixtures, table, scores, signed };
}
