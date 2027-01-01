// Everything the player owns and what it earns, with buses, trains and land to buy.
import {
  Bus,
  Car,
  CarTaxiFront,
  Fuel,
  Recycle,
  Sandwich,
  Hammer,
  MapPin,
  Store,
  TrainFront,
  TramFront,
  Wrench,
  X,
} from "lucide-react";
import { useState, type ReactNode } from "react";
import { BUS_ROUTES, typesOn, type BusRoute } from "@/game/buses";
import { STOCK } from "@/game/bratislava/fleet";
import { CITY } from "@/game/city";
import { RANK_STATION, TRAIN_LINE } from "@/game/city";
import {
  TUNING,
  businessOf,
  type Business,
  busBlocked,
  busPrice,
  busProfit,
  openStops,
  rankBlocked,
  trainBlocked,
  trainProfit,
} from "@/game/economy";
import type { TileId } from "@/game/grid";
import { TAXI, carsOf } from "@/game/taxis";
import type { Plot } from "@/game/rules";
import type { GameState } from "@/game/useGame";
import Row from "./Row";
import { Line, money } from "./parts";

interface Props {
  game: GameState;
  nameOf: (p: Plot) => string;
  onShop: (plotId: number) => void;
  onTile: (id: TileId) => void;
  onRank: () => void;
  say: (msg: string) => void;
  onClose: () => void;
}

const TABS = ["Summary", "Shops", "Transport", "Land"] as const;
/** The real vehicles that work a line, such as "Škoda 29T". */
const typeNames = (r: BusRoute) => [...new Set(typesOn(r).map((id) => STOCK[id].name))].slice(0, 2);
const count = (n: number, one: string, many = `${one}s`) =>
  `${n.toLocaleString("en-GB")} ${n === 1 ? one : many}`;

export default function Portfolio({ game, nameOf, onShop, onTile, onRank, say, onClose }: Props) {
  const [tab, setTab] = useState<(typeof TABS)[number]>("Summary");
  const { books, holdings, worth } = game;
  const running = (b: Business) => books.shops.filter((r) => businessOf(r.plot) === b).length;
  const garages = running("garage");
  const dealers = running("dealer");
  const stations = running("fuel");
  const drives = running("drive");
  const wastes = running("waste");
  const others = garages + dealers + stations + drives + wastes;
  const crowd = (b: Business) => Math.round(books.crowds[b].wanted).toLocaleString("en-GB");
  const lines = BUS_ROUTES.map((r) => ({ r, stops: openStops(r, holdings.tiles) }));
  const inReach = lines.filter(({ r, stops }) => stops > 0 || holdings.buses[r.no]);
  const further = lines.length - inReach.length;
  return (
    <div className="absolute inset-0 z-30 overflow-y-auto bg-background p-4">
      <div className="mx-auto max-w-xl pb-10">
        <div className="flex items-center justify-between">
          <h2 className="font-display text-3xl font-semibold">Portfolio</h2>
          <button onClick={onClose} aria-label="Close" className="game-btn bg-card px-3">
            <X className="size-4" />
          </button>
        </div>
        <p className="mt-1 text-sm text-muted-foreground tabular-nums">
          Worth {money(worth)}, with {money(game.money)} in the bank
        </p>
        <div role="tablist" className="mt-4 grid grid-cols-4 gap-1">
          {TABS.map((t) => (
            <button
              key={t}
              role="tab"
              aria-selected={tab === t}
              onClick={() => setTab(t)}
              className={`min-h-11 rounded-lg border-2 border-foreground text-sm font-semibold ${
                tab === t ? "bg-foreground text-background" : "bg-card text-card-foreground"
              }`}
            >
              {t}
            </button>
          ))}
        </div>

        {tab === "Summary" && (
          <>
            <h3 className="mt-6 font-display text-xl font-semibold">Income a day</h3>
            <dl className="mt-1">
              <Line label="Rent from tenants" value={money(books.rent)} />
              <Line
                label={`Profit from ${count(books.shops.length, others ? "business" : "shop", others ? "businesses" : "shops")} you run`}
                value={money(books.shopProfit)}
              />
              <Line label={count(books.busCount, "bus", "buses")} value={money(books.busProfit)} />
              <Line label={count(holdings.trains, "train")} value={money(books.trainProfit)} />
              {holdings.taxis.rank && (
                <Line
                  label={count(carsOf(holdings.taxis), "taxi")}
                  value={money(books.taxis.profit)}
                />
              )}
              {holdings.clubs.length > 0 && (
                <Line
                  label={count(holdings.clubs.length, "football club")}
                  value={money(books.clubProfit)}
                />
              )}
              {holdings.council.open && (
                <>
                  <Line label="Council tax" value={money(books.tax)} />
                  <Line label="Public services" value={money(-books.serviceCost)} />
                </>
              )}
              <Line label="Total" value={money(books.incomeDay)} strong />
            </dl>
            <h3 className="mt-6 font-display text-xl font-semibold">What you own</h3>
            <dl className="mt-1">
              <Line
                label={count(game.builtCount, "building")}
                value={money(books.worth.property)}
              />
              <Line
                label={others ? "Shops and other businesses" : "Shop businesses"}
                value={money(books.worth.shops)}
              />
              <Line label="Buses, trains and taxis" value={money(books.worth.transport)} />
              {holdings.clubs.length > 0 && (
                <Line label="Football clubs" value={money(books.worth.clubs)} />
              )}
              <Line label="Land bought" value={money(books.worth.land)} />
              <Line label="In the bank" value={money(game.money)} />
              <Line label="Total" value={money(worth)} strong />
            </dl>
            <button
              onClick={() => {
                if (game.crewUpgradeCost === null) return;
                if (game.upgradeCrew()) say("Bigger crew hired: one tap now builds more plots");
              }}
              disabled={game.crewUpgradeCost === null || game.money < game.crewUpgradeCost}
              className="game-btn mt-6 w-full bg-primary text-primary-foreground disabled:opacity-50"
            >
              <Hammer className="size-4" />
              {game.crewUpgradeCost === null
                ? `Building crew ×${game.crewSize}, the biggest there is`
                : `Bigger building crew for ${money(game.crewUpgradeCost)}`}
            </button>
          </>
        )}

        {tab === "Shops" && (
          <>
            <p className="mt-4 text-sm">
              {count(Math.round(books.shoppers), "shopper")} a day are out in your town
              {books.shops.length > others &&
                `, and your shops have room for ${Math.round(books.shoppersWanted).toLocaleString("en-GB")}`}
              . Homes, buses and trains bring more.
              {garages > 0 &&
                ` ${count(Math.round(books.crowds.garage.come), "car")} a day need a repair, and your ${garages === 1 ? "garage has" : "garages have"} room for ${crowd("garage")}.`}
              {dealers > 0 &&
                ` ${count(Math.round(books.crowds.dealer.come), "person", "people")} a day are looking for a car to buy, and your ${dealers === 1 ? "dealership has" : "dealerships have"} room for ${crowd("dealer")}.`}
              {stations > 0 &&
                ` ${count(Math.round(books.crowds.fuel.come), "driver")} a day fill up, and your petrol ${stations === 1 ? "station has" : "stations have"} room for ${crowd("fuel")}.`}
              {drives > 0 &&
                ` ${count(Math.round(books.crowds.drive.come), "car")} a day stop for a meal, and your ${drives === 1 ? "drive-thru has" : "drive-thrus have"} room for ${crowd("drive")}.`}
              {wastes > 0 &&
                ` ${count(Math.round(books.crowds.waste.come), "contract")} a day need waste collected, and your ${wastes === 1 ? "waste company has" : "waste companies have"} room for ${crowd("waste")}.`}
            </p>
            {books.shops.length === 0 ? (
              <Note>
                You do not run any shops yet. Build a shop, a car repair garage, a car dealership, a
                petrol station, a drive-thru or a waste and recycling company, then tap it on the map
                to buy the business from its tenant.
              </Note>
            ) : (
              <ul className="mt-4 space-y-2">
                {[...books.shops]
                  .sort((a, b) => a.profit - a.rentGivenUp - (b.profit - b.rentGivenUp))
                  .map((r) => (
                    <Row
                      key={r.plot.id}
                      icon={
                        r.plot.garage ? (
                          <Wrench className="size-5" />
                        ) : r.plot.dealer ? (
                          <Car className="size-5" />
                        ) : r.plot.fuel ? (
                          <Fuel className="size-5" />
                        ) : r.plot.drive ? (
                          <Sandwich className="size-5" />
                        ) : r.plot.waste ? (
                          <Recycle className="size-5" />
                        ) : (
                          <Store className="size-5" />
                        )
                      }
                      title={nameOf(r.plot)}
                      detail={`${money(r.profit)}/day${r.profit < r.rentGivenUp ? " · less than rent" : ""}`}
                      action="Manage"
                      onAction={() => onShop(r.plot.id)}
                    />
                  ))}
              </ul>
            )}
          </>
        )}

        {tab === "Transport" && (
          <>
            <ul className="mt-4 space-y-2">
              <Row
                icon={<TrainFront className="size-5" />}
                title={`${TRAIN_LINE} · ${holdings.trains} of ${TUNING.train.max}`}
                detail={
                  trainBlocked(game.station, holdings, worth) ??
                  `Each earns ${money(trainProfit(books.people))}/day`
                }
                action={money(TUNING.train.price)}
                disabled={
                  trainBlocked(game.station, holdings, worth) !== null ||
                  game.money < TUNING.train.price
                }
                onAction={() => game.buyTrain() && say("Your train is on its way to the station")}
              />
              <Row
                icon={<CarTaxiFront className="size-5" />}
                title={
                  holdings.taxis.rank
                    ? `Taxi rank · ${carsOf(holdings.taxis)} of ${TAXI.spaces} cars`
                    : "Taxi rank"
                }
                detail={
                  rankBlocked(holdings) ??
                  (holdings.taxis.rank
                    ? `${count(holdings.taxis.drivers, "driver")} · ${money(books.taxis.profit)}/day`
                    : `For sale at ${RANK_STATION} for ${money(TAXI.rank)}`)
                }
                action={holdings.taxis.rank ? "Manage" : "View"}
                disabled={rankBlocked(holdings) !== null}
                onAction={onRank}
              />
            </ul>
            {CITY.id === "bratislava" && (
              <Note>
                Trams, trolleybuses and buses of the city run on your land from the start. Buy your
                own to put more on a line and earn their fares.
              </Note>
            )}
            <ul className="mt-2 space-y-2">
              {inReach
                .sort((a, b) => busProfit(b.r, b.stops) - busProfit(a.r, a.stops))
                .map(({ r, stops }) => {
                  const blocked = busBlocked(r, holdings, worth);
                  return (
                    <Row
                      key={r.no}
                      icon={r.tram ? <TramFront className="size-5" /> : <Bus className="size-5" />}
                      title={`${r.no} ${r.ends}`}
                      detail={`${[...typeNames(r), `${holdings.buses[r.no] ?? 0} of ${r.buses} bought`].join(" · ")} · ${
                        blocked ??
                        `${count(stops, "stop")} on your land · each ${r.tram ? "tram" : "bus"} earns ${money(busProfit(r, stops))}/day`
                      }`}
                      action={money(busPrice(r))}
                      disabled={blocked !== null || game.money < busPrice(r)}
                      onAction={() =>
                        game.buyBus(r.no) &&
                        say(`A new ${r.tram ? "tram" : "bus"} is out on route ${r.no}`)
                      }
                    />
                  );
                })}
            </ul>
            {further > 0 && (
              <Note>
                {count(further, "more real bus line")} {further === 1 ? "runs" : "run"} elsewhere on
                the map. Open more land and {further === 1 ? "it" : "they"} will appear here.
              </Note>
            )}
          </>
        )}

        {tab === "Land" && (
          <>
            <p className="mt-4 text-sm">
              You own {count(game.tiles.size, "tile")}. You can buy any tile next to your land, and
              each one you buy makes the next dearer.
            </p>
            <ul className="mt-4 space-y-2">
              {game.offers.map(({ info, price }) => (
                <Row
                  key={info.id}
                  icon={<MapPin className="size-5" />}
                  title={info.name}
                  detail={
                    info.plots === 0
                      ? `${info.area} · countryside`
                      : [
                          info.area,
                          count(info.plots, "plot"),
                          info.shops > 0 && count(info.shops, "shop"),
                          info.landmarks > 0 && count(info.landmarks, "landmark"),
                          info.station && "station",
                        ]
                          .filter(Boolean)
                          .join(" · ")
                  }
                  action={money(price)}
                  onAction={() => onTile(info.id)}
                />
              ))}
            </ul>
          </>
        )}
      </div>
    </div>
  );
}

function Note({ children }: { children: ReactNode }) {
  return (
    <p className="mt-4 rounded-lg border-2 border-foreground bg-card p-3 text-sm">{children}</p>
  );
}
