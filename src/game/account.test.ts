import { readFileSync } from "node:fs";
import { afterEach, describe, expect, it, vi } from "vitest";
import { checksum } from "./backups";
import { getAccount, hasOwnPlay, sync } from "./account";
import { CITIES, CITY } from "./city";
import { freshSave, type Save } from "./save";

const rpc = vi.hoisted(() => vi.fn());
vi.mock("@supabase/supabase-js", () => ({
  createClient: () => ({
    auth: {
      getSession: async () => ({ data: { session: { user: { id: "u", email: null } } } }),
    },
    from: () => ({ select: async () => ({ data: [], error: null }) }),
    rpc,
  }),
}));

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

describe("the cities an account can hold", () => {
  afterEach(() => localStorage.clear());

  it("are all accepted by the database", () => {
    const schema = readFileSync("tools/account/schema.sql", "utf8");
    const allowed = /check \(city in \(([^)]*)\)\)/.exec(schema)?.[1]?.match(/\w+/g);
    expect(allowed?.sort()).toEqual(CITIES.map((c) => c.id).sort());
  });

  it("do not stop the town being played from saving when another one is refused", async () => {
    const refused = CITIES.find((c) => c.id !== CITY.id)!;
    localStorage.setItem("build-account", "signed in");
    localStorage.setItem(refused.saveKey, JSON.stringify(town()));
    rpc.mockImplementation(async (_: string, { p_city }: { p_city: string }) =>
      p_city === refused.id ? { data: null, error: new Error("check") } : { data: 1, error: null },
    );
    await sync(town());
    expect(rpc.mock.calls.map(([, args]) => args.p_city)).toEqual([refused.id, CITY.id]);
    expect(getAccount().status).toBe("saved");
  });
});
