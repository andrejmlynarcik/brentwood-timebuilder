import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  BookOpen,
  BriefcaseBusiness,
  Building2,
  Vote,
  CircleHelp,
  Coins,
  Eye,
  EyeOff,
  Croissant,
  Fuel,
  Sandwich,
  Hammer,
  Home,
  Landmark as LandmarkIcon,
  ListChecks,
  MapPin,
  Plane,
  Minus,
  Moon,
  Plus,
  Recycle,
  Save as SaveIcon,
  Search as SearchIcon,
  Ship,
  Store,
  Sun,
  Sunrise,
  Sunset,
  TreePine,
  TrendingUp,
  Users,
  Warehouse,
  Wrench,
  Car,
  X,
} from "lucide-react";
import {
  DEFAULT_DAY_MIN,
  MAX_DAY_MIN,
  MIN_DAY_MIN,
  SUNRISE_H,
  SUNSET_H,
  clockLabel,
  dayNumber,
  dayPart,
  hourOf,
  type DayPart,
} from "@/game/daylight";
import { TownChoice } from "./AccountPanel";
import CityMap, { type CityMapHandle, type RideView } from "./CityMap";
import Portfolio from "./Portfolio";
import { BusSheet, RideBar } from "./Ride";
import Saves from "./Saves";
import Search from "./Search";
import ShopSheet from "./ShopSheet";
import TaxiSheet from "./TaxiSheet";
import FarLandmarkSheet from "./FarLandmarkSheet";
import PhotoFigure from "./PhotoFigure";
import TileSheet from "./TileSheet";
import Travel from "./Travel";
import Town, { type TownTab } from "./Town";
import { Sheet, money, shortMoney } from "./parts";
import { cameBack } from "@/game/account";
import { keepBeforeReset } from "@/game/backups";
import type { Bus } from "@/game/buses";
import type { CityData } from "@/game/data";
import { useCity } from "@/game/useCity";
import { CITIES, CITY, type City, type CityId } from "@/game/city";
import { LANDMARKS, TOWN_FACTS, landmarkById } from "@/game/landmarks";
import {
  COST_PER_M2,
  CREW_REACH_M,
  CREW_SIZES,
  CREW_UPGRADE_COSTS,
  KIND_LABEL,
  START_MONEY,
  affordablePlots,
  plotCost,
  paybackDays,
  plotIncomePerDay,
  plotLabel,
  type Kind,
  type Plot,
} from "@/game/rules";
import { MODEL_CREDITS } from "@/game/credits";
import { COUNCIL } from "@/game/council";
import { TUNING, canRun, linesOn, tradeOf, type TileOffer } from "@/game/economy";
import { FOOTBALL, clubOf, leagueName } from "@/game/football";
import { tileCentre, tileIdAt, type TileId } from "@/game/grid";
import { HIDDEN_HOUSES, type HiddenPlace } from "@/game/hidden";
import { zoomFor, type Found } from "@/game/search";
import { RANK_AT, TAXI } from "@/game/taxis";
import { useAccount, useAccountSync } from "@/game/useAccount";
import { useGame } from "@/game/useGame";
import { PHOTOS, plotBrandDomain, plotPhoto, type Photo } from "@/game/media";

const FLY_MS = 2500; // to a search result, however far away
const LIST_LIMIT = 40;
const DAY_PRESETS = [1, 3, 5, 10];
const PART_ICON: Record<DayPart, typeof Sun> = { Day: Sun, Night: Moon, Sunrise, Sunset };
const LIST_KINDS: Kind[] = ["home", "shop", "civic", "generic", "small", "park", "landmark"];
/** Lists of one trade, beside those of one kind of plot. */
const LIST_EXTRA = {
  pub: { label: "Pubs", has: (p: Plot) => p.k === "shop" && tradeOf(p) === "pub" },
  garage: { label: "Car repairs", has: (p: Plot) => p.garage === true },
  dealer: { label: "Car dealers", has: (p: Plot) => p.dealer === true },
  fuel: { label: "Petrol stations", has: (p: Plot) => p.fuel === true },
  drive: { label: "Drive-thrus", has: (p: Plot) => p.drive === true },
  waste: { label: "Waste and recycling", has: (p: Plot) => p.waste === true },
  barber: { label: "Barbers", has: (p: Plot) => p.k === "shop" && tradeOf(p) === "barber" },
  football: { label: "Football", has: (p: Plot) => clubOf(p) !== null },
};
type ListKey = Kind | "all" | keyof typeof LIST_EXTRA;
const LIST_KEYS: ListKey[] = [
  "all",
  ...LIST_KINDS,
  "pub",
  "barber",
  "garage",
  "dealer",
  "fuel",
  "drive",
  "waste",
  "football",
];
const inList = (key: ListKey, p: Plot) =>
  key === "all" ||
  (key in LIST_EXTRA ? LIST_EXTRA[key as keyof typeof LIST_EXTRA].has(p) : p.k === key);
const listLabel = (key: ListKey) =>
  key === "all"
    ? "All"
    : key in LIST_EXTRA
      ? LIST_EXTRA[key as keyof typeof LIST_EXTRA].label
      : KIND_LABEL[key as Kind];
const plotName = (p: Plot) => (p.k === "landmark" ? landmarkById(p.lm)?.name : p.n) ?? plotLabel(p);

const LANDMARKS_REACH: Record<CityId, string> = {
  brentwood: "from Brentwood to Romford, Ongar and Billericay",
  london: "from Westminster and the City to Camden, Southwark and the Tower",
  bratislava: "from the castle and the Old Town to Petržalka",
};

interface Story {
  kicker?: string; // the line above the title, when it is not about history
  title: string;
  era: string;
  fact: string;
  fresh: boolean;
  photo?: Photo;
}

export default function Game() {
  const { data, failed, open } = useCity();
  const [goingTo, setGoingTo] = useState<City | null>(null);
  // Instead of the game, not over it: the map would slow the trip down, and the town is saved.
  if (goingTo) return <Travel from={CITY} to={goingTo} />;
  if (!data)
    return (
      <main className="grid h-dvh place-items-center bg-background px-6 text-center">
        <div>
          <h1 className="font-display text-4xl font-semibold">Build {CITY.name}</h1>
          <p className="mt-3 text-muted-foreground">
            {failed ? "The map could not be loaded. Please refresh." : "Unrolling the map…"}
          </p>
        </div>
      </main>
    );
  return <Play data={data} openLand={open} onTravel={setGoingTo} />;
}

interface PlayProps {
  data: CityData;
  openLand: (ids: Iterable<TileId>) => void;
  onTravel: (to: City) => void;
}

function Play({ data, openLand, onTravel }: PlayProps) {
  const game = useGame(data);
  useEffect(() => openLand(game.tiles), [openLand, game.tiles]);
  useAccountSync(game.save);
  const account = useAccount();
  const [chooseLater, setChooseLater] = useState(false);
  const mapRef = useRef<CityMapHandle>(null);
  const [selected, setSelected] = useState<number | null>(null);
  const [story, setStory] = useState<Story | null>(null);
  const [bookOpen, setBookOpen] = useState(false);
  const [rulesOpen, setRulesOpen] = useState(false);
  const [savesOpen, setSavesOpen] = useState(cameBack !== "no");
  const [creditsOpen, setCreditsOpen] = useState(false);
  const [citiesOpen, setCitiesOpen] = useState(false);
  const [listOpen, setListOpen] = useState(false);
  const [dayOpen, setDayOpen] = useState(false);
  const part = dayPart(hourOf(game.clock));
  const PartIcon = PART_ICON[part];
  const [listKind, setListKind] = useState<ListKey>("all");
  const [interior, setInterior] = useState<number | null>(null);
  const insidePlot = interior === null ? undefined : data.plotById.get(interior);
  const [portfolioOpen, setPortfolioOpen] = useState(false);
  const [townTab, setTownTab] = useState<TownTab | null>(null);
  const lastTownTab = useRef<TownTab>("People");
  const openTown = (t: TownTab) => {
    lastTownTab.current = t;
    setTownTab(t);
  };
  // News that arrives while playing pops up; older news waits in the Town screen.
  const latest = game.news[0];
  const [seenNews, setSeenNews] = useState(latest?.id ?? 0);
  const popUp = game.news.filter((n) => n.id > seenNews && n.kind !== "town").at(-1);
  const [tileId, setTileId] = useState<TileId | null>(null);
  // Only a way of looking at the map: it is not saved, and the game never hears of it.
  const [farLandmark, setFarLandmark] = useState<string | null>(null);
  const [showAll, setShowAll] = useState(false);
  /** Where the map looked when the search screen was opened. Null while it is closed. */
  const [searchFrom, setSearchFrom] = useState<[number, number] | null>(null);
  const closeSearch = useCallback(() => setSearchFrom(null), []);
  const [found, setFound] = useState<Found | null>(null);
  // An effect, because the map only lets the view leave the player's land once all land is shown.
  useEffect(() => {
    if (found) mapRef.current?.focus(found.c, zoomFor(found), FLY_MS);
  }, [found]);
  const [rankOpen, setRankOpen] = useState(false);
  const [bus, setBus] = useState<Bus | null>(null);
  const [ride, setRide] = useState<RideView | null>(null);
  const [shopId, setShopId] = useState<number | null>(null);
  const [toast, setToast] = useState<string | null>(null);
  const toastTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    if (interior === null) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") mapRef.current?.leaveInterior();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [interior]);

  const say = useCallback((msg: string) => {
    setToast(msg);
    if (toastTimer.current) clearTimeout(toastTimer.current);
    toastTimer.current = setTimeout(() => setToast(null), 2200);
  }, []);

  const showTownFact = (i: number) => {
    const f = TOWN_FACTS[i];
    if (f) setStory({ title: f.title, era: f.era, fact: f.fact, fresh: true });
  };

  /** Only one sheet shows at a time. */
  const closeSheets = () => {
    setCitiesOpen(false);
    setSelected(null);
    setStory(null);
    setDayOpen(false);
    setTileId(null);
    setFarLandmark(null);
    setShopId(null);
    setRankOpen(false);
    setBus(null);
  };
  const onBusTap = (b: Bus) => {
    closeSheets();
    setBus(b);
  };
  const openTravel = () => {
    closeSheets();
    setCitiesOpen(true);
  };
  const openRank = () => {
    closeSheets();
    setRankOpen(true);
  };

  const onTileTap = (id: TileId) => {
    if (!game.offers.some((o) => o.info.id === id)) {
      const name = showAll && data.tiles.get(id)?.name;
      return say(`${name ? `${name}: you` : "You"} can only buy land next to your own`);
    }
    closeSheets();
    setTileId(id);
  };
  const offer = game.offers.find((o) => o.info.id === tileId);
  /** Every landmark opens its own card, because one piece of land can hold several. */
  const onFarLandmark = (id: string) => {
    closeSheets();
    setFarLandmark(id);
  };
  const farLm = landmarkById(farLandmark ?? undefined);
  const farTile = farLm && tileIdAt(farLm.at);
  const farOffer = game.offers.find((o) => o.info.id === farTile);
  const buyLand = (offer: TileOffer) => {
    if (!game.buyTile(offer.info.id)) return;
    setTileId(null);
    setFarLandmark(null);
    mapRef.current?.focus(tileCentre(offer.info.id), 16);
    const lines = linesOn(new Set([...game.tiles, offer.info.id]))
      .map((r) => r.no)
      .filter((no) => !linesOn(game.tiles).some((r) => r.no === no));
    say(
      lines.length
        ? `${offer.info.name} is yours, and ${lines.length === 1 ? "a new bus line reaches" : "new bus lines reach"} you: ${lines.join(", ")}`
        : `${offer.info.name} is yours: tap its plots to build`,
    );
  };
  // A new list only when a price or what is affordable changes, not on every tick of the till.
  const saleKey = game.offers.map((o) => (game.money >= o.price ? "1" : "0")).join("");
  const forSale = useMemo(
    () =>
      game.offers.map(({ info, price }, i) => ({
        id: info.id,
        label: `${info.name}\n${money(price)}`,
        affordable: saleKey[i] === "1",
      })),
    [game.offers, saleKey],
  );
  const isMine = (c: [number, number]) => {
    const t = tileIdAt(c);
    return t !== null && game.tiles.has(t);
  };
  const isOpen = (p: Plot) => isMine(p.c);

  const openSearch = () => {
    closeSheets();
    setSearchFrom(mapRef.current?.centre() ?? tileCentre(TUNING.startTiles[0] ?? "13_9"));
  };
  const goTo = (f: Found) => {
    closeSearch();
    if (!showAll && !isMine(f.c)) {
      setShowAll(true);
      say("Showing all land, because this place isn't on yours yet");
    }
    setFound({ ...f }); // a new object each time, so that choosing it again flies back to it
  };
  const toggleShowAll = () => {
    if (showAll && found && !isMine(found.c)) setFound(null);
    setShowAll(!showAll);
  };

  const shopPlot = shopId === null ? undefined : data.plotById.get(shopId);

  const onTap = (id: number) => {
    const p = data.plotById.get(id);
    if (!p) return;
    if (p.k === "landmark") {
      const lm = landmarkById(p.lm);
      if (game.built.has(id) && lm)
        setStory({ title: lm.name, era: lm.era, fact: lm.fact, fresh: false, ...photoOf(lm.id) });
      else {
        closeSheets();
        setSelected(id);
      }
      return;
    }
    if (game.built.has(id)) {
      if (canRun(p)) {
        closeSheets();
        setShopId(id);
      } else if (clubOf(p)) openTown("Football");
      else
        say(
          `${plotName(p)} · ${money(plotIncomePerDay(p) * (p.k === "home" ? game.people / Math.max(1, game.books.homes) : 1))} a day`,
        );
      return;
    }
    const r = game.build(id);
    if (!r.ok)
      return say(
        game.incomeDay > 0
          ? `You need ${money(r.need)} more. Your buildings are earning ${money(game.incomeDay)} a day`
          : `You need ${money(r.need)} more. Build a cheaper plot first to start earning rent`,
      );
    say(
      `${r.ids.length > 1 ? `${r.ids.length} plots built` : `${plotName(p)} built`} · −${money(r.spent)}`,
    );
    if (r.newTownFact !== null) {
      setSelected(null);
      showTownFact(r.newTownFact);
    }
  };

  const onHiddenTap = ({ house }: HiddenPlace) => {
    const fresh = !game.found.includes(house.id);
    const n = game.found.length + (fresh ? 1 : 0);
    closeSheets();
    game.findHidden(house.id);
    setStory({
      kicker: `${fresh ? "You found a hidden house" : "Hidden house"} · ${n} of ${HIDDEN_HOUSES.length}`,
      title: house.name,
      era: house.genre,
      fact:
        fresh && n === HIDDEN_HOUSES.length
          ? `${house.story} That was the last one: you have found them all.`
          : house.story,
      fresh,
    });
  };

  const selectedPlot = selected !== null ? data.plotById.get(selected) : undefined;
  const selectedLm = landmarkById(selectedPlot?.lm);

  const buildLandmark = () => {
    if (selected === null || !selectedLm) return;
    const r = game.build(selected);
    if (!r.ok) return;
    setSelected(null);
    setStory({
      title: selectedLm.name,
      era: selectedLm.era,
      fact: selectedLm.fact,
      fresh: true,
      ...photoOf(selectedLm.id),
    });
  };

  const canBuild = listOpen ? affordablePlots(game.openPlots, game.built, game.money) : [];
  const listed = canBuild.filter((p) => inList(listKind, p));
  const showOnMap = (p: Plot) => {
    setListOpen(false);
    mapRef.current?.focus(p.c);
    if (p.k === "landmark") onTap(p.id);
  };

  const landmarkPlots = LANDMARKS.map((lm) => ({
    lm,
    plot: data.plots.find((p) => p.lm === lm.id),
  }));
  const places = [...new Set(LANDMARKS.map((l) => l.place))];
  const landmarksBuilt = landmarkPlots.filter((x) => x.plot && game.built.has(x.plot.id)).length;
  const townUnlocked = TOWN_FACTS.filter((f) => game.builtCount >= f.at).length;
  const storiesFound = landmarksBuilt + townUnlocked;
  const storiesTotal = LANDMARKS.length + TOWN_FACTS.length;

  return (
    <main
      className="relative h-dvh overflow-hidden bg-background"
      data-riding={ride ? "" : undefined}
    >
      <CityMap
        ref={mapRef}
        data={data}
        built={game.built}
        tiles={game.tiles}
        showAll={showAll}
        forSale={forSale}
        buses={game.holdings.buses}
        trains={game.holdings.trains}
        taxis={game.holdings.taxis}
        lanes={game.lanes}
        litter={game.council.open ? Math.round(game.council.litter * 20) / 20 : 0}
        hidden={game.hidden}
        onHiddenTap={onHiddenTap}
        onTap={onTap}
        onTileTap={onTileTap}
        onFarLandmark={onFarLandmark}
        onRankTap={openRank}
        onBusTap={onBusTap}
        onRide={setRide}
        getClock={game.getClock}
        onInteriorChange={setInterior}
        found={insidePlot || ride ? null : found}
      />

      {ride && (
        <RideBar
          ride={ride}
          onAhead={() => mapRef.current?.lookAhead()}
          onLeave={() => mapRef.current?.ride(null)}
        />
      )}

      {insidePlot && (
        <div className="pointer-events-none absolute inset-x-0 bottom-24 z-20 p-3">
          <div className="panel pointer-events-auto mx-auto flex max-w-xl items-center justify-between gap-3 rounded-xl border-2 border-foreground bg-card px-3 py-2">
            <div className="min-w-0">
              <p className="truncate text-sm font-semibold">Inside {plotName(insidePlot)}</p>
              <p className="text-xs text-muted-foreground">
                Click the exit doors or press Esc to step back outside.
              </p>
            </div>
            <button
              onClick={() => mapRef.current?.leaveInterior()}
              className="game-btn shrink-0 bg-primary px-3 text-primary-foreground"
            >
              Leave
            </button>
          </div>
        </div>
      )}

      <header className="pointer-events-none absolute inset-x-0 top-0 z-10 p-3">
        <div className="panel pointer-events-auto mx-auto max-w-xl rounded-xl border-2 border-foreground bg-card px-3 py-2">
          <div className="flex items-baseline justify-between gap-2">
            <h1 className="font-display text-lg font-semibold leading-none">
              <button
                onClick={openTravel}
                aria-label={`Build ${CITY.name}. Travel to another city`}
                className="whitespace-nowrap"
              >
                Build {CITY.name}
              </button>
            </h1>
            <span className="flex items-center gap-2 whitespace-nowrap text-xs text-muted-foreground">
              <span>
                {game.builtCount}
                <span className="hidden min-[380px]:inline"> / {game.openPlots.length}</span>
                <span className="hidden min-[420px]:inline"> plots</span>
              </span>
              <button
                onClick={openTravel}
                className="flex items-center gap-1 font-semibold text-primary underline-offset-2 hover:underline"
              >
                <Plane className="size-4" /> Travel
              </button>
              <button
                onClick={() => setSavesOpen(true)}
                aria-label="Save and restore"
                className="flex items-center gap-1 font-semibold text-primary underline-offset-2 hover:underline"
              >
                <SaveIcon className="size-4" />
                <span className="hidden min-[420px]:inline">Save</span>
              </button>
              <button
                onClick={() => setRulesOpen(true)}
                aria-label="Rules"
                className="flex items-center gap-1 font-semibold text-primary underline-offset-2 hover:underline"
              >
                <CircleHelp className="size-4" />
                <span className="hidden min-[420px]:inline">Rules</span>
              </button>
            </span>
          </div>
          <dl className="mt-2 grid grid-cols-3 gap-2 text-sm font-semibold tabular-nums">
            <Stat
              icon={<Coins className="size-4 text-gold" />}
              label="Money"
              value={game.money < 1e7 ? money(game.money) : shortMoney(game.money)}
            />
            <Stat
              icon={<TrendingUp className="size-4 text-grass" />}
              label="Income"
              value={`${shortMoney(game.incomeDay)}/day`}
            />
            <Stat
              icon={<Users className="size-4 text-primary" />}
              label="People"
              value={game.people.toLocaleString("en-GB")}
            />
          </dl>
          <button
            onClick={() => {
              closeSheets();
              setDayOpen(true);
            }}
            aria-label="Day length"
            className="mt-2 flex w-full items-center justify-between gap-2 border-t border-border pt-2 text-xs font-semibold tabular-nums"
          >
            <span className="flex items-center gap-1.5">
              <PartIcon className="size-4 text-gold" />
              Day {dayNumber(game.clock)} · {clockLabel(game.clock)} · {part}
            </span>
            <span className="text-primary underline-offset-2 hover:underline">
              {game.dayMin} min day
            </span>
          </button>
        </div>
      </header>

      {game.builtCount === 0 && !selectedPlot && !story && !dayOpen && !offer && !farLm && (
        <p className="panel absolute inset-x-6 top-36 z-10 mx-auto max-w-sm rounded-lg border-2 border-foreground bg-accent px-3 py-2 text-center text-sm font-medium text-accent-foreground">
          {
            { brentwood: "The High Street", bratislava: "The Old Town", london: "The Strand" }[
              CITY.id
            ]
          }{" "}
          is yours. Tap a dashed plot to build on it, and every building pays you rent each day.
          Save up to run your own shops and to buy the land next door.
        </p>
      )}

      {toast && (
        <p
          role="status"
          className="absolute inset-x-0 bottom-36 z-40 mx-auto w-fit max-w-[90%] rounded-full bg-foreground px-4 py-2 text-sm font-medium text-background"
        >
          {toast}
        </p>
      )}

      <footer className="pointer-events-none absolute inset-x-0 bottom-0 z-10 p-3 pb-10">
        {!insidePlot && (
          <div className="mx-auto mb-2 flex max-w-xl justify-end gap-2">
            <div className="pointer-events-auto flex min-w-0 flex-1">
              <button
                onClick={openSearch}
                aria-label="Search streets and places"
                className="game-btn min-w-0 flex-1 bg-card px-3 text-card-foreground"
              >
                <SearchIcon className="size-4 shrink-0" />
                <span className="min-w-0 flex-1 truncate text-left">{found?.name ?? "Search"}</span>
              </button>
              {found && (
                <button
                  onClick={() => setFound(null)}
                  aria-label="Clear the search"
                  className="game-btn ml-2 shrink-0 bg-card px-3 text-card-foreground"
                >
                  <X className="size-4" />
                </button>
              )}
            </div>
            <button
              onClick={toggleShowAll}
              aria-pressed={showAll}
              className={`game-btn pointer-events-auto shrink-0 px-3 ${
                showAll ? "bg-foreground text-background" : "bg-card text-card-foreground"
              }`}
            >
              {showAll ? <EyeOff className="size-4" /> : <Eye className="size-4" />}
              {showAll ? "Show only my land" : "Show all land"}
            </button>
          </div>
        )}
        <div className="pointer-events-auto mx-auto flex max-w-xl gap-2">
          <button
            onClick={() => setBookOpen(true)}
            aria-label={`History book, ${storiesFound} of ${storiesTotal} stories`}
            className="game-btn shrink-0 bg-card px-3 text-card-foreground"
          >
            <BookOpen className="size-4" />
          </button>
          <button
            onClick={() => setListOpen(true)}
            className="game-btn flex-1 whitespace-nowrap bg-accent px-2 text-accent-foreground"
          >
            <ListChecks className="size-4" />
            Build
          </button>
          <button
            onClick={() => openTown(lastTownTab.current)}
            className="game-btn flex-1 whitespace-nowrap bg-card px-2 text-card-foreground"
          >
            <Vote className="size-4" />
            Town
          </button>
          <button
            onClick={() => setPortfolioOpen(true)}
            className="game-btn flex-1 whitespace-nowrap bg-primary px-2 text-primary-foreground"
          >
            <BriefcaseBusiness className="size-4" />
            Portfolio
          </button>
        </div>
        <button
          onClick={() => setCreditsOpen(true)}
          className="pointer-events-auto absolute bottom-1 left-1/2 -translate-x-1/2 whitespace-nowrap rounded-full bg-card/80 px-3 py-1.5 text-[11px] leading-none text-card-foreground"
        >
          © OpenStreetMap · Credits
        </button>
      </footer>

      {!story && selectedPlot && selectedLm && (
        <Sheet onClose={() => setSelected(null)}>
          <p className="text-xs font-semibold uppercase tracking-widest text-primary">
            Landmark · {selectedLm.era}
          </p>
          <h2 className="mt-1 font-display text-2xl font-semibold">{selectedLm.name}</h2>
          <PhotoFigure photo={PHOTOS[selectedLm.id]} alt={selectedLm.name} />
          <p className="mt-2 text-sm text-muted-foreground">
            Build it to unlock its story for your history book.
          </p>
          {game.money < selectedLm.cost && (
            <p className="mt-2 text-sm">
              {game.incomeDay > 0
                ? `Your buildings earn ${money(game.incomeDay)} a day. Build more homes and shops to get there faster.`
                : "Money comes from rent: build some homes and shops first and they will pay you every day."}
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

      {dayOpen && !story && !(selectedPlot && selectedLm) && (
        <Sheet onClose={() => setDayOpen(false)}>
          <p className="text-xs font-semibold uppercase tracking-widest text-primary">
            Day {dayNumber(game.clock)} · {clockLabel(game.clock)} · {part}
          </p>
          <h2 className="mt-1 font-display text-2xl font-semibold">Day and night</h2>
          <p className="mt-2 text-sm text-muted-foreground">
            Choose how many minutes one full day lasts. The sun rises at {SUNRISE_H}:00 and sets at{" "}
            {SUNSET_H}:00.
          </p>
          <div className="mt-3 flex items-center gap-2">
            <button
              onClick={() => game.setDayMin(game.dayMin - 1)}
              disabled={game.dayMin <= MIN_DAY_MIN}
              aria-label="Shorter day"
              className="game-btn bg-card px-3 disabled:opacity-50"
            >
              <Minus className="size-4" />
            </button>
            <label className="flex flex-1 items-center justify-center gap-2 rounded-lg border-2 border-foreground bg-background px-3 py-2 text-sm font-semibold">
              <input
                type="number"
                inputMode="numeric"
                min={MIN_DAY_MIN}
                max={MAX_DAY_MIN}
                value={game.dayMin}
                onChange={(e) => {
                  const n = Number(e.target.value);
                  if (e.target.value !== "" && Number.isFinite(n)) game.setDayMin(n);
                }}
                aria-label="Minutes per day"
                className="w-14 bg-transparent text-center text-lg tabular-nums outline-hidden"
              />
              minutes per day
            </label>
            <button
              onClick={() => game.setDayMin(game.dayMin + 1)}
              disabled={game.dayMin >= MAX_DAY_MIN}
              aria-label="Longer day"
              className="game-btn bg-card px-3 disabled:opacity-50"
            >
              <Plus className="size-4" />
            </button>
          </div>
          <div className="mt-3 flex flex-wrap gap-2">
            {DAY_PRESETS.map((m) => (
              <button
                key={m}
                onClick={() => game.setDayMin(m)}
                aria-pressed={game.dayMin === m}
                className={`rounded-full border-2 border-foreground px-3 py-1 text-xs font-semibold ${
                  game.dayMin === m
                    ? "bg-foreground text-background"
                    : "bg-card text-card-foreground"
                }`}
              >
                {m} min{m === DEFAULT_DAY_MIN ? " · standard" : ""}
              </button>
            ))}
          </div>
          <p className="mt-3 text-sm">
            Rent is paid by the day: your town earns {money(game.incomeDay)} a day, which is{" "}
            {money(game.incomeDay / game.dayMin)} a minute at this speed. A shorter day pays you
            sooner.
          </p>
        </Sheet>
      )}

      {story && (
        <Sheet onClose={() => setStory(null)}>
          <p className="text-xs font-semibold uppercase tracking-widest text-primary">
            {story.kicker ??
              `${story.fresh ? "Story unlocked" : "From your history book"} · ${story.era}`}
          </p>
          <h2 className="mt-1 font-display text-2xl font-semibold">{story.title}</h2>
          {story.kicker && <p className="mt-1 text-sm text-muted-foreground">{story.era}</p>}
          <PhotoFigure photo={story.photo} alt={story.title} />
          <p className="mt-3 leading-relaxed">{story.fact}</p>
          <button
            onClick={() => setStory(null)}
            className="game-btn mt-4 w-full bg-accent text-accent-foreground"
          >
            Keep building
          </button>
        </Sheet>
      )}

      {farLm && !story && (
        <FarLandmarkSheet
          landmark={farLm}
          land={farTile ? data.tiles.get(farTile)?.name : undefined}
          offer={farOffer}
          cash={game.money}
          onBuy={() => farOffer && buyLand(farOffer)}
          onLand={() => farTile && onTileTap(farTile)}
          onClose={() => setFarLandmark(null)}
        />
      )}

      {offer && (
        <TileSheet
          offer={offer}
          cash={game.money}
          onBuy={() => buyLand(offer)}
          onClose={() => setTileId(null)}
        />
      )}

      {bus && (
        <BusSheet
          bus={bus}
          onRide={() => {
            setBus(null);
            mapRef.current?.ride(bus);
          }}
          onClose={() => setBus(null)}
        />
      )}

      {rankOpen && <TaxiSheet game={game} say={say} onClose={() => setRankOpen(false)} />}

      {shopPlot && (
        <ShopSheet
          key={shopPlot.id}
          plot={shopPlot}
          name={plotName(shopPlot)}
          cash={game.money}
          trading={game.books.shops.find((x) => x.plot.id === shopPlot.id)}
          onTakeOver={(trade) => game.takeOverShop(shopPlot.id, trade)}
          onSet={(set) => game.setShop(shopPlot.id, set)}
          onRefit={() => game.refitShop(shopPlot.id)}
          onLetOut={() => game.letShopOut(shopPlot.id)}
          onClose={() => setShopId(null)}
        />
      )}

      {popUp && !story && (
        <Sheet onClose={() => setSeenNews(popUp.id)}>
          <p className="text-xs font-semibold uppercase tracking-widest text-primary">
            Town news · Day {popUp.day}
          </p>
          <h2 className="mt-1 font-display text-2xl font-semibold">{popUp.title}</h2>
          <p className="mt-2 text-sm">{popUp.text}</p>
          <button
            onClick={() => {
              setSeenNews(popUp.id);
              openTown(
                popUp.kind === "football"
                  ? "Football"
                  : popUp.kind === "election" ||
                      (popUp.kind !== "garbage" && game.council.electionDay !== null)
                    ? "Election"
                    : "Services",
              );
            }}
            className="game-btn mt-4 w-full bg-accent text-accent-foreground"
          >
            Open the Town screen
          </button>
        </Sheet>
      )}

      {townTab && (
        <Town
          game={game}
          data={data}
          tab={townTab}
          onTab={openTown}
          say={say}
          onShow={(c, zoom) => {
            setTownTab(null);
            mapRef.current?.focus(c, zoom);
          }}
          onClose={() => setTownTab(null)}
        />
      )}

      {portfolioOpen && (
        <Portfolio
          game={game}
          nameOf={plotName}
          say={say}
          onShop={(id) => {
            const p = data.plotById.get(id);
            setPortfolioOpen(false);
            closeSheets();
            setShopId(id);
            if (p) mapRef.current?.focus(p.c);
          }}
          onTile={(id) => {
            setPortfolioOpen(false);
            onTileTap(id);
            mapRef.current?.focus(tileCentre(id), 15.5);
          }}
          onRank={() => {
            setPortfolioOpen(false);
            openRank();
            mapRef.current?.focus(RANK_AT);
          }}
          onClose={() => setPortfolioOpen(false)}
        />
      )}

      {listOpen && (
        <div className="absolute inset-0 z-30 overflow-y-auto bg-background p-4">
          <div className="mx-auto max-w-xl pb-10">
            <div className="flex items-center justify-between">
              <h2 className="font-display text-3xl font-semibold">Build list</h2>
              <button
                onClick={() => setListOpen(false)}
                aria-label="Close"
                className="game-btn bg-card px-3"
              >
                <X className="size-4" />
              </button>
            </div>
            <p className="mt-1 text-sm text-muted-foreground">
              Everything you can afford right now with {money(game.money)}, best earners first.
            </p>
            <div className="mt-4 flex flex-wrap gap-2">
              {LIST_KEYS.map((k) => {
                const n = canBuild.filter((p) => inList(k, p)).length;
                return (
                  <button
                    key={k}
                    onClick={() => setListKind(k)}
                    aria-pressed={listKind === k}
                    className={`rounded-full border-2 border-foreground px-3 py-1 text-xs font-semibold ${
                      listKind === k
                        ? "bg-foreground text-background"
                        : "bg-card text-card-foreground"
                    } ${n === 0 ? "opacity-50" : ""}`}
                  >
                    {listLabel(k)} · {n}
                  </button>
                );
              })}
            </div>
            {listed.length === 0 ? (
              <p className="mt-6 rounded-lg border-2 border-foreground bg-card p-3 text-sm">
                Nothing here fits your budget yet.{" "}
                {game.incomeDay > 0
                  ? `Your buildings are earning ${money(game.incomeDay)} a day, so check back soon.`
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
                        {plotLabel(p)} · costs {money(plotCost(p))} · earns {CITY.currency}
                        {plotIncomePerDay(p).toFixed(1)}/day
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
                        <button
                          onClick={() => onTap(p.id)}
                          className="game-btn bg-primary px-3 text-primary-foreground"
                        >
                          <Hammer className="size-4" /> Build
                        </button>
                      )}
                    </div>
                  </li>
                ))}
              </ul>
            )}
            <p className="mt-4 text-xs text-muted-foreground">
              Photos from Wikimedia Commons, credited where shown. Logos provided by Logo.dev and
              belong to their brands.
            </p>
            {listed.length > LIST_LIMIT && (
              <p className="mt-3 text-xs text-muted-foreground">
                Showing the top {LIST_LIMIT} of {listed.length} plots you can afford.
              </p>
            )}
          </div>
        </div>
      )}

      {searchFrom && (
        <Search from={searchFrom} isOpen={isMine} onPick={goTo} onClose={closeSearch} />
      )}

      {account.other && !chooseLater && !savesOpen && (
        <Sheet onClose={() => setChooseLater(true)}>
          <TownChoice playing={game.save} other={account.other} />
        </Sheet>
      )}

      {savesOpen && <Saves playing={game.save} onClose={() => setSavesOpen(false)} />}

      {rulesOpen && (
        <div className="absolute inset-0 z-30 overflow-y-auto bg-background p-4">
          <div className="mx-auto max-w-xl pb-10">
            <div className="flex items-center justify-between">
              <h2 className="font-display text-3xl font-semibold">How to play</h2>
              <button
                onClick={() => setRulesOpen(false)}
                aria-label="Close"
                className="game-btn bg-card px-3"
              >
                <X className="size-4" />
              </button>
            </div>
            <button
              onClick={() => setCreditsOpen(true)}
              className="mt-1 py-2 text-sm font-semibold text-primary underline-offset-2 hover:underline"
            >
              Map and photo credits
            </button>
            <ol className="mt-2 space-y-3 text-sm leading-relaxed">
              <Rule title="1. Build on empty plots">
                You start on {CITY.startStreet} with {money(START_MONEY)}. The streets are real and
                every building is missing. Tap a dashed plot to build on it. Bigger plots cost more.
              </Rule>
              <Rule title="2. Buildings pay you rent">
                Every finished building pays you rent every game day, for ever, trickling in through
                the day and the night. The more you build, the faster your money grows.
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
                              ? `${money(10)} to ${money(300)}`
                              : `${CITY.currency}${COST_PER_M2[k].toFixed(2)} per m²${CITY.countStoreys && k === "home" ? ", more for tall blocks" : ""}`}
                        </td>
                        <td className="py-1">{paybackDays(k).toFixed(1)} days</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                <p className="mt-2">Homes also bring people to your town.</p>
              </Rule>
              <Rule title="4. Run your own shops">
                Tap a shop you have built to buy the business from its tenant. You then keep the
                profit instead of the rent. Set the prices, hire staff and refit the shop to sell
                more. Every kind of shop has its own customers, so try different prices. Shoppers
                come from homes, buses and trains, and too many shops have to share them. Car repair
                garages work the same way: hire mechanics, and more residents bring more cars. Car
                dealerships sell few cars, each for a small profit on a big price, so hire only as
                many salespeople as there are buyers. Petrol stations serve many drivers and earn a
                little on each. Waste and recycling companies collect contracts from homes and
                businesses, and every one you build also gives the council a free garbage team.
              </Rule>
              <Rule title="5. Buy land to open up the map">
                The rest of the map is hidden. Tiles next to your land show their price: buy one to
                see its streets and build there. Each tile you buy makes the next one dearer. Tap
                Show all land to look round the whole map, with its buildings finished, without
                buying it. Tap Search to go straight to any street, town, shop, pub or landmark.
              </Rule>
              <Rule title="6. Buses, trains and taxis">
                {CITY.id === "bratislava" &&
                  "The city's own trams, trolleybuses and buses run on your land from the start. "}
                Tap a bus, trolleybus or tram to ride along in the driver's seat. When your
                portfolio is worth {money(TUNING.bus.unlockWorth)} you can buy buses for the real
                bus lines that call on your land, and opening more of the map brings more of them.
                They earn more the more of their stops are on your land. Trains unlock at{" "}
                {money(TUNING.train.unlockWorth)}, once you have built the station. On the station's
                tile you can also buy the taxi rank for {money(TAXI.rank)}. It earns money once you
                have bought cars and hired a driver for each.
              </Rule>
              <Rule title="7. Look after your people">
                At {COUNCIL.opensAt} people your town gets a council. Collect council tax and hire
                schools, police, ambulances, firefighters and garbage collectors on the Town screen.
                Garbage that nobody is paid to collect piles up and stinks; building a recycling
                centre or buying a waste company also puts a free garbage team on the road. You can
                also build cycle lanes there, which raise the town score for good. A town with a
                good score fills its homes, which brings more rent, tax, shoppers and football fans.
                In a badly run town people move away.
              </Rule>
              <Rule title="8. Vote">
                At {COUNCIL.electionsAt.toLocaleString("en-GB")} people the town holds an election
                every {COUNCIL.termDays} days. Back a party whose programme suits your town. Its
                policies then apply, and keeping its pledge wins trust.
              </Rule>
              <Rule title="9. Football clubs">
                Build a real club's ground, then buy the club on the Town screen. Appoint a manager
                and sign better players before the next match. The top {FOOTBALL.promoted} go up at
                the end of a season and the last {FOOTBALL.relegated} go down, from the local
                leagues to the {leagueName(1)}.
              </Rule>
              <Rule title="10. Landmarks unlock history">
                Stars mark {LANDMARKS.length} real landmarks, {LANDMARKS_REACH[CITY.id]}. Each has
                its own price, and building one unlocks its story in your History book. A white star
                with a dashed edge stands on land you can buy.
              </Rule>
              <Rule title="11. The town has stories too">
                More stories unlock when you have built {TOWN_FACTS.map((f) => f.at).join(", ")}{" "}
                plots.
              </Rule>
              <Rule title="12. Hire a bigger crew">
                Hire one from your Portfolio. A bigger crew builds several plots of the same type
                within {CREW_REACH_M} m from one tap, as far as your money goes. Crew sizes are{" "}
                {CREW_SIZES.join(", ")} and the upgrades cost{" "}
                {CREW_UPGRADE_COSTS.map(money).join(", ")}.
              </Rule>
              <Rule title="13. Day and night">
                A full day lasts {game.dayMin} {game.dayMin === 1 ? "minute" : "minutes"}; tap the
                clock at the top to choose between {MIN_DAY_MIN} and {MAX_DAY_MIN}. Rent is counted
                per day, so a shorter day pays you sooner. The sun rises at {SUNRISE_H}:00 and sets
                at {SUNSET_H}:00. Roads are busiest at 8:00 and 17:00 and almost empty at night,
                when the street lamps and the windows of your buildings light up.
              </Rule>
              <Rule title="14. Not sure what to build?">
                Open the Build list. It only shows plots you can afford right now, with the best
                earners at the top.
              </Rule>
              <Rule title="15. Travel to another city">
                Tap Travel at the top to fly to{" "}
                {CITIES.filter((c) => c.id !== CITY.id)
                  .map((c) => c.name)
                  .join(" or ")}
                . Each city is a game of its own with its own money, and this one waits for you just
                as you leave it.
              </Rule>
              <Rule title="16. Save and restore">
                Your town is saved in this browser as you play. Tap Save at the top to keep a copy
                you can go back to, or to take your towns to another phone or computer.
              </Rule>
            </ol>
            <button
              onClick={() => setRulesOpen(false)}
              className="game-btn mt-4 w-full bg-accent text-accent-foreground"
            >
              Start building
            </button>
          </div>
        </div>
      )}

      {citiesOpen && (
        <Sheet onClose={() => setCitiesOpen(false)}>
          <h2 className="font-display text-2xl font-semibold">Travel to another city</h2>
          <p className="mt-1 text-sm text-muted-foreground">
            Each city is a game of its own, and stays saved while you play the other.
          </p>
          <ul className="mt-3 space-y-2">
            {CITIES.map((c) => (
              <li key={c.id}>
                <button
                  onClick={() => (c.id === CITY.id ? setCitiesOpen(false) : onTravel(c))}
                  aria-current={c.id === CITY.id}
                  className={`w-full rounded-lg border-2 border-foreground p-3 text-left ${
                    c.id === CITY.id ? "bg-accent text-accent-foreground" : "bg-card"
                  }`}
                >
                  <span className="flex items-baseline justify-between gap-3">
                    <span className="font-display text-lg font-semibold">{c.name}</span>
                    <span className="text-xs">{c.id === CITY.id ? "You are here" : c.country}</span>
                  </span>
                  <span className="mt-1 block text-sm">{c.blurb}</span>
                  {c.id !== CITY.id && (
                    <span className="mt-2 flex items-center gap-1.5 text-sm font-semibold text-primary">
                      <Plane className="size-4 shrink-0" />
                      Fly from {CITY.airport.name} to {c.airport.name}
                    </span>
                  )}
                </button>
              </li>
            ))}
          </ul>
        </Sheet>
      )}

      {creditsOpen && (
        <div className="absolute inset-0 z-30 overflow-y-auto bg-background p-4">
          <div className="mx-auto max-w-xl pb-10">
            <div className="flex items-center justify-between">
              <h2 className="font-display text-3xl font-semibold">Credits</h2>
              <button
                onClick={() => setCreditsOpen(false)}
                aria-label="Close"
                className="game-btn bg-card px-3"
              >
                <X className="size-4" />
              </button>
            </div>
            <h3 className="mt-4 font-display text-xl font-semibold">Map</h3>
            <p className="mt-1 text-sm [&_a]:text-primary [&_a]:underline">
              Streets and building outlines ©{" "}
              <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">
                OpenStreetMap contributors
              </a>
              , and beyond the old town from{" "}
              <a href="https://docs.overturemaps.org/attribution/" target="_blank" rel="noreferrer">
                Overture Maps Foundation
              </a>
              , with building outlines by Microsoft, all under the Open Database License. Some shop
              and business names come from Overture Maps, Meta, Microsoft, Foursquare and
              AllThePlaces.
            </p>
            <h3 className="mt-6 font-display text-xl font-semibold">3D models</h3>
            <ul className="mt-2 divide-y divide-border text-sm leading-relaxed [&_a]:text-primary [&_a]:underline">
              {MODEL_CREDITS.map((credit) => (
                <li key={credit} className="py-2" dangerouslySetInnerHTML={{ __html: credit }} />
              ))}
            </ul>
          </div>
        </div>
      )}

      {bookOpen && (
        <div className="absolute inset-0 z-30 overflow-y-auto bg-background p-4">
          <div className="mx-auto max-w-xl pb-10">
            <div className="flex items-center justify-between">
              <h2 className="font-display text-3xl font-semibold">History book</h2>
              <button
                onClick={() => setBookOpen(false)}
                aria-label="Close"
                className="game-btn bg-card px-3"
              >
                <X className="size-4" />
              </button>
            </div>
            <p className="mt-1 text-sm text-muted-foreground">
              {storiesFound} of {storiesTotal} stories found
            </p>

            {places.map((place) => {
              const here = landmarkPlots.filter((x) => x.lm.place === place);
              const found = here.filter((x) => x.plot && game.built.has(x.plot.id)).length;
              return (
                <section key={place}>
                  <h3 className="mt-6 flex items-baseline justify-between gap-3 font-display text-xl font-semibold">
                    {place}
                    <span className="font-sans text-xs font-normal text-muted-foreground">
                      {found} of {here.length} found
                    </span>
                  </h3>
                  <ul className="mt-2 space-y-2">
                    {here.map(({ lm, plot }) => {
                      const done = !!plot && game.built.has(plot.id);
                      return (
                        <li
                          key={lm.id}
                          className="rounded-lg border-2 border-foreground bg-card p-3"
                        >
                          <div className="flex items-start justify-between gap-3">
                            <div>
                              <p className="font-semibold">{lm.name}</p>
                              <p className="text-xs text-muted-foreground">
                                {done
                                  ? lm.era
                                  : plot && isOpen(plot)
                                    ? `Not built yet · ${money(lm.cost)}`
                                    : "On land you have not bought yet"}
                              </p>
                            </div>
                            {plot && isOpen(plot) && (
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
                </section>
              );
            })}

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

            {game.found.length > 0 && (
              <section>
                <h3 className="mt-6 flex items-baseline justify-between gap-3 font-display text-xl font-semibold">
                  Hidden houses
                  <span className="font-sans text-xs font-normal text-muted-foreground">
                    {game.found.length} of {HIDDEN_HOUSES.length} found
                  </span>
                </h3>
                <ul className="mt-2 space-y-2">
                  {game.hidden.map(({ house, at }) => {
                    const done = game.found.includes(house.id);
                    const tile = tileIdAt(at);
                    const reachable = showAll || (tile !== null && game.tiles.has(tile));
                    return (
                      <li
                        key={house.id}
                        className="rounded-lg border-2 border-foreground bg-card p-3"
                      >
                        <div className="flex items-start justify-between gap-3">
                          <div>
                            <p className="font-semibold">{done ? house.name : "Still hidden"}</p>
                            <p className="text-xs text-muted-foreground">{house.genre}</p>
                          </div>
                          {done && reachable && (
                            <button
                              onClick={() => {
                                setBookOpen(false);
                                mapRef.current?.focus(at);
                              }}
                              className="flex shrink-0 items-center gap-1 text-sm font-semibold text-primary underline-offset-2 hover:underline"
                            >
                              <MapPin className="size-4" /> Show
                            </button>
                          )}
                        </div>
                        {done && <p className="mt-2 text-sm leading-relaxed">{house.story}</p>}
                      </li>
                    );
                  })}
                </ul>
              </section>
            )}

            <button
              onClick={() => {
                if (
                  !window.confirm(
                    "Clear the whole town and start again? A copy of it is kept under Save.",
                  )
                )
                  return;
                if (
                  !keepBeforeReset(game.save) &&
                  !window.confirm(
                    "This browser has no room to keep a copy of your town. Start again without one?",
                  )
                )
                  return;
                game.reset();
                setSeenNews(0);
                setBookOpen(false);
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
  const box =
    "grid size-12 shrink-0 place-items-center overflow-hidden rounded-md border-2 border-foreground bg-background";
  if (photo && !failed)
    return (
      <a
        href={photo.page}
        target="_blank"
        rel="noreferrer"
        title={`Photo: ${photo.credit}`}
        className={box}
      >
        <img
          src={photo.url}
          alt=""
          loading="lazy"
          onError={() => setFailed(true)}
          className="size-full object-cover"
        />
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
  const Icon = plot.garage
    ? Wrench
    : plot.dealer
      ? Car
      : plot.fuel
        ? Fuel
        : plot.boat
          ? Ship
          : plot.drive
            ? Sandwich
            : plot.bakery
              ? Croissant
              : plot.waste
                ? Recycle
                : KIND_ICON[plot.k];
  return (
    <span className={box}>
      <Icon className="size-5 text-muted-foreground" />
    </span>
  );
}
