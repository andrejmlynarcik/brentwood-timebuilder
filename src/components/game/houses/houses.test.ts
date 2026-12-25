import { describe, expect, it } from "vitest";
import type { DrawnPlot, Kind } from "@/game/rules";
import { buildSite, tapParts } from "./build";
import { Mesh, UNIT, type P2 } from "./mesh";
import { area, frontOf, metresFrom, rectangles, survey, tidy, type Road } from "./outline";

const HERE: P2 = [0.3, 51.62];
const kx = 111320 * Math.cos((HERE[1] * Math.PI) / 180);
const ll = ([x, y]: P2): P2 => [HERE[0] + x / kx, HERE[1] + y / 110540];

/** A plot with its outline in metres from HERE. */
function plot(id: number, ring: P2[], k: Kind = "home", h = 7): DrawnPlot {
  const mid: P2 = [
    ring.reduce((s, p) => s + p[0], 0) / ring.length,
    ring.reduce((s, p) => s + p[1], 0) / ring.length,
  ];
  return { id, k, h, a: Math.abs(area(ring)), c: ll(mid), g: [...ring, ring[0] as P2].map(ll) };
}
const rect = (x: number, y: number, w: number, d: number): P2[] => [
  [x, y],
  [x + w, y],
  [x + w, y + d],
  [x, y + d],
];
const street: Road = { line: [ll([-50, -12]), ll([50, -12])], named: true };

function meshOf(plots: DrawnPlot[]) {
  const m = new Mesh();
  for (const s of survey(plots, [street], HERE)) buildSite(m, s, HERE);
  return m.done();
}

describe("survey", () => {
  it("joins the two halves of a semi and leaves a detached house alone", () => {
    const [a, b, c] = survey(
      [plot(1, rect(0, 0, 6, 9)), plot(2, rect(6, 0, 6, 9)), plot(3, rect(20, 0, 8, 9))],
      [street],
      HERE,
    );
    expect(a?.joined).toBe(2);
    expect(b?.group).toBe(1);
    expect(a?.edges.filter((e) => e.party)).toHaveLength(1);
    expect(c?.joined).toBe(1);
  });

  it("puts the front on the side of the street", () => {
    const [s] = survey([plot(1, rect(0, 0, 6, 9))], [street], HERE);
    expect(s && frontOf(s)?.n[1]).toBeCloseTo(-1);
  });

  it("reads clockwise outlines the same way", () => {
    expect(area(tidy(rect(0, 0, 6, 9).reverse()))).toBeCloseTo(54);
  });
});

describe("rectangles", () => {
  it("splits an L into a main part and a wing", () => {
    const l: P2[] = [
      [0, 0],
      [12, 0],
      [12, 7],
      [4, 7],
      [4, 12],
      [0, 12],
    ];
    expect(rectangles(l, [1, 0])).toHaveLength(2);
  });
  it("gives up on slanting walls", () => {
    expect(
      rectangles(
        [
          [0, 0],
          [10, 0],
          [14, 6],
          [5, 11],
          [-3, 6],
        ],
        [1, 0],
      ),
    ).toBeNull();
  });
});

describe("buildSite", () => {
  const outlines: P2[][] = [
    rect(0, 0, 8, 9),
    rect(0, 0, 45, 8),
    rect(0, 0, 40, 30),
    rect(0, 0, 3, 4),
    [
      [0, 0],
      [10, 0],
      [5, 9],
    ],
  ];
  const kinds: Kind[] = ["home", "shop", "civic", "small", "generic"];

  it("makes every kind of building at every shape, standing on its plot", () => {
    for (const k of kinds)
      for (const ring of outlines) {
        const a = meshOf([plot(7, ring, k)]);
        expect(a.ranges).toEqual([[7, 0, a.index.length]]);
        expect(a.index.length).toBeGreaterThan(0);
        const xs = a.pos.filter((_, i) => i % 4 === 0);
        const zs = a.pos.filter((_, i) => i % 4 === 2);
        const wide = Math.max(...ring.map((p) => p[0]));
        expect(Math.min(...xs) / UNIT).toBeGreaterThan(-2);
        expect(Math.max(...xs) / UNIT).toBeLessThan(wide + 2);
        expect(Math.min(...zs)).toBe(0);
        expect(Math.max(...zs) / UNIT).toBeLessThan(25);
      }
  });

  it("gives both halves of a semi the same walls and roof", () => {
    const colours = (a: ReturnType<typeof meshOf>, i: number) => {
      const [, start, count] = a.ranges[i] ?? [0, 0, 0];
      const first = a.index.slice(start, start + count);
      return new Set([...first].map((v) => a.col.slice(v * 4, v * 4 + 3).join()));
    };
    for (let id = 1; id < 40; id += 2) {
      const a = meshOf([plot(id, rect(0, 0, 6, 9)), plot(id + 1, rect(6, 0, 6, 9))]);
      expect(colours(a, 0)).toEqual(colours(a, 1));
    }
  });
});

describe("tapParts", () => {
  it("stays inside the walls, so it never shows through them", () => {
    const p = plot(1, rect(0, 0, 8, 9));
    const [body] = tapParts(p);
    const m = (body?.ring ?? []).map(metresFrom(HERE));
    expect(Math.min(...m.map((q) => q[0]))).toBeGreaterThan(0.2);
    expect(Math.max(...m.map((q) => q[1]))).toBeLessThan(8.8);
  });
});
