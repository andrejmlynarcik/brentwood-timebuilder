import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  AUTO_KEPT,
  allTowns,
  backupText,
  dropKept,
  keepBeforeReset,
  keepTown,
  keptTowns,
  readBackup,
  restoreTowns,
} from "./backups";
import { CITIES, CITY } from "./city";
import { freshSave, holdSaving, storeSave, storedTown, type Save } from "./save";

const other = CITIES.find((c) => c.id !== CITY.id)!;
const town = (built: number[], money = 100): Save => ({ ...freshSave(), built, money });
const put = (key: string, s: Save) => localStorage.setItem(key, JSON.stringify(s));

beforeEach(() => localStorage.clear());
afterEach(() => {
  holdSaving(false);
  vi.restoreAllMocks();
});

/** Refuses to write what `full` picks, as a browser does when its storage is full. */
function fillStorage(full: (key: string) => boolean) {
  const write = Storage.prototype.setItem;
  vi.spyOn(Storage.prototype, "setItem").mockImplementation(function (this: Storage, k, v) {
    if (full(k)) throw new DOMException("full", "QuotaExceededError");
    write.call(this, k, v);
  });
}

describe("copies in the browser", () => {
  it("lists the latest first, with the whole town, for one city at a time", () => {
    const first = town([1, 2]);
    keepTown(first, "First");
    keepTown(town([3]), "Second");
    keepTown(town([9]), "Elsewhere", { city: other });
    expect(keptTowns().map((k) => k.name)).toEqual(["Second", "First"]);
    expect(keptTowns()[1]!.town).toEqual(first);
    dropKept(keptTowns()[0]!.key);
    expect(keptTowns().map((k) => k.name)).toEqual(["First"]);
    expect(keptTowns(other)).toHaveLength(1);
  });

  it("leaves nothing behind when there is no room", () => {
    fillStorage((k) => k === "build-reserve");
    expect(keepTown(town([1]), "Too much")).toBeNull();
    expect(localStorage).toHaveLength(0);
  });

  it("keeps a copy before starting over, unless nothing is built", () => {
    expect(keepBeforeReset(town([]))).toBe(true);
    expect(keptTowns()).toHaveLength(0);
    expect(keepBeforeReset(town([1]))).toBe(true);
    expect(keptTowns()[0]).toMatchObject({ auto: true, town: { built: [1] } });
  });
});

describe("a backup file", () => {
  it("brings back the towns of every city as they were", () => {
    const [here, there] = [town([1, 2], 1234.5), town([1_000_001], 7)];
    put(other.saveKey, there);
    const read = readBackup(backupText(allTowns(here)));
    expect(read).toMatchObject({ ok: true, towns: { [CITY.id]: here, [other.id]: there } });
  });

  it("is refused when it is something else, damaged, or from a newer game", () => {
    const text = backupText(allTowns(town([1, 2], 500)));
    const why = (t: string) => {
      const r = readBackup(t);
      return r.ok ? null : r.why;
    };
    expect(why("hello")).toBe("other");
    expect(why('{"money":1}')).toBe("other");
    expect(why(text.slice(0, -20))).toBe("damaged");
    expect(why(text.replace('"money":500', '"money":900'))).toBe("damaged");
    expect(why(text.replace('"version":1', '"version":2'))).toBe("newer");
    expect(why(backupText({ [CITY.id]: { built: "all" } as unknown as Save }))).toBe("damaged");
  });
});

describe("restoring", () => {
  it("replaces the town, keeps a copy of it, and stops the running game writing over it", () => {
    const now = town([1, 2, 3]);
    storeSave(now);
    expect(restoreTowns({ [CITY.id]: town([7]) }, now)).toBe(true);
    storeSave(now); // the last tick of the game that is still running
    expect(storedTown()?.built).toEqual([7]);
    expect(keptTowns()[0]).toMatchObject({ auto: true, town: { built: [1, 2, 3] } });
  });

  it("leaves the town being played alone when only another city is restored", () => {
    const now = town([1]);
    expect(restoreTowns({ [other.id]: town([1_000_001]) }, now)).toBe(true);
    storeSave(now);
    expect(storedTown()?.built).toEqual([1]);
    expect(storedTown(other)?.built).toEqual([1_000_001]);
    expect(keptTowns(other)).toHaveLength(0); // nothing was there to lose
  });

  it("changes nothing at all when the browser runs out of room half way", () => {
    const now = town([1]);
    storeSave(now);
    put(other.saveKey, town([1_000_001]));
    for (let i = 0; i < AUTO_KEPT; i++) keepTown(town([i]), `Old ${i}`, { auto: true });
    const before = { ...localStorage };
    fillStorage((k) => k === other.saveKey);
    expect(restoreTowns({ [CITY.id]: town([7]), [other.id]: town([8]) }, now)).toBe(false);
    expect({ ...localStorage }).toEqual(before);
    storeSave(town([1, 2]));
    expect(storedTown()?.built).toEqual([1, 2]); // still saving
  });

  it("keeps only the latest of its own copies, and all of the player's", () => {
    keepTown(town([5]), "Mine");
    for (let i = 1; i <= AUTO_KEPT + 2; i++) restoreTowns({ [CITY.id]: town([i]) }, town([i * 10]));
    expect(keptTowns().filter((k) => k.auto)).toHaveLength(AUTO_KEPT);
    expect(keptTowns().some((k) => k.name === "Mine")).toBe(true);
  });
});
