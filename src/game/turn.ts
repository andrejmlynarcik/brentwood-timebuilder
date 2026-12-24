// What time does to the town: money comes in, residents move, and at midnight there are matches
// and elections. Pure TypeScript: no React, no map imports.
import { COUNCIL, PARTIES, fullness, holdElection, programme } from "./council";
import type { Report } from "./economy";
import { playMatch } from "./football";
import type { Save } from "./save";

export type NewsKind = "council" | "election" | "football" | "town";
export interface News {
  id: number;
  day: number;
  kind: NewsKind;
  title: string;
  text: string;
}
const NEWS_KEPT = 12;
const LEAVING_AT = 35; // attractiveness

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
  if (council.electionDay === null && next.population >= COUNCIL.electionsAt) {
    council = { ...council, electionDay: today + COUNCIL.firstElectionDays };
    news.push({
      kind: "council",
      title: "An election is coming",
      text: "Your town is big enough to vote. Read what each party promises and back one before election day.",
    });
  }

  if (today > Math.floor(s.clock)) {
    const matches = s.clubs.map((c) => playMatch(c, today, council.seed));
    next.clubs = matches.map((m) => m.club);
    for (const { club, season } of matches)
      if (season)
        news.push({
          kind: "football",
          title: season === "up" ? `${club.name} are promoted` : `${club.name} go down`,
          text: `They start the new season in Division ${club.division}.`,
        });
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
