// The online account on the save screen, and the question of which town to go on with when one was
// played on two devices. How they are kept in step is in src/game/account.ts.
import { useEffect, useState } from "react";
import { Cloud, LogOut, Smartphone, Trash2 } from "lucide-react";
import {
  cameBack,
  canSignIn,
  choose,
  deleteAccount,
  signIn,
  signOut,
  type Account,
} from "@/game/account";
import { CITY } from "@/game/city";
import type { Save } from "@/game/save";
import { useAccount } from "@/game/useAccount";
import { townLine, when } from "./parts";

export default function AccountPanel({ playing }: { playing: Save }) {
  const account = useAccount();
  const [ready, setReady] = useState(false);
  const [working, setWorking] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const off = account.status === "off";

  useEffect(() => {
    if (!off) return;
    let gone = false;
    void canSignIn().then((yes) => !gone && setReady(yes));
    return () => {
      gone = true;
    };
  }, [off]);

  const run = async (work: () => Promise<boolean | void>, failed: string) => {
    setWorking(true);
    setProblem(null);
    if ((await work().catch(() => false)) === false) setProblem(failed);
    setWorking(false);
  };

  // Nothing to offer before Google sign-in is switched on, or while the database is out of reach.
  if (off && !ready) return null;

  return (
    <section className="mt-6">
      <h3 className="font-display text-xl font-semibold">Online account</h3>
      {off ? (
        <>
          <p className="mt-1 text-sm text-muted-foreground">
            Sign in, and your towns follow you to any phone or computer you sign in on.
          </p>
          <button
            onClick={() =>
              void run(signIn, "Google could not be reached. Check your connection and try again.")
            }
            disabled={working}
            className="game-btn mt-3 w-full bg-primary text-primary-foreground disabled:opacity-50"
          >
            <Cloud className="size-4" /> Sign in with Google
          </button>
          <p className="mt-2 text-xs text-muted-foreground">
            Your Google name, picture, email address and towns are stored with your account. You can
            delete it here at any time.
          </p>
        </>
      ) : (
        <div className="mt-2 rounded-lg border-2 border-foreground bg-card p-3">
          <p className="truncate font-semibold">{account.email ?? "Signed in"}</p>
          <p className="text-sm text-muted-foreground">
            {account.status === "saved"
              ? `${CITY.name} is saved in your account${account.savedAt ? `, last at ${when.format(account.savedAt)}` : ""}.`
              : account.status === "waiting"
                ? "Your account can't be reached right now. Your town is saved in this browser and goes there later."
                : account.status === "busy"
                  ? "Saving to your account…"
                  : "Choose which town to go on with."}
          </p>
          {account.other && (
            <div className="mt-3 border-t border-border pt-3">
              <TownChoice playing={playing} other={account.other} />
            </div>
          )}
          <div className="mt-3 flex flex-wrap gap-2">
            <button
              onClick={() =>
                void run(() => signOut(playing), "Signing out didn't work. Try again.")
              }
              disabled={working}
              className="game-btn bg-card px-3 disabled:opacity-50"
            >
              <LogOut className="size-4" /> Sign out
            </button>
            <button
              onClick={() => {
                const ask =
                  "Delete your account and the towns saved in it? The towns in this browser stay.";
                if (window.confirm(ask))
                  void run(deleteAccount, "Your account could not be deleted. Try again later.");
              }}
              disabled={working}
              className="game-btn bg-card px-3 text-destructive disabled:opacity-50"
            >
              <Trash2 className="size-4" /> Delete account
            </button>
          </div>
        </div>
      )}
      {(problem || (off && cameBack !== "no")) && (
        <p role="alert" className="mt-2 text-sm font-medium text-destructive">
          {problem ?? "You are not signed in. If you meant to be, try again."}
        </p>
      )}
    </section>
  );
}

/** The town here and the one in the account, when both have been played. */
export function TownChoice({
  playing,
  other,
}: {
  playing: Save;
  other: NonNullable<Account["other"]>;
}) {
  const [noRoom, setNoRoom] = useState(false);
  const pick = (which: "account" | "here") =>
    void choose(which, playing).then((ok) => setNoRoom(!ok));
  const row = "w-full rounded-lg border-2 border-foreground bg-card p-3 text-left";
  return (
    <>
      <h2 className="font-display text-2xl font-semibold">Which {CITY.name} do you want?</h2>
      <p className="mt-1 text-sm text-muted-foreground">
        Your town was also played somewhere else. Choose the one to go on with. The other is kept
        under Save, in this browser.
      </p>
      <div className="mt-3 space-y-2">
        <button onClick={() => pick("account")} className={row}>
          <span className="flex items-center gap-2 font-semibold">
            <Cloud className="size-4 shrink-0" /> The one in your account
          </span>
          <span className="mt-1 block text-xs text-muted-foreground tabular-nums">
            {townLine(other.town, CITY)} · saved {when.format(other.savedAt)}
          </span>
        </button>
        <button onClick={() => pick("here")} className={row}>
          <span className="flex items-center gap-2 font-semibold">
            <Smartphone className="size-4 shrink-0" /> The one on this device
          </span>
          <span className="mt-1 block text-xs text-muted-foreground tabular-nums">
            {townLine(playing, CITY)}
          </span>
        </button>
      </div>
      {noRoom && (
        <p role="alert" className="mt-2 text-sm font-medium text-destructive">
          This browser has no room to keep the other town. Delete a saved copy first.
        </p>
      )}
    </>
  );
}
