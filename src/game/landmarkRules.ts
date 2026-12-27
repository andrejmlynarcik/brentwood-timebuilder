// What every landmark has to keep to, in every city. Used by the tests.
import type { Landmark } from "./landmarks";

/** Those that come more than once. */
export const repeats = <T>(list: T[]): T[] => list.filter((x, i) => list.indexOf(x) !== i);

const plain = (name: string) =>
  name
    .normalize("NFD")
    .replace(/[^a-z0-9]/gi, "")
    .toLowerCase();

/** Pairs of landmarks that share a name, a story or a spot, so are one place listed twice. */
export function twins(all: readonly Landmark[]): string[] {
  return all.flatMap((a, i) =>
    all
      .slice(i + 1)
      .filter(
        (b) =>
          plain(a.name) === plain(b.name) ||
          a.fact === b.fact ||
          Math.hypot((a.at[0] - b.at[0]) * 72_000, (a.at[1] - b.at[1]) * 111_000) < 10,
      )
      .map((b) => `${a.name} and ${b.name}`),
  );
}

/** Older landmarks that still have no photo. Take them off as they get one, and never add to it. */
export const NO_PHOTO_YET = new Set([
  "baytree",
  "southweald",
  "warleychapel",
  "greatwarley",
  "thorndonhall",
  "ingrave",
  "shenfieldchurch",
  "shenfieldstation",
  "huttonpoplars",
  "billericaychurch",
  "cater",
  "burstead",
  "ingatestonehall",
  "ingatestonechurch",
  "ingatestonestation",
  "margaretting",
  "stock",
  "blackmore",
  "stondon",
  "bunker",
  "ongarchurch",
  "budworth",
  "ongarstation",
  "greensted",
  "haroldwoodstation",
  "grange",
  "stpeter",
  "noakhill",
  "deersrest",
  "stgeorge",
  "myplace",
  "havering",
  "gideaparkstation",
  "harehall",
  "ship",
  "stmichael",
  "stedward",
  "churchhouse",
  "romfordstation",
  "haveringtownhall",
  "hornchurch",
  "queenstheatre",
  "fairkytes",
  "epen",
  "elmparkstation",
  "windmill",
  "upminsterchurch",
  "tithebarn",
  "oldchapel",
  "cranham",
  "northockendon",
]);
