import { useEffect, useRef, useSyncExternalStore } from "react";
import { getAccount, onAccount, skipIdle, sync } from "./account";
import type { Save } from "./save";

const EVERY_MS = 30_000;

export const useAccount = () => useSyncExternalStore(onAccount, getAccount, getAccount);

/** Copies the town to the player's account while they play, and as they leave. */
export function useAccountSync(save: Save): void {
  const latest = useRef(save);
  latest.current = save;
  useEffect(() => {
    // Only the page being looked at saves, or one forgotten on a computer would keep writing over
    // the town being played on the phone.
    let leftAt: number | null = null;
    const timer = setInterval(() => {
      if (document.visibilityState === "visible") void sync(latest.current);
    }, EVERY_MS);
    const onSwitch = () => {
      if (document.visibilityState === "hidden") {
        leftAt = latest.current.clock;
        void sync(latest.current);
      } else {
        if (leftAt !== null) skipIdle(leftAt, latest.current.clock);
        leftAt = null;
        void sync(latest.current, true);
      }
    };
    document.addEventListener("visibilitychange", onSwitch);
    return () => {
      clearInterval(timer);
      document.removeEventListener("visibilitychange", onSwitch);
      void sync(latest.current); // off to another city
    };
  }, []);
}
