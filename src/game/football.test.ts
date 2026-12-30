import { existsSync, readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { GLB_MODELS } from "./glbModels";
import {
  CLUBS,
  FOOTBALL,
  LOWEST,
  averageRating,
  candidates,
  clubOf,
  goesDown,
  goesUp,
  leagueName,
  newClub,
  odds,
  offers,
  placeOf,
  playMatch,
  playedOf,
  readClub,
  realLevel,
  runClub,
  shortName,
  sign,
  standings,
  teamRating,
  type Club,
  type SeasonEnd,
} from "./football";
import { tileIdAt } from "./grid";
import { LEAGUES, REAL_FIXTURES } from "./leagues";
import { withName } from "./plotNames";
import type { Plot } from "./rules";

const SEED = 7;
const rated = (c: Club, rating: number): Club => ({
  ...c,
  squad: c.squad.map((p) => ({ ...p, rating })),
});
function season(c: Club, seed = SEED): { club: Club; end: SeasonEnd; last: Club } {
  for (let i = 0; i < 100; i++) {
    const r = playMatch(c, [c], seed);
    if (r.end) return { club: r.club, end: r.end, last: c };
    c = r.club;
  }
  throw new Error("The season never ends");
}

describe("the real leagues", () => {
  it("lists each club once, in leagues of an even size", () => {
    const all = LEAGUES.flatMap((l) => l.clubs);
    expect(new Set(all).size).toBe(all.length);
    for (const l of LEAGUES) expect(l.clubs.length % 2).toBe(0);
  });

  it("finds a ground for each club in its tile, and its league", () => {
    for (const c of CLUBS) {
      const { plots } = JSON.parse(readFileSync(`public/data/tiles/${c.tile}.json`, "utf8")) as {
        plots: Plot[];
      };
      const ground = plots.map(withName).find((p) => clubOf(p) === c.name);
      expect(ground && tileIdAt(ground.c), c.name).toBe(c.tile);
      expect(LEAGUES[realLevel(c.name) - 1]?.clubs).toContain(shortName(c.name));
    }
  });

  it("has every real fixture once at home and once away", () => {
    for (const [name, matches] of Object.entries(REAL_FIXTURES)) {
      const { clubs } = LEAGUES[realLevel(name) - 1]!;
      const seen = matches.map((m) => `${m.against} ${m.home}`);
      expect(new Set(seen).size, name).toBe(seen.length);
      for (const m of matches) expect(clubs).toContain(m.against);
      if (name !== "Harold Wood Athletic") expect(seen).toHaveLength((clubs.length - 1) * 2);
    }
  });

  it("starts with the real fixtures and fills in what is missing", () => {
    for (const { name } of CLUBS) {
      const c = newClub(name, SEED);
      expect(c.fixtures).toHaveLength((c.teams.length - 1) * 2);
      expect(new Set(c.fixtures.map(([t, h]) => t * 2 + h)).size).toBe(c.fixtures.length);
      (REAL_FIXTURES[shortName(name)] ?? []).forEach((f, i) => {
        expect(c.teams[c.fixtures[i]![0]]).toBe(f.against);
        expect(c.fixtures[i]![1] === 1).toBe(f.home);
      });
    }
  });

  it("has a detailed model for every Brentwood-area league ground built in December 2026", () => {
    const grounds: [number, string][] = [
      [29439, "Brentwood Town FC"],
      [99044, "Hornchurch FC"],
      [20436, "Harold Hill FC"],
      [38935, "Shenfield Association FC"],
      [104943, "Emerson & Upminster FC"],
      [103193, "Ongar Town FC"],
      [56979, "Romford FC"],
      [19857, "Harold Wood Athletic FC"],
      [138056, "Forest Glade FC"],
    ];
    for (const [id, name] of grounds) {
      const model = GLB_MODELS[`#${id}`];
      expect(model, name).toBeDefined();
      expect(existsSync(`public${model!.url}`), name).toBe(true);
    }
  });
});

describe("a season", () => {
  it("gives every club the same number of matches, and tallies that add up", () => {
    const { last } = season(newClub("Hutton FC", SEED));
    const { club } = { club: last };
    for (const s of standings(club)) expect(playedOf(s.tally)).toBe(club.scores.length);
    const sum = (i: number) => club.table.reduce((n, t) => n + t[i]!, 0);
    expect(sum(0)).toBe(sum(2));
    expect(sum(3)).toBe(sum(4));
  });

  it("comes out the same when it is played again", () => {
    const c = newClub("Romford FC", SEED);
    expect(season(c)).toEqual(season(c));
  });

  it("sends a strong team up and a weak one down", () => {
    const c = newClub("Hutton FC", SEED);
    const up = season(rated(c, averageRating(c.level) + 15));
    expect(up.end.move).toBe("up");
    expect(up.club.level).toBe(c.level - 1);
    expect(leagueName(up.club.level)).toBe("Isthmian North Division");
    expect(up.club.teams).toContain("Hutton");
    expect(up.club.teams).toHaveLength(LEAGUES[up.club.level - 1]!.clubs.length);
    const down = season(rated(c, averageRating(c.level) - 15));
    expect(down.end.move).toBe("down");
    expect(up.end.prize).toBeGreaterThan(down.end.prize);
  });

  it("puts a club left alone at risk, but not without hope", () => {
    const ends = Array.from(
      { length: 40 },
      (_, seed) => season(newClub("Hutton FC", seed), seed).end,
    );
    const share = (m: string | null) => ends.filter((e) => e.move === m).length / ends.length;
    expect(share("down")).toBeGreaterThan(0.1);
    expect(share("down")).toBeLessThan(0.5);
    expect(share("up")).toBeLessThan(0.3);
  });

  it("has no way up from the top or down from the bottom", () => {
    expect(goesUp(1, 1)).toBe(false);
    expect(goesDown(LOWEST, 12, 12)).toBe(false);
  });

  it("gives two clubs of the player's one score when they meet", () => {
    let both = [newClub("Hutton FC", SEED), newClub("Romford FC", SEED)];
    const meet = both[0]!.fixtures.findIndex(([t]) => both[0]!.teams[t] === "Romford");
    for (let i = 0; i <= meet; i++) both = both.map((c) => playMatch(c, both, SEED).club);
    const [hutton, romford] = both as [Club, Club];
    expect(hutton.scores[meet]).toEqual([...romford.scores[meet]!].reverse());
  });
});

describe("running a club", () => {
  it("makes the team better with a new player and a manager", () => {
    const c = newClub("Harold Hill FC", SEED);
    const best = offers(c, SEED).reduce((a, b) => (b.player.rating > a.player.rating ? b : a));
    const next = sign(c, best);
    expect(teamRating(next)).toBeGreaterThan(teamRating(c));
    expect(next.squad).toHaveLength(11);
    expect(offers(next, SEED)).toHaveLength(2);
    const { manager } = candidates(c, SEED)[2]!;
    const led = { ...c, manager: { ...manager, style: "balanced" as const } };
    expect(odds(led, [led], SEED)[0]).toBeGreaterThan(odds(c, [c], SEED)[0]);
    const [w, d, l] = odds(c, [c], SEED);
    expect(w + d + l).toBeCloseTo(1);
  });

  it("asks more for better managers", () => {
    const fees = candidates(newClub("Hutton FC", SEED), SEED).map((c) => c.fee);
    expect(fees).toEqual([...fees].sort((a, b) => a - b));
  });

  it("earns more in a bigger town, up to what the ground holds", () => {
    const c = newClub("Hutton FC", SEED);
    expect(runClub(c, 6000).profit).toBeGreaterThan(runClub(c, 1000).profit);
    expect(runClub(c, 1e7).crowd).toBe(FOOTBALL.grounds[c.ground]!.seats);
  });
});

describe("saved clubs", () => {
  it("reads back what was saved", () => {
    let c = newClub("Hornchurch FC", SEED);
    c = { ...c, manager: candidates(c, SEED)[1]!.manager };
    for (let i = 0; i < 5; i++) c = playMatch(c, [c], SEED).club;
    expect(readClub(JSON.parse(JSON.stringify(c)) as Club, SEED)).toEqual(c);
  });

  it("keeps the squad, ground and climb of a club from before there were players", () => {
    const old = { name: "Hutton FC", squad: 2, ground: 1, division: 4, played: 3, points: 5 };
    const c = readClub(old as unknown as Club, SEED);
    expect(c.level).toBe(realLevel("Hutton FC") - 1);
    expect(teamRating(c)).toBeGreaterThan(averageRating(c.level));
    expect(c.paid).toBe(30_000 + 200_000 + 60_000);
    expect(c.scores).toEqual([]);
    expect(placeOf(c)).toBeGreaterThan(0);
  });

  it("starts the season again when it cannot be read", () => {
    const c = { ...newClub("Hutton FC", SEED), table: "?" } as unknown as Club;
    expect(readClub(c, SEED).table).toHaveLength(20);
  });
});
