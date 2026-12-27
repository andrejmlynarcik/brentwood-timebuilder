// The save screen: copies of the town kept in this browser, and a file with the towns of every city
// to take to another device. What is kept, and how, is in src/game/backups.ts.
import { useEffect, useRef, useState } from "react";
import { Download, FolderOpen, History, Save as SaveIcon, Trash2, X } from "lucide-react";
import {
  NAME_MAX,
  allTowns,
  backupName,
  backupText,
  dropKept,
  keepTown,
  keptTowns,
  readBackup,
  restoreTowns,
  townSummary,
  type Kept,
  type Towns,
} from "@/game/backups";
import { CITIES, CITY, type City } from "@/game/city";
import type { Save } from "@/game/save";
import { shortMoney } from "./parts";

const when = new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeStyle: "short" });

const NO_ROOM =
  "This browser has no room for another copy. Delete a saved town first, or download a file instead.";
const WRONG_FILE = {
  other: "That file isn't a saved game. Choose one that was downloaded from this screen.",
  newer: "That file comes from a newer version of the game. Refresh this page and try again.",
  damaged: "That file is damaged, so it can't be restored. Your town hasn't changed.",
};

const describe = (town: Partial<Save>, city: City) => {
  const { day, built, money } = townSummary(town);
  const amount = shortMoney(money).replace(CITY.currency, city.currency);
  return `Day ${day} · ${built.toLocaleString("en-GB")} ${built === 1 ? "building" : "buildings"} · ${amount}`;
};

interface Props {
  playing: Save;
  onClose: () => void;
}

export default function Saves({ playing, onClose }: Props) {
  const [kept, setKept] = useState(() => keptTowns());
  const [name, setName] = useState("");
  const [note, setNote] = useState<{ text: string; bad?: boolean } | null>(null);
  /** The towns of a file that was opened, and which of them to restore. */
  const [file, setFile] = useState<{ savedAt: Date | null; towns: Towns } | null>(null);
  const [skipped, setSkipped] = useState<string[]>([]);
  const picker = useRef<HTMLInputElement>(null);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  const keep = () => {
    const title = name.trim() || `Day ${townSummary(playing).day}`;
    if (!keepTown(playing, title)) return setNote({ text: NO_ROOM, bad: true });
    setKept(keptTowns());
    setName("");
    setNote({ text: `Saved as “${title}”.` });
  };

  const remove = (k: Kept) => {
    if (!window.confirm(`Delete “${k.name}”? You can't get it back.`)) return;
    dropKept(k.key);
    setKept(keptTowns());
    setNote(null);
  };

  const restore = (towns: Towns) => {
    if (!restoreTowns(towns, playing)) return setNote({ text: NO_ROOM, bad: true });
    // Loading the page again fetches the land of the restored town before anything is drawn.
    if (towns[CITY.id]) return window.location.reload();
    setFile(null);
    const names = CITIES.filter((c) => towns[c.id]).map((c) => c.name);
    setNote({ text: `${names.join(" and ")} restored. Tap Travel to go there.` });
  };

  const goBackTo = (k: Kept) => {
    const ask = `Go back to “${k.name}”? A copy of your town as it is now is kept in the list.`;
    if (window.confirm(ask)) restore({ [CITY.id]: k.town });
  };

  const download = () => {
    const url = URL.createObjectURL(
      new Blob([backupText(allTowns(playing))], { type: "application/json" }),
    );
    const a = document.createElement("a");
    a.href = url;
    a.download = backupName();
    document.body.append(a);
    a.click();
    a.remove();
    // Some browsers only read the file after asking the player where to put it.
    setTimeout(() => URL.revokeObjectURL(url), 60_000);
    setNote({ text: `Your file is called ${a.download}.` });
  };

  const openFile = async (chosen: File) => {
    setFile(null);
    const read = readBackup(await chosen.text().catch(() => ""));
    if (!read.ok) return setNote({ text: WRONG_FILE[read.why], bad: true });
    setNote(null);
    setSkipped([]);
    setFile(read);
  };

  const inFile = file ? CITIES.filter((c) => file.towns[c.id]) : [];
  const picked = inFile.filter((c) => !skipped.includes(c.id));

  return (
    <div className="absolute inset-0 z-30 overflow-y-auto bg-background p-4">
      <div className="mx-auto max-w-xl pb-10">
        <div className="flex items-center justify-between">
          <h2 className="font-display text-3xl font-semibold">Save and restore</h2>
          <button onClick={onClose} aria-label="Close" className="game-btn bg-card px-3">
            <X className="size-4" />
          </button>
        </div>
        <p className="mt-1 text-sm text-muted-foreground">
          The game saves itself in this browser as you play. Here you can keep copies to go back to,
          or move your towns to another device.
        </p>

        <p
          role="status"
          className={
            note
              ? `mt-4 rounded-lg border-2 border-foreground p-3 text-sm font-medium ${
                  note.bad ? "bg-card text-destructive" : "bg-accent text-accent-foreground"
                }`
              : "sr-only"
          }
        >
          {note?.text}
        </p>

        <section className="mt-6">
          <h3 className="font-display text-xl font-semibold">Saved copies of {CITY.name}</h3>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              keep();
            }}
            className="mt-2 flex gap-2"
          >
            <input
              value={name}
              onChange={(e) => setName(e.target.value)}
              maxLength={NAME_MAX}
              placeholder={`Day ${townSummary(playing).day}`}
              aria-label="Name for this copy"
              className="min-w-0 flex-1 rounded-lg border-2 border-foreground bg-card px-3 py-2 text-base"
            />
            <button className="game-btn shrink-0 bg-primary px-3 text-primary-foreground">
              <SaveIcon className="size-4" /> Save a copy
            </button>
          </form>
          {kept.length === 0 ? (
            <p className="mt-3 text-sm text-muted-foreground">No copies yet.</p>
          ) : (
            <ul className="mt-3 space-y-2">
              {kept.map((k) => (
                <li
                  key={k.key}
                  className="flex items-center justify-between gap-3 rounded-lg border-2 border-foreground bg-card p-3"
                >
                  <div className="min-w-0">
                    <p className="truncate font-semibold">{k.name}</p>
                    <p className="text-xs text-muted-foreground tabular-nums">
                      {describe(k.town, CITY)}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      {when.format(k.at)}
                      {k.auto && " · kept by the game"}
                    </p>
                  </div>
                  <div className="flex shrink-0 gap-2">
                    <button
                      onClick={() => goBackTo(k)}
                      aria-label={`Restore ${k.name}`}
                      className="game-btn bg-accent px-3 text-accent-foreground"
                    >
                      <History className="size-4" /> Restore
                    </button>
                    <button
                      onClick={() => remove(k)}
                      aria-label={`Delete ${k.name}`}
                      className="game-btn bg-card px-3 text-destructive"
                    >
                      <Trash2 className="size-4" />
                    </button>
                  </div>
                </li>
              ))}
            </ul>
          )}
          <p className="mt-2 text-xs text-muted-foreground">
            These copies are only in this browser, and clearing its data deletes them. Download a
            file to be safe.
          </p>
        </section>

        <section className="mt-8">
          <h3 className="font-display text-xl font-semibold">Move to another device</h3>
          <p className="mt-1 text-sm text-muted-foreground">
            The file holds your town in every city. Send it to your other phone or computer, open
            the game there and choose it on this screen.
          </p>
          <div className="mt-3 flex flex-wrap gap-2">
            <button
              onClick={download}
              className="game-btn flex-1 whitespace-nowrap bg-primary px-3 text-primary-foreground"
            >
              <Download className="size-4" /> Download a file
            </button>
            <button
              onClick={() => picker.current?.click()}
              className="game-btn flex-1 whitespace-nowrap bg-card px-3 text-card-foreground"
            >
              <FolderOpen className="size-4" /> Restore from a file
            </button>
            {/* Any kind of file can be chosen, because some phones grey out .json files. */}
            <input
              ref={picker}
              type="file"
              aria-label="Saved game file"
              className="hidden"
              onChange={(e) => {
                const chosen = e.target.files?.[0];
                e.target.value = ""; // so that the same file can be chosen again
                if (chosen) void openFile(chosen);
              }}
            />
          </div>

          {file && (
            <div className="mt-3 rounded-lg border-2 border-foreground bg-card p-3">
              <h4 className="font-semibold">
                {file.savedAt ? `Saved on ${when.format(file.savedAt)}` : "In this file"}
              </h4>
              <ul className="mt-2 space-y-2">
                {inFile.map((c) => (
                  <li key={c.id}>
                    <label className="flex items-start gap-3 text-sm">
                      <input
                        type="checkbox"
                        checked={!skipped.includes(c.id)}
                        onChange={(e) =>
                          setSkipped((s) =>
                            e.target.checked ? s.filter((id) => id !== c.id) : [...s, c.id],
                          )
                        }
                        className="mt-0.5 size-5 shrink-0"
                      />
                      <span>
                        <span className="block font-semibold">{c.name}</span>
                        <span className="text-xs text-muted-foreground tabular-nums">
                          {describe(file.towns[c.id] ?? {}, c)}
                        </span>
                      </span>
                    </label>
                  </li>
                ))}
              </ul>
              <p className="mt-3 text-sm">
                This replaces the towns you tick. A copy of each one as it is now is kept in its
                city's list.
              </p>
              <div className="mt-3 flex gap-2">
                <button
                  onClick={() =>
                    restore(Object.fromEntries(picked.map((c) => [c.id, file.towns[c.id]])))
                  }
                  disabled={picked.length === 0}
                  className="game-btn flex-1 bg-accent px-3 text-accent-foreground disabled:opacity-50"
                >
                  <History className="size-4" /> Restore
                </button>
                <button onClick={() => setFile(null)} className="game-btn bg-card px-3">
                  Cancel
                </button>
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
