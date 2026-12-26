import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import {
  COUNCIL,
  PARTIES,
  SERVICES,
  SERVICE_IDS,
  effectsOf,
  freshCouncil,
  holdElection,
  polls,
  programme,
  serviceOf,
  smellOf,
  type CouncilState,
  type Standing,
} from "./council";
import { cityFrom, streetFrom, type Raw, type RawStreet } from "./data";
import { canRun, emptyHoldings, report, tradeOf, tradeRun, type Holdings } from "./economy";
import { CLUBS, FOOTBALL, clubOf, newClub, playMatch, runClub, winChance } from "./football";
import { withName } from "./plotNames";
import type { TileInfo } from "./tiles";
import { tileIdAt } from "./grid";
import type { Plot } from "./rules";
import { freshSave, readSave, type Save } from "./save";
import { advance } from "./turn";

const read = (name: string) => JSON.parse(readFileSync(`public/data/${name}.json`, "utf8"));
const city = cityFrom(
  read("brentwood") as Raw,
  streetFrom(read("brentwood-street") as RawStreet),
  (read("tiles/index") as { tiles: TileInfo[] }).tiles,
);
const all = new Set(city.plots.map((p) => p.id));
const full = report(city, { ...emptyHoldings(), built: all }).homes;
const council = (c: Partial<CouncilState> = {}): CouncilState => ({
  ...freshCouncil(7),
  open: true,
  ...c,
});
const town = (h: Partial<Holdings> = {}) =>
  report(city, { ...emptyHoldings(), built: all, population: full, council: council(), ...h });
const everyone = { school: 99, police: 99, ambulance: 99, fire: 99, garbage: 99 };

/** What a save owns, as report() takes it. */
const owned = (s: Save): Holdings => ({
  ...s,
  built: new Set(s.built),
  tiles: new Set(s.tiles),
  lanes: new Set(s.lanes),
});

/** Plays on for some days, ten steps a day. */
function play(s: Save, days: number): Save {
  for (let i = 0; i < days * 10; i++) s = advance(s, 0.1, s.clock + 0.1, report(city, owned(s)));
  return s;
}
const built = (c: Partial<CouncilState> = {}): Save => ({
  ...freshSave(),
  built: [...all],
  population: full,
  money: 1e6,
  council: council(c),
});

describe("services and people", () => {
  it("makes a town that is looked after more attractive, and fuller", () => {
    const good = play(built({ teams: everyone }), 6);
    const bad = play(built({ tax: COUNCIL.tax.max }), 6);
    expect(good.population).toBeGreaterThan(full * 1.2);
    expect(bad.population).toBeLessThan(full * 0.7);
  });

  it("pays for itself: a well-run town earns more than a neglected one", () => {
    const teams = Object.fromEntries(
      SERVICE_IDS.map((s) => [s, Math.ceil((full * 1.5) / SERVICES[s].serves)]),
    ) as CouncilState["teams"];
    const income = (s: Save) => report(city, owned(s)).incomeDay;
    expect(income(play(built({ teams }), 8))).toBeGreaterThan(income(play(built(), 8)));
  });

  it("counts real stations as free teams", () => {
    const fire = city.plots.find((p) => p.n === "Brentwood Fire Station")!;
    expect(town().services.fire).toMatchObject({ free: 1, teams: 1, cost: 0 });
    expect(town({ built: new Set([...all].filter((i) => i !== fire.id)) }).services.fire.free).toBe(
      0,
    );
    expect(serviceOf("Ongar Road Dental Surgery")).toBeNull();
    expect(serviceOf("The Harold Wood School of Motoring")).toBeNull();
  });

  it("counts the schools of Harold Hill, Harold Wood and Gidea Park, but not their driving schools", () => {
    for (const n of ["Drapers' Academy", "The Royal Liberty School", "Hilldene Primary School"])
      expect(serviceOf(n)).toBe("school");
    expect(serviceOf("Monarch School Of Motoring")).toBeNull();
    expect(serviceOf("Playdays Preschool")).toBeNull();
  });

  it("opens the council once enough people live in the town", () => {
    const small = play({ ...freshSave(), population: 0 }, 1);
    expect(small.council.open).toBe(false);
    expect(town({ council: freshCouncil(1) }).tax).toBe(0);
    const s = play({ ...built(), council: freshCouncil(1) }, 0.1);
    expect(s.council.open).toBe(true);
    expect(s.news.some((n) => n.kind === "council")).toBe(true);
  });
});

describe("garbage", () => {
  const day = (s: Save) => play(s, 1);

  it("piles up and stinks when nobody collects it, and is cleared again", () => {
    const start = { ...built({ teams: { ...everyone, garbage: 0 } }), money: 1e9 };
    const dirty = play(start, 6);
    expect(dirty.council.litter).toBeGreaterThan(0.8);
    expect(dirty.news.filter((n) => n.kind === "garbage")).toHaveLength(1);
    const clean = town({ council: start.council });
    const smelly = town({ council: { ...start.council, litter: 1 } });
    expect(clean.appeal.total - smelly.appeal.total).toBeCloseTo(COUNCIL.garbage.smellPoints);
    expect(smelly.shoppers).toBeLessThan(clean.shoppers);
    const cleared = play({ ...dirty, council: { ...dirty.council, teams: everyone } }, 3);
    expect(smellOf(cleared.council)).toBe(0);
  });

  it("stays away while there are enough collectors", () => {
    const s = play({ ...built({ teams: everyone }), money: 1e9 }, 5);
    expect(s.council.litter).toBeCloseTo(0);
    expect(s.news.some((n) => n.kind === "garbage")).toBe(false);
  });

  it("is left lying when the money runs out", () => {
    const poor: Save = {
      ...freshSave(),
      money: 0,
      population: 600,
      council: council({ tax: 0, teams: everyone }),
    };
    expect(day(poor).council.litter).toBeGreaterThan(0.25);
    expect(day({ ...poor, money: 1e7 }).council.litter).toBeCloseTo(0);
  });

  it("starts at none in saves from before there were collectors", () => {
    const { litter: _, ...old } = council();
    const s = readSave({ ...built(), council: old as CouncilState }, city);
    expect(s.council.litter).toBe(0);
    expect(s.council.teams.garbage).toBe(0);
  });
});

describe("elections", () => {
  const standing: Standing = town().standing;

  it("gives every party the same programme each time it is read", () => {
    PARTIES.forEach((_, i) => {
      const a = programme(7, 3, i);
      expect(programme(7, 3, i)).toEqual(a);
      expect(a.policies).toHaveLength(2);
    });
    const texts = new Set(
      [1, 2, 3, 4, 5].map((e) =>
        programme(7, e, 0)
          .policies.map((p) => p.text)
          .join(),
      ),
    );
    expect(texts.size).toBeGreaterThan(1);
  });

  it("lets the player's vote and donations move the polls", () => {
    const before = polls(council(), standing);
    expect(before.reduce((a, b) => a + b)).toBeCloseTo(1);
    PARTIES.forEach((_, i) => {
      const backed = polls(council({ backing: i }), standing)[i]!;
      const paid = polls(council({ backing: i, donations: 3 }), standing)[i]!;
      expect(backed).toBeGreaterThan(before[i]!);
      expect(paid).toBeGreaterThan(backed);
    });
  });

  it("puts the leader of the polls in charge and applies its policies", () => {
    const c = council({ backing: 1, donations: 3 });
    const share = polls(c, standing);
    const { council: next, winner } = holdElection(c, standing, 10);
    expect(winner).toBe(share.indexOf(Math.max(...share)));
    expect(next).toMatchObject({ election: 2, electionDay: 10 + COUNCIL.termDays, backing: null });
    expect(effectsOf(c)).toEqual({ appeal: 0, rent: 0, shoppers: 0, services: 0, fares: 0 });
    expect(Object.values(effectsOf(next)).some((v) => v !== 0)).toBe(true);
  });

  it("rewards a kept pledge and punishes a broken one", () => {
    const ruling = { election: 1, party: 2 };
    const good = {
      ...standing,
      coverage: { school: 1, police: 1, ambulance: 1, fire: 1, garbage: 1 },
    };
    const poor = {
      ...standing,
      coverage: { school: 0, police: 0, ambulance: 0, fire: 0, garbage: 1 },
    };
    expect(holdElection(council({ ruling }), good, 1).council.trust).toBe(COUNCIL.pledgeTrust);
    expect(holdElection(council({ ruling }), poor, 1).council.trust).toBe(-COUNCIL.pledgeTrust);
  });

  it("holds one vote each term, at midnight", () => {
    const s = play({ ...built({ teams: everyone }), clock: 0.5 }, COUNCIL.termDays * 2 + 4);
    expect(s.council.election).toBe(4);
    expect(s.news.filter((n) => n.kind === "election")).toHaveLength(3);
    expect(new Set(s.news.map((n) => n.id)).size).toBe(s.news.length);
  });
});

describe("pubs, barbers and football", () => {
  it("knows a pub and a barber by name, and lets unnamed shops be either", () => {
    const named = (n: string) => ({ n }) as Plot;
    for (const n of ["Victoria Arms", "The Gardeners Arms", "Nags Head", "The Olde Dog Inn"])
      expect(tradeOf(named(n))).toBe("pub");
    for (const n of ["HQ Barbers Station", "Cut 'N' Shave"])
      expect(tradeOf(named(n))).toBe("barber");
    for (const n of ["Holiday Inn", "Premier Inn, Brentwood", "Golden Fish Bar"])
      expect(tradeOf(named(n))).not.toBe("pub");
    const shop = { id: 1, level: 0, staff: 1, price: "normal", trade: "pub" } as const;
    expect(tradeRun({}, shop)).toBe("pub");
    expect(tradeRun({ n: "Boots" }, shop)).toBe("goods");
  });

  it("finds a ground for each club in its tile", () => {
    for (const c of CLUBS) {
      const { plots } = read(`tiles/${c.tile}`) as { plots: Plot[] };
      const ground = plots.map(withName).find((p) => clubOf(p) === c.name);
      expect(ground && tileIdAt(ground.c)).toBe(c.tile);
    }
  });

  it("wins more with a better squad and earns more in a bigger town", () => {
    const c = newClub("Hutton FC");
    expect(winChance({ ...c, squad: 2 })).toBeGreaterThan(winChance(c));
    expect(runClub(c, 6000).profit).toBeGreaterThan(runClub(c, 1000).profit);
    expect(runClub(c, 1e6).crowd).toBe(FOOTBALL.grounds[0]!.seats);
  });

  it("moves a club up and down the divisions over the seasons", () => {
    const seasons = (squad: number) => {
      let c = { ...newClub("Hutton FC"), squad, division: 3 };
      for (let day = 0; day < 40; day++) c = playMatch(c, day, 5).club;
      return c.division;
    };
    expect(seasons(4)).toBeLessThan(3);
    expect(seasons(0)).toBeGreaterThan(3);
  });
});

describe("saves", () => {
  it("fills the homes of a town from before people could move", () => {
    const s = readSave({ built: [...all] }, city);
    expect(s.population).toBe(full);
    expect(s.council.open).toBe(false);
  });

  it("keeps the council, and drops a club whose ground is gone", () => {
    const c = council({
      election: 3,
      electionDay: 9,
      backing: 2,
      ruling: { election: 2, party: 1 },
    });
    const s = readSave({ built: [...all], council: c, clubs: [newClub("Hutton FC")] }, city);
    expect(s.council).toEqual(c);
    expect(s.clubs).toEqual([]);
  });

  it("keeps the trade chosen for an unnamed shop", () => {
    const p = city.plots.find((x) => canRun(x) && !x.n)!;
    const shop = {
      id: p.id,
      level: 0,
      staff: 1,
      price: "normal" as const,
      trade: "barber" as const,
    };
    expect(readSave({ built: [p.id], shops: [shop] }, city).shops).toEqual([shop]);
  });
});
