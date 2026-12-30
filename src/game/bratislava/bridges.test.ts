// The bridges over the Danube and the boats moored on it. Bratislava is chosen before anything loads.
import { readFileSync, readdirSync } from "node:fs";
import { describe, expect, it, vi } from "vitest";

vi.hoisted(() => {
  process.env["CITY"] = "bratislava";
});
import { buildBridges } from "../../components/game/bridgeModel";
import { buildSite } from "../../components/game/houses/build";
import { Mesh, UNIT } from "../../components/game/houses/mesh";
import { survey } from "../../components/game/houses/outline";
import { BOAT_PLOTS, withBoat } from "../boats";
import { BRIDGES, BRIDGE_ORIGIN, onGround, roadHeight } from "../bridges";
import { FLYOVER_ORIGIN, unpackFlyovers, type RawFlyovers } from "../flyovers";
import { glbModelFor } from "../glbModels";
import { tileIdAt } from "../grid";
import { withName } from "../plotNames";
import { withPub } from "../pubs";
import { plotLabel, plotPeople, type DrawnPlot } from "../rules";
import type { TileData } from "../tileLoader";
import { KX, KY, type LL } from "../traffic";

const dir = "public/data/bratislava/tiles";
const tiles = new Map(
  readdirSync(dir)
    .filter((f) => /^-?\d+_\d+\.json$/.test(f))
    .map((f) => [
      f.slice(0, -5),
      JSON.parse(readFileSync(`${dir}/${f}`, "utf8")) as TileData & { plots: DrawnPlot[] },
    ]),
);
const lonLat = (p: { x: number; y: number }): LL => [
  BRIDGE_ORIGIN[0] + p.x / KX,
  BRIDGE_ORIGIN[1] + p.y / KY,
];
const metres = (a: LL, b: LL) => Math.hypot((a[0] - b[0]) * KX, (a[1] - b[1]) * KY);

describe("the bridges over the Danube", () => {
  it("are the five that cross the river on the map", () => {
    expect(BRIDGES.map((b) => b.id)).toEqual([
      "lanfranconi",
      "snp",
      "stary",
      "apollo",
      "pristavny",
    ]);
  });

  it("rise from the ground and come back down to it, without a step a car could not climb", () => {
    for (const b of BRIDGES) {
      const [from, to] = b.span;
      expect(b.height(from), b.name).toBeCloseTo(0, 1);
      expect(b.height(to), b.name).toBeCloseTo(0, 1);
      expect(b.height((from + to) / 2), b.name).toBeGreaterThan(6);
      for (let s = from; s < to; s++)
        expect(Math.abs(b.height(s + 1) - b.height(s)), `${b.name} at ${s}`).toBeLessThan(0.12);
    }
  });

  it("lift what drives along them, and not what passes underneath", () => {
    for (const b of BRIDGES.filter((x) => x.id !== "stary")) {
      const { way, height } = b.roads.reduce((a, r) => (r.way.length > a.way.length ? r : a));
      const s = [...Array(Math.floor(way.length)).keys()].reduce((a, x) =>
        height(x) > height(a) ? x : a,
      );
      const [p, q] = [way.point(s), way.point(s + 1)];
      const len = Math.hypot(q.x - p.x, q.y - p.y);
      const [ux, uy] = [(q.x - p.x) / len, (q.y - p.y) / len];
      expect(roadHeight(lonLat(p), ux, uy, 0).z, b.name).toBeGreaterThan(6);
      expect(roadHeight(lonLat(p), -uy, ux, 0).z, `under ${b.name}`).toBe(0);
    }
  });

  it("clear the roofs of the houses under the ramps of Most SNP", () => {
    const { roads } = unpackFlyovers(
      JSON.parse(readFileSync("public/data/bratislava/flyovers.json", "utf8")) as RawFlyovers,
    );
    const snp = BRIDGES.find((b) => b.id === "snp")!;
    const plots = [...tiles.values()].flatMap((t) => t.plots);
    const NEAR_M = 150; // further than either house reaches
    for (const id of [1008351, 1008356]) {
      const plot = plots.find((p) => p.id === id)!;
      const m = new Mesh();
      for (const site of survey([plot], [], plot.c)) buildSite(m, site, plot.c);
      const { pos, index } = m.done();
      const corner = (i: number) =>
        [0, 1, 2].map((k) => (pos[(index[i] ?? 0) * 4 + k] ?? 0) / UNIT);
      const [x0, y0] = [(plot.c[0] - FLYOVER_ORIGIN[0]) * KX, (plot.c[1] - FLYOVER_ORIGIN[1]) * KY];
      // Only the main roads near the house: looking at all of them for every point takes seconds.
      const near = roads.flatMap(({ cls, pts }) =>
        cls === 0
          ? pts
              .slice(1)
              .map((q, j) => [pts[j]!, q] as const)
              .filter(([p, q]) =>
                [0, 1].every(
                  (k) =>
                    Math.min(p[k]!, q[k]!) < [x0, y0][k]! + NEAR_M &&
                    Math.max(p[k]!, q[k]!) > [x0, y0][k]! - NEAR_M,
                ),
              )
          : [],
      );
      let least = Infinity;
      let under = 0;
      const clear = (z: number, deck: number, thick: number) => {
        under++;
        least = Math.min(least, deck - thick - z);
      };
      for (let i = 0; i < index.length; i += 3) {
        const [a, b, c] = [corner(i), corner(i + 1), corner(i + 2)];
        for (let u = 0; u <= 10; u++)
          for (let v = 0; v <= 10 - u; v++) {
            const at = (k: number) =>
              a[k]! + ((b[k]! - a[k]!) * u) / 10 + ((c[k]! - a[k]!) * v) / 10;
            const [x, y, z] = [x0 + at(0), y0 + at(1), at(2)];
            const deck = snp.axis.nearest([x, y]);
            if (deck.d < snp.road) clear(z, snp.height(deck.s), 1.1);
            for (const r of snp.slips) {
              const n = r.way.nearest([x, y]);
              if (n.d < 3.2 && n.s < r.down) clear(z, r.height(n.s), 0.9);
            }
            for (const [p, q] of near) {
              const [dx, dy] = [q[0] - p[0], q[1] - p[1]];
              const t = ((x - p[0]) * dx + (y - p[1]) * dy) / (dx * dx + dy * dy || 1);
              const off = Math.abs((x - p[0]) * dy - (y - p[1]) * dx) / (Math.hypot(dx, dy) || 1);
              if (t >= 0 && t <= 1 && off < 3.5) clear(z, p[2] + (q[2] - p[2]) * t, 0.8);
            }
          }
      }
      expect(under, String(id)).toBeGreaterThan(0);
      expect(least, String(id)).toBeGreaterThan(0.2);
    }
  });

  it("take their roads off the flat map", () => {
    let cut = 0;
    for (const t of tiles.values())
      for (const [, line] of t.roads) {
        const left = onGround(line, 0);
        if (left.length !== 1 || left[0]?.length !== line.length) cut++;
      }
    expect(cut).toBeGreaterThan(20);
  });

  it("are drawn whole, on tiles the player can open, with no broken corner", () => {
    const parts = buildBridges();
    let triangles = 0;
    for (const [id, { solid, lamps }] of parts) {
      expect(tiles.has(id), id).toBe(true);
      for (const part of [solid, lamps]) {
        expect(part.at.every(Number.isFinite)).toBe(true);
        expect(part.at.length).toBe(part.colours.length * 9);
        triangles += part.colours.length;
      }
    }
    expect(triangles).toBeGreaterThan(10_000);
    expect(triangles).toBeLessThan(150_000); // for phones
  });
});

describe("the boats on the Danube", () => {
  const plots = new Map([...tiles.values()].flatMap((t) => t.plots.map((p) => [p.id, p] as const)));

  it("are boats with a model, and nobody lives on them", () => {
    for (const id of BOAT_PLOTS) {
      const p = withBoat(withPub(withName(plots.get(id)!)));
      expect(p.boat, String(id)).toBe(true);
      expect(plotPeople(p), String(id)).toBe(0);
      const at = glbModelFor(p)?.at;
      expect(at && metres(at, p.c), String(id)).toBeLessThan(0.5);
    }
    expect(plotLabel({ k: "generic", boat: true })).toBe("Boat");
    expect(withBoat(withPub(plots.get(1005914)!))).toMatchObject({ k: "shop", pub: true });
  });

  it("are every building that stands in the river", () => {
    const inside = ([x, y]: LL, ring: LL[]) =>
      ring.reduce((odd, [x1, y1], i) => {
        const [x2, y2] = ring[(i + 1) % ring.length]!;
        return y1 > y !== y2 > y && x < ((x2 - x1) * (y - y1)) / (y2 - y1) + x1 ? !odd : odd;
      }, false);
    // The treatment tanks at the edge of the city stand in basins, not in the river.
    const river = ["6_13", "7_13", "8_13", "9_13", "10_13", "11_13", "12_12", "13_12"];
    for (const id of river)
      for (const p of tiles.get(id)?.plots ?? []) {
        if (p.k === "park" || BOAT_PLOTS.includes(p.id) || tileIdAt(p.c) !== id) continue;
        const wet = tiles.get(id)!.water.some((g) => inside(p.c, g as unknown as LL[]));
        expect(wet, `${p.id} ${p.n ?? ""}`).toBe(false);
      }
  });
});
