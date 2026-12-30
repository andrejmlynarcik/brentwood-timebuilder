import { describe, expect, it } from "vitest";
import type { DrawnPlot } from "@/game/rules";
import { buildSite } from "./build";
import { Mesh, UNIT, WIN, type P2 } from "./mesh";
import { survey } from "./outline";
import { wallsOf } from "./slovak";
import { lookAt } from "./slovakAreas";

const NIVY: P2 = [17.1314, 48.15];
const OSTREDKY: P2 = [17.1686, 48.1603];
const PRIEVOZ: P2 = [17.1679, 48.143];
const KOLIBA: P2 = [17.1064, 48.169];
const PETRZALKA: P2 = [17.1149, 48.12];
const DLHE_DIELY: P2 = [17.0465, 48.1565];
const DUBRAVKA: P2 = [17.036, 48.1885];
const KUTIKY: P2 = [17.0295, 48.1605];
const DEVIN: P2 = [16.985, 48.1745];
const KARLOVES: P2 = [17.0527, 48.1592];
const RIVIERA: P2 = [17.063, 48.1498];
const GRUNTY: P2 = [17.0685, 48.1585];
const plot = (
  c: P2,
  y: NonNullable<DrawnPlot["y"]>,
  h: number,
  k: DrawnPlot["k"] = "home",
  a = 120,
) => ({
  c,
  y,
  h,
  k,
  a,
});

describe("lookAt", () => {
  it("never draws four floors as a villa in the east", () => {
    expect(lookAt(plot(NIVY, "v", 13.4))).toBe("w");
    expect(lookAt(plot(OSTREDKY, "v", 13.4))).toBe("b");
    expect(lookAt(plot(KOLIBA, "v", 13.4))).toBe("w");
  });
  it("keeps the panel blocks of Petržalka to Petržalka", () => {
    expect(lookAt(plot(PETRZALKA, "p", 28.4))).toBe("p");
    expect(lookAt(plot(OSTREDKY, "p", 28.4))).toBe("b");
    expect(lookAt(plot(PRIEVOZ, "p", 25.4))).toBe("b");
  });
  it("gives the west districts their own looks: estates, hill houses and the old village", () => {
    expect(lookAt(plot(DLHE_DIELY, "p", 28.4))).toBe("e");
    expect(lookAt(plot(DUBRAVKA, "p", 25.4))).toBe("d");
    expect(lookAt(plot(DUBRAVKA, "p", 34.4))).toBe("b");
    expect(lookAt(plot(DUBRAVKA, "f", 16.4))).toBe("w");
    expect(lookAt(plot(KUTIKY, "v", 7.5))).toBe("k");
    expect(lookAt(plot(DEVIN, "v", 7.5))).toBe("h");
    expect(lookAt(plot(DEVIN, "p", 25.4))).toBe("b");
    expect(lookAt(plot(DEVIN, "p", 13.4))).toBe("w");
  });
  it("gives the old Karlova Ves blocks, the campus and modern flats their own looks", () => {
    expect(lookAt(plot(KARLOVES, "f", 13.4))).toBe("r");
    expect(lookAt(plot(KARLOVES, "p", 40.4))).toBe("n");
    expect(lookAt(plot(RIVIERA, "p", 28.4))).toBe("n");
    expect(lookAt(plot(GRUNTY, "f", 16.4, "civic", 1200))).toBe("c");
    expect(lookAt(plot(GRUNTY, "f", 16.4, "generic", 1500))).toBe("c");
    expect(lookAt(plot(GRUNTY, "p", 28.4))).toBe("n");
  });
  it("leaves buildings outside the west boroughs alone, even beside them", () => {
    expect(lookAt(plot([17.084, 48.156], "f", 16.4, "civic", 1200))).toBe("f");
    expect(lookAt(plot([17.081, 48.165], "v", 7.5))).toBe("v");
  });
  it("leaves houses, halls and town houses as the map has them", () => {
    expect(lookAt(plot(PRIEVOZ, "v", 7.5))).toBe("v");
    expect(lookAt(plot(KOLIBA, "v", 7.5))).toBe("k");
    expect(lookAt(plot(OSTREDKY, "f", 16.4, "civic"))).toBe("f");
    expect(lookAt(plot(NIVY, "t", 16.4))).toBe("t");
  });
});

describe("the buildings of the east", () => {
  const build = (
    c: P2,
    y: NonNullable<DrawnPlot["y"]>,
    h: number,
    w: number,
    d: number,
    id = 1000001,
  ) => {
    const kx = 111320 * Math.cos((c[1] * Math.PI) / 180);
    const ring: P2[] = [
      [0, 0],
      [w, 0],
      [w, d],
      [0, d],
      [0, 0],
    ];
    const g = ring.map(([a, b]): P2 => [c[0] + a / kx, c[1] + b / 110540]);
    const p: DrawnPlot = { id, k: "home", h, a: w * d, c, y, g };
    const m = new Mesh();
    for (const s of survey([p], [], c)) buildSite(m, s, c);
    const a = m.done();
    const top = Math.max(...a.pos.filter((_, i) => i % 4 === 2)) / UNIT;
    const wins = new Set(a.fac.filter((_, i) => i % 4 === 2));
    return { p, top, wins, triangles: a.index.length / 3 };
  };

  it("have roofs above the solid that catches taps, and few triangles", () => {
    for (const [c, y, h, w, d] of [
      [NIVY, "v", 13.4, 15, 12],
      [OSTREDKY, "p", 28.4, 60, 12],
      [KOLIBA, "v", 7.5, 14, 13],
      [PRIEVOZ, "v", 7.5, 11, 10],
    ] as const)
      for (let id = 1000001; id < 1000020; id++) {
        const b = build(c, y, h, w, d, id);
        expect(b.top).toBeGreaterThan(wallsOf(b.p));
        expect(b.top).toBeLessThan(h + 5);
        expect(b.triangles).toBeLessThan(250);
      }
  });
  it("put balconies on the blocks of Ostredky", () => {
    expect(build(OSTREDKY, "p", 28.4, 60, 12).wins.has(WIN.balcony)).toBe(true);
  });
  it("draws the new western looks with roofs and few triangles", () => {
    for (const [c, y, h, k] of [
      [DUBRAVKA, "p", 25.4, "home"],
      [DUBRAVKA, "p", 34.4, "home"],
      [DUBRAVKA, "f", 16.4, "home"],
      [DLHE_DIELY, "p", 28.4, "home"],
      [KARLOVES, "f", 13.4, "home"],
      [RIVIERA, "p", 28.4, "home"],
      [GRUNTY, "f", 16.4, "civic"],
      [DEVIN, "v", 7.5, "home"],
    ] as const) {
      const b = build(c, y, h, 14, 11, 1000001);
      expect(b.top).toBeGreaterThan(wallsOf(b.p));
      expect(b.top).toBeLessThan(h + 5);
      expect(b.triangles).toBeLessThan(300);
    }
  });
});
