import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { BUS_ROUTES } from "./buses";
import type { CityData } from "./data";
import { START_CLOCK, clampDayMin } from "./daylight";
import {
  busBlocked,
  busPrice,
  cabBlocked,
  canRun,
  maxStaff,
  refitCost,
  rankBlocked,
  report,
  tally,
  shopSaleValue,
  staffFor,
  takeoverCost,
  tileOffers,
  trainBlocked,
  TUNING,
  type Holdings,
  type PriceLevel,
  type RunShop,
  type Trade,
} from "./economy";
import { laneOffers } from "./cycling";
import { COUNCIL, type ServiceId } from "./council";
import {
  clubOf,
  clubPrice,
  groundUpgrade,
  newClub,
  sign,
  type Candidate,
  type Club,
  type Offer,
} from "./football";
import { TAXI, carsOf, type CabKind } from "./taxis";
import { advance } from "./turn";
import { tileIdAt, type TileId } from "./grid";
import { hidingPlaces } from "./hidden";
import { freshSave, loadSave, storeSave, type Save } from "./save";
import {
  CREW_SIZES,
  CREW_UPGRADE_COSTS,
  pickCrew,
  plotCost,
  plotPeople,
  townFactsUnlocked,
} from "./rules";

/** The ticker never counts more than this per tick, so a sleeping tab does not jump ahead. */
const MAX_TICK_S = 2;

export type BuildResult =
  | { ok: true; ids: number[]; spent: number; newTownFact: number | null }
  | { ok: false; need: number };

export function useGame(data: CityData) {
  const [save, setSave] = useState<Save>(() => loadSave(data));
  const built = useMemo(() => new Set(save.built), [save.built]);

  const tiles = useMemo(() => new Set(save.tiles), [save.tiles]);
  const lanes = useMemo(() => new Set(save.lanes), [save.lanes]);
  const openPlots = useMemo(
    () =>
      data.plots.filter((p) => {
        const t = tileIdAt(p.c);
        return t !== null && tiles.has(t);
      }),
    [data.plots, tiles],
  );
  const { shops, buses, trains, taxis, landSpent, population, council, clubs } = save;
  const holdings: Holdings = useMemo(
    () => ({
      built,
      tiles,
      lanes,
      shops,
      buses,
      trains,
      taxis,
      landSpent,
      population,
      council,
      clubs,
    }),
    [built, tiles, lanes, shops, buses, trains, taxis, landSpent, population, council, clubs],
  );
  // The slow sum over every building, apart from the figures that move with the population.
  const totals = useMemo(
    () => tally(data, built, new Set(shops.map((s) => s.id))),
    [data, built, shops],
  );
  const books = useMemo(() => report(data, holdings, totals), [data, holdings, totals]);
  const offers = useMemo(() => tileOffers(data.tiles, tiles), [data.tiles, tiles]);
  const hidden = useMemo(() => hidingPlaces(council.seed), [council.seed]);
  const station = useMemo(() => data.plots.find((p) => p.lm === "station"), [data.plots]);

  // The clock lives in a ref so the map can read it every frame; the save copies it each tick.
  const live = useRef({ books, dayMin: save.dayMin, clock: save.clock, at: 0 });
  live.current.books = books;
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
      const standing = l.books;
      setSave((s) => advance(s, days, clock, standing));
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
      let movingIn = 0;
      for (const id of ids) {
        const p = data.plotById.get(id);
        if (!p) continue;
        spent += plotCost(p);
        movingIn += plotPeople(p);
      }
      const before = townFactsUnlocked(save.built.length);
      const after = townFactsUnlocked(save.built.length + ids.length);
      setSave((s) => ({
        ...s,
        money: s.money - spent,
        built: [...s.built, ...ids],
        population: s.population + movingIn,
      }));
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

  const takeOverShop = (id: number, trade?: Trade): boolean => {
    const p = data.plotById.get(id);
    if (!p || !canRun(p) || !built.has(id) || shops.some((s) => s.id === id)) return false;
    const shop: RunShop = { id, level: 0, staff: 0, price: "normal", ...(trade && { trade }) };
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

  const buyRank = (): boolean =>
    !taxis.rank &&
    rankBlocked(holdings) === null &&
    pay(TAXI.rank, (s) => ({ taxis: { ...s.taxis, rank: true } }));
  const buyCab = (kind: CabKind): boolean =>
    cabBlocked(holdings) === null &&
    pay(TAXI.cars[kind].price, (s) => ({ taxis: { ...s.taxis, [kind]: s.taxis[kind] + 1 } }));
  /** One driver for each car at most. */
  const setDrivers = (n: number) =>
    pay(0, (s) => ({
      taxis: { ...s.taxis, drivers: Math.min(carsOf(s.taxis), Math.max(0, n)) },
    }));

  const setCouncil = (change: Partial<Save["council"]>) =>
    pay(0, (s) => ({ council: { ...s.council, ...change } }));
  const setTax = (tax: number) => {
    if (council.open) setCouncil({ tax: Math.min(COUNCIL.tax.max, Math.max(0, tax)) });
  };
  const hire = (id: ServiceId, teams: number) => {
    if (council.open) setCouncil({ teams: { ...council.teams, [id]: Math.max(0, teams) } });
  };
  /** Builds cycle lanes on these tiles, all of them or none. */
  const buildLanes = (ids: TileId[]): boolean => {
    if (!council.open) return false;
    const picked = laneOffers(data, tiles, lanes, books.homesOn).filter((o) => ids.includes(o.id));
    if (!picked.length) return false;
    return pay(
      picked.reduce((n, o) => n + o.price, 0),
      (s) => ({ lanes: [...new Set([...s.lanes, ...picked.map((o) => o.id)])] }),
    );
  };
  /** Backs a party. Money given to another one stays spent. */
  const backParty = (party: number) => {
    if (council.electionDay !== null && council.backing !== party)
      setCouncil({ backing: party, donations: 0 });
  };
  const donationCost = Math.max(1000, Math.round(books.incomeDay * COUNCIL.donationShare));
  const donate = (): boolean =>
    council.backing !== null &&
    council.donations < COUNCIL.maxDonations &&
    pay(donationCost, (s) => ({ council: { ...s.council, donations: s.council.donations + 1 } }));

  const buyClub = (name: string): boolean => {
    if (clubs.some((c) => c.name === name)) return false;
    if (!openPlots.some((p) => built.has(p.id) && clubOf(p) === name)) return false;
    return pay(clubPrice(name), (s) => ({
      clubs: [...s.clubs, newClub(name, s.council.seed, s.clubs)],
    }));
  };
  const changeClub = (name: string, cost: number, change: (c: Club) => Club): boolean =>
    clubs.some((c) => c.name === name) &&
    pay(cost, (s) => ({ clubs: s.clubs.map((c) => (c.name === name ? change(c) : c)) }));
  const buildStands = (name: string): boolean => {
    const club = clubs.find((c) => c.name === name);
    const cost = club ? groundUpgrade(club) : null;
    if (cost === null) return false;
    return changeClub(name, cost, (c) => ({ ...c, ground: c.ground + 1, paid: c.paid + cost }));
  };
  const signPlayer = (name: string, offer: Offer): boolean =>
    changeClub(name, offer.fee - offer.back, (c) => sign(c, offer));
  const appoint = (name: string, { manager, fee }: Candidate): boolean =>
    changeClub(name, fee, (c) => ({ ...c, manager }));

  const findHidden = (id: string) => {
    if (!save.hidden.includes(id)) setSave((s) => ({ ...s, hidden: [...s.hidden, id] }));
  };

  const reset = useCallback(() => {
    live.current.clock = START_CLOCK;
    setSave((s) => freshSave(s.dayMin));
  }, []);

  return {
    /** The town as it is saved, for making a copy of it. */
    save,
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
    buyRank,
    buyCab,
    setDrivers,
    news: save.news,
    hidden,
    found: save.hidden,
    findHidden,
    council,
    setTax,
    hire,
    lanes,
    buildLanes,
    backParty,
    donationCost,
    donate,
    buyClub,
    buildStands,
    signPlayer,
    appoint,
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
