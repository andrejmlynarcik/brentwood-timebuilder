// The business side of the game: land, shops you run yourself, buses, trains and the portfolio
// that adds them up. Pure TypeScript: no React, no map imports.
// Every price and threshold is in TUNING, so the game can be rebalanced in one place.
import { BUS_ROUTES, BUS_STOPS, type BusRoute } from "./buses";
import type { CityData } from "./data";
import { neighbours, tileIdAt, type TileId } from "./grid";
import { plotCost, plotIncomePerDay, plotPeople, type Plot } from "./rules";
import type { TileInfo } from "./tiles";

export const TUNING = {
  /** Tiles open at the start: the two halves of the High Street. */
  startTiles: ["13_9", "14_9"] as TileId[],
  tile: {
    base: 5000, // price of empty countryside
    valueShare: 2, // plus this many times what its plots cost to build
    risePerTile: 0.2, // each tile bought adds this much of the price to the next one
  },
  shop: {
    takeover: 1.5, // price of the business, as a multiple of what the building cost
    refits: [2, 3], // price of each refit, same measure
    size: [1, 1.4, 1.8], // how much a shop can sell at each level
    sellBack: 0.5, // share of the money put in that comes back when you let the shop out again
    shoppersPerM2: 0.5, // shoppers a day a shop attracts, by floor area
    spend: 14, // pounds a shopper spends at normal prices
    stockShare: 0.5, // share of that spent on stock
    servedPerStaff: 25, // shoppers one member of staff can serve a day
    wage: 25, // pounds a day
  },
  shoppers: { passersBy: 1000, perPerson: 5, perBus: 400, perTrain: 2500 },
  bus: {
    unlockWorth: 100_000, // portfolio value needed before buses are for sale
    price: 40_000,
    doubleDeckerPrice: 60_000,
    minStops: 2, // stops of the route on land you own
    faresPerStop: 1500, // pounds a day for each such stop
    doubleDeckerFares: 1.4,
    running: 2000, // pounds a day
  },
  train: {
    unlockWorth: 1_000_000,
    price: 750_000,
    max: 4,
    fares: 60_000, // pounds a day
    faresPerPerson: 25,
    running: 25_000,
  },
};

export type PriceLevel = "low" | "normal" | "high";
export const PRICE_LEVELS: PriceLevel[] = ["low", "normal", "high"];
const PRICE_FACTOR: Record<PriceLevel, number> = { low: 0.8, normal: 1, high: 1.3 };

export type Trade = "groceries" | "takeaway" | "restaurant" | "services" | "goods";
interface TradeInfo {
  label: string;
  /** What the player is told about the customers. */
  hint: string;
  /** How many of the usual shoppers come at each price level. */
  appeal: Record<PriceLevel, number>;
}
export const TRADES: Record<Trade, TradeInfo> = {
  groceries: {
    label: "Groceries",
    hint: "Shoppers here hunt for bargains.",
    appeal: { low: 2, normal: 1, high: 0.45 },
  },
  takeaway: {
    label: "Quick food",
    hint: "Customers here notice every penny.",
    appeal: { low: 1.9, normal: 1, high: 0.5 },
  },
  restaurant: {
    label: "Restaurant",
    hint: "Diners here pay more for a good evening.",
    appeal: { low: 1.2, normal: 1, high: 0.75 },
  },
  services: {
    label: "Services",
    hint: "Customers here care more about trust than price.",
    appeal: { low: 1.1, normal: 1, high: 0.78 },
  },
  goods: {
    label: "General goods",
    hint: "Customers here compare prices with other shops.",
    appeal: { low: 1.4, normal: 1, high: 0.55 },
  },
};

const TRADE_WORDS: [Trade, RegExp][] = [
  [
    "groceries",
    /tesco|sainsbury|iceland|co-op\b|marks & spencer|mini market|nisa|aldi|lidl|percy ingle/i,
  ],
  [
    "takeaway",
    /greggs|kfc|mcdonald|papa john|domino|subway|cr[eê]perie|eighttea|caff|coffee|costa/i,
  ],
  [
    "restaurant",
    /nando|pizza|zizzi|squid|peking|taro|bar\b|restaurant|grill|carvery|rossi|yaya|inn\b/i,
  ],
  [
    "services",
    /bank|hsbc|halifax|natwest|santander|building society|funeral|hair|barber|shave|gym|letting|brown|beauty|solicitor|insurance|coral|betfred|specsavers|hospital/i,
  ],
];
export const tradeOf = (p: Pick<Plot, "n">): Trade =>
  TRADE_WORDS.find(([, words]) => words.test(p.n ?? ""))?.[0] ?? "goods";

/** A shop the player runs, instead of letting it to a tenant. */
export interface RunShop {
  id: number; // plot id
  level: number; // 0 as bought, then one per refit
  staff: number;
  price: PriceLevel;
}

/** Everything the player owns, apart from cash. */
export interface Holdings {
  built: ReadonlySet<number>;
  tiles: ReadonlySet<TileId>;
  shops: RunShop[];
  buses: Record<string, number>; // by route number
  trains: number;
  landSpent: number;
}

export const canRun = (p: Plot) => p.k === "shop";

/** Shoppers a day who would come to this shop if the town had plenty of them. */
const wantedBy = (p: Plot, s: RunShop) =>
  p.a *
  TUNING.shop.shoppersPerM2 *
  (TUNING.shop.size[s.level] ?? 1) *
  TRADES[tradeOf(p)].appeal[s.price];

/** Staff needed to serve everyone who could want to come. */
export const staffFor = (p: Plot, s: RunShop) =>
  Math.max(1, Math.ceil(wantedBy(p, s) / TUNING.shop.servedPerStaff));
export const maxStaff = (p: Plot, s: RunShop) =>
  Math.max(...PRICE_LEVELS.map((price) => staffFor(p, { ...s, price })));

export const takeoverCost = (p: Plot) => Math.round(plotCost(p) * TUNING.shop.takeover);
export function refitCost(p: Plot, s: RunShop): number | null {
  const times = TUNING.shop.refits[s.level];
  return times === undefined ? null : Math.round(plotCost(p) * times);
}
/** Money put into a shop business so far. */
export function shopInvested(p: Plot, s: RunShop): number {
  let sum = takeoverCost(p);
  for (let level = 0; level < s.level; level++) sum += refitCost(p, { ...s, level }) ?? 0;
  return sum;
}
export const shopSaleValue = (p: Plot, s: RunShop) =>
  Math.round(shopInvested(p, s) * TUNING.shop.sellBack);

export interface ShopReport {
  shop: RunShop;
  plot: Plot;
  wanted: number; // shoppers who would like to come, given how many the town has
  served: number;
  sales: number;
  stock: number;
  wages: number;
  profit: number;
  rentGivenUp: number;
}

/** A day's trading. `busy` is the share of its possible shoppers that each shop gets, 0 to 1. */
export function runShop(plot: Plot, shop: RunShop, busy: number): ShopReport {
  const t = TUNING.shop;
  const wanted = wantedBy(plot, shop) * busy;
  const served = Math.min(wanted, shop.staff * t.servedPerStaff);
  const sales = served * t.spend * PRICE_FACTOR[shop.price];
  const stock = served * t.spend * t.stockShare;
  const wages = shop.staff * t.wage;
  return {
    shop,
    plot,
    wanted,
    served,
    sales,
    stock,
    wages,
    profit: sales - stock - wages,
    rentGivenUp: plotIncomePerDay(plot),
  };
}

const owns = (tiles: ReadonlySet<TileId>, c: [number, number]) => {
  const id = tileIdAt(c);
  return id !== null && tiles.has(id);
};

/** How many of a route's stops are on the player's land. */
export function openStops(route: BusRoute, tiles: ReadonlySet<TileId>): number {
  const names = new Set(route.trips.flat().filter((p) => p in BUS_STOPS));
  return [...names].filter((p) => owns(tiles, BUS_STOPS[p as keyof typeof BUS_STOPS].c)).length;
}
export const busPrice = (r: BusRoute) =>
  r.doubleDecker ? TUNING.bus.doubleDeckerPrice : TUNING.bus.price;
export const busProfit = (r: BusRoute, stops: number) =>
  Math.round(
    stops * TUNING.bus.faresPerStop * (r.doubleDecker ? TUNING.bus.doubleDeckerFares : 1),
  ) - TUNING.bus.running;
export const trainProfit = (people: number) =>
  TUNING.train.fares + people * TUNING.train.faresPerPerson - TUNING.train.running;

export interface Report {
  rent: number; // all figures are per game day
  shopProfit: number;
  busProfit: number;
  trainProfit: number;
  incomeDay: number;
  people: number;
  shoppers: number;
  shoppersWanted: number; // by the shops you run
  busy: number;
  shops: ShopReport[];
  busCount: number;
  worth: { property: number; shops: number; transport: number; land: number };
  /** Everything owned except cash. */
  assets: number;
}

export function report(data: Pick<CityData, "plotById">, h: Holdings): Report {
  const running = new Map(h.shops.map((s) => [s.id, s]));
  let rent = 0;
  let people = 0;
  let property = 0;
  for (const id of h.built) {
    const p = data.plotById.get(id);
    if (!p) continue;
    property += plotCost(p);
    people += plotPeople(p);
    if (!running.has(id)) rent += plotIncomePerDay(p);
  }

  let busCount = 0;
  let buses = 0;
  let transport = h.trains * TUNING.train.price;
  for (const r of BUS_ROUTES) {
    const n = h.buses[r.no] ?? 0;
    if (!n) continue;
    busCount += n;
    buses += n * busProfit(r, openStops(r, h.tiles));
    transport += n * busPrice(r);
  }
  const trains = h.trains * trainProfit(people);

  const s = TUNING.shoppers;
  const shoppers = s.passersBy + people * s.perPerson + busCount * s.perBus + h.trains * s.perTrain;
  const mine = h.shops.flatMap((shop) => {
    const plot = data.plotById.get(shop.id);
    return plot ? [{ shop, plot }] : [];
  });
  // Measured at normal prices, so a dear shop loses its shoppers to the rest of the town.
  const shoppersWanted = mine.reduce(
    (sum, { shop, plot }) => sum + wantedBy(plot, { ...shop, price: "normal" }),
    0,
  );
  const busy = shoppersWanted > 0 ? Math.min(1, shoppers / shoppersWanted) : 1;
  const shops = mine.map(({ shop, plot }) => runShop(plot, shop, busy));
  const shopProfit = shops.reduce((sum, r) => sum + r.profit, 0);
  const worth = {
    property,
    shops: mine.reduce((sum, { shop, plot }) => sum + shopInvested(plot, shop), 0),
    transport,
    land: h.landSpent,
  };
  return {
    rent,
    shopProfit,
    busProfit: buses,
    trainProfit: trains,
    incomeDay: rent + shopProfit + buses + trains,
    people,
    shoppers,
    shoppersWanted,
    busy,
    shops,
    busCount,
    worth,
    assets: worth.property + worth.shops + worth.transport + worth.land,
  };
}

/** The price of a tile once this many have been bought. */
export function tilePrice(info: Pick<TileInfo, "value">, bought: number): number {
  const t = TUNING.tile;
  const price = (t.base + info.value * t.valueShare) * (1 + t.risePerTile * bought);
  return Math.round(price / 50) * 50;
}
export const tilesBought = (tiles: ReadonlySet<TileId>) =>
  [...tiles].filter((t) => !TUNING.startTiles.includes(t)).length;

export interface TileOffer {
  info: TileInfo;
  price: number;
}
/** Tiles next to the player's land, cheapest first. */
export function tileOffers(
  infos: ReadonlyMap<TileId, TileInfo>,
  tiles: ReadonlySet<TileId>,
): TileOffer[] {
  const bought = tilesBought(tiles);
  const next = new Set([...tiles].flatMap(neighbours).filter((t) => !tiles.has(t)));
  return [...next]
    .flatMap((t) => {
      const info = infos.get(t);
      return info ? [{ info, price: tilePrice(info, bought) }] : [];
    })
    .sort((a, b) => a.price - b.price || a.info.id.localeCompare(b.info.id));
}

/** Why a bus on this route cannot be bought yet, or null when only the money matters. */
export function busBlocked(r: BusRoute, h: Holdings, worth: number): string | null {
  const t = TUNING.bus;
  if (worth < t.unlockWorth)
    return `Buses unlock at a portfolio of £${t.unlockWorth.toLocaleString("en-GB")}`;
  if ((h.buses[r.no] ?? 0) >= r.buses) return "This route has all its buses";
  const stops = openStops(r, h.tiles);
  if (stops < t.minStops) return `Needs ${t.minStops} stops on your land, has ${stops}`;
  return null;
}

/** Why a train cannot be bought yet, or null when only the money matters. */
export function trainBlocked(station: Plot | undefined, h: Holdings, worth: number): string | null {
  const t = TUNING.train;
  if (worth < t.unlockWorth)
    return `Trains unlock at a portfolio of £${t.unlockWorth.toLocaleString("en-GB")}`;
  if (h.trains >= t.max) return "The line has all its trains";
  if (!station || !h.built.has(station.id))
    return "Buy the station's tile and build the station first";
  return null;
}
