// A trip from one city to another. What there is to see on the way is all in TravelScene; this
// screen lets the player skip it, warms the next city's map files in the background while the
// sheet plays, and opens the other city at the end.
import { useCallback, useEffect, useRef, useState } from "react";
import { playCity, type City } from "@/game/city";
import { canWarm, warmCity, type WarmProgress } from "@/game/warmCity";
import TravelScene from "./TravelScene";

export default function Travel({ from, to }: { from: City; to: City }) {
  const arrived = useRef(false);
  /** Once only: Skip can be tapped just as the scene ends. */
  const arrive = useCallback(() => {
    if (arrived.current) return;
    arrived.current = true;
    playCity(to.id);
  }, [to.id]);

  // While the sheet plays, fetch the destination's index, lamps, roads and first tiles into the
  // warm cache; the arriving page reads them from there before the network.
  const [warm, setWarm] = useState<WarmProgress | null>(null);
  const [warmReady, setWarmReady] = useState(!canWarm());
  useEffect(() => {
    if (!canWarm()) return;
    const ctl = new AbortController();
    setWarm(null);
    setWarmReady(false);
    warmCity(to, { signal: ctl.signal, onProgress: setWarm })
      .then((p) => {
        if (ctl.signal.aborted) return;
        setWarm(p);
        setWarmReady(true);
      })
      .catch(() => {
        if (!ctl.signal.aborted) setWarmReady(true);
      });
    return () => ctl.abort();
  }, [to]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") arrive();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [arrive]);

  return (
    <main className="relative h-dvh overflow-hidden bg-background">
      <TravelScene from={from} to={to} onEnd={arrive} warm={warm} warmReady={warmReady} />
      <button
        onClick={arrive}
        className="game-btn absolute bottom-10 right-4 z-10 bg-card px-4 text-card-foreground"
      >
        Skip
      </button>
    </main>
  );
}
