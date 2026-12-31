// The taxi rank at the station: buying it, its cars and its drivers.
import { Car, CarTaxiFront } from "lucide-react";
import { CITY, RANK_STATION } from "@/game/city";
import { cabBlocked, rankBlocked } from "@/game/economy";
import { TAXI, carsOf, type CabKind } from "@/game/taxis";
import type { GameState } from "@/game/useGame";
import Row from "./Row";
import { Line, Sheet, Stepper, money } from "./parts";

const NAMES: Record<CabKind, string> = {
  black: CITY.id !== "bratislava" ? "Black cab" : "Premium taxi",
  regular: CITY.id !== "bratislava" ? "Regular cab" : "Taxi",
};
const whole = (n: number) => Math.round(n).toLocaleString("en-GB");
const cars = (n: number) => (n === 1 ? "1 car" : `${n} cars`);

interface Props {
  game: GameState;
  say: (msg: string) => void;
  onClose: () => void;
}

export default function TaxiSheet({ game, say, onClose }: Props) {
  const { taxis } = game.holdings;
  const r = game.books.taxis;
  const total = carsOf(taxis);
  const full = cabBlocked(game.holdings);
  const short = TAXI.rank - game.money;
  const noLand = rankBlocked(game.holdings);
  const profitOf = (kind: CabKind) =>
    TAXI.ridesPerCab * TAXI.cars[kind].fare - TAXI.wage - TAXI.cars[kind].running;
  const idle = total - taxis.drivers;
  return (
    <Sheet onClose={onClose}>
      <p className="text-xs font-semibold uppercase tracking-widest text-primary">{RANK_STATION}</p>
      <h2 className="mt-1 font-display text-2xl font-semibold">Taxi rank</h2>
      {!taxis.rank ? (
        <>
          <p className="mt-2 text-sm text-muted-foreground">
            Other drivers work this rank now. Buy it and the fares are yours, but you start with no
            cars and no drivers: you need both to earn.
          </p>
          <dl className="mt-2">
            <Line label="Room for" value={cars(TAXI.spaces)} />
            <Line label="Customers a day" value={whole(r.customers)} />
          </dl>
          <button
            onClick={() => game.buyRank() && say("The rank is yours: now buy a car")}
            disabled={noLand !== null || short > 0}
            className="game-btn mt-3 w-full bg-primary text-primary-foreground disabled:opacity-50"
          >
            <CarTaxiFront className="size-4" />
            {noLand ??
              (short > 0
                ? `Costs ${money(TAXI.rank)}, ${money(Math.ceil(short))} to go`
                : `Buy the rank for ${money(TAXI.rank)}`)}
          </button>
        </>
      ) : (
        <>
          <p className="mt-1 text-sm font-semibold">
            {total === 0
              ? "Buy your first car, then hire a driver for it."
              : idle > 0
                ? `${cars(idle)} ${idle === 1 ? "has" : "have"} no driver and ${idle === 1 ? "earns" : "earn"} nothing. Hire ${idle === 1 ? "one" : "more"}.`
                : r.room > r.customers
                  ? "Your drivers wait about for customers. More people and trains bring more."
                  : "Every driver is busy, and more customers are waiting."}
          </p>
          <ul className="mt-3 space-y-2">
            {(["black", "regular"] as const).map((kind) => (
              <Row
                key={kind}
                icon={
                  kind === "black" ? (
                    <CarTaxiFront className="size-5" />
                  ) : (
                    <Car className="size-5" />
                  )
                }
                title={`${NAMES[kind]} · ${taxis[kind]}`}
                detail={full ?? `Earns up to ${money(profitOf(kind))}/day with a driver`}
                action={money(TAXI.cars[kind].price)}
                disabled={full !== null || game.money < TAXI.cars[kind].price}
                onAction={() =>
                  game.buyCab(kind) && say(`${NAMES[kind]} bought: it needs a driver to earn`)
                }
              />
            ))}
          </ul>
          <div className="mt-2 flex items-center justify-between gap-3 rounded-lg border-2 border-foreground bg-card p-3">
            <div>
              <p className="font-semibold">Drivers</p>
              <p className="text-xs text-muted-foreground">
                {money(TAXI.wage)} a day each, one for each car
              </p>
            </div>
            <Stepper
              value={`${taxis.drivers}`}
              less="Let a driver go"
              more="Hire a driver"
              onLess={taxis.drivers > 0 ? () => game.setDrivers(taxis.drivers - 1) : null}
              onMore={taxis.drivers < total ? () => game.setDrivers(taxis.drivers + 1) : null}
            />
          </div>
          <dl className="mt-2">
            <Line label="Customers served" value={`${whole(r.rides)} of ${whole(r.customers)}`} />
            <Line label="Fares" value={`${money(r.fares)}/day`} />
            <Line label="Wages" value={`${money(-r.wages)}/day`} />
            <Line label="Fuel and upkeep" value={`${money(-r.running)}/day`} />
            <Line label="Profit" value={`${money(r.profit)}/day`} strong />
          </dl>
        </>
      )}
    </Sheet>
  );
}
