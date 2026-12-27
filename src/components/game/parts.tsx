// Small pieces shared by the game's sheets and screens.
import { Minus, Plus, X } from "lucide-react";
import type { ReactNode } from "react";
import { townSummary } from "@/game/backups";
import { CITY, type City } from "@/game/city";
import type { Save } from "@/game/save";

/** Whole pounds or euros, with the minus sign in front of the currency. */
export const money = (n: number) => {
  const whole = Math.floor(Math.abs(n));
  return `${n < 0 && whole > 0 ? "−" : ""}${CITY.currency}${whole.toLocaleString("en-GB")}`;
};

const compact = new Intl.NumberFormat("en-GB", { notation: "compact", maximumFractionDigits: 1 });
/** Pounds for narrow places: exact up to six figures, then 235.8K or 1.2M. */
export const shortMoney = (n: number) =>
  Math.abs(n) < 100_000
    ? money(n)
    : `${n < 0 ? "−" : ""}${CITY.currency}${compact.format(Math.abs(n))}`;

/** A card that slides up from the bottom, over the map. */
export function Sheet({ children, onClose }: { children: ReactNode; onClose: () => void }) {
  return (
    <div className="absolute inset-x-0 bottom-0 z-20 p-3 pb-10">
      <div className="panel sheet-in relative mx-auto max-h-[70dvh] max-w-xl overflow-y-auto rounded-xl border-2 border-foreground bg-card p-4 pr-10">
        <button
          onClick={onClose}
          aria-label="Close"
          className="absolute right-3 top-3 text-muted-foreground"
        >
          <X className="size-5" />
        </button>
        {children}
      </div>
    </div>
  );
}

/** A label on the left and a figure on the right. */
export function Line({
  label,
  value,
  strong = false,
}: {
  label: ReactNode;
  value: ReactNode;
  strong?: boolean;
}) {
  return (
    <div
      className={`flex items-baseline justify-between gap-3 py-1 text-sm tabular-nums ${
        strong ? "border-t-2 border-foreground font-semibold" : ""
      }`}
    >
      <dt className={strong ? "" : "text-muted-foreground"}>{label}</dt>
      <dd className="shrink-0">{value}</dd>
    </div>
  );
}

/** A figure with a button either side to change it. */
export function Stepper(props: {
  value: string;
  less: string;
  more: string;
  onLess: (() => void) | null;
  onMore: (() => void) | null;
}) {
  return (
    <div className="flex shrink-0 items-center gap-2">
      <button
        onClick={() => props.onLess?.()}
        disabled={!props.onLess}
        aria-label={props.less}
        className="game-btn bg-card px-3 disabled:opacity-50"
      >
        <Minus className="size-4" />
      </button>
      <span className="min-w-10 text-center text-lg font-semibold tabular-nums">{props.value}</span>
      <button
        onClick={() => props.onMore?.()}
        disabled={!props.onMore}
        aria-label={props.more}
        className="game-btn bg-card px-3 disabled:opacity-50"
      >
        <Plus className="size-4" />
      </button>
    </div>
  );
}

export const when = new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeStyle: "short" });

/** What tells one saved town from another, on one line. */
export const townLine = (town: Partial<Save>, city: City) => {
  const { day, built, money } = townSummary(town);
  const amount = shortMoney(money).replace(CITY.currency, city.currency);
  return `Day ${day} · ${built.toLocaleString("en-GB")} ${built === 1 ? "building" : "buildings"} · ${amount}`;
};
