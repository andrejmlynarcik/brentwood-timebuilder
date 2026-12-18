import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { CityData } from "./data";
import { DEFAULT_DAY_MIN, START_CLOCK, clampDayMin } from "./daylight";
import {
  CREW_SIZES,
  CREW_UPGRADE_COSTS,
  START_MONEY,
  pickCrew,
  plotCost,
  plotIncomePerDay,
  plotPeople,
  townFactsUnlocked,
} from "./rules";

const KEY = "build-brentwood-v1";

interface Save {
  money: number;
  built: number[];
  crew: number;
  dayMin: number; // real minutes one game day lasts
  clock: number; // game days played, with the time of day as the fraction
}

const fresh = (dayMin = DEFAULT_DAY_MIN): Save => ({
  money: START_MONEY,
  built: [],
  crew: 0,
  dayMin,
  clock: START_CLOCK,
});
/** The ticker never counts more than this per tick, so a sleeping tab does not jump ahead. */
const MAX_TICK_S = 2;

function load(max: number): Save {
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return fresh();
    const s = JSON.parse(raw) as Partial<Save>;
    return {
      money: typeof s.money === "number" ? s.money : START_MONEY,
      built: Array.isArray(s.built) ? s.built.filter((i) => Number.isInteger(i) && i >= 0 && i < max) : [],
      crew: Math.min(CREW_SIZES.length - 1, Math.max(0, s.crew ?? 0)),
      dayMin: clampDayMin(s.dayMin ?? DEFAULT_DAY_MIN),
      clock: typeof s.clock === "number" && s.clock >= 0 ? s.clock : START_CLOCK,
    };
  } catch {
    return fresh();
  }
}

export type BuildResult =
  | { ok: true; ids: number[]; spent: number; newTownFact: number | null }
  | { ok: false; need: number };

export function useGame(data: CityData) {
  const [save, setSave] = useState<Save>(() => load(data.plots.length));
  const built = useMemo(() => new Set(save.built), [save.built]);

  const stats = useMemo(() => {
    let incomeDay = 0;
    let people = 0;
    for (const id of save.built) {
      const p = data.plots[id];
      if (!p) continue;
      incomeDay += plotIncomePerDay(p);
      people += plotPeople(p);
    }
    return { incomeDay, people };
  }, [save.built, data.plots]);

  // The clock lives in a ref so the map can read it every frame; the save copies it each tick.
  const live = useRef({ income: stats.incomeDay, dayMin: save.dayMin, clock: save.clock, at: 0 });
  live.current.income = stats.incomeDay;
  live.current.dayMin = save.dayMin;
  useEffect(() => {
    live.current.at = performance.now();
    const t = setInterval(() => {
      const l = live.current;
      const now = performance.now();
      const days = Math.min(MAX_TICK_S, (now - l.at) / 1000) / (l.dayMin * 60);
      l.at = now;
      l.clock += days;
      const clock = l.clock;
      const earned = l.income * days;
      setSave((s) => ({ ...s, clock, money: s.money + earned }));
    }, 1000);
    return () => clearInterval(t);
  }, []);
  /** The clock right now, running smoothly between ticks. */
  const getClock = useCallback(() => {
    const l = live.current;
    return l.clock + Math.min(MAX_TICK_S, Math.max(0, performance.now() - l.at) / 1000) / (l.dayMin * 60);
  }, []);
  const setDayMin = useCallback((n: number) => setSave((s) => ({ ...s, dayMin: clampDayMin(n) })), []);

  useEffect(() => {
    try {
      localStorage.setItem(KEY, JSON.stringify(save));
    } catch {
      /* storage full or blocked: keep playing */
    }
  }, [save]);

  const build = useCallback(
    (plotId: number): BuildResult => {
      const target = data.plots[plotId];
      if (!target) return { ok: false, need: 0 };
      const size = target.k === "landmark" ? 1 : (CREW_SIZES[save.crew] ?? 1);
      const ids = pickCrew(data.plots, built, target, size, save.money);
      if (ids.length === 0) return { ok: false, need: Math.ceil(plotCost(target) - save.money) };
      let spent = 0;
      for (const id of ids) {
        const p = data.plots[id];
        if (p) spent += plotCost(p);
      }
      const before = townFactsUnlocked(save.built.length);
      const after = townFactsUnlocked(save.built.length + ids.length);
      setSave((s) => ({ ...s, money: s.money - spent, built: [...s.built, ...ids] }));
      return { ok: true, ids, spent, newTownFact: after > before ? after - 1 : null };
    },
    [data.plots, built, save.money, save.crew, save.built.length],
  );

  const crewUpgradeCost = CREW_UPGRADE_COSTS[save.crew] ?? null;
  const upgradeCrew = useCallback(() => {
    if (crewUpgradeCost === null || save.money < crewUpgradeCost) return false;
    setSave((s) => ({ ...s, money: s.money - crewUpgradeCost, crew: s.crew + 1 }));
    return true;
  }, [crewUpgradeCost, save.money]);

  const reset = useCallback(() => {
    live.current.clock = START_CLOCK;
    setSave((s) => fresh(s.dayMin));
  }, []);

  return {
    money: save.money,
    built,
    builtCount: save.built.length,
    crewSize: CREW_SIZES[save.crew] ?? 1,
    crewUpgradeCost,
    ...stats,
    dayMin: save.dayMin,
    clock: save.clock,
    getClock,
    setDayMin,
    build,
    upgradeCrew,
    reset,
  };
}
