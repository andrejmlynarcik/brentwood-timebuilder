import { useCallback, useEffect, useRef, useState } from "react";
import { BookOpen, Coins, Hammer, Home, MapPin, TrendingUp, Users, X } from "lucide-react";
import CityMap, { type CityMapHandle } from "./CityMap";
import { loadCity, type CityData } from "@/game/data";
import { LANDMARKS, TOWN_FACTS, landmarkById } from "@/game/landmarks";
import { KIND_LABEL, plotCost } from "@/game/rules";
import { useGame } from "@/game/useGame";

const money = (n: number) => `£${Math.floor(n).toLocaleString("en-GB")}`;

interface Story {
  title: string;
  era: string;
  fact: string;
  fresh: boolean;
}

export default function Game() {
  const [data, setData] = useState<CityData | null>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    loadCity().then(setData, () => setFailed(true));
  }, []);
  if (!data)
    return (
      <main className="grid h-dvh place-items-center bg-background px-6 text-center">
        <div>
          <h1 className="font-display text-4xl font-semibold">Build Brentwood</h1>
          <p className="mt-3 text-muted-foreground">
            {failed ? "The map could not be loaded. Please refresh." : "Unrolling the map…"}
          </p>
        </div>
      </main>
    );
  return <Play data={data} />;
}

function Play({ data }: { data: CityData }) {
  const game = useGame(data);
  const mapRef = useRef<CityMapHandle>(null);
  const [selected, setSelected] = useState<number | null>(null);
  const [story, setStory] = useState<Story | null>(null);
  const [bookOpen, setBookOpen] = useState(false);
  const [toast, setToast] = useState<string | null>(null);
  const toastTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  const say = useCallback((msg: string) => {
    setToast(msg);
    if (toastTimer.current) clearTimeout(toastTimer.current);
    toastTimer.current = setTimeout(() => setToast(null), 2200);
  }, []);

  const showTownFact = (i: number) => {
    const f = TOWN_FACTS[i];
    if (f) setStory({ title: f.title, era: f.era, fact: f.fact, fresh: true });
  };

  const onTap = (id: number) => {
    const p = data.plots[id];
    if (!p) return;
    if (p.k === "landmark") {
      const lm = landmarkById(p.lm);
      if (game.built.has(id) && lm) setStory({ title: lm.name, era: lm.era, fact: lm.fact, fresh: false });
      else {
        setStory(null);
        setSelected(id);
      }
      return;
    }
    if (game.built.has(id)) {
      say(p.n ?? KIND_LABEL[p.k]);
      return;
    }
    const r = game.build(id);
    if (!r.ok)
      return say(
        game.income > 0
          ? `You need ${money(r.need)} more. Your buildings are earning ${money(game.income * 60)}/min`
          : `You need ${money(r.need)} more. Build a cheaper plot first to start earning rent`,
      );
    say(`${r.ids.length > 1 ? `${r.ids.length} plots built` : `${p.n ?? KIND_LABEL[p.k]} built`} · −${money(r.spent)}`);
    if (r.newTownFact !== null) {
      setSelected(null);
      showTownFact(r.newTownFact);
    }
  };

  const selectedPlot = selected !== null ? data.plots[selected] : undefined;
  const selectedLm = landmarkById(selectedPlot?.lm);

  const buildLandmark = () => {
    if (selected === null || !selectedLm) return;
    const r = game.build(selected);
    if (!r.ok) return;
    setSelected(null);
    setStory({ title: selectedLm.name, era: selectedLm.era, fact: selectedLm.fact, fresh: true });
  };

  const landmarkPlots = LANDMARKS.map((lm) => ({ lm, plot: data.plots.find((p) => p.lm === lm.id) }));
  const landmarksBuilt = landmarkPlots.filter((x) => x.plot && game.built.has(x.plot.id)).length;
  const townUnlocked = TOWN_FACTS.filter((f) => game.builtCount >= f.at).length;
  const storiesFound = landmarksBuilt + townUnlocked;
  const storiesTotal = LANDMARKS.length + TOWN_FACTS.length;

  return (
    <main className="relative h-dvh overflow-hidden bg-background">
      <CityMap ref={mapRef} data={data} built={game.built} onTap={onTap} />

      <header className="pointer-events-none absolute inset-x-0 top-0 z-10 p-3">
        <div className="panel pointer-events-auto mx-auto max-w-xl rounded-xl border-2 border-foreground bg-card px-3 py-2">
          <div className="flex items-baseline justify-between gap-2">
            <h1 className="font-display text-lg font-semibold leading-none">Build Brentwood</h1>
            <span className="text-xs text-muted-foreground">
              {game.builtCount} / {data.plots.length} plots
            </span>
          </div>
          <dl className="mt-2 grid grid-cols-3 gap-2 text-sm font-semibold tabular-nums">
            <Stat icon={<Coins className="size-4 text-gold" />} label="Money" value={money(game.money)} />
            <Stat
              icon={<TrendingUp className="size-4 text-grass" />}
              label="Income"
              value={`${money(game.income * 60)}/min`}
            />
            <Stat icon={<Users className="size-4 text-primary" />} label="People" value={game.people.toLocaleString("en-GB")} />
          </dl>
        </div>
      </header>

      {game.builtCount === 0 && !selectedPlot && !story && (
        <p className="panel absolute inset-x-6 top-28 z-10 mx-auto max-w-sm rounded-lg border-2 border-foreground bg-accent px-3 py-2 text-center text-sm font-medium text-accent-foreground">
          Tap a dashed plot to build on it. Every building you finish pays you rent each second, so start with small homes and shops, then save up for the starred landmarks.
        </p>
      )}

      {toast && (
        <p
          role="status"
          className="absolute inset-x-0 bottom-28 z-20 mx-auto w-fit max-w-[90%] rounded-full bg-foreground px-4 py-2 text-sm font-medium text-background"
        >
          {toast}
        </p>
      )}

      <footer className="pointer-events-none absolute inset-x-0 bottom-0 z-10 p-3 pb-10">
        <div className="pointer-events-auto mx-auto flex max-w-xl gap-2">
          <button onClick={() => setBookOpen(true)} className="game-btn flex-1 bg-card text-card-foreground">
            <BookOpen className="size-4" />
            History {storiesFound}/{storiesTotal}
          </button>
          <button
            onClick={() => {
              if (game.crewUpgradeCost === null) return say("Your crew is as big as it gets");
              if (!game.upgradeCrew()) say(`A bigger crew costs ${money(game.crewUpgradeCost)}`);
              else say("Bigger crew hired: one tap now builds more plots");
            }}
            className="game-btn flex-1 bg-primary text-primary-foreground"
          >
            <Hammer className="size-4" />
            Crew ×{game.crewSize}
            {game.crewUpgradeCost !== null && <span className="opacity-80">· {money(game.crewUpgradeCost)}</span>}
          </button>
        </div>
      </footer>

      {!story && selectedPlot && selectedLm && (
        <Sheet onClose={() => setSelected(null)}>
          <p className="text-xs font-semibold uppercase tracking-widest text-primary">Landmark · {selectedLm.era}</p>
          <h2 className="mt-1 font-display text-2xl font-semibold">{selectedLm.name}</h2>
          <p className="mt-2 text-sm text-muted-foreground">Build it to unlock its story for your history book.</p>
          {game.money < selectedLm.cost && (
            <p className="mt-2 text-sm">
              {game.income > 0
                ? `Your buildings earn ${money(game.income * 60)} a minute. Build more homes and shops to get there faster.`
                : "Money comes from rent: build some homes and shops first and they will pay you every second."}
            </p>
          )}
          <button
            onClick={buildLandmark}
            disabled={game.money < selectedLm.cost}
            className="game-btn mt-4 w-full bg-primary text-primary-foreground disabled:opacity-50"
          >
            <Hammer className="size-4" />
            {game.money < selectedLm.cost
              ? `Needs ${money(selectedLm.cost)} — ${money(selectedLm.cost - game.money)} to go`
              : `Build for ${money(plotCost(selectedPlot))}`}
          </button>
        </Sheet>
      )}

      {story && (
        <Sheet onClose={() => setStory(null)}>
          <p className="text-xs font-semibold uppercase tracking-widest text-primary">
            {story.fresh ? "Story unlocked" : "From your history book"} · {story.era}
          </p>
          <h2 className="mt-1 font-display text-2xl font-semibold">{story.title}</h2>
          <p className="mt-3 leading-relaxed">{story.fact}</p>
          <button onClick={() => setStory(null)} className="game-btn mt-4 w-full bg-accent text-accent-foreground">
            Keep building
          </button>
        </Sheet>
      )}

      {bookOpen && (
        <div className="absolute inset-0 z-30 overflow-y-auto bg-background p-4">
          <div className="mx-auto max-w-xl pb-10">
            <div className="flex items-center justify-between">
              <h2 className="font-display text-3xl font-semibold">History book</h2>
              <button onClick={() => setBookOpen(false)} aria-label="Close" className="game-btn bg-card px-3">
                <X className="size-4" />
              </button>
            </div>
            <p className="mt-1 text-sm text-muted-foreground">
              {storiesFound} of {storiesTotal} stories found
            </p>

            <h3 className="mt-6 font-display text-xl font-semibold">Landmarks</h3>
            <ul className="mt-2 space-y-2">
              {landmarkPlots.map(({ lm, plot }) => {
                const done = !!plot && game.built.has(plot.id);
                return (
                  <li key={lm.id} className="rounded-lg border-2 border-foreground bg-card p-3">
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <p className="font-semibold">{lm.name}</p>
                        <p className="text-xs text-muted-foreground">
                          {done ? lm.era : `Not built yet · ${money(lm.cost)}`}
                        </p>
                      </div>
                      {plot && (
                        <button
                          onClick={() => {
                            setBookOpen(false);
                            mapRef.current?.focus(plot.c);
                          }}
                          className="flex shrink-0 items-center gap-1 text-sm font-semibold text-primary underline-offset-2 hover:underline"
                        >
                          <MapPin className="size-4" /> Show
                        </button>
                      )}
                    </div>
                    {done && <p className="mt-2 text-sm leading-relaxed">{lm.fact}</p>}
                  </li>
                );
              })}
            </ul>

            <h3 className="mt-6 font-display text-xl font-semibold">Town story</h3>
            <ul className="mt-2 space-y-2">
              {TOWN_FACTS.map((f) => {
                const done = game.builtCount >= f.at;
                return (
                  <li key={f.at} className="rounded-lg border-2 border-foreground bg-card p-3">
                    <p className="font-semibold">{done ? f.title : "A story yet to be told"}</p>
                    <p className="text-xs text-muted-foreground">
                      {done ? f.era : `Unlocks when you have built ${f.at} plots`}
                    </p>
                    {done && <p className="mt-2 text-sm leading-relaxed">{f.fact}</p>}
                  </li>
                );
              })}
            </ul>

            <button
              onClick={() => {
                if (window.confirm("Clear the whole town and start again?")) {
                  game.reset();
                  setBookOpen(false);
                }
              }}
              className="mt-8 flex items-center gap-2 text-sm font-semibold text-destructive"
            >
              <Home className="size-4" /> Start over
            </button>
            <p className="mt-6 text-xs text-muted-foreground">
              Streets and building outlines © OpenStreetMap contributors.
            </p>
          </div>
        </div>
      )}
    </main>
  );
}

function Stat({ icon, label, value }: { icon: React.ReactNode; label: string; value: string }) {
  return (
    <div className="flex items-center gap-1.5">
      {icon}
      <dt className="sr-only">{label}</dt>
      <dd className="truncate">{value}</dd>
    </div>
  );
}

function Sheet({ children, onClose }: { children: React.ReactNode; onClose: () => void }) {
  return (
    <div className="absolute inset-x-0 bottom-0 z-20 p-3 pb-10">
      <div className="panel sheet-in relative mx-auto max-w-xl rounded-xl border-2 border-foreground bg-card p-4 pr-10">
        <button onClick={onClose} aria-label="Close" className="absolute right-3 top-3 text-muted-foreground">
          <X className="size-5" />
        </button>
        {children}
      </div>
    </div>
  );
}
