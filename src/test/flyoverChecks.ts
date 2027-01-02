// What must hold for the flyovers of each city, whichever is chosen when this is imported.
import { readFileSync, readdirSync } from "node:fs";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { buildFlyovers } from "@/components/game/flyoverModel";
import { onGround, roadHeight } from "@/game/bridges";
import { CITY } from "@/game/city";
import { setFlyovers, unpackFlyovers, type RawFlyovers, type V3 } from "@/game/flyovers";
import { networkFrom, KX, KY, type LL, type RawNetwork } from "@/game/traffic";
import type { TileData } from "@/game/tileLoader";

const read = <T>(f: string) => JSON.parse(readFileSync(`public/${CITY.data}/${f}`, "utf8")) as T;

/** Heights where two stretches cross, if they do. */
function crossing(a: V3, b: V3, c: V3, d: V3): [number, number] | null {
  const [ux, uy, vx, vy] = [b[0] - a[0], b[1] - a[1], d[0] - c[0], d[1] - c[1]];
  const by = ux * vy - uy * vx;
  if (Math.abs(by) < 1e-6) return null;
  const s = ((c[0] - a[0]) * vy - (c[1] - a[1]) * vx) / by;
  const t = ((c[0] - a[0]) * uy - (c[1] - a[1]) * ux) / by;
  if (s < 0 || s > 1 || t < 0 || t > 1) return null;
  return [a[2] + (b[2] - a[2]) * s, c[2] + (d[2] - c[2]) * t];
}

interface Limits {
  /** At least this many places where roads are off the ground. */
  lifted: number;
  /** At most this many where the map leaves too little length to climb for full headroom. */
  tight: number;
  /** At most this many steps in a road: one tram track, where it meets the Old Bridge. */
  steps: number;
}

export function flyoverChecks(least: Limits) {
  const all = unpackFlyovers(read<RawFlyovers>("flyovers.json"));

  describe(`the flyovers and underpasses of ${CITY.name}`, () => {
    beforeAll(() => setFlyovers(all));
    afterAll(() => setFlyovers(null));

    it("have a height for every point and a sign for every stretch", () => {
      expect(all.roads.length).toBeGreaterThan(300);
      for (const { pts, signs } of all.roads) {
        expect(signs.length).toBe(pts.length - 1);
        for (const p of pts) {
          expect(p.every(Number.isFinite)).toBe(true);
          expect(Math.abs(p[2])).toBeLessThan(14);
        }
      }
    });

    it("leave room for a bus wherever one road passes over another", () => {
      const stretches = all.roads.flatMap(({ pts }) =>
        pts.slice(1).map((b, i): [V3, V3] => [pts[i] as V3, b]),
      );
      const squares = new Map<string, number[]>();
      stretches.forEach(([a, b], i) => {
        for (let x = Math.floor(Math.min(a[0], b[0]) / 50); x <= Math.max(a[0], b[0]) / 50; x++)
          for (let y = Math.floor(Math.min(a[1], b[1]) / 50); y <= Math.max(a[1], b[1]) / 50; y++)
            squares.set(`${x}_${y}`, [...(squares.get(`${x}_${y}`) ?? []), i]);
      });
      let over = 0;
      const tight = new Set<string>();
      for (const near of squares.values())
        for (const i of near)
          for (const j of near) {
            if (j <= i) continue;
            const [a, b] = stretches[i] as [V3, V3];
            const [c, d] = stretches[j] as [V3, V3];
            const z = crossing(a, b, c, d);
            const gap = z ? Math.abs(z[0] - z[1]) : 0;
            if (gap > 4.6) over++;
            // Roads that meet are level with each other.
            else if (gap > 0.8) tight.add(`${Math.round(a[0])},${Math.round(a[1])} ${gap}`);
          }
      expect(over).toBeGreaterThan(least.lifted / 2);
      expect([...tight].length, [...tight].join("; ")).toBeLessThanOrEqual(least.tight);
    });

    it("carry traffic up and down without a step", () => {
      let lifted = 0;
      const steps: string[] = [];
      for (const { cls, line } of networkFrom(read<RawNetwork>("network.json")).roads) {
        let was: number | null = null;
        for (let i = 1; i < line.length; i++) {
          const [a, b] = [line[i - 1] as LL, line[i] as LL];
          const [dx, dy] = [(b[0] - a[0]) * KX, (b[1] - a[1]) * KY];
          const len = Math.hypot(dx, dy);
          if (len < 0.01) continue;
          const n = Math.ceil(len / 3);
          for (let k = 0; k <= n; k++) {
            const c: LL = [a[0] + ((b[0] - a[0]) * k) / n, a[1] + ((b[1] - a[1]) * k) / n];
            const { z } = roadHeight(c, dx / len, dy / len, cls);
            if (Math.abs(z) > 0.5) lifted++;
            if (was !== null && Math.abs(z - was) > 0.8) steps.push(c.join());
            was = z;
          }
        }
      }
      expect(lifted).toBeGreaterThan(least.lifted);
      expect(steps.length, steps.join(" ")).toBeLessThanOrEqual(least.steps);
    });

    it("take their roads off the flat map", () => {
      let cut = 0;
      for (const f of readdirSync(`public/${CITY.data}/tiles`)) {
        if (f === "index.json") continue;
        for (const [cls, line] of read<TileData>(`tiles/${f}`).roads)
          if (cls < 3 && onGround(line, cls).length !== 1) cut++;
      }
      expect(cut).toBeGreaterThan(least.lifted / 2);
    }, 15000);

    it("are drawn without a broken corner, and lightly enough for a phone", () => {
      let triangles = 0;
      let most = 0;
      for (const { solid, edge, road, mask } of buildFlyovers(all).values()) {
        for (const at of [solid.at, edge.at, road.at, mask]) {
          expect(at.every(Number.isFinite)).toBe(true);
          expect(at.length % 9).toBe(0);
        }
        for (const { at, uv } of [edge, road]) expect(uv.length / 2).toBe(at.length / 3);
        const here = (solid.at.length + edge.at.length + road.at.length + mask.length) / 9;
        triangles += here;
        most = Math.max(most, here);
      }
      expect(triangles).toBeGreaterThan(10_000);
      expect(most).toBeLessThan(25_000);
    });
  });
}
