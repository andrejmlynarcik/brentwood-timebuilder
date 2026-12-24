import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { BUS_ROUTES } from "./buses";
import type { CityData } from "./data";
import { START_CLOCK, clampDayMin } from "./daylight";
import {
  busBlocked,
  busPrice,
  canRun,
  maxStaff,
  refitCost,
  report,
  shopSaleValue,
  staffFor,
  takeoverCost,
  tileOffers,
  trainBlocked,
  TUNING,
  type Holdings,
  type PriceLevel,
  type RunShop,
} from "./economy";
import { tileIdAt, type TileId } from "./grid";
import { freshSave, loadSave, storeSave, type Save } from "./save";
import { CREW_SIZES, CREW_UPGRADE_COSTS, pickCrew, plotCost, townFactsUnlocked } from "./rules";

/** The ticker never counts more than this per tick, so a sleeping tab does not jump ahead. */
const MAX_TICK_S = 2;

export type BuildResult =
  | { ok: true; ids: number[]; spent: number; newTownFact: number | null }
  | { ok: false; need: number };

export function useGame(data: CityData) {
  const [save, setSave] = useState<Save>(() => loadSave(data));
  const built = useMemo(() => new Set(save.built), [save.built]);

  const tiles = useMemo(() => new Set(save.tiles), [save.tiles]);
  const openPlots = useMemo(
    () =>
      data.plots.filter((p) => {
        const t = tileIdAt(p.c);
        return t !== null && tiles.has(t);
      }),
    [data.plots, tiles],
  );
  const { shops, buses, trains, landSpent } = save;
  const holdings: Holdings = useMemo(
    () => ({ built, tiles, shops, buses, trains, landSpent }),
    [built, tiles, shops, buses, trains, landSpent],
  );
  const books = useMemo(() => report(data, holdings), [data, holdings]);
  const offers = useMemo(() => tileOffers(data.tiles, tiles), [data.tiles, tiles]);
  const station = useMemo(() => data.plots.find((p) => p.lm === "station"), [data.plots]);

  // The clock lives in a ref so the map can read it every frame; the save copies it each tick.
  const live = useRef({ income: books.incomeDay, dayMin: save.dayMin, clock: save.clock, at: 0 });
  live.current.income = books.incomeDay;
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
      setSave((s) => ({ ...s, clock, money: Math.max(0, s.money + earned) }));
    }, 1000);
    return () => clearInterval(t);
  }, []);
  /** The clock right now, running smoothly between ticks. */
  const getClock = useCallback(() => {
    const l = live.current;
    return (
      l.clock + Math.min(MAX_TICK_S, Math.max(0, performance.now() - l.at) / 1000) / (l.dayMin * 60)
    );
  }, []);
  const setDayMin = useCallback(
    (n: number) => setSave((s) => ({ ...s, dayMin: clampDayMin(n) })),
    [],
  );

  useEffect(() => storeSave(save), [save]);

  const build = useCallback(
    (plotId: number): BuildResult => {
      const target = data.plotById.get(plotId);
      const tile = target && tileIdAt(target.c);
      if (!target || !tile || !tiles.has(tile)) return { ok: false, need: 0 };
      const size = target.k === "landmark" ? 1 : (CREW_SIZES[save.crew] ?? 1);
      const ids = pickCrew(openPlots, built, target, size, save.money);
      if (ids.length === 0) return { ok: false, need: Math.ceil(plotCost(target) - save.money) };
      let spent = 0;
      for (const id of ids) {
        const p = data.plotById.get(id);
        if (p) spent += plotCost(p);
      }
      const before = townFactsUnlocked(save.built.length);
      const after = townFactsUnlocked(save.built.length + ids.length);
      setSave((s) => ({ ...s, money: s.money - spent, built: [...s.built, ...ids] }));
      return { ok: true, ids, spent, newTownFact: after > before ? after - 1 : null };
    },
    [data.plotById, openPlots, tiles, built, save.money, save.crew, save.built.length],
  );

  const crewUpgradeCost = CREW_UPGRADE_COSTS[save.crew] ?? null;
  const upgradeCrew = useCallback(() => {
    if (crewUpgradeCost === null || save.money < crewUpgradeCost) return false;
    setSave((s) => ({ ...s, money: s.money - crewUpgradeCost, crew: s.crew + 1 }));
    return true;
  }, [crewUpgradeCost, save.money]);

  /** Takes the price from the till and changes the save, or does nothing if there is too little. */
  const pay = (cost: number, change: (s: Save) => Partial<Save>): boolean => {
    if (save.money < cost) return false;
    setSave((s) => ({ ...s, ...change(s), money: s.money - cost }));
    return true;
  };
  const changeShop = (id: number, change: (s: RunShop) => RunShop) => (s: Save) => ({
    shops: s.shops.map((x) => (x.id === id ? change(x) : x)),
  });

  const buyTile = (id: TileId): boolean => {
    const offer = offers.find((o) => o.info.id === id);
    if (!offer) return false;
    return pay(offer.price, (s) => ({
      tiles: [...s.tiles, id],
      landSpent: s.landSpent + offer.price,
    }));
  };

  const takeOverShop = (id: number): boolean => {
    const p = data.plotById.get(id);
    if (!p || !canRun(p) || !built.has(id) || shops.some((s) => s.id === id)) return false;
    const shop: RunShop = { id, level: 0, staff: 0, price: "normal" };
    shop.staff = staffFor(p, shop);
    return pay(takeoverCost(p), (s) => ({ shops: [...s.shops, shop] }));
  };
  const setShop = (id: number, set: { staff?: number; price?: PriceLevel }) => {
    const p = data.plotById.get(id);
    if (!p) return;
    pay(
      0,
      changeShop(id, (x) => {
        const next = { ...x, ...set };
        return { ...next, staff: Math.min(maxStaff(p, next), Math.max(0, next.staff)) };
      }),
    );
  };
  const refitShop = (id: number): boolean => {
    const p = data.plotById.get(id);
    const shop = shops.find((s) => s.id === id);
    const cost = p && shop ? refitCost(p, shop) : null;
    if (!p || cost === null) return false;
    return pay(
      cost,
      changeShop(id, (x) => {
        const bigger = { ...x, level: x.level + 1 };
        return { ...bigger, staff: Math.max(x.staff, staffFor(p, bigger)) };
      }),
    );
  };
  const letShopOut = (id: number) => {
    const p = data.plotById.get(id);
    const shop = shops.find((s) => s.id === id);
    if (!p || !shop) return;
    pay(-shopSaleValue(p, shop), (s) => ({ shops: s.shops.filter((x) => x.id !== id) }));
  };

  const worth = save.money + books.assets;
  const buyBus = (no: string): boolean => {
    const route = BUS_ROUTES.find((r) => r.no === no);
    if (!route || busBlocked(route, holdings, worth) !== null) return false;
    return pay(busPrice(route), (s) => ({ buses: { ...s.buses, [no]: (s.buses[no] ?? 0) + 1 } }));
  };
  const buyTrain = (): boolean =>
    trainBlocked(station, holdings, worth) === null &&
    pay(TUNING.train.price, (s) => ({ trains: s.trains + 1 }));

  const reset = useCallback(() => {
    live.current.clock = START_CLOCK;
    setSave((s) => freshSave(s.dayMin));
  }, []);

  return {
    money: save.money,
    built,
    builtCount: save.built.length,
    crewSize: CREW_SIZES[save.crew] ?? 1,
    crewUpgradeCost,
    books,
    incomeDay: books.incomeDay,
    people: books.people,
    worth,
    holdings,
    tiles,
    openPlots,
    offers,
    station,
    buyTile,
    takeOverShop,
    setShop,
    refitShop,
    letShopOut,
    buyBus,
    buyTrain,
    dayMin: save.dayMin,
    clock: save.clock,
    getClock,
    setDayMin,
    build,
    upgradeCrew,
    reset,
  };
}

export type GameState = ReturnType<typeof useGame>;
