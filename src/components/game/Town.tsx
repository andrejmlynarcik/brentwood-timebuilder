// The town as a place to live: how attractive it is, council tax, public services, football clubs
// and elections.
import { Bike, Flame, GraduationCap, Shield, Siren, Trash2, Trophy, X } from "lucide-react";
import { useMemo, useState, type ReactNode } from "react";
import {
  COUNCIL,
  PARTIES,
  SERVICES,
  SERVICE_IDS,
  canPay,
  fullness,
  polls,
  programme,
  smellOf,
  type Effects,
  type Policy,
  type ServiceId,
} from "@/game/council";
import { CYCLING, laneOffers } from "@/game/cycling";
import type { CityData } from "@/game/data";
import { CLUBS, FOOTBALL, clubOf, groundUpgrade, squadUpgrade, winChance } from "@/game/football";
import { tileCentre, tileIdAt } from "@/game/grid";
import type { Plot } from "@/game/rules";
import type { GameState } from "@/game/useGame";
import Row from "./Row";
import { Line, Stepper, money } from "./parts";

export const TOWN_TABS = ["People", "Services", "Football", "Election"] as const;
export type TownTab = (typeof TOWN_TABS)[number];

interface Props {
  game: GameState;
  data: CityData;
  tab: TownTab;
  onTab: (t: TownTab) => void;
  onShow: (c: Plot["c"], zoom?: number) => void;
  say: (msg: string) => void;
  onClose: () => void;
}

const SERVICE_ICON: Record<ServiceId, typeof Shield> = {
  school: GraduationCap,
  police: Shield,
  ambulance: Siren,
  fire: Flame,
  garbage: Trash2,
};
const whole = (n: number) => Math.round(n).toLocaleString("en-GB");
const percent = (n: number) => `${Math.floor(n * 100 + 1e-6)}%`;
const signed = (n: number) => {
  const r = Math.round(n);
  return r > 0 ? `+${r}` : r < 0 ? `−${-r}` : "0";
};
const EFFECT_LABEL: Record<Exclude<keyof Effects, "appeal">, string> = {
  rent: "rent",
  shoppers: "shoppers",
  services: "cost of services",
  fares: "bus and train income",
};
const effectText = (p: Policy) =>
  [
    p.appeal ? `${signed(p.appeal)} town score` : "",
    ...(Object.keys(EFFECT_LABEL) as (keyof typeof EFFECT_LABEL)[]).map((k) =>
      p[k] ? `${signed((p[k] ?? 0) * 100)}% ${EFFECT_LABEL[k]}` : "",
    ),
  ]
    .filter(Boolean)
    .join(", ");

export default function Town({ game, data, tab, onTab, onShow, say, onClose }: Props) {
  return (
    <div className="absolute inset-0 z-30 overflow-y-auto bg-background p-4">
      <div className="mx-auto max-w-xl pb-10">
        <div className="flex items-center justify-between">
          <h2 className="font-display text-3xl font-semibold">Town</h2>
          <button onClick={onClose} aria-label="Close" className="game-btn bg-card px-3">
            <X className="size-4" />
          </button>
        </div>
        <p className="mt-1 text-sm text-muted-foreground tabular-nums">
          {whole(game.people)} people live here
          {game.council.open && ` · town score ${Math.round(game.books.appeal.total)} of 100`}
        </p>
        <div role="tablist" className="mt-4 grid grid-cols-4 gap-1">
          {TOWN_TABS.map((t) => (
            <button
              key={t}
              role="tab"
              aria-selected={tab === t}
              onClick={() => onTab(t)}
              className={`min-h-11 rounded-lg border-2 border-foreground text-sm font-semibold ${
                tab === t ? "bg-foreground text-background" : "bg-card text-card-foreground"
              }`}
            >
              {t}
            </button>
          ))}
        </div>
        {tab === "People" && <People game={game} />}
        {tab === "Services" && <Services game={game} data={data} onShow={onShow} say={say} />}
        {tab === "Football" && <Football game={game} onShow={onShow} say={say} />}
        {tab === "Election" && <Election game={game} say={say} />}
      </div>
    </div>
  );
}

function Note({ children }: { children: ReactNode }) {
  return (
    <p className="mt-4 rounded-lg border-2 border-foreground bg-card p-3 text-sm">{children}</p>
  );
}

const Closed = () => (
  <Note>
    Your town gets a council when {COUNCIL.opensAt} people live in it. You can then collect council
    tax and pay for schools, police, ambulances, firefighters and garbage collectors. Build homes to
    bring people in.
  </Note>
);

function People({ game }: { game: GameState }) {
  const { books, council, news } = game;
  const goal = books.homes * fullness(books.appeal.total);
  const gap = goal - books.people;
  const { step, max } = COUNCIL.tax;
  return (
    <>
      {!council.open ? (
        <Closed />
      ) : (
        <>
          <p className="mt-4 text-sm">
            {Math.abs(gap) < Math.max(3, books.people * 0.01)
              ? "The number of people is steady."
              : gap > 0
                ? `People are moving in: at this score your homes would fill up to ${whole(goal)}.`
                : `People are leaving: at this score only ${whole(goal)} would stay.`}{" "}
            Fuller homes pay more rent, more council tax and send more shoppers to your shops.
          </p>
          <div className="mt-4 flex items-center justify-between gap-3">
            <div>
              <p className="font-semibold">Council tax</p>
              <p className="text-xs text-muted-foreground">
                Each person, each day. Brings in {money(books.tax)}
              </p>
            </div>
            <Stepper
              value={`£${council.tax}`}
              less="Lower council tax"
              more="Raise council tax"
              onLess={council.tax > 0 ? () => game.setTax(council.tax - step) : null}
              onMore={council.tax < max ? () => game.setTax(council.tax + step) : null}
            />
          </div>
          <h3 className="mt-6 font-display text-xl font-semibold">Town score</h3>
          <dl className="mt-1">
            {books.appeal.parts.map((p) => (
              <Line key={p.label} label={p.label} value={signed(p.points)} />
            ))}
            <Line label="Total" value={`${Math.round(books.appeal.total)} of 100`} strong />
          </dl>
        </>
      )}
      {news.length > 0 && (
        <>
          <h3 className="mt-6 font-display text-xl font-semibold">Town news</h3>
          <ul className="mt-2 space-y-2">
            {news.map((n) => (
              <li key={n.id} className="rounded-lg border-2 border-foreground bg-card p-3">
                <p className="text-xs text-muted-foreground">Day {n.day}</p>
                <p className="font-semibold">{n.title}</p>
                <p className="mt-1 text-sm">{n.text}</p>
              </li>
            ))}
          </ul>
        </>
      )}
    </>
  );
}

type ServicesProps = Pick<Props, "game" | "data" | "onShow" | "say">;
function Services(props: ServicesProps) {
  const { game } = props;
  const { books, council } = game;
  if (!council.open) return <Closed />;
  const left = books.tax - books.serviceCost;
  return (
    <>
      <dl className="mt-4">
        <Line label="Council tax" value={money(books.tax)} />
        <Line label="Public services" value={money(-books.serviceCost)} />
        <Line label={left >= 0 ? "Left for you" : "You pay the rest"} value={money(left)} strong />
      </dl>
      <ul className="mt-4 space-y-2">
        {SERVICE_IDS.map((id) => {
          const s = SERVICES[id];
          const r = books.services[id];
          const Icon = SERVICE_ICON[id];
          const hired = council.teams[id];
          return (
            <li key={id} className="rounded-lg border-2 border-foreground bg-card p-3">
              <div className="flex items-center gap-3">
                <Icon className="size-5 shrink-0 text-primary" />
                <div className="min-w-0 flex-1">
                  <p className="font-semibold">{s.label}</p>
                  <p className="text-xs text-muted-foreground tabular-nums">
                    Reach {percent(r.served)} of residents
                  </p>
                </div>
                <Stepper
                  value={whole(r.teams)}
                  less={`Fewer: ${s.label}`}
                  more={`More: ${s.label}`}
                  onLess={hired > 0 ? () => game.hire(id, hired - 1) : null}
                  onMore={r.served < 1 ? () => game.hire(id, hired + 1) : null}
                />
              </div>
              <div className="mt-2 h-2 overflow-hidden rounded-full border border-foreground bg-background">
                <div className="h-full bg-primary" style={{ width: percent(r.served) }} />
              </div>
              <p className="mt-2 text-xs text-muted-foreground tabular-nums">
                Each {s.team} looks after {whole(s.serves)} people for {money(s.cost)} a day.
                {r.free > 0 && ` ${r.free} free from buildings you built.`}
              </p>
              {id === "garbage" && <Streets game={game} />}
              {r.served < 1 && (
                <button
                  onClick={() =>
                    game.hire(id, Math.max(0, Math.ceil(books.people / s.serves) - r.free))
                  }
                  className="mt-1 min-h-11 text-sm font-semibold text-primary underline-offset-2 hover:underline"
                >
                  Hire enough for everyone
                </button>
              )}
            </li>
          );
        })}
      </ul>
      <p className="mt-3 text-xs text-muted-foreground">
        Schools, surgeries, hospitals, council depots, fire, police and ambulance stations you build
        on the map each give one free team.
      </p>
      <CycleLanes {...props} />
    </>
  );
}

const AREAS_SHOWN = 6;
const kilometres = (m: number) => `${(m / 1000).toFixed(1)} km`;

/** Cycle lanes, built one piece of land at a time. */
function CycleLanes({ game, data, onShow, say }: ServicesProps) {
  const { lanes, tiles, books, money: cash } = game;
  const [all, setAll] = useState(false);
  const { homesOn } = books;
  const offers = useMemo(
    () => laneOffers(data, tiles, lanes, homesOn),
    [data, tiles, lanes, homesOn],
  );
  const total = offers.reduce((n, o) => n + o.price, 0);
  const nameOf = (id: string) => data.tiles.get(id)?.name ?? "This land";
  const build = (ids: string[], where: string) => {
    if (game.buildLanes(ids)) say(`Cycle lanes built: ${where}`);
  };
  return (
    <section className="mt-6">
      <h3 className="flex items-center gap-2 font-display text-xl font-semibold">
        <Bike className="size-5 text-primary" /> Cycle lanes
      </h3>
      <p className="mt-1 text-sm">
        Lanes along your streets make people happier with the town. You pay once, and they add up to{" "}
        {CYCLING.points} points to the town score when everyone lives near one.
      </p>
      <p className="mt-2 text-xs text-muted-foreground tabular-nums">
        Reach {percent(books.cycling)} of residents · {signed(CYCLING.points * books.cycling)} town
        score
      </p>
      <div className="mt-1 h-2 overflow-hidden rounded-full border border-foreground bg-background">
        <div className="h-full bg-primary" style={{ width: percent(books.cycling) }} />
      </div>
      {offers.length === 0 ? (
        <p className="mt-3 text-sm">All your land has cycle lanes. Buy more land to extend them.</p>
      ) : (
        <>
          <ul className="mt-3 space-y-2">
            {offers.slice(0, all ? undefined : AREAS_SHOWN).map((o) => (
              <li
                key={o.id}
                className="flex items-center gap-3 rounded-lg border-2 border-foreground bg-card p-3"
              >
                <div className="min-w-0 flex-1">
                  <p className="font-semibold leading-tight">{nameOf(o.id)}</p>
                  <p className="text-xs text-muted-foreground tabular-nums">
                    {data.tiles.get(o.id)?.area} · {kilometres(o.metres)}
                    <br />
                    Homes for {whole(o.people)} people
                  </p>
                </div>
                <button
                  onClick={() => onShow(tileCentre(o.id), 16)}
                  aria-label={`Show ${nameOf(o.id)}`}
                  className="min-h-11 text-sm font-semibold text-primary underline-offset-2 hover:underline"
                >
                  Show
                </button>
                <button
                  onClick={() => build([o.id], nameOf(o.id))}
                  disabled={cash < o.price}
                  aria-label={`Build cycle lanes: ${nameOf(o.id)}`}
                  className="game-btn shrink-0 bg-primary px-3 text-primary-foreground disabled:opacity-50"
                >
                  {money(o.price)}
                </button>
              </li>
            ))}
          </ul>
          {offers.length > AREAS_SHOWN && (
            <button
              onClick={() => setAll(!all)}
              className="mt-1 min-h-11 text-sm font-semibold text-primary underline-offset-2 hover:underline"
            >
              {all ? "Show fewer" : `Show all ${whole(offers.length)}`}
            </button>
          )}
          {offers.length > 1 && (
            <button
              onClick={() =>
                build(
                  offers.map((o) => o.id),
                  "all your land",
                )
              }
              disabled={cash < total}
              className="game-btn mt-2 w-full bg-accent text-accent-foreground disabled:opacity-50"
            >
              Build on all your land for {money(total)}
            </button>
          )}
        </>
      )}
    </section>
  );
}

/** How clean the streets are, and what the smell costs. */
function Streets({ game }: { game: GameState }) {
  const { council, books, money: cash } = game;
  const smell = smellOf(council);
  const { smellPoints, smellShoppers } = COUNCIL.garbage;
  const unpaid = books.services.garbage.cost > 0 && !canPay(cash, books.incomeDay);
  return (
    <p className={`mt-2 text-sm ${smell > 0 || unpaid ? "font-semibold text-primary" : ""}`}>
      {unpaid && "You have no money left, so the collectors have stopped work. "}
      {smell > 0
        ? `Garbage lies in ${percent(council.litter)} of the streets and it stinks: ${signed(-smellPoints * smell)} town score, ${signed(-smellShoppers * smell * 100)}% shoppers.`
        : council.litter >= 0.01
          ? `Garbage lies in ${percent(council.litter)} of the streets, but it does not smell.`
          : "The streets are clean."}
    </p>
  );
}

function Football({ game, onShow, say }: { game: GameState } & Pick<Props, "onShow" | "say">) {
  const { books } = game;
  return (
    <>
      <p className="mt-4 text-sm">
        Buy a club to earn from its fans. It plays one match a day, and {FOOTBALL.season} matches
        make a season. Climbing the divisions brings bigger crowds and a better town score.
      </p>
      <ul className="mt-4 space-y-2">
        {CLUBS.map(({ name, area, tile }) => {
          const mine = books.clubs.find((c) => c.club.name === name);
          if (mine) {
            const { club } = mine;
            const squad = squadUpgrade(club);
            const ground = groundUpgrade(club);
            const seats = FOOTBALL.grounds[club.ground]?.seats ?? 0;
            return (
              <li key={name} className="rounded-lg border-2 border-foreground bg-card p-3">
                <div className="flex items-center gap-3">
                  <Trophy className="size-5 shrink-0 text-primary" />
                  <div className="min-w-0 flex-1">
                    <p className="truncate font-semibold">{name}</p>
                    <p className="text-xs text-muted-foreground tabular-nums">
                      Division {club.division} · {club.points} points from {club.played} matches
                      {club.last && ` · ${club.last}`}
                    </p>
                  </div>
                </div>
                <dl className="mt-2">
                  <Line label={`${whole(mine.crowd)} fans a match`} value={money(mine.gate)} />
                  <Line label="Players' wages" value={money(-mine.wages)} />
                  <Line label="Profit" value={`${money(mine.profit)}/day`} strong />
                </dl>
                <p className="mt-1 text-sm text-muted-foreground">
                  {mine.fans > seats
                    ? `${whole(mine.fans - seats)} fans cannot get in. The ground holds ${whole(seats)}.`
                    : `The ground holds ${whole(seats)}. More residents mean more fans.`}{" "}
                  Chance of winning: {percent(winChance(club))}.
                </p>
                <div className="mt-3 flex gap-2">
                  <button
                    onClick={() => game.improveClub(name, "squad")}
                    disabled={squad === null || game.money < squad}
                    className="game-btn flex-1 bg-primary px-2 text-primary-foreground disabled:opacity-50"
                  >
                    {squad === null ? "Best squad" : `Players ${money(squad)}`}
                  </button>
                  <button
                    onClick={() => game.improveClub(name, "ground")}
                    disabled={ground === null || game.money < ground}
                    className="game-btn flex-1 bg-card px-2 disabled:opacity-50"
                  >
                    {ground === null ? "Biggest ground" : `Stands ${money(ground)}`}
                  </button>
                </div>
              </li>
            );
          }
          const plots = game.openPlots.filter((p) => clubOf(p) === name);
          const built = plots.some((p) => game.built.has(p.id));
          const plot = plots[0];
          const reached = game.tiles.has(tile) || plot !== undefined;
          const row = { icon: <Trophy className="size-5" />, title: name };
          if (!reached || !plot)
            return (
              <Row
                key={name}
                {...row}
                detail={`Its ground is on land you do not own yet, in ${area}`}
                action={money(FOOTBALL.price)}
                disabled
                onAction={() => {}}
              />
            );
          return built ? (
            <Row
              key={name}
              {...row}
              detail={`Division ${FOOTBALL.divisions}, in ${area}`}
              action={money(FOOTBALL.price)}
              disabled={game.money < FOOTBALL.price}
              onAction={() => game.buyClub(name) && say(`${name} is yours`)}
            />
          ) : (
            <Row
              key={name}
              {...row}
              detail="Build its ground on the map first"
              action="Show"
              onAction={() => plot.c && tileIdAt(plot.c) && onShow(plot.c)}
            />
          );
        })}
      </ul>
    </>
  );
}

function Election({ game, say }: { game: GameState; say: (msg: string) => void }) {
  const { council, books } = game;
  const share = polls(council, books.standing);
  const ruling = council.ruling;
  const inForce = ruling && programme(council.seed, ruling.election, ruling.party);
  const left = council.electionDay === null ? null : council.electionDay - Math.floor(game.clock);
  return (
    <>
      {ruling && inForce && (
        <section className="mt-4 rounded-lg border-2 border-foreground bg-accent p-3 text-accent-foreground">
          <p className="text-xs font-semibold uppercase tracking-widest">In charge now</p>
          <h3 className="font-display text-xl font-semibold">{PARTIES[ruling.party]?.name}</h3>
          <Programme plan={inForce} />
          <p className="mt-2 text-sm font-semibold">
            Pledge {inForce.pledge.kept(books.standing) ? "on track" : "not met yet"}. It is judged
            on election day.
          </p>
        </section>
      )}
      {left === null ? (
        <Note>
          Elections start when {whole(COUNCIL.electionsAt)} people live in your town. Parties then
          offer their programmes, and the winner&apos;s policies change how your town does.
        </Note>
      ) : (
        <>
          <p className="mt-4 text-sm">
            {left <= 1 ? "The vote is at midnight." : `The vote is in ${left} days.`} Back one
            party: your support moves the polls, and a donation moves them further. The
            winner&apos;s programme then applies for {COUNCIL.termDays} days.
          </p>
          <ul className="mt-4 space-y-3">
            {PARTIES.map((party, i) => {
              const backed = council.backing === i;
              return (
                <li
                  key={party.name}
                  className={`rounded-lg border-2 bg-card p-3 ${backed ? "border-primary" : "border-foreground"}`}
                >
                  <div className="flex items-baseline justify-between gap-3">
                    <h3 className="font-display text-lg font-semibold">{party.name}</h3>
                    <span className="text-sm font-semibold tabular-nums">
                      {percent(share[i] ?? 0)}
                    </span>
                  </div>
                  <div className="mt-1 h-2 overflow-hidden rounded-full border border-foreground bg-background">
                    <div
                      className="h-full"
                      style={{ width: percent(share[i] ?? 0), background: party.colour }}
                    />
                  </div>
                  <p className="mt-2 text-xs text-muted-foreground">{party.slogan}</p>
                  <Programme plan={programme(council.seed, council.election, i)} />
                  <button
                    onClick={() => {
                      if (!backed) {
                        game.backParty(i);
                        say(`You back the ${party.name}`);
                      } else if (game.donate()) say(`Donated ${money(game.donationCost)}`);
                    }}
                    disabled={
                      backed &&
                      (council.donations >= COUNCIL.maxDonations || game.money < game.donationCost)
                    }
                    className={`game-btn mt-3 w-full disabled:opacity-50 ${
                      backed
                        ? "bg-accent text-accent-foreground"
                        : "bg-primary text-primary-foreground"
                    }`}
                  >
                    {!backed
                      ? "Vote for this party"
                      : council.donations >= COUNCIL.maxDonations
                        ? "Your vote · fully funded"
                        : `Your vote · donate ${money(game.donationCost)}`}
                  </button>
                </li>
              );
            })}
          </ul>
          <p className="mt-3 text-xs text-muted-foreground">All parties are invented.</p>
        </>
      )}
    </>
  );
}

function Programme({ plan }: { plan: ReturnType<typeof programme> }) {
  return (
    <ul className="mt-2 space-y-1 text-sm">
      {plan.policies.map((p) => (
        <li key={p.text}>
          {p.text} <span className="text-xs opacity-75">({effectText(p)})</span>
        </li>
      ))}
      <li>
        <span className="font-semibold">Pledge:</span> {plan.pledge.text}
      </li>
    </ul>
  );
}
