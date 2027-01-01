// One shop, garage, car dealership, petrol station, drive-thru or waste company: take it over from the tenant, then set prices and staff, refit it or let it out again.
import { Minus, Plus, Store } from "lucide-react";
import { useState } from "react";
import {
  PRICE_LEVELS,
  TRADES,
  CUSTOMERS,
  businessOf,
  maxStaff,
  refitCost,
  shopSaleValue,
  takeoverCost,
  TRADE_IDS,
  canChooseTrade,
  tradeOf,
  tradeRun,
  type Business,
  type PriceLevel,
  type ShopReport,
  type Trade,
} from "@/game/economy";
import { plotIncomePerDay, type Plot } from "@/game/rules";
import { Line, Sheet, money } from "./parts";

interface Props {
  plot: Plot;
  name: string;
  cash: number;
  /** Today's figures, when the player runs this shop. */
  trading: ShopReport | undefined;
  onTakeOver: (trade?: Trade) => void;
  onSet: (set: { staff?: number; price?: PriceLevel }) => void;
  onRefit: () => void;
  onLetOut: () => void;
  onClose: () => void;
}

const WORDS: Record<
  Business,
  { customers: string; staff: string; stock: string; sales: string; pays: string }
> = {
  shop: {
    customers: "shoppers",
    staff: "Staff",
    stock: "Stock",
    sales: "Sales to",
    pays: "stock and staff",
  },
  garage: {
    customers: "cars",
    staff: "Mechanics",
    stock: "Parts",
    sales: "Repairs to",
    pays: "parts and mechanics",
  },
  dealer: {
    customers: "buyers",
    staff: "Salespeople",
    stock: "Cars bought in",
    sales: "Cars sold to",
    pays: "the cars you sell and salespeople",
  },
  fuel: {
    customers: "drivers",
    staff: "Cashiers",
    stock: "Fuel and duty",
    sales: "Fuel for",
    pays: "fuel, duty and cashiers",
  },
  drive: {
    customers: "cars",
    staff: "Crew",
    stock: "Food and packaging",
    sales: "Meals for",
    pays: "food, packaging and crew",
  },
  waste: {
    customers: "contracts",
    staff: "Collectors",
    stock: "Disposal and fuel",
    sales: "Collections for",
    pays: "disposal, fuel and collectors",
  },
};
/** Small dealers sell less than one car on some days, which must not read as none. */
const people = (n: number) =>
  (n < 10 ? Math.floor(n * 10) / 10 : Math.floor(n)).toLocaleString("en-GB");

const PRICE_LABEL: Record<PriceLevel, string> = { low: "Low", normal: "Normal", high: "High" };

export default function ShopSheet(props: Props) {
  const { plot, name, cash, trading, onTakeOver, onSet, onRefit, onLetOut, onClose } = props;
  const [chosen, setChosen] = useState<Trade>("goods");
  const business = businessOf(plot);
  const words = WORDS[business];
  const free = canChooseTrade(plot);
  const trade = TRADES[trading ? tradeRun(plot, trading.shop) : free ? chosen : tradeOf(plot)];
  if (!trading) {
    const cost = takeoverCost(plot);
    return (
      <Sheet onClose={onClose}>
        <p className="text-xs font-semibold uppercase tracking-widest text-primary">
          {free ? "Shop" : trade.label} · let to a tenant
        </p>
        <h2 className="mt-1 font-display text-2xl font-semibold">{name}</h2>
        <p className="mt-2 text-sm">
          The tenant pays you {money(plotIncomePerDay(plot))} a day. Buy the business and you keep
          the profit instead of the rent, but you also pay for {words.pays}.
        </p>
        {free && (
          <>
            <p className="mt-3 text-sm font-semibold">Open it as</p>
            <div className="mt-2 flex flex-wrap gap-2">
              {TRADE_IDS.map((t) => (
                <button
                  key={t}
                  onClick={() => setChosen(t)}
                  aria-pressed={chosen === t}
                  className={`min-h-11 rounded-full border-2 border-foreground px-3 text-sm font-semibold ${
                    chosen === t ? "bg-foreground text-background" : "bg-card text-card-foreground"
                  }`}
                >
                  {TRADES[t].label}
                </button>
              ))}
            </div>
          </>
        )}
        <p className="mt-2 text-sm text-muted-foreground">{trade.hint}</p>
        <button
          onClick={() => onTakeOver(free ? chosen : undefined)}
          disabled={cash < cost}
          className="game-btn mt-4 w-full bg-primary text-primary-foreground disabled:opacity-50"
        >
          <Store className="size-4" />
          {cash < cost
            ? `Costs ${money(cost)}, ${money(Math.ceil(cost - cash))} to go`
            : `Buy the business for ${money(cost)}`}
        </button>
      </Sheet>
    );
  }

  const { shop } = trading;
  const perStaff = CUSTOMERS[business].servedPerStaff;
  const refit = refitCost(plot, shop);
  const turnedAway = Math.floor(trading.wanted - trading.served);
  const idle = Math.floor(shop.staff - trading.served / perStaff);
  const advice =
    turnedAway > 0
      ? `${turnedAway} ${words.customers} a day leave because nobody can serve them. Hire more ${words.staff.toLowerCase()}.`
      : idle > 0
        ? `${idle} of your ${words.staff.toLowerCase()} have nothing to do.`
        : trade.hint;
  return (
    <Sheet onClose={onClose}>
      <p className="text-xs font-semibold uppercase tracking-widest text-primary">
        {trade.label} · run by you · level {shop.level + 1}
      </p>
      <h2 className="mt-1 font-display text-2xl font-semibold">{name}</h2>

      <div className="mt-3 flex items-center justify-between gap-3">
        <span className="text-sm font-semibold">Prices</span>
        <div className="flex gap-2">
          {PRICE_LEVELS.map((p) => (
            <button
              key={p}
              onClick={() => onSet({ price: p })}
              aria-pressed={shop.price === p}
              className={`min-h-11 rounded-full border-2 border-foreground px-3 text-sm font-semibold ${
                shop.price === p ? "bg-foreground text-background" : "bg-card text-card-foreground"
              }`}
            >
              {PRICE_LABEL[p]}
            </button>
          ))}
        </div>
      </div>
      <div className="mt-2 flex items-center justify-between gap-3">
        <span className="text-sm font-semibold">{words.staff}</span>
        <div className="flex items-center gap-2">
          <button
            onClick={() => onSet({ staff: shop.staff - 1 })}
            disabled={shop.staff <= 0}
            aria-label={`Fewer ${words.staff.toLowerCase()}`}
            className="game-btn bg-card px-3 disabled:opacity-50"
          >
            <Minus className="size-4" />
          </button>
          <span className="w-10 text-center text-lg font-semibold tabular-nums">{shop.staff}</span>
          <button
            onClick={() => onSet({ staff: shop.staff + 1 })}
            disabled={shop.staff >= maxStaff(plot, shop)}
            aria-label={`More ${words.staff.toLowerCase()}`}
            className="game-btn bg-card px-3 disabled:opacity-50"
          >
            <Plus className="size-4" />
          </button>
        </div>
      </div>

      <dl className="mt-3">
        <Line
          label={`${words.sales} ${business === "dealer" ? people(trading.served) : Math.floor(trading.served).toLocaleString("en-GB")} ${words.customers}`}
          value={`${money(trading.sales)}/day`}
        />
        <Line label={words.stock} value={money(-trading.stock)} />
        <Line label="Wages" value={money(-trading.wages)} />
        <Line label="Profit" value={`${money(trading.profit)}/day`} strong />
      </dl>
      <p className="mt-1 text-sm text-muted-foreground">
        {advice}
        {trading.profit < trading.rentGivenUp &&
          ` A tenant would pay you ${money(trading.rentGivenUp)} a day.`}
      </p>

      <div className="mt-3 flex gap-2">
        <button
          onClick={onRefit}
          disabled={refit === null || cash < refit}
          className="game-btn flex-1 bg-primary px-2 text-primary-foreground disabled:opacity-50"
        >
          {refit === null ? "Fully refitted" : `Refit ${money(refit)}`}
        </button>
        <button onClick={onLetOut} className="game-btn flex-1 bg-card px-2">
          Let out +{money(shopSaleValue(plot, shop))}
        </button>
      </div>
    </Sheet>
  );
}
