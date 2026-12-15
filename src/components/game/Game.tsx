import { useCallback, useEffect, useRef, useState } from "react";
import { BookOpen, Building2, CircleHelp, Coins, Hammer, Home, Landmark as LandmarkIcon, ListChecks, MapPin, Store, TreePine, TrendingUp, Users, Warehouse, X } from "lucide-react";
import CityMap, { type CityMapHandle } from "./CityMap";
import { loadCity, type CityData } from "@/game/data";
import { LANDMARKS, TOWN_FACTS, landmarkById } from "@/game/landmarks";
import {
  COST_PER_M2,
  CREW_REACH_M,
  CREW_SIZES,
  CREW_UPGRADE_COSTS,
  KIND_LABEL,
  PAYBACK_SECONDS,
  START_MONEY,
  affordablePlots,
  plotCost,
  plotIncome,
  type Kind,
  type Plot,
} from "@/game/rules";
import { useGame } from "@/game/useGame";
import { PHOTOS, plotBrandDomain, plotPhoto, type Photo } from "@/game/media";

const money = (n: number) => `£${Math.floor(n).toLocaleString("en-GB")}`;
const LIST_LIMIT = 40;
const LIST_KINDS: Kind[] = ["home", "shop", "civic", "generic", "small", "park", "landmark"];
const plotName = (p: Plot) => (p.k === "landmark" ? landmarkById(p.lm)?.name : p.n) ?? KIND_LABEL[p.k];

interface Story {
  title: string;
  era: string;
  fact: string;
  fresh: boolean;
  photo?: Photo;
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
  const [rulesOpen, setRulesOpen] = useState(false);
  const [listOpen, setListOpen] = useState(false);
  const [listKind, setListKind] = useState<Kind | "all">("all");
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
      if (game.built.has(id) && lm) setStory({ title: lm.name, era: lm.era, fact: lm.fact, fresh: false, ...photoOf(lm.id) });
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
    setStory({ title: selectedLm.name, era: selectedLm.era, fact: selectedLm.fact, fresh: true, ...photoOf(selectedLm.id) });
  };

  const canBuild = listOpen ? affordablePlots(data.plots, game.built, game.money) : [];
  const listed = listKind === "all" ? canBuild : canBuild.filter((p) => p.k === listKind);
  const showOnMap = (p: Plot) => {
    setListOpen(false);
    mapRef.current?.focus(p.c);
    if (p.k === "landmark") onTap(p.id);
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
            <span className="flex items-center gap-2 text-xs text-muted-foreground">
              {game.builtCount} / {data.plots.length} plots
              <button
                onClick={() => setRulesOpen(true)}
                className="flex items-center gap-1 font-semibold text-primary underline-offset-2 hover:underline"
              >
                <CircleHelp className="size-4" /> Rules
              </button>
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
          className="absolute inset-x-0 bottom-28 z-40 mx-auto w-fit max-w-[90%] rounded-full bg-foreground px-4 py-2 text-sm font-medium text-background"
        >
          {toast}
        </p>
      )}

      <footer className="pointer-events-none absolute inset-x-0 bottom-0 z-10 p-3 pb-10">
        <div className="pointer-events-auto mx-auto flex max-w-xl gap-2">
          <button onClick={() => setBookOpen(true)} aria-label="History book" className="game-btn shrink-0 bg-card px-3 text-card-foreground">
            <BookOpen className="size-4" />
            {storiesFound}/{storiesTotal}
          </button>
          <button onClick={() => setListOpen(true)} className="game-btn flex-1 bg-accent px-2 text-accent-foreground">
            <ListChecks className="size-4" />
            Build list
          </button>
          <button
            onClick={() => {
              if (game.crewUpgradeCost === null) return say("Your crew is as big as it gets");
              if (!game.upgradeCrew()) say(`A bigger crew costs ${money(game.crewUpgradeCost)}`);
              else say("Bigger crew hired: one tap now builds more plots");
            }}
            className="game-btn flex-1 whitespace-nowrap bg-primary px-2 text-primary-foreground"
          >
            <Hammer className="size-4" />
            Crew ×{game.crewSize}
            {game.crewUpgradeCost !== null && <span className="opacity-80">{money(game.crewUpgradeCost)}</span>}
          </button>
        </div>
      </footer>

      {!story && selectedPlot && selectedLm && (
        <Sheet onClose={() => setSelected(null)}>
          <p className="text-xs font-semibold uppercase tracking-widest text-primary">Landmark · {selectedLm.era}</p>
          <h2 className="mt-1 font-display text-2xl font-semibold">{selectedLm.name}</h2>
          <PhotoFigure photo={PHOTOS[selectedLm.id]} alt={selectedLm.name} />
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
          <PhotoFigure photo={story.photo} alt={story.title} />
          <p className="mt-3 leading-relaxed">{story.fact}</p>
          <button onClick={() => setStory(null)} className="game-btn mt-4 w-full bg-accent text-accent-foreground">
            Keep building
          </button>
        </Sheet>
      )}

      {listOpen && (
        <div className="absolute inset-0 z-30 overflow-y-auto bg-background p-4">
          <div className="mx-auto max-w-xl pb-10">
            <div className="flex items-center justify-between">
              <h2 className="font-display text-3xl font-semibold">Build list</h2>
              <button onClick={() => setListOpen(false)} aria-label="Close" className="game-btn bg-card px-3">
                <X className="size-4" />
              </button>
            </div>
            <p className="mt-1 text-sm text-muted-foreground">
              Everything you can afford right now with {money(game.money)}, best earners first.
            </p>
            <div className="mt-4 flex flex-wrap gap-2">
              {(["all", ...LIST_KINDS] as const).map((k) => {
                const n = k === "all" ? canBuild.length : canBuild.filter((p) => p.k === k).length;
                return (
                  <button
                    key={k}
                    onClick={() => setListKind(k)}
                    aria-pressed={listKind === k}
                    className={`rounded-full border-2 border-foreground px-3 py-1 text-xs font-semibold ${
                      listKind === k ? "bg-foreground text-background" : "bg-card text-card-foreground"
                    } ${n === 0 ? "opacity-50" : ""}`}
                  >
                    {k === "all" ? "All" : KIND_LABEL[k]} · {n}
                  </button>
                );
              })}
            </div>
            {listed.length === 0 ? (
              <p className="mt-6 rounded-lg border-2 border-foreground bg-card p-3 text-sm">
                Nothing here fits your budget yet.{" "}
                {game.income > 0
                  ? `Your buildings are earning ${money(game.income * 60)} a minute, so check back soon.`
                  : "Try another type above."}
              </p>
            ) : (
              <ul className="mt-4 space-y-2">
                {listed.slice(0, LIST_LIMIT).map((p) => (
                  <li
                    key={p.id}
                    className="flex items-center justify-between gap-3 rounded-lg border-2 border-foreground bg-card p-3"
                  >
                    <PlotThumb plot={p} />
                    <div className="min-w-0 flex-1">
                      <p className="truncate font-semibold">{plotName(p)}</p>
                      <p className="text-xs text-muted-foreground">
                        {KIND_LABEL[p.k]} · costs {money(plotCost(p))} · earns £{(plotIncome(p) * 60).toFixed(1)}/min
                      </p>
                    </div>
                    <div className="flex shrink-0 items-center gap-3">
                      <button
                        onClick={() => showOnMap(p)}
                        className="flex items-center gap-1 text-sm font-semibold text-primary underline-offset-2 hover:underline"
                      >
                        <MapPin className="size-4" /> Show
                      </button>
                      {p.k !== "landmark" && (
                        <button onClick={() => onTap(p.id)} className="game-btn bg-primary px-3 text-primary-foreground">
                          <Hammer className="size-4" /> Build
                        </button>
                      )}
                    </div>
                  </li>
                ))}
              </ul>
            )}
            <p className="mt-4 text-xs text-muted-foreground">
              Photos from Wikimedia Commons, credited where shown. Logos provided by Logo.dev and belong to their brands.
            </p>
            {listed.length > LIST_LIMIT && (
              <p className="mt-3 text-xs text-muted-foreground">
                Showing the top {LIST_LIMIT} of {listed.length} plots you can afford.
              </p>
            )}
          </div>
        </div>
      )}

      {rulesOpen && (
        <div className="absolute inset-0 z-30 overflow-y-auto bg-background p-4">
          <div className="mx-auto max-w-xl pb-10">
            <div className="flex items-center justify-between">
              <h2 className="font-display text-3xl font-semibold">How to play</h2>
              <button onClick={() => setRulesOpen(false)} aria-label="Close" className="game-btn bg-card px-3">
                <X className="size-4" />
              </button>
            </div>
            <ol className="mt-4 space-y-3 text-sm leading-relaxed">
              <Rule title="1. Build on empty plots">
                The map shows Brentwood's real streets with every building missing. Tap a dashed plot to build on it.
                You start with {money(START_MONEY)}, and bigger plots cost more.
              </Rule>
              <Rule title="2. Buildings pay you rent">
                Every finished building pays you money each second, for ever. That is the only way to earn. The more
                you build, the faster your money grows.
              </Rule>
              <Rule title="3. Each type is different">
                <table className="mt-2 w-full text-left text-xs tabular-nums">
                  <thead>
                    <tr className="text-muted-foreground">
                      <th className="py-1 font-medium">Type</th>
                      <th className="py-1 font-medium">Price</th>
                      <th className="py-1 font-medium">Pays for itself in</th>
                    </tr>
                  </thead>
                  <tbody>
                    {LIST_KINDS.map((k) => (
                      <tr key={k} className="border-t border-border">
                        <td className="py-1 font-semibold">{KIND_LABEL[k]}</td>
                        <td className="py-1">
                          {k === "landmark"
                            ? "fixed price"
                            : k === "park"
                              ? "£10 to £300"
                              : `£${COST_PER_M2[k].toFixed(2)} per m²`}
                        </td>
                        <td className="py-1">
                          {PAYBACK_SECONDS[k] % 60 === 0
                            ? `${PAYBACK_SECONDS[k] / 60} min`
                            : `${Math.floor(PAYBACK_SECONDS[k] / 60)} min ${PAYBACK_SECONDS[k] % 60} s`}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                <p className="mt-2">Homes also bring people to your town.</p>
              </Rule>
              <Rule title="4. Landmarks unlock history">
                Stars mark {LANDMARKS.length} real landmarks. Each has its own price, and building one unlocks its
                story in your History book.
              </Rule>
              <Rule title="5. The town has stories too">
                More stories unlock when you have built {TOWN_FACTS.map((f) => f.at).join(", ")} plots.
              </Rule>
              <Rule title="6. Hire a bigger crew">
                A bigger crew builds several plots of the same type within {CREW_REACH_M} m from one tap, as far as
                your money goes. Crew sizes are {CREW_SIZES.join(", ")} and the upgrades cost{" "}
                {CREW_UPGRADE_COSTS.map(money).join(", ")}.
              </Rule>
              <Rule title="7. Not sure what to build?">
                Open the Build list. It only shows plots you can afford right now, with the best earners at the top.
              </Rule>
            </ol>
            <p className="mt-6 text-xs text-muted-foreground">Your town is saved on this device.</p>
            <button onClick={() => setRulesOpen(false)} className="game-btn mt-4 w-full bg-accent text-accent-foreground">
              Start building
            </button>
          </div>
        </div>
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

function Rule({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <li className="rounded-lg border-2 border-foreground bg-card p-3">
      <h3 className="font-semibold">{title}</h3>
      <div className="mt-1">{children}</div>
    </li>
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

const photoOf = (id: string): { photo?: Photo } => {
  const photo = PHOTOS[id];
  return photo ? { photo } : {};
};

const LOGO_KEY = import.meta.env["VITE_LOVABLE_CONNECTOR_LOGO_DEV_API_KEY"] as string | undefined;

const KIND_ICON: Record<Kind, typeof Home> = {
  home: Home,
  shop: Store,
  civic: Building2,
  small: Warehouse,
  generic: Building2,
  park: TreePine,
  landmark: LandmarkIcon,
};

/** Real photo of the building, else its brand logo, else an icon for its type. */
function PlotThumb({ plot }: { plot: Plot }) {
  const [failed, setFailed] = useState(false);
  const photo = plotPhoto(plot);
  const domain = plotBrandDomain(plot);
  const box = "grid size-12 shrink-0 place-items-center overflow-hidden rounded-md border-2 border-foreground bg-background";
  if (photo && !failed)
    return (
      <a href={photo.page} target="_blank" rel="noreferrer" title={`Photo: ${photo.credit}`} className={box}>
        <img src={photo.url} alt="" loading="lazy" onError={() => setFailed(true)} className="size-full object-cover" />
      </a>
    );
  if (domain && LOGO_KEY && !failed)
    return (
      <span className={box}>
        <img
          src={`https://img.logo.dev/${domain}?token=${LOGO_KEY}&size=96&format=png&retina=true&fallback=404`}
          alt={`${plot.n ?? domain} logo`}
          loading="lazy"
          onError={() => setFailed(true)}
          className="size-full object-contain"
        />
      </span>
    );
  const Icon = KIND_ICON[plot.k];
  return (
    <span className={box}>
      <Icon className="size-5 text-muted-foreground" />
    </span>
  );
}

function PhotoFigure({ photo, alt }: { photo: Photo | undefined; alt: string }) {
  if (!photo) return null;
  return (
    <figure className="mt-3">
      <img src={photo.url} alt={alt} loading="lazy" className="h-36 w-full rounded-lg border-2 border-foreground object-cover" />
      <figcaption className="mt-1 text-[11px] text-muted-foreground">
        Photo:{" "}
        <a href={photo.page} target="_blank" rel="noreferrer" className="underline">
          {photo.credit}
        </a>
        , via Wikimedia Commons
      </figcaption>
    </figure>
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
