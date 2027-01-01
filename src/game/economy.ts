// The business side of the game: land, shops you run yourself, buses, trains and the portfolio
// that adds them up. Pure TypeScript: no React, no map imports.
// Prices and thresholds are in TUNING here, COUNCIL and SERVICES in council.ts, FOOTBALL in
// football.ts, TAXI in taxis.ts and CYCLING in cycling.ts, so the game can be rebalanced without touching the rules.
import { BUS_ROUTES, tilesOfStops, type BusRoute } from "./buses";
import {
  COUNCIL,
  SERVICES,
  SERVICE_IDS,
  smellOf,
  appealOf,
  effectsOf,
  freshCouncil,
  noTeams,
  serviceOf,
  type CouncilState,
  type Counts,
  type Part,
  type Standing,
} from "./council";
import { CITY, ofCity } from "./city";
import { CYCLING } from "./cycling";
import type { CityData } from "./data";
import { footballPoints, runClub, type Club, type ClubReport } from "./football";
import { neighbours, tileIdAt, type TileId } from "./grid";
import { plotCost, plotIncomePerDay, plotPeople, type Plot } from "./rules";
import {
  RANK_TILE,
  TAXI,
  carsOf,
  noTaxis,
  runTaxis,
  taxisInvested,
  type TaxiReport,
  type Taxis,
} from "./taxis";
import type { TileInfo } from "./tiles";

export const TUNING = {
  /** Tiles open at the start: the middle of the town. */
  startTiles: CITY.startTiles as TileId[],
  tile: {
    base: 5000, // price of empty countryside
    valueShare: 2, // plus this many times what its plots cost to build
    risePerTile: 0.1, // each tile bought adds this much of the price to the next one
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
  /** Garages have fewer customers than shops, who each spend far more. */
  garage: {
    carsPerM2: 0.045, // cars a day a garage attracts, by floor area
    spend: 160, // pounds a repair costs at normal prices
    partsShare: 0.4, // share of that spent on parts
    servedPerStaff: 3, // cars one mechanic can repair in a day
    wage: 120, // pounds a day
    cars: { passersBy: 40, perPerson: 0.1 }, // cars a day in the whole town that need a repair
  },
  /** Dealers sell few cars, each at a small profit on a big price. */
  dealer: {
    buyersPerM2: 0.01, // buyers a day a dealership attracts, by floor area
    leastM2: 120, // a small office still has a forecourt outside
    spend: 10_000, // pounds a car sells for at normal prices
    carShare: 0.96, // share of that spent on buying the car in
    servedPerStaff: 1, // cars one salesperson can sell in a day
    wage: 120, // pounds a day
    buyers: { passersBy: 8, perPerson: 0.02 }, // people a day in the whole town after a car
    // Buyers know what a car is worth, so prices move far less than in a shop.
    price: { low: 0.985, normal: 1, high: 1.02 },
  },
  /** Petrol stations fill many cars and keep little of what each driver pays. */
  fuel: {
    driversPerM2: 0.7, // drivers a day a station attracts, by the size of its canopy
    spend: 40, // pounds a driver pays at normal prices
    fuelShare: 0.9, // share of that spent on fuel and duty
    servedPerStaff: 60, // drivers one cashier can serve in a day
    wage: 40, // pounds a day
    drivers: { passersBy: 400, perPerson: 1 }, // drivers a day in the whole town who fill up
    // The price is on a big sign by the road, so a few pence make all the difference.
    price: { low: 0.95, normal: 1, high: 1.06 },
  },
  /** Drive-thrus serve one car after another, each for the price of a meal. */
  drive: {
    carsPerM2: 0.9, // cars a day a drive-thru attracts, by floor area
    spend: 9, // pounds a car spends at normal prices
    foodShare: 0.4, // share of that spent on food and packaging
    servedPerStaff: 30, // cars one member of the crew can serve in a day
    wage: 40, // pounds a day
    cars: { passersBy: 400, perPerson: 1 }, // cars a day in the whole town that stop for a meal
  },
  /** Waste and recycling companies: regular collection contracts, low margins after disposal. */
  waste: {
    contractsPerM2: 0.03, // contracts a day a waste company attracts, by floor area
    leastM2: 250, // a small depot still runs a collection round
    spend: 175, // pounds a contract pays at normal prices
    disposalShare: 0.45, // share of that spent on disposal, landfill tax and fuel
    servedPerStaff: 5, // contracts one collector can serve in a day
    wage: 110, // pounds a day
    contracts: { passersBy: 60, perPerson: 0.12 }, // contracts a day in the whole town
  },
  /** How much of the rent on shops, offices and the like follows how full the homes are. */
  tenantShare: 0.5,
  shoppers: { passersBy: 1000, perPerson: 5, perBus: 400, perTrain: 2500 },
  bus: {
    unlockWorth: 100_000, // portfolio value needed before buses are for sale
    price: 40_000,
    doubleDeckerPrice: 60_000,
    minStops: 2, // stops of the route on land you own
    faresPerStop: 1500, // pounds a day for each such stop
    mostStops: 26, // a bus is full by then: more stops earn nothing extra
    doubleDeckerFares: 1.4,
    running: 2000, // pounds a day
  },
  train: {
    unlockWorth: 1_000_000,
    price: 750_000,
    max: 4,
    fares: 75_000, // pounds a day
    faresPerPerson: 3,
    running: 25_000,
  },
};

export type PriceLevel = "low" | "normal" | "high";
export const PRICE_LEVELS: PriceLevel[] = ["low", "normal", "high"];
const PRICE_FACTOR: Record<PriceLevel, number> = { low: 0.8, normal: 1, high: 1.3 };

export type Trade =
  | "groceries"
  | "takeaway"
  | "restaurant"
  | "pub"
  | "barber"
  | "garage"
  | "dealer"
  | "fuel"
  | "drive"
  | "waste"
  | "bakery"
  | "services"
  | "goods";
/** The trades a shop without a name can be opened as. Garages, car dealers, petrol stations, drive-thrus and bakeries need their own site. */
export const TRADE_IDS: Trade[] = [
  "groceries",
  "takeaway",
  "restaurant",
  "pub",
  "barber",
  "services",
  "goods",
];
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
  pub: {
    label: "Pub",
    hint: "Regulars here come more often when the beer is cheap.",
    appeal: { low: 1.8, normal: 1, high: 0.55 },
  },
  barber: {
    label: "Barber",
    hint: "Customers here gladly pay more for a good cut.",
    appeal: { low: 1.1, normal: 1, high: 0.8 },
  },
  garage: {
    label: "Car repairs",
    hint: "Drivers here ask around for a fair price.",
    appeal: { low: 1.5, normal: 1, high: 0.5 },
  },
  dealer: {
    label: "Car dealership",
    hint: "Buyers here have seen the same car for less online.",
    appeal: { low: 1.4, normal: 1, high: 0.55 },
  },
  fuel: {
    label: "Petrol station",
    hint: "Drivers here read the prices on the big sign before they pull in.",
    appeal: { low: 2.3, normal: 1, high: 0.55 },
  },
  drive: {
    label: "Drive-thru",
    hint: "Drivers here go for the cheap menu, and won't wait in a long queue.",
    appeal: { low: 1.9, normal: 1, high: 0.5 },
  },
  waste: {
    label: "Waste and recycling",
    hint: "Households and businesses switch hauliers when the price is wrong.",
    appeal: { low: 1.4, normal: 1, high: 0.6 },
  },
  bakery: {
    label: "Bakery",
    hint: "Neighbours here come for warm rolls, and more of them when the rolls are cheap.",
    appeal: { low: 1.8, normal: 1, high: 0.55 },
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
  ["barber", /barber|hair|cut 'n' shave/i],
  [
    "pub",
    /\bpub\b|\barms\b|\binn\b(?!,)(?<!premier inn|holiday inn)|\bhead\b|white horse|black horse|coach & horses|rose & crown|red lion|the bull\b|the crown\b|robin hood|king harold|saxon king|brewery tap|cocktail bar|harry's bar|teriss bar|tavern/i,
  ],
  [
    "groceries",
    /tesco|sainsbury|iceland|co-op\b|marks & spencer|mini market|nisa|aldi|lidl|percy ingle/i,
  ],
  [
    "takeaway",
    /greggs|kfc|mcdonald|papa john|domino|subway|cr[eê]perie|eighttea|caff|coffee|costa|tea cosy|country kitchen/i,
  ],
  ["restaurant", /nando|pizza|zizzi|squid|peking|taro|bar\b|restaurant|grill|carvery|rossi|yaya/i],
  [
    "services",
    /bank|hsbc|halifax|natwest|santander|building society|funeral|gym|letting|brown|beauty|solicitor|insurance|coral|betfred|specsavers|hospital/i,
  ],
];
/** The kinds of business there are. Each has a crowd of customers that the others don't share. */
export const BUSINESSES = ["shop", "garage", "dealer", "fuel", "drive", "waste"] as const;
export type Business = (typeof BUSINESSES)[number];
type Sort = Pick<Plot, "garage" | "dealer" | "fuel" | "drive" | "waste">;
export const businessOf = (p: Sort): Business =>
  p.garage
    ? "garage"
    : p.dealer
      ? "dealer"
      : p.fuel
        ? "fuel"
        : p.drive
          ? "drive"
          : p.waste
            ? "waste"
            : "shop";

export const tradeOf = (p: Pick<Plot, "n" | "pub" | "bakery"> & Sort): Trade => {
  const b = businessOf(p);
  if (b !== "shop") return b;
  if (p.pub) return "pub";
  if (p.bakery) return "bakery";
  return TRADE_WORDS.find(([, words]) => words.test(p.n ?? ""))?.[0] ?? "goods";
};

interface Customers {
  perM2: number;
  leastM2: number;
  spend: number;
  stockShare: number;
  servedPerStaff: number;
  wage: number;
  price: Record<PriceLevel, number>;
}
/** What a customer brings in and what serving them takes, at normal prices. */
export const CUSTOMERS: Record<Business, Customers> = {
  shop: { ...TUNING.shop, perM2: TUNING.shop.shoppersPerM2, leastM2: 0, price: PRICE_FACTOR },
  garage: {
    ...TUNING.garage,
    perM2: TUNING.garage.carsPerM2,
    leastM2: 0,
    stockShare: TUNING.garage.partsShare,
    price: PRICE_FACTOR,
  },
  dealer: {
    ...TUNING.dealer,
    perM2: TUNING.dealer.buyersPerM2,
    stockShare: TUNING.dealer.carShare,
  },
  fuel: {
    ...TUNING.fuel,
    perM2: TUNING.fuel.driversPerM2,
    leastM2: 0,
    stockShare: TUNING.fuel.fuelShare,
  },
  drive: {
    ...TUNING.drive,
    perM2: TUNING.drive.carsPerM2,
    leastM2: 0,
    stockShare: TUNING.drive.foodShare,
    price: PRICE_FACTOR,
  },
  waste: {
    ...TUNING.waste,
    perM2: TUNING.waste.contractsPerM2,
    leastM2: TUNING.waste.leastM2,
    stockShare: TUNING.waste.disposalShare,
    price: PRICE_FACTOR,
  },
};
const customersOf = (p: Sort) => CUSTOMERS[businessOf(p)];

/** A shop, garage, dealership, petrol station or drive-thru the player runs, instead of letting it to a tenant. */
export interface RunShop {
  id: number; // plot id
  level: number; // 0 as bought, then one per refit
  staff: number;
  price: PriceLevel;
  trade?: Trade; // chosen by the player, for a shop the map has no name for
}
/** A shop without a real name can be opened as anything. */
export const canChooseTrade = (p: Pick<Plot, "n">) => !p.n;
export const tradeRun = (p: Pick<Plot, "n"> & Sort, s: RunShop): Trade =>
  (canChooseTrade(p) && s.trade) || tradeOf(p);

/** Everything the player owns, apart from cash. */
export interface Holdings {
  built: ReadonlySet<number>;
  tiles: ReadonlySet<TileId>;
  shops: RunShop[];
  buses: Record<string, number>; // by route number
  trains: number;
  taxis: Taxis;
  lanes: ReadonlySet<TileId>; // tiles with cycle lanes
  landSpent: number;
  population: number;
  council: CouncilState;
  clubs: Club[];
}

/** Holdings with nothing in them but the start land. */
export const emptyHoldings = (): Holdings => ({
  built: new Set(),
  tiles: new Set(TUNING.startTiles),
  shops: [],
  buses: {},
  trains: 0,
  taxis: noTaxis(),
  lanes: new Set(),
  landSpent: 0,
  population: 0,
  council: freshCouncil(1),
  clubs: [],
});

export const canRun = (p: Plot) => p.k === "shop" || businessOf(p) !== "shop";

/** Customers a day who would come to this business if the town had plenty of them. */
const wantedBy = (p: Plot, s: RunShop) =>
  Math.max(p.a, customersOf(p).leastM2) *
  customersOf(p).perM2 *
  (TUNING.shop.size[s.level] ?? 1) *
  TRADES[tradeRun(p, s)].appeal[s.price];

/** Staff needed to serve everyone who could want to come. */
export const staffFor = (p: Plot, s: RunShop) =>
  Math.max(1, Math.ceil(wantedBy(p, s) / customersOf(p).servedPerStaff));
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
  wanted: number; // customers who would like to come, given how many the town has
  served: number;
  sales: number;
  stock: number;
  wages: number;
  profit: number;
  rentGivenUp: number;
}

/** A day's trading. `busy` is the share of its possible customers that each one gets, 0 to 1. */
export function runShop(plot: Plot, shop: RunShop, busy: number): ShopReport {
  const t = customersOf(plot);
  const wanted = wantedBy(plot, shop) * busy;
  const served = Math.min(wanted, shop.staff * t.servedPerStaff);
  const sales = served * t.spend * t.price[shop.price];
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
  return tilesOfStops(route).filter((t) => tiles.has(t)).length;
}
/** Open stops for each vehicle the city itself runs on a line. In Brentwood it runs none. */
const CITY_RUNS = ofCity<{ bus: number; tram: number } | null>({
  brentwood: null,
  bratislava: { bus: 6, tram: 3 },
  london: { bus: 8, tram: 0 },
});
/** How many vehicles are out on each line: the city's own, and those the player has bought. */
export const vehiclesOut = (
  bought: Record<string, number>,
  tiles: ReadonlySet<TileId>,
): Record<string, number> =>
  Object.fromEntries(
    BUS_ROUTES.map((r) => {
      const every = CITY_RUNS?.[r.tram ? "tram" : "bus"];
      const city = every ? Math.ceil(openStops(r, tiles) / every) : 0;
      return [r.no, Math.min(r.buses, city + (bought[r.no] ?? 0))];
    }),
  );
/** The bus lines with enough stops on this land to be bought. */
export const linesOn = (tiles: ReadonlySet<TileId>): BusRoute[] =>
  BUS_ROUTES.filter((r) => openStops(r, tiles) >= TUNING.bus.minStops);
export const busPrice = (r: BusRoute) =>
  r.doubleDecker ? TUNING.bus.doubleDeckerPrice : TUNING.bus.price;
export const busProfit = (r: BusRoute, stops: number) =>
  Math.round(
    Math.min(stops, TUNING.bus.mostStops) *
      TUNING.bus.faresPerStop *
      (r.doubleDecker ? TUNING.bus.doubleDeckerFares : 1),
  ) - TUNING.bus.running;
export const trainProfit = (people: number) =>
  TUNING.train.fares + people * TUNING.train.faresPerPerson - TUNING.train.running;

/** Sums over everything built, which only change when the player builds or takes over a shop. */
export interface Tally {
  homeRent: number; // when every home is exactly full
  otherRent: number;
  homes: number; // places for people in them
  homesOn: Map<TileId, number>; // the same for each tile
  property: number;
  shopArea: number; // m²
  parkArea: number;
  stations: Counts; // buildings that house a service
}
export function tally(
  data: Pick<CityData, "plotById">,
  built: Iterable<number>,
  running: ReadonlySet<number>,
): Tally {
  const t: Tally = {
    homeRent: 0,
    otherRent: 0,
    homes: 0,
    homesOn: new Map(),
    property: 0,
    shopArea: 0,
    parkArea: 0,
    stations: noTeams(),
  };
  for (const id of built) {
    const p = data.plotById.get(id);
    if (!p) continue;
    t.property += plotCost(p);
    const places = plotPeople(p);
    t.homes += places;
    const tile = places ? tileIdAt(p.c) : null;
    if (tile) t.homesOn.set(tile, (t.homesOn.get(tile) ?? 0) + places);
    if (p.k === "home") t.homeRent += plotIncomePerDay(p);
    else if (!running.has(id)) t.otherRent += plotIncomePerDay(p);
    if (p.k === "shop") t.shopArea += p.a;
    if (p.k === "park") t.parkArea += p.a;
    const service = p.lm === "school" ? "school" : p.k === "park" ? null : serviceOf(p.n);
    if (service) t.stations[service]++;
    // A waste or recycling company the player has built also keeps one garbage team on the road.
    if (p.waste) t.stations.garbage++;
  }
  return t;
}

export interface ServiceReport {
  teams: number; // hired, plus one for each station built
  free: number;
  served: number; // share of residents, 0 to 1
  cost: number;
}

export interface Crowd {
  come: number;
  wanted: number;
}

export interface Report {
  rent: number; // all figures are per game day
  shopProfit: number;
  busProfit: number;
  trainProfit: number;
  taxis: TaxiReport;
  clubProfit: number;
  tax: number;
  serviceCost: number;
  incomeDay: number;
  people: number;
  homes: number; // places in the homes built
  homesOn: ReadonlyMap<TileId, number>;
  cycling: number; // share of residents with cycle lanes near home, 0 to 1
  appeal: { total: number; parts: Part[] };
  standing: Standing;
  services: Record<keyof Counts, ServiceReport>;
  clubs: ClubReport[];
  shoppers: number;
  shoppersWanted: number; // by the shops you run
  busy: number;
  /** For each kind of business: customers a day in the town, and room for them where you run it. */
  crowds: Record<Business, Crowd>;
  shops: ShopReport[];
  busCount: number;
  worth: { property: number; shops: number; transport: number; clubs: number; land: number };
  /** Everything owned except cash. */
  assets: number;
}

const enough = (have: number, need: number) => (need > 0 ? Math.min(1, have / need) : 1);

export function report(
  data: Pick<CityData, "plotById">,
  h: Holdings,
  t: Tally = tally(data, h.built, new Set(h.shops.map((s) => s.id))),
): Report {
  const people = Math.round(h.population);
  const { council } = h;
  const effects = effectsOf(council);
  const full = t.homes ? h.population / t.homes : 1;
  // Tenants of shops and offices do well in a full town and badly in an empty one.
  const trade = 1 + TUNING.tenantShare * (full - 1);
  const rent = (t.otherRent * trade + t.homeRent * full) * (1 + effects.rent);

  const serviceReport = (id: keyof Counts): ServiceReport => {
    const free = t.stations[id];
    const teams = council.teams[id] + free;
    return {
      teams,
      free,
      served: enough(teams * SERVICES[id].serves, people),
      cost: council.open ? council.teams[id] * SERVICES[id].cost * (1 + effects.services) : 0,
    };
  };
  const services = {
    school: serviceReport("school"),
    police: serviceReport("police"),
    ambulance: serviceReport("ambulance"),
    fire: serviceReport("fire"),
    garbage: serviceReport("garbage"),
  };
  const needs = {
    coverage: {
      school: services.school.served,
      police: services.police.served,
      ambulance: services.ambulance.served,
      fire: services.fire.served,
      garbage: services.garbage.served,
    },
    parks: enough(t.parkArea, people * COUNCIL.parkM2PerPerson),
    shops: enough(t.shopArea, people * COUNCIL.shopM2PerPerson),
  };
  const nearLanes = [...h.lanes].reduce((n, id) => n + (t.homesOn.get(id) ?? 0), 0);
  const cycling = t.homes ? nearLanes / t.homes : 0;
  const appeal = appealOf(council, needs, footballPoints(h.clubs), CYCLING.points * cycling);
  const tax = council.open ? people * council.tax : 0;
  const serviceCost = SERVICE_IDS.reduce((n, id) => n + services[id].cost, 0);

  const clubs = h.clubs.map((c) => runClub(c, people));
  const clubProfit = clubs.reduce((n, c) => n + c.profit, 0);

  let busCount = 0;
  let buses = 0;
  let transport = h.trains * TUNING.train.price + taxisInvested(h.taxis);
  for (const r of BUS_ROUTES) {
    const n = h.buses[r.no] ?? 0;
    if (!n) continue;
    busCount += n;
    buses += n * busProfit(r, openStops(r, h.tiles));
    transport += n * busPrice(r);
  }
  buses *= 1 + effects.fares;
  const trains = h.trains * trainProfit(people) * (1 + effects.fares);

  const taxis = runTaxis(h.taxis, people, h.trains);

  const s = TUNING.shoppers;
  const shoppers =
    (s.passersBy + people * s.perPerson + busCount * s.perBus + h.trains * s.perTrain) *
    (1 + effects.shoppers) *
    (1 - COUNCIL.garbage.smellShoppers * smellOf(council));
  const mine = h.shops.flatMap((shop) => {
    const plot = data.plotById.get(shop.id);
    return plot ? [{ shop, plot }] : [];
  });
  // Measured at normal prices, so a dear shop loses its shoppers to the rest of the town.
  const room = (b: Business) =>
    mine.reduce(
      (sum, { shop, plot }) =>
        businessOf(plot) === b ? sum + wantedBy(plot, { ...shop, price: "normal" }) : sum,
      0,
    );
  // Every kind of business has a crowd of its own, so garages and shops don't compete.
  const from = (c: { passersBy: number; perPerson: number }) => c.passersBy + people * c.perPerson;
  const crowds: Record<Business, Crowd> = {
    shop: { come: shoppers, wanted: room("shop") },
    garage: { come: from(TUNING.garage.cars), wanted: room("garage") },
    dealer: { come: from(TUNING.dealer.buyers), wanted: room("dealer") },
    fuel: { come: from(TUNING.fuel.drivers), wanted: room("fuel") },
    drive: { come: from(TUNING.drive.cars), wanted: room("drive") },
    waste: { come: from(TUNING.waste.contracts), wanted: room("waste") },
  };
  const busyAt = (b: Business) => enough(crowds[b].come, crowds[b].wanted);
  const shops = mine.map(({ shop, plot }) => runShop(plot, shop, busyAt(businessOf(plot))));
  const shopProfit = shops.reduce((sum, r) => sum + r.profit, 0);
  const worth = {
    property: t.property,
    shops: mine.reduce((sum, { shop, plot }) => sum + shopInvested(plot, shop), 0),
    transport,
    clubs: h.clubs.reduce((sum, c) => sum + c.paid, 0),
    land: h.landSpent,
  };
  return {
    rent,
    shopProfit,
    busProfit: buses,
    trainProfit: trains,
    taxis,
    clubProfit,
    tax,
    serviceCost,
    incomeDay: rent + shopProfit + buses + trains + taxis.profit + clubProfit + tax - serviceCost,
    people,
    homes: t.homes,
    homesOn: t.homesOn,
    cycling,
    appeal,
    standing: { ...needs, tax: council.tax, appeal: appeal.total },
    services,
    clubs,
    shoppers,
    shoppersWanted: crowds.shop.wanted,
    busy: busyAt("shop"),
    crowds,
    shops,
    busCount,
    worth,
    assets: worth.property + worth.shops + worth.transport + worth.clubs + worth.land,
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
    return `Buses unlock at a portfolio of ${CITY.currency}${t.unlockWorth.toLocaleString("en-GB")}`;
  if ((h.buses[r.no] ?? 0) >= r.buses) return "This route has all its buses";
  const stops = openStops(r, h.tiles);
  if (stops < t.minStops) return `Needs ${t.minStops} stops on your land, has ${stops}`;
  return null;
}

/** Why a train cannot be bought yet, or null when only the money matters. */
export function trainBlocked(station: Plot | undefined, h: Holdings, worth: number): string | null {
  const t = TUNING.train;
  if (worth < t.unlockWorth)
    return `Trains unlock at a portfolio of ${CITY.currency}${t.unlockWorth.toLocaleString("en-GB")}`;
  if (h.trains >= t.max) return "The line has all its trains";
  if (!station || !h.built.has(station.id))
    return "Buy the station's tile and build the station first";
  return null;
}

/** Why the taxi rank cannot be bought yet, or null when only the money matters. */
export const rankBlocked = (h: Holdings): string | null =>
  h.tiles.has(RANK_TILE) ? null : "Buy the station's tile first";
/** Why another cab cannot be bought, or null when only the money matters. */
export function cabBlocked(h: Holdings): string | null {
  if (!h.taxis.rank) return "Buy the rank first";
  return carsOf(h.taxis) >= TAXI.spaces ? "The rank is full" : null;
}
