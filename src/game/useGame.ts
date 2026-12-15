import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { CityData } from "./data";
import {
  CREW_SIZES,
  CREW_UPGRADE_COSTS,
  START_MONEY,
  pickCrew,
  plotCost,
  plotIncome,
  plotPeople,
  townFactsUnlocked,
} from "./rules";

const KEY = "build-brentwood-v1";

interface Save {
  money: number;
  built: number[];
  crew: number;
}

const fresh = (): Save => ({ money: START_MONEY, built: [], crew: 0 });

function load(max: number): Save {
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return fresh();
    const s = JSON.parse(raw) as Partial<Save>;
    return {
      money: typeof s.money === "number" ? s.money : START_MONEY,
      built: Array.isArray(s.built) ? s.built.filter((i) => Number.isInteger(i) && i >= 0 && i < max) : [],
      crew: Math.min(CREW_SIZES.length - 1, Math.max(0, s.crew ?? 0)),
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
    let income = 0;
    let people = 0;
    for (const id of save.built) {
      const p = data.plots[id];
      if (!p) continue;
      income += plotIncome(p);
      people += plotPeople(p);
    }
    return { income, people };
  }, [save.built, data.plots]);

  const incomeRef = useRef(stats.income);
  incomeRef.current = stats.income;
  useEffect(() => {
    const t = setInterval(() => {
      if (incomeRef.current > 0) setSave((s) => ({ ...s, money: s.money + incomeRef.current }));
    }, 1000);
    return () => clearInterval(t);
  }, []);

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

  const reset = useCallback(() => setSave(fresh()), []);

  return {
    money: save.money,
    built,
    builtCount: save.built.length,
    crewSize: CREW_SIZES[save.crew] ?? 1,
    crewUpgradeCost,
    ...stats,
    build,
    upgradeCrew,
    reset,
  };
}
