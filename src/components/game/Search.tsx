// The search screen: type a street, town, shop or landmark, tap it and the map flies there.
import { useDeferredValue, useEffect, useMemo, useState } from "react";
import {
  Beer,
  Building,
  Building2,
  Car,
  Fuel,
  Landmark,
  MapPin,
  Recycle,
  Sandwich,
  Search as SearchIcon,
  Signpost,
  Store,
  TrainFront,
  TreePine,
  Trophy,
  Wrench,
  X,
  type LucideIcon,
} from "lucide-react";
import { ofCity } from "@/game/city";
import {
  FOUND_LABEL,
  loadIndex,
  search,
  type Found,
  type FoundKind,
  type SearchIndex,
} from "@/game/search";

const ICON: Record<FoundKind, LucideIcon> = {
  town: MapPin,
  station: TrainFront,
  landmark: Landmark,
  street: Signpost,
  football: Trophy,
  pub: Beer,
  shop: Store,
  garage: Wrench,
  dealer: Car,
  fuel: Fuel,
  drive: Sandwich,
  waste: Recycle,
  civic: Building2,
  park: TreePine,
  building: Building,
};
/** Offered before anything is typed. */
const TOWNS = ofCity({
  brentwood: [
    "Brentwood",
    "Shenfield",
    "Hutton",
    "Warley",
    "Pilgrims Hatch",
    "Ingatestone",
    "Billericay",
    "Chipping Ongar",
    "Harold Hill",
    "Harold Wood",
    "Gidea Park",
    "Romford",
    "Hornchurch",
    "Upminster",
  ],
  bratislava: [
    "Staré Mesto",
    "Hrad",
    "Obchodná",
    "Dunajská",
    "Eurovea",
    "Slavín",
    "Hlavná stanica",
    "Petržalka",
    "Dvory",
    "Háje",
    "Lúky",
    "Nivy",
    "Ružinov",
    "Koliba",
  ],
  london: [
    "Central London",
    "Westminster",
    "City of London",
    "Camden",
    "Islington",
    "Hackney",
    "Tower Hamlets",
    "Southwark",
    "Lambeth",
    "Kensington",
    "Chelsea",
    "Hammersmith",
    "Fulham",
    "Soho",
    "Covent Garden",
    "The City",
    "Canary Wharf",
  ],
});

interface Props {
  /** The middle of the map, because places near it are listed first. */
  from: [number, number];
  isOpen: (c: [number, number]) => boolean;
  onPick: (f: Found) => void;
  onClose: () => void;
}

export default function Search({ from, isOpen, onPick, onClose }: Props) {
  const [index, setIndex] = useState<SearchIndex | null>(null);
  const [failed, setFailed] = useState(false);
  const [typed, setTyped] = useState("");
  const query = useDeferredValue(typed.trim());

  useEffect(() => {
    if (failed) return;
    let gone = false;
    loadIndex().then(
      (i) => !gone && setIndex(i),
      () => !gone && setFailed(true),
    );
    return () => {
      gone = true;
    };
  }, [failed]);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  const results = useMemo(
    () => (index && query ? search(index, query, from) : []),
    [index, query, from],
  );
  const towns = useMemo(
    () => TOWNS.flatMap((name) => index?.find((e) => e.kind === "town" && e.name === name) ?? []),
    [index],
  );

  return (
    <div className="absolute inset-0 z-30 overflow-y-auto bg-background px-4 pb-10">
      <div className="mx-auto max-w-xl">
        <form
          role="search"
          onSubmit={(e) => {
            e.preventDefault();
            // Enter can come before the list has caught up with the last letters.
            const first = index && search(index, typed, from, 1)[0];
            if (first) onPick(first);
          }}
          className="sticky top-0 z-10 flex gap-2 bg-background pb-3 pt-4"
        >
          <label className="flex min-w-0 flex-1 items-center gap-2 rounded-lg border-2 border-foreground bg-card px-3 text-card-foreground focus-within:ring-2 focus-within:ring-primary">
            <SearchIcon className="size-4 shrink-0" />
            <input
              autoFocus
              type="search"
              enterKeyHint="search"
              autoComplete="off"
              autoCorrect="off"
              spellCheck={false}
              value={typed}
              onChange={(e) => setTyped(e.target.value)}
              placeholder="Street, town, shop or pub"
              aria-label="Search streets and places"
              // 16 px, because iPhones zoom the page in on smaller text.
              className="h-11 w-full min-w-0 bg-transparent text-base outline-hidden"
            />
          </label>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close"
            className="game-btn shrink-0 bg-card px-3"
          >
            <X className="size-4" />
          </button>
        </form>

        {failed ? (
          <p className="rounded-lg border-2 border-foreground bg-card p-3 text-sm">
            The list of places didn't load.{" "}
            <button
              onClick={() => setFailed(false)}
              className="font-semibold text-primary underline underline-offset-2"
            >
              Try again
            </button>
          </p>
        ) : !index ? (
          <p className="text-sm text-muted-foreground">Loading the list of places…</p>
        ) : !query ? (
          <>
            <h2 className="mt-2 font-display text-xl font-semibold">Go to a town</h2>
            <div className="mt-3 flex flex-wrap gap-2">
              {towns.map((t) => (
                <button
                  key={t.name}
                  onClick={() => onPick(t)}
                  className="min-h-11 rounded-full border-2 border-foreground bg-card px-4 text-sm font-semibold text-card-foreground"
                >
                  {t.name}
                </button>
              ))}
            </div>
            <p className="mt-4 text-sm text-muted-foreground">
              Add a town to narrow it down, such as “high street billericay” or “pubs warley”.
            </p>
          </>
        ) : results.length === 0 ? (
          <p role="status" className="rounded-lg border-2 border-foreground bg-card p-3 text-sm">
            Nothing on the map is called “{query}”. Check the spelling, or try only part of the
            name.
          </p>
        ) : (
          <ul className="space-y-2" aria-label="Results">
            {results.map((f) => {
              const Icon = ICON[f.kind];
              return (
                <li key={`${f.kind} ${f.name} ${f.c.join()}`}>
                  <button
                    onClick={() => onPick(f)}
                    className="flex w-full items-center gap-3 rounded-lg border-2 border-foreground bg-card p-3 text-left text-card-foreground"
                  >
                    <Icon className="size-5 shrink-0 text-primary" />
                    <span className="min-w-0 flex-1">
                      <span className="block font-semibold leading-tight">{f.name}</span>
                      <span className="block text-xs text-muted-foreground">
                        {FOUND_LABEL[f.kind]}
                        {f.kind !== "town" && ` · ${f.area}`}
                        {!isOpen(f.c) && " · not your land yet"}
                      </span>
                    </span>
                  </button>
                </li>
              );
            })}
          </ul>
        )}
      </div>
    </div>
  );
}
