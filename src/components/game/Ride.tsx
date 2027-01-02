// Riding along on a bus, trolleybus or tram: the card that offers it, and what is on screen on the
// way. The view itself is rideCamera.ts.
import { ArrowUp, Armchair, LogOut } from "lucide-react";
import { useEffect } from "react";
import type { Bus } from "@/game/buses";
import { STOCK, isTrolleybus } from "@/game/bratislava/fleet";
import type { RideView } from "./CityMap";
import { Sheet } from "./parts";

const nameOf = ({ plan: { route }, stock }: Bus) =>
  `${route.tram ? "Tram" : stock && isTrolleybus(stock) ? "Trolleybus" : "Bus"} ${route.no}`;

export function BusSheet({
  bus,
  onRide,
  onClose,
}: {
  bus: Bus;
  onRide: () => void;
  onClose: () => void;
}) {
  return (
    <Sheet onClose={onClose}>
      <p className="text-xs font-semibold uppercase tracking-widest text-primary">{nameOf(bus)}</p>
      <h2 className="mt-1 font-display text-2xl font-semibold">{bus.plan.route.ends}</h2>
      {bus.stock && <p className="mt-1 text-sm text-muted-foreground">{STOCK[bus.stock].name}</p>}
      <p className="mt-2 text-sm">
        Take the driver's seat and watch the city go by. Drag to look around. Only land that is
        shown is on the way.
      </p>
      <button onClick={onRide} className="game-btn mt-4 w-full bg-primary text-primary-foreground">
        <Armchair className="size-4" /> Ride along
      </button>
    </Sheet>
  );
}

export function RideBar({
  ride: { bus, nextStop, away, dark, turned },
  onAhead,
  onLeave,
}: {
  ride: RideView;
  onAhead: () => void;
  onLeave: () => void;
}) {
  // Nobody touches the screen on a ride, so the phone is asked not to switch it off.
  useEffect(() => {
    const lock = navigator.wakeLock?.request("screen").catch(() => null);
    return () => void lock?.then((l) => l?.release());
  }, []);
  return (
    <div data-ride className="pointer-events-none absolute inset-0 z-20">
      <div
        className={`absolute inset-0 grid place-items-center overflow-hidden bg-black px-6 text-center text-sm font-medium text-white transition-opacity duration-300 ${
          away || dark ? "opacity-100" : "opacity-0"
        }`}
      >
        {dark && !away && [0, 1, 2, 3].map((n) => <i key={n} className={`tunnel-rib rib-${n}`} />)}
        <span role="status">
          {away ? "Going on to the next part of the line" : dark ? "In the tunnel" : ""}
        </span>
      </div>
      <div className="absolute inset-x-0 bottom-0 p-3 pb-6">
        {turned && (
          <button
            onClick={onAhead}
            className="game-btn pointer-events-auto absolute bottom-full left-1/2 -translate-x-1/2 bg-card px-3 text-card-foreground"
          >
            <ArrowUp className="size-4" /> Look ahead
          </button>
        )}
        <div className="panel pointer-events-auto mx-auto flex max-w-xl items-center justify-between gap-3 rounded-xl border-2 border-foreground bg-card px-3 py-2">
          <div className="min-w-0">
            <p className="truncate text-sm font-semibold">
              {nameOf(bus)} · {bus.plan.route.ends}
            </p>
            <p className="truncate text-xs text-muted-foreground">
              {nextStop ? `Next stop: ${nextStop}` : "On the way"}
            </p>
          </div>
          <button
            onClick={onLeave}
            className="game-btn shrink-0 bg-primary px-3 text-primary-foreground"
          >
            <LogOut className="size-4" /> Get off
          </button>
        </div>
      </div>
    </div>
  );
}
