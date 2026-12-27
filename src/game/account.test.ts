import { describe, expect, it } from "vitest";
import { checksum } from "./backups";
import { hasOwnPlay } from "./account";
import { freshSave, type Save } from "./save";

const town = (change: Partial<Save> = {}): Save => ({ ...freshSave(3), built: [1, 2], ...change });

describe("a newer town in the account", () => {
  it("replaces an untouched town, and is not taken over one that was built here", () => {
    expect(hasOwnPlay(null, null)).toBe(false);
    expect(hasOwnPlay(freshSave(), null)).toBe(false);
    expect(hasOwnPlay(town(), null)).toBe(true);
  });

  it("is taken without asking after a little idle time, but not after real play", () => {
    const s = town({ clock: 4 });
    // What account.ts remembers is private to it, so learn the number of an unchanged town.
    const acts = [s].map((t) => {
      const parts = (x: Save) => [
        x.built.length,
        x.tiles.length,
        x.lanes.length,
        x.crew,
        x.shops,
        x.buses,
        x.trains,
        x.taxis,
        x.hidden.length,
        [x.council.tax, x.council.teams, x.council.backing, x.council.donations],
        x.clubs,
      ];
      const sorted = (_: string, v: unknown) =>
        typeof v === "object" && v !== null && !Array.isArray(v)
          ? Object.fromEntries(Object.entries(v).sort(([a], [b]) => (a < b ? -1 : 1)))
          : v;
      return checksum(JSON.stringify(parts(t), sorted));
    })[0]!;
    const known = { clock: 4, acts };
    expect(hasOwnPlay({ ...s, clock: 5, money: 9999 }, known)).toBe(false); // three minutes
    expect(hasOwnPlay({ ...s, clock: 6 }, known)).toBe(true); // six minutes
    expect(hasOwnPlay({ ...s, built: [1, 2, 3] }, known)).toBe(true);
  });
});
