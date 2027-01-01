// What time does to the town: money comes in, residents move, and at midnight there are
// elections. Football matches are spread over the day. Pure TypeScript: no React, no map imports.
import {
  COUNCIL,
  PARTIES,
  SERVICES,
  canPay,
  fullness,
  holdElection,
  litterAfter,
  programme,
  smellOf,
} from "./council";
import { CITY } from "./city";
import type { Report } from "./economy";
import { FOOTBALL, goesDown, leagueName, placeOf, playMatch, shortName } from "./football";
import type { Save } from "./save";

export type NewsKind = "council" | "election" | "football" | "garbage" | "town";
export interface News {
  id: number;
  day: number;
  kind: NewsKind;
  title: string;
  text: string;
}
const NEWS_KEPT = 12;
const WARN_AT = 0.7; // of a season gone, when a club near the bottom makes the news
const LEAVING_AT = 35; // attractiveness

export const ordinal = (n: number) => {
  const teen = n % 100 > 10 && n % 100 < 14;
  return `${n}${(!teen && ["", "st", "nd", "rd"][n % 10]) || "th"}`;
};

/** Moves the game on by part of a day, given the books as they stand. */
export function advance(s: Save, days: number, clock: number, books: Report): Save {
  let next: Save = {
    ...s,
    clock,
    money: Math.max(0, s.money + books.incomeDay * days),
  };
  const today = Math.floor(clock);
  const news: Omit<News, "id" | "day">[] = [];

  const goal = books.homes * fullness(books.appeal.total);
  const step = 1 - Math.exp(-COUNCIL.movePerDay * days);
  next.population = s.population + (goal - s.population) * step;

  let council = s.council;
  if (!council.open && next.population >= COUNCIL.opensAt) {
    council = { ...council, open: true };
    news.push({
      kind: "council",
      title: "Your town has a council",
      text: "Residents now pay council tax and expect schools, police, ambulances and firefighters. Look after them and more people will move in.",
    });
  }
  if (council.open) {
    const { served, free } = books.services.garbage;
    const paid = canPay(next.money, books.incomeDay);
    // Without pay only the crews of a depot or waste company the player has built turn up.
    const reach = Math.min(1, (free * SERVICES.garbage.serves) / Math.max(1, books.people));
    const before = smellOf(council);
    const litter = litterAfter(council.litter, paid ? served : reach, days);
    if (litter !== council.litter) council = { ...council, litter };
    if (before === 0 && smellOf(council) > 0)
      news.push({
        kind: "garbage",
        title: "The streets stink",
        text: paid
          ? "Garbage is piling up because nobody collects enough of it. The smell drives residents and shoppers away. Hire garbage collectors or build a recycling centre to clear it."
          : "You have no money left to pay the garbage collectors, so they have stopped work. The smell drives residents and shoppers away.",
      });
  }
  if (council.electionDay === null && next.population >= COUNCIL.electionsAt) {
    council = { ...council, electionDay: today + COUNCIL.firstElectionDays };
    news.push({
      kind: "council",
      title: "An election is coming",
      text: "Your town is big enough to vote. Read what each party promises and back one before election day.",
    });
  }

  const { matchesPerDay } = FOOTBALL;
  const rounds = Math.floor(clock * matchesPerDay) - Math.floor(s.clock * matchesPerDay);
  for (let i = 0; i < rounds && next.clubs.length; i++) {
    const before = next.clubs;
    next.clubs = before.map((c) => {
      const { club, end } = playMatch(c, before, council.seed);
      const team = shortName(c.name);
      if (end) {
        next.money += end.prize;
        const won = end.place === 1;
        const league = leagueName(end.level);
        news.push({
          kind: "football",
          title:
            end.move === "down"
              ? `${team} are relegated`
              : won
                ? `${team} win the league`
                : end.move === "up"
                  ? `${team} are promoted`
                  : `${team} finish ${ordinal(end.place)}`,
          text: `They finished ${ordinal(end.place)} in the ${league} and earned ${CITY.currency}${end.prize.toLocaleString("en-GB")} in prize money. ${
            end.move === "up"
              ? `Next season they play in the ${leagueName(club.level)}, against better teams.`
              : end.move === "down"
                ? `Next season they play in the ${leagueName(club.level)}.`
                : "They stay in the same league next season."
          } Your players are a season older, so think about new signings.`,
        });
      } else if (
        club.scores.length === Math.floor(club.fixtures.length * WARN_AT) &&
        goesDown(club.level, placeOf(club), club.teams.length)
      )
        news.push({
          kind: "football",
          title: `${team} fear relegation`,
          text: `They are ${ordinal(placeOf(club))} of ${club.teams.length} with ${club.fixtures.length - club.scores.length} matches left, and the last ${FOOTBALL.relegated} go down. A better manager or new players could still save them.`,
        });
      return club;
    });
  }

  if (today > Math.floor(s.clock)) {
    if (council.electionDay !== null && today >= council.electionDay) {
      const before = council.ruling;
      const vote = holdElection(council, books.standing, today);
      council = vote.council;
      const plan = programme(council.seed, council.election - 1, vote.winner);
      const judged =
        before && vote.kept !== null
          ? `The ${PARTIES[before.party]?.name} ${vote.kept ? "kept" : "broke"} its pledge, and people trust the council ${vote.kept ? "more" : "less"}. `
          : "";
      news.push({
        kind: "election",
        title: `${PARTIES[vote.winner]?.name} wins the election`,
        text: `${judged}Now in force: ${plan.policies.map((p) => p.text).join(". ")}. Its pledge, which you have ${COUNCIL.termDays} days to keep: ${plan.pledge.text}.`,
      });
    }
    if (council.open && books.appeal.total < LEAVING_AT)
      news.push({
        kind: "town",
        title: "People are leaving",
        text: `Your town scores only ${Math.round(books.appeal.total)} out of 100. Hire more public services or cut council tax.`,
      });
  }
  if (council !== s.council) next = { ...next, council };
  if (news.length) {
    const from = (s.news[0]?.id ?? 0) + 1;
    const fresh = news.map((n, i): News => ({ ...n, id: from + i, day: today + 1 }));
    next.news = [...fresh.reverse(), ...s.news].slice(0, NEWS_KEPT);
  }
  return next;
}
