// A trip from one city to another. What there is to see on the way is all in TravelScene; this
// screen lets the player skip it and opens the other city at the end.
import { useCallback, useEffect, useRef } from "react";
import { playCity, type City } from "@/game/city";
import TravelScene from "./TravelScene";

export default function Travel({ from, to }: { from: City; to: City }) {
  const arrived = useRef(false);
  /** Once only: Skip can be tapped just as the scene ends. */
  const arrive = useCallback(() => {
    if (arrived.current) return;
    arrived.current = true;
    playCity(to.id);
  }, [to.id]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") arrive();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [arrive]);

  return (
    <main className="relative h-dvh overflow-hidden bg-background">
      <TravelScene from={from} to={to} onEnd={arrive} />
      <button
        onClick={arrive}
        className="game-btn absolute bottom-10 right-4 z-10 bg-card px-4 text-card-foreground"
      >
        Skip
      </button>
    </main>
  );
}
