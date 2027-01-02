// Finds the named streets that no traffic drives on, such as Panská or Oxford Street, and adds them
// to public/data/network.json for people to walk. Farm lanes and park roads, with hardly a building
// beside them, are left out. Run after drives.ts or tiles.py:
//   bun tools/osm/walks.ts   (CITY=bratislava or london for the others)
import { writeFileSync } from "node:fs";
import { KX, KY, networkFrom, type LL } from "../../src/game/traffic";
import { DIR, ground, read } from "./ground";

const ROAD_NEAR_M = 6; // a street this close to one with traffic is the same street
const PLOT_NEAR_M = 30;
const PLOTS_PER_100M = 3;
const SHOPS_PER_100M = 1; // from here on a street is as busy as a main road
const STEP_M = 3;

const m = ([x, y]: LL): LL => [x * KX, y * KY];
const gap = (a: LL, b: LL) => Math.hypot(a[0] - b[0], a[1] - b[1]);
function* along(line: LL[]) {
  for (let i = 1; i < line.length; i++) {
    const [a, b] = [m(line[i - 1]!), m(line[i]!)];
    const n = Math.max(1, Math.ceil(gap(a, b) / STEP_M));
    for (let k = 0; k < n; k++) {
      const f = (k + 0.5) / n;
      yield [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f] as LL;
    }
  }
}
/** What lies within r metres of a point, out of things filed by where they are. */
function finder<T>(r: number, all: Iterable<[LL, T]>) {
  const squares = new Map<string, [LL, T][]>();
  for (const one of all) {
    const key = `${Math.floor(one[0][0] / r)} ${Math.floor(one[0][1] / r)}`;
    squares.set(key, [...(squares.get(key) ?? []), one]);
  }
  return function* (p: LL) {
    const [x, y] = [Math.floor(p[0] / r), Math.floor(p[1] / r)];
    for (const i of [x - 1, x, x + 1])
      for (const j of [y - 1, y, y + 1])
        for (const [at, what] of squares.get(`${i} ${j}`) ?? []) if (gap(at, p) < r) yield what;
  };
}

const raw = read<Parameters<typeof networkFrom>[0]>("network.json");
const driven = finder(
  ROAD_NEAR_M,
  networkFrom(raw).roads.flatMap((r) =>
    r.tram ? [] : [...along(r.line)].map((p): [LL, true] => [p, true]),
  ),
);
const plots = finder(
  PLOT_NEAR_M,
  ground.plots.flatMap((plot) => plot.g.map((c): [LL, typeof plot] => [m(c), plot])),
);

const walks: number[][] = [];
const names = new Set<string>();
for (const { cls, line, name } of ground.roads) {
  if (!name || cls > 2) continue;
  const points = [...along(line)];
  const free = points.filter((p) => driven(p).next().done);
  if (free.length < points.length / 2) continue;
  const beside = new Set(points.flatMap((p) => [...plots(p)]));
  const hundreds = (points.length * STEP_M) / 100;
  if (beside.size < hundreds * PLOTS_PER_100M) continue;
  const shops = [...beside].filter((plot) => plot.k === "shop" || plot.k === "pub").length;
  let [x, y] = [0, 0];
  const busy = shops > 0 && shops >= hundreds * SHOPS_PER_100M;
  walks.push([
    busy ? 0 : 2, // a main road or a street, as in the list of roads
    ...line.flatMap((p) => {
      const [px, py] = [Math.round(p[0] * 1e6), Math.round(p[1] * 1e6)];
      const step = [px - x, py - y];
      [x, y] = [px, py];
      return step;
    }),
  ]);
  names.add(busy ? name.toUpperCase() : name);
}
raw.walks = walks;
writeFileSync(`${DIR}/network.json`, JSON.stringify(raw));
console.log(walks.length, "pieces of street to walk:", [...names].sort().join(", "));
