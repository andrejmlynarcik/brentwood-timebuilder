// Small pieces shared by the game's sheets and screens.
import { X } from "lucide-react";
import type { ReactNode } from "react";

/** Whole pounds, with the minus sign in front of the pound sign. */
export const money = (n: number) => {
  const whole = Math.floor(Math.abs(n));
  return `${n < 0 && whole > 0 ? "−" : ""}£${whole.toLocaleString("en-GB")}`;
};

const compact = new Intl.NumberFormat("en-GB", { notation: "compact", maximumFractionDigits: 1 });
/** Pounds for narrow places: exact up to six figures, then 235.8K or 1.2M. */
export const shortMoney = (n: number) =>
  Math.abs(n) < 100_000 ? money(n) : `${n < 0 ? "−" : ""}£${compact.format(Math.abs(n))}`;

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
