// The football clubs on the Town screen: which ones can be bought, and running the ones you own.
import { ChevronDown, ChevronUp, Star, Trophy } from "lucide-react";
import { useState } from "react";
import {
  CLUBS,
  FOOTBALL,
  LINES,
  LOWEST,
  candidates,
  clubOf,
  clubPrice,
  goesDown,
  goesUp,
  groundUpgrade,
  leagueName,
  odds,
  offers,
  placeOf,
  playedOf,
  pointsOf,
  realLevel,
  shortName,
  standings,
  teamRating,
  type Club,
  type ClubReport,
  type Style,
} from "@/game/football";
import { REAL_FIXTURES, REAL_SEASON } from "@/game/leagues";
import type { Plot } from "@/game/rules";
import { ordinal } from "@/game/turn";
import type { GameState } from "@/game/useGame";
import Row from "./Row";
import { Line, money, shortMoney } from "./parts";

interface Props {
  game: GameState;
  onShow: (c: Plot["c"], zoom?: number) => void;
  say: (msg: string) => void;
}

const VIEWS = ["Table", "Players", "Manager", "Matches"] as const;
type View = (typeof VIEWS)[number];
const STYLE_TEXT: Record<Style, string> = {
  balanced: "Balanced football",
  attacking: "Attacks: more goals at both ends",
  careful: "Defends: fewer goals at both ends",
};
const whole = (n: number) => Math.round(n).toLocaleString("en-GB");
const percent = (n: number) => `${Math.round(n * 100)}%`;
const small = "game-btn shrink-0 px-3 text-sm disabled:opacity-50";

export default function Football({ game, onShow, say }: Props) {
  const { books } = game;
  const owned = CLUBS.filter((c) => books.clubs.some((x) => x.club.name === c.name));
  const [open, setOpen] = useState<string | null>(owned[0]?.name ?? null);
  return (
    <>
      <p className="mt-4 text-sm">
        Buy a local club, appoint a manager and sign better players. A club plays{" "}
        {FOOTBALL.matchesPerDay} matches a day. At the end of a season the top {FOOTBALL.promoted}{" "}
        go up a league and the last {FOOTBALL.relegated} go down. There are {LOWEST} levels, up to
        the Premier League.
      </p>
      <p className="mt-2 text-xs text-muted-foreground">
        Leagues and clubs are those of {REAL_SEASON}. Players, managers and results are invented.
      </p>
      <ul className="mt-4 space-y-2">
        {books.clubs.map((report) => (
          <Mine
            key={report.club.name}
            report={report}
            game={game}
            say={say}
            open={open === report.club.name}
            onToggle={() => setOpen(open === report.club.name ? null : report.club.name)}
          />
        ))}
        {CLUBS.filter((c) => !owned.includes(c)).map(({ name, area, tile, note }) => {
          const plots = game.openPlots.filter((p) => clubOf(p) === name);
          const plot = plots[0];
          const price = clubPrice(name);
          const league = `${leagueName(realLevel(name))}, level ${realLevel(name)}`;
          const row = { icon: <Trophy className="size-5" />, title: name };
          const extra = note ? ` ${note}` : "";
          if (!game.tiles.has(tile) || !plot)
            return (
              <Row
                key={name}
                {...row}
                detail={`${league}. Its ground is on land you do not own yet, in ${area}.${extra}`}
                action={shortMoney(price)}
                disabled
                onAction={() => {}}
              />
            );
          return plots.some((p) => game.built.has(p.id)) ? (
            <Row
              key={name}
              {...row}
              detail={`${league}. In ${area}.${extra}`}
              action={shortMoney(price)}
              disabled={game.money < price}
              onAction={() => {
                if (!game.buyClub(name)) return;
                setOpen(name);
                say(`${name} is yours`);
              }}
            />
          ) : (
            <Row
              key={name}
              {...row}
              detail={`${league}. Build its ground on the map first.${extra}`}
              action="Show"
              onAction={() => onShow(plot.c)}
            />
          );
        })}
      </ul>
    </>
  );
}

function Mine(props: {
  report: ClubReport;
  game: GameState;
  say: Props["say"];
  open: boolean;
  onToggle: () => void;
}) {
  const { report, game, say, open } = props;
  const { club } = report;
  const [view, setView] = useState<View>("Table");
  const place = placeOf(club);
  const played = club.scores.length;
  const ground = groundUpgrade(club);
  const seats = FOOTBALL.grounds[club.ground]?.seats ?? 0;
  const last = club.scores[played - 1];
  const before = club.fixtures[played - 1];
  return (
    <li className="rounded-lg border-2 border-foreground bg-card p-3">
      <button
        onClick={props.onToggle}
        aria-expanded={open}
        className="flex w-full items-center gap-3 text-left"
      >
        <Trophy className="size-5 shrink-0 text-primary" />
        <span className="min-w-0 flex-1">
          <span className="block truncate font-semibold">{club.name}</span>
          <span className="block text-xs text-muted-foreground tabular-nums">
            {leagueName(club.level)} ·{" "}
            {played ? `${ordinal(place)} of ${club.teams.length}` : "new season"}
            {` · match ${played} of ${club.fixtures.length}`}
          </span>
        </span>
        {open ? <ChevronUp className="size-5" /> : <ChevronDown className="size-5" />}
      </button>
      {open && (
        <>
          <Outlook club={club} place={place} />
          {last && before && (
            <p className="mt-1 text-sm">
              Last match: {last[0] > last[1] ? "won" : last[0] === last[1] ? "drew" : "lost"}{" "}
              {last[0]}–{last[1]} {before[1] ? "at home to" : "away at"} {club.teams[before[0]]}.
            </p>
          )}
          <Next club={club} game={game} />
          <div role="tablist" className="mt-3 grid grid-cols-4 gap-1">
            {VIEWS.map((v) => (
              <button
                key={v}
                role="tab"
                aria-selected={view === v}
                onClick={() => setView(v)}
                className={`min-h-10 rounded-lg border-2 border-foreground text-xs font-semibold ${
                  view === v ? "bg-foreground text-background" : "bg-card text-card-foreground"
                }`}
              >
                {v}
              </button>
            ))}
          </div>
          {view === "Table" && <Table club={club} />}
          {view === "Players" && <Players club={club} game={game} say={say} />}
          {view === "Manager" && <Managers club={club} game={game} say={say} />}
          {view === "Matches" && <Matches club={club} />}
          <dl className="mt-3">
            <Line
              label={`Tickets, ${whole(report.crowd)} fans at each home match`}
              value={money(report.gate)}
            />
            <Line label="Players' wages" value={money(-report.wages)} />
            {club.manager && <Line label="Manager's wage" value={money(-report.managerWage)} />}
            <Line label="Profit" value={`${money(report.profit)}/day`} strong />
          </dl>
          <div className="mt-2 flex items-center gap-3">
            <p className="flex-1 text-xs text-muted-foreground">
              {report.fans > seats
                ? `${whole(report.fans - seats)} more fans want to come, but the ground holds ${whole(seats)}.`
                : `The ground holds ${whole(seats)}. More residents and a higher league bring more fans.`}
            </p>
            {ground !== null && (
              <button
                onClick={() => game.buildStands(club.name) && say("The new stands are open")}
                disabled={game.money < ground}
                className={`${small} bg-card`}
              >
                Stands {shortMoney(ground)}
              </button>
            )}
          </div>
        </>
      )}
    </li>
  );
}

/** Where the season is heading, in one line. */
function Outlook({ club, place }: { club: Club; place: number }) {
  if (!club.scores.length) return null;
  const rows = standings(club);
  const points = (at: number) => pointsOf(rows[at - 1]!.tally);
  const mine = points(place);
  const n = rows.length;
  const down = goesDown(club.level, place, n);
  const safe = n - FOOTBALL.relegated;
  const gap = (x: number) => `${x} ${x === 1 ? "point" : "points"}`;
  const text = down
    ? `In the relegation places, ${gap(points(safe) - mine)} from safety.`
    : goesUp(club.level, place)
      ? place === 1
        ? "Top of the league."
        : "In the promotion places."
      : club.level === 1
        ? `${gap(points(1) - mine)} behind the leaders.`
        : club.level < LOWEST && place > n / 2
          ? `${gap(mine - points(safe + 1))} above the relegation places.`
          : `${gap(points(FOOTBALL.promoted) - mine)} from promotion.`;
  return <p className={`mt-2 text-sm font-semibold ${down ? "text-primary" : ""}`}>{text}</p>;
}

function Next({ club, game }: { club: Club; game: GameState }) {
  const next = club.fixtures[club.scores.length];
  if (!next) return null;
  const all = game.books.clubs.map((c) => c.club);
  const [win, draw, lose] = odds(club, all, game.council.seed);
  return (
    <p className="mt-1 text-sm">
      Next: {next[1] ? "at home to" : "away at"} {club.teams[next[0]]}. Win {percent(win)}, draw{" "}
      {percent(draw)}, lose {percent(lose)}.
    </p>
  );
}

function Table({ club }: { club: Club }) {
  const rows = standings(club);
  return (
    <>
      <table className="mt-3 w-full text-xs tabular-nums">
        <thead className="text-muted-foreground">
          <tr>
            <th className="w-7 text-left font-normal">#</th>
            <th className="text-left font-normal">Club</th>
            <th className="w-9 text-right font-normal">Pld</th>
            <th className="w-9 text-right font-normal">GD</th>
            <th className="w-9 text-right font-normal">Pts</th>
          </tr>
        </thead>
        <tbody>
          {rows.map(({ team, tally, mine }, i) => {
            const up = goesUp(club.level, i + 1);
            const down = goesDown(club.level, i + 1, rows.length);
            const gd = tally[3] - tally[4];
            const edge =
              (up && i + 1 === FOOTBALL.promoted) ||
              (club.level < LOWEST && i + 1 === rows.length - FOOTBALL.relegated);
            return (
              <tr
                key={team}
                className={`${mine ? "bg-accent font-semibold text-accent-foreground" : ""} ${
                  edge ? "border-b-2 border-dashed border-foreground" : ""
                }`}
              >
                <td className="py-0.5">{i + 1}</td>
                <td>
                  {team}
                  {up && <span className="sr-only"> (promotion place)</span>}
                  {down && <span className="sr-only"> (relegation place)</span>}
                </td>
                <td className="text-right">{playedOf(tally)}</td>
                <td className="text-right">{gd > 0 ? `+${gd}` : gd < 0 ? `−${-gd}` : 0}</td>
                <td className="text-right">{pointsOf(tally)}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <p className="mt-1 text-xs text-muted-foreground">
        {club.level > 1 && "Clubs above the first dashed line go up. "}
        {club.level < LOWEST && "Clubs below the last one go down."}
      </p>
    </>
  );
}

function Players({ club, game, say }: { club: Club; game: GameState; say: Props["say"] }) {
  const found = offers(club, game.council.seed);
  return (
    <>
      <p className="mt-3 text-sm">
        Your team is rated {teamRating(club).toFixed(1)}. Before the next match these players would
        join. Each takes the place of your weakest player in that position, who is sold.
      </p>
      <ul className="mt-2 space-y-2">
        {found.map((o) => {
          const cost = o.fee - o.back;
          const gain = Math.round(o.player.rating - o.out.rating);
          return (
            <li key={o.id} className="flex items-center gap-3 border-t border-foreground/20 pt-2">
              <div className="min-w-0 flex-1">
                <p className="text-sm font-semibold">
                  {o.player.name}, {LINES[o.player.line]?.toLowerCase()}, {o.player.rating}
                </p>
                <p className="text-xs text-muted-foreground tabular-nums">
                  For {o.out.name}, {Math.round(o.out.rating)}
                  {gain > 0 ? ` (+${gain})` : " (no better)"}. Fee {money(o.fee)}, less{" "}
                  {money(o.back)} for the sale.
                </p>
              </div>
              <button
                onClick={() =>
                  game.signPlayer(club.name, o) && say(`${o.player.name} joins ${club.name}`)
                }
                disabled={game.money < cost || gain <= 0}
                className={`${small} bg-primary text-primary-foreground`}
              >
                {shortMoney(cost)}
              </button>
            </li>
          );
        })}
        {!found.length && (
          <li className="text-sm text-muted-foreground">
            Everyone on offer has signed. New players come after the next match.
          </li>
        )}
      </ul>
      <h4 className="mt-3 text-sm font-semibold">Your eleven</h4>
      <ul className="mt-1 text-xs tabular-nums">
        {club.squad.map((p, i) => (
          <li key={i} className="flex justify-between py-0.5">
            <span>
              {p.name} <span className="text-muted-foreground">{LINES[p.line]}</span>
            </span>
            <span>{Math.round(p.rating)}</span>
          </li>
        ))}
      </ul>
      <p className="mt-1 text-xs text-muted-foreground">
        Players lose {FOOTBALL.ageing} at the end of each season, and a good manager wins it back.
      </p>
    </>
  );
}

const Stars = ({ n }: { n: number }) => (
  <span role="img" aria-label={`${n} of 5 stars`} className="inline-flex align-[-2px]">
    {Array.from({ length: n }, (_, i) => (
      <Star key={i} className="size-3.5 fill-current" />
    ))}
  </span>
);

function Managers({ club, game, say }: { club: Club; game: GameState; say: Props["say"] }) {
  const { manager } = club;
  return (
    <>
      <p className="mt-3 text-sm">
        {manager ? (
          <>
            {manager.name} <Stars n={manager.stars} /> is in charge. {STYLE_TEXT[manager.style]}.
          </>
        ) : (
          "Nobody is in charge. A manager makes the team play better than its players alone, and trains them between seasons."
        )}
      </p>
      <ul className="mt-2 space-y-2">
        {candidates(club, game.council.seed)
          .filter((c) => c.manager.name !== manager?.name)
          .map((c) => (
            <li
              key={c.manager.name}
              className="flex items-center gap-3 border-t border-foreground/20 pt-2"
            >
              <div className="min-w-0 flex-1">
                <p className="text-sm font-semibold">
                  {c.manager.name} <Stars n={c.manager.stars} />
                </p>
                <p className="text-xs text-muted-foreground tabular-nums">
                  {STYLE_TEXT[c.manager.style]}. Wage {money(c.manager.wage)} a day.
                </p>
              </div>
              <button
                onClick={() =>
                  game.appoint(club.name, c) && say(`${c.manager.name} takes over ${club.name}`)
                }
                disabled={game.money < c.fee}
                className={`${small} bg-primary text-primary-foreground`}
              >
                {manager ? "Replace" : "Appoint"} {shortMoney(c.fee)}
              </button>
            </li>
          ))}
      </ul>
    </>
  );
}

function Matches({ club }: { club: Club }) {
  const real = club.season === 0 ? (REAL_FIXTURES[shortName(club.name)] ?? []) : [];
  const date = (against: string | undefined, home: boolean) =>
    real.find((f) => f.against === against && f.home === home)?.date;
  const undated = club.fixtures.filter(([t, h]) => !date(club.teams[t], h === 1)).length;
  return (
    <>
      <p className="mt-3 text-xs text-muted-foreground">
        {!real.length
          ? "The game drew up these fixtures."
          : undated
            ? `Fixtures with a date are the real ones of ${REAL_SEASON}. The game drew up the others.`
            : `These are the club's real fixtures of ${REAL_SEASON}.`}
      </p>
      <ul className="mt-1 text-xs tabular-nums">
        {club.fixtures.map(([t, h], i) => {
          const score = club.scores[i];
          return (
            <li
              key={i}
              className={`flex gap-2 py-0.5 ${i === club.scores.length ? "font-semibold" : ""}`}
            >
              {real.length > 0 && (
                <span className="w-12 shrink-0">{date(club.teams[t], h === 1)}</span>
              )}
              <span className="w-10 shrink-0 text-muted-foreground">{h ? "Home" : "Away"}</span>
              <span className="flex-1">{club.teams[t]}</span>
              <span>
                {score
                  ? `${score[0] > score[1] ? "W" : score[0] === score[1] ? "D" : "L"} ${score[0]}–${score[1]}`
                  : i === club.scores.length
                    ? "next"
                    : ""}
              </span>
            </li>
          );
        })}
      </ul>
    </>
  );
}
