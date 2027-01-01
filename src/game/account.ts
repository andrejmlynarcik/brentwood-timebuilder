// The online account: a player signs in with Google, and the town of each city follows them from
// device to device. The browser's own save stays the one the game runs on; this copies it to the
// account and back. The database is described in tools/account/schema.sql.
// Pure TypeScript apart from the browser: no React, no map imports.
import type { SupabaseClient } from "@supabase/supabase-js";
import { checksum, isTown, keepTown, restoreTowns } from "./backups";
import { CITIES, CITY, type City } from "./city";
import { DEFAULT_DAY_MIN } from "./daylight";
import { holdSaving, isHeld, storedTown, type Save } from "./save";

type Town = Partial<Save>;

const URL_BASE = import.meta.env["VITE_ACCOUNT_URL"] as string | undefined;
const KEY = import.meta.env["VITE_ACCOUNT_KEY"] as string | undefined;
const SESSION_KEY = "build-account";
/** Real minutes of play that may be dropped for a newer town without asking the player. */
const SMALL_LOSS_MIN = 5;
/** A page may send this much while it closes (browsers stop at 64 KB, and letters can take two). */
const LAST_WORDS = 30_000;

// ---- What the screens show

export interface Account {
  /** "off" is signed out, "waiting" is out of reach for now, "ask" needs the player's choice. */
  status: "off" | "busy" | "saved" | "waiting" | "ask";
  email: string | null;
  savedAt: number | null;
  /** The town in the account, when it and this one have both been played. */
  other: { town: Town; rev: number; savedAt: number } | null;
}
const OFF: Account = { status: "off", email: null, savedAt: null, other: null };
let account: Account = OFF;
const listeners = new Set<() => void>();
const set = (change: Partial<Account>) => {
  account = { ...account, ...change };
  listeners.forEach((f) => f());
};
export const getAccount = () => account;
export const onAccount = (f: () => void) => {
  listeners.add(f);
  return () => void listeners.delete(f);
};

// ---- What this device knows about the town in the account

interface Known {
  user: string;
  rev: number;
  /** The town as it was when it and the account were last the same. */
  clock: number;
  acts: number;
}
const knownKey = (city: City) => `${city.saveKey}:account`;

/** The same text for the same things: the database puts the parts of a town in another order. */
const inOrder = (x: unknown): string =>
  JSON.stringify(x, (_, v: unknown) =>
    typeof v === "object" && v !== null && !Array.isArray(v)
      ? Object.fromEntries(Object.entries(v).sort(([a], [b]) => (a < b ? -1 : 1)))
      : v,
  );

/** A number that changes when the player does something, and not when time only passes. */
const actsOf = (t: Town): number =>
  checksum(
    inOrder([
      t.built?.length,
      t.tiles?.length,
      t.lanes?.length,
      t.crew,
      t.shops,
      t.buses,
      t.trains,
      t.taxis,
      t.hidden?.length,
      t.council && [t.council.tax, t.council.teams, t.council.backing, t.council.donations],
      t.clubs?.map((c) => [c.name, c.ground, c.paid, c.manager?.name]),
    ]),
  );

function readKnown(user: string, city: City = CITY): Known | null {
  try {
    const k = JSON.parse(localStorage.getItem(knownKey(city)) ?? "null") as Known | null;
    return k && k.user === user && typeof k.rev === "number" ? k : null;
  } catch {
    return null;
  }
}
function writeKnown(user: string, rev: number, town: Town, city: City = CITY): void {
  const known: Known = { user, rev, clock: town.clock ?? 0, acts: actsOf(town) };
  try {
    localStorage.setItem(knownKey(city), JSON.stringify(known));
  } catch {
    /* the player is asked which town to keep, rather than losing one */
  }
}
function forget(): void {
  try {
    for (const city of CITIES) localStorage.removeItem(knownKey(city));
  } catch {
    /* nothing was stored */
  }
}

/** Whether a town holds play that the account has never seen, and that the player would miss. */
export function hasOwnPlay(town: Town | null, known: Pick<Known, "clock" | "acts"> | null) {
  if (!town) return false;
  if (!known) return (town.built?.length ?? 0) > 0;
  const minutes = Math.abs((town.clock ?? 0) - known.clock) * (town.dayMin ?? DEFAULT_DAY_MIN);
  return actsOf(town) !== known.acts || minutes > SMALL_LOSS_MIN;
}

// ---- Signing in and out

const params = () => new URLSearchParams(typeof window === "undefined" ? "" : location.search);
/** Whether this page was opened by Google sending the player back, and if that went wrong. */
export const cameBack: "no" | "yes" | "failed" = params().has("error")
  ? "failed"
  : params().has("code")
    ? "yes"
    : "no";

let made: Promise<SupabaseClient> | null = null;
/** The connection, loaded only for players who sign in: it is as big as a small game. */
const connect = () =>
  (made ??= import("@supabase/supabase-js").then(({ createClient }) =>
    createClient(URL_BASE ?? "", KEY ?? "", {
      auth: { flowType: "pkce", storageKey: SESSION_KEY },
      global: {
        fetch: (url, init) =>
          fetch(url, {
            ...init,
            // Lets the last save finish while the page is being closed.
            keepalive:
              document.visibilityState === "hidden" && String(init?.body ?? "").length < LAST_WORDS,
          }),
      },
    }),
  ));

const maySignIn = () => {
  if (!URL_BASE || !KEY) return false;
  try {
    return cameBack === "yes" || localStorage.getItem(SESSION_KEY) !== null;
  } catch {
    return false;
  }
};

/** Whether Google sign-in is switched on in the database's settings, and it can be reached. */
export async function canSignIn(): Promise<boolean> {
  if (!URL_BASE || !KEY) return false;
  try {
    const r = await fetch(`${URL_BASE}/auth/v1/settings`, { headers: { apikey: KEY } });
    const settings = (await r.json()) as { external?: { google?: boolean } };
    return settings.external?.google === true;
  } catch {
    return false;
  }
}

/** Leaves the page for Google, which sends the player back to the city they were in. */
export async function signIn(): Promise<boolean> {
  try {
    const { error } = await (
      await connect()
    ).auth.signInWithOAuth({
      provider: "google",
      options: { redirectTo: `${location.origin}${location.pathname}?city=${CITY.id}` },
    });
    return !error;
  } catch {
    return false;
  }
}

/** Signs out on this device. The town stays here and in the account. */
export async function signOut(save: Save): Promise<void> {
  if (account.status !== "ask") await sync(save);
  await inTurn(async () => {
    await (await connect()).auth.signOut({ scope: "local" });
    forget();
    set(OFF);
  });
}

/** Deletes the account and the towns in it. The towns on this device stay. */
export const deleteAccount = (): Promise<boolean> =>
  inTurn(async () => {
    try {
      const db = await connect();
      const { error } = await db.rpc("delete_account");
      if (error) return false;
      await db.auth.signOut({ scope: "local" });
      forget();
      set(OFF);
      return true;
    } catch {
      return false;
    }
  });

// ---- Keeping the two in step

let queue: Promise<unknown> = Promise.resolve();
/** One thing at a time, so that two saves can't cross. */
function inTurn<T>(work: () => Promise<T>): Promise<T> {
  const next = queue.then(work, work);
  queue = next.catch(() => {});
  return next;
}

/** Runs with the signed-in player, or marks the account as signed out or out of reach. */
async function asPlayer(work: (db: SupabaseClient, user: string) => Promise<void>) {
  if (!maySignIn()) return;
  try {
    const db = await connect();
    const { data, error } = await db.auth.getSession();
    if (error) throw error;
    if (!data.session) return set(OFF);
    if (account.status === "off") set({ status: "busy" });
    set({ email: data.session.user.email ?? null });
    await work(db, data.session.user.id);
  } catch {
    // Offline, or the database is asleep. The town is safe in the browser until the next try.
    if (account.status !== "ask") set({ status: "waiting" });
  }
}

/** Sends a town, unless the account holds a version this device hasn't seen. */
async function send(db: SupabaseClient, user: string, town: Town, rev: number, city = CITY) {
  const { data, error } = await db.rpc("save_town", { p_city: city.id, p_town: town, p_rev: rev });
  if (error) throw error;
  if (typeof data !== "number") return false;
  writeKnown(user, data, town, city);
  if (city.id === CITY.id) set({ status: "saved", savedAt: Date.now(), other: null });
  return true;
}

/** Compares versions first, and then sends this town, takes the other one, or asks. */
async function compare(
  db: SupabaseClient,
  user: string,
  town: Town | null,
  take: (town: Town) => void,
  playing = true,
) {
  // Without the towns themselves: they are large, and mostly nothing has changed.
  const { data: rows, error } = await db.from("towns").select("city, rev");
  if (error) throw error;
  const revOf = (c: City) => rows.find((r) => r.city === c.id)?.rev as number | undefined;

  for (const city of CITIES) {
    const there = city.id !== CITY.id && revOf(city) === undefined ? storedTown(city) : null;
    if (!there || !isTown(there) || !there.built?.length) continue;
    try {
      await send(db, user, there, 0, city);
    } catch {
      // It stays on this device. One city the account refuses must not hold up the town being played.
    }
  }

  const known = readKnown(user);
  const rev = revOf(CITY);
  if (rev === undefined || rev === known?.rev) {
    if (town) await send(db, user, town, rev ?? 0);
    else set({ status: "saved" });
    return;
  }
  const { data: row, error: failed } = await db
    .from("towns")
    .select("town, rev, saved_at")
    .eq("city", CITY.id)
    .single();
  if (failed) throw failed;
  if (!isTown(row.town)) throw new Error("not a town");
  const other = { town: row.town, rev: row.rev as number, savedAt: Date.parse(row.saved_at) };
  // Another device was only left open: go on here, without loading the page again for nothing.
  if (town && known && playing && !hasOwnPlay(other.town, known)) {
    if (await send(db, user, town, other.rev)) return;
    throw new Error("saved again meanwhile"); // the next try sees that version
  }
  if (hasOwnPlay(town, known)) return set({ status: "ask", other });
  take(other.town);
  writeKnown(user, other.rev, other.town);
  set({ status: "saved", savedAt: other.savedAt, other: null });
}

/** Puts the account's town in place of this one, and loads the page again to play it. */
function takeAndReload(town: Town): void {
  localStorage.setItem(CITY.saveKey, JSON.stringify(town));
  holdSaving(true);
  location.reload();
}

/**
 * Before the town is read from the browser: fetches a newer one from the account. Gives up after
 * `patience` milliseconds, so that a bad connection never keeps the player out of the game.
 */
export async function fetchNewer(patience = 4000): Promise<void> {
  if (!maySignIn()) return;
  let late = false;
  const work = inTurn(() =>
    asPlayer((db, user) =>
      compare(
        db,
        user,
        storedTown(),
        (town) => {
          // The game is already running on the old town: the next sync() deals with it.
          if (late) throw new Error("too late");
          localStorage.setItem(CITY.saveKey, JSON.stringify(town));
        },
        false,
      ),
    ),
  );
  await Promise.race([work, new Promise((r) => setTimeout(r, patience))]);
  late = true;
}

/** Copies the town being played to the account. `look` first checks for a newer one there. */
export const sync = (save: Save, look = false): Promise<void> =>
  inTurn(async () => {
    // As a page closes to load another town, it must not send the old one.
    if (account.status === "ask" || isHeld()) return;
    await asPlayer(async (db, user) => {
      const known = readKnown(user);
      if (known && !look && (await send(db, user, save, known.rev))) return;
      await compare(db, user, save, takeAndReload);
    });
  });

/** Time passes in a page nobody is looking at. It isn't play, so it is no reason to ask. */
export function skipIdle(from: number, to: number): void {
  try {
    const known = JSON.parse(localStorage.getItem(knownKey(CITY)) ?? "null") as Known | null;
    if (!known) return;
    localStorage.setItem(
      knownKey(CITY),
      JSON.stringify({ ...known, clock: known.clock + to - from }),
    );
  } catch {
    /* the player may be asked once more than needed */
  }
}

/**
 * Settles which town to go on with. The other one is kept as a copy on this device. False if there
 * is no room for that copy, and nothing has changed.
 */
export const choose = (which: "account" | "here", save: Save): Promise<boolean> =>
  inTurn(async () => {
    const other = account.other;
    if (!other) return true;
    if (which === "account") {
      if (!restoreTowns({ [CITY.id]: other.town }, save)) return false;
      await asPlayer(async (_, user) => writeKnown(user, other.rev, other.town));
      location.reload();
      return true;
    }
    if (!keepTown(other.town, "From your account", { auto: true })) return false;
    set({ status: "busy", other: null });
    await asPlayer(async (db, user) => {
      if (!(await send(db, user, save, other.rev))) await compare(db, user, save, takeAndReload);
    });
    return true;
  });
