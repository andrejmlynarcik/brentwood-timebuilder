// What the player sees on the way from one city to another. For now a still card; the animation of
// the journey to the airport, the flight and the arrival takes its place here. Whatever is shown
// fills its parent, works in both directions and calls onEnd when it is over.
import { useEffect } from "react";
import { Plane } from "lucide-react";
import type { City } from "@/game/city";

export interface TravelSceneProps {
  from: City;
  to: City;
  /** Lands: opens the other city. */
  onEnd: () => void;
}

const CARD_MS = 3000;

export default function TravelScene({ from, to, onEnd }: TravelSceneProps) {
  useEffect(() => {
    const t = setTimeout(onEnd, CARD_MS);
    return () => clearTimeout(t);
  }, [onEnd]);

  return (
    <div className="grid h-full place-items-center p-6">
      <div
        role="status"
        className="panel w-full max-w-sm rounded-xl border-2 border-foreground bg-card p-5 text-center"
      >
        <h1 className="font-display text-2xl font-semibold">Flying to {to.name}</h1>
        <div className="mt-4 grid grid-cols-[1fr_auto_1fr] items-center gap-3">
          <Airport city={from} />
          <Plane className="size-6 rotate-45 text-primary" />
          <Airport city={to} />
        </div>
      </div>
    </div>
  );
}

function Airport({ city }: { city: City }) {
  return (
    <div>
      <p className="font-display text-3xl font-semibold">{city.airport.code}</p>
      <p className="mt-1 text-xs text-muted-foreground">{city.airport.name}</p>
    </div>
  );
}
