// Checks the pedestrians: every walker keeps to a pavement of a walkable street, moves at walking
// pace, turns at junctions and is never on a bus-only stretch; fewer are out at night.
import { describe, expect, it } from "vitest";
import { STRIDE_FRAMES, WALK_OFFSET_M, createPeople, stepPeople, walkerPoses } from "./people";
import type { Edge, Graph, LL } from "./traffic";

/** A town square of four streets with a bus-only diagonal. */
function square(): Graph {
  const pos: LL[] = [
    [0, 0],
    [100, 0],
    [100, 100],
    [0, 100],
    [50, 50],
  ];
  const adj: Edge[][] = [[], [], [], [], []];
  const link = (a: number, b: number, cls = 2, busOnly = false) => {
    const len = Math.hypot(pos[a]![0] - pos[b]![0], pos[a]![1] - pos[b]![1]);
    adj[a]!.push({ to: b, len, cls, ...(busOnly ? { busOnly: true } : {}) });
    adj[b]!.push({ to: a, len, cls, ...(busOnly ? { busOnly: true } : {}) });
  };
  link(0, 1, 2);
  link(1, 2, 2);
  link(2, 3, 2);
  link(3, 0, 2);
  link(0, 2, 2, true); // the bus-only short cut across the square
  link(1, 4, 2);
  link(2, 4, 2);
  return {
    pos,
    origin: [17.1, 48.15],
    adj,
    signals: {} as Graph["signals"],
    exits: [],
    near: new Map(),
    tracks: new Map(),
  };
}

const distToSeg = (p: LL, a: LL, b: LL) => {
  const dx = b[0] - a[0];
  const dy = b[1] - a[1];
  const l2 = dx * dx + dy * dy || 1;
  const t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2));
  return Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy);
};

describe("pedestrians", () => {
  const g = square();
  const people = createPeople(g, 7, 200);

  it("walk the streets of every town, on one side of the road", () => {
    expect(people.length).toBeGreaterThan(10);
    for (const w of people) {
      const p = { c: [w.t, 0] as LL };
      const a = g.pos[w.from]!;
      const b = g.pos[w.to]!;
      const ux = (b[0] - a[0]) / w.len;
      const uy = (b[1] - a[1]) / w.len;
      p.c = [a[0] + ux * w.t - uy * w.side * w.off, a[1] + uy * w.t + ux * w.side * w.off];
      const d = distToSeg(p.c, a, b);
      expect(d).toBeGreaterThan(WALK_OFFSET_M * 0.8); // never in the middle of the road
      expect(d).toBeLessThan(WALK_OFFSET_M * 1.2); // on the pavement beside it
    }
    const sides = new Set(people.map((w) => w.side));
    expect(sides.size).toBe(2);
  });

  it("move at walking pace and turn at junctions", () => {
    const before = walkerPoses(g, people).map((p) => p.m);
    const edgesBefore = people.map((w) => `${w.from}-${w.to}`);
    for (let i = 0; i < 120; i++) stepPeople(g, people, 1); // two minutes
    const after = walkerPoses(g, people).map((p) => p.m);
    let moved = 0;
    before.forEach((a, i) => {
      if (Math.hypot(after[i]![0] - a[0], after[i]![1] - a[1]) > 50) moved++;
    });
    expect(moved).toBeGreaterThan(0);
    expect(people.map((w) => `${w.from}-${w.to}`).some((e, i) => e !== edgesBefore[i])).toBe(true);
    for (const w of people) {
      expect(w.t).toBeGreaterThanOrEqual(0);
      expect(w.t).toBeLessThanOrEqual(w.len);
      expect(g.adj[w.from]!.some((e) => e.to === w.to)).toBe(true);
    }
  });

  it("never walk a bus-only stretch", () => {
    for (let i = 0; i < 300; i++) {
      stepPeople(g, people, 0.5);
      for (const w of people) {
        const e = g.adj[w.from]!.find((x) => x.to === w.to)!;
        expect(e.busOnly).toBeUndefined();
      }
    }
  });

  it("swing their legs and arms through the frames of the stride as they walk", () => {
    const walkers = createPeople(g, 11, 50);
    expect(walkerPoses(g, walkers).every((p) => p.frame === STRIDE_FRAMES)).toBe(true); // standing still on the first look
    const seen = new Set<number>();
    for (let i = 0; i < 200; i++) {
      stepPeople(g, walkers, 0.15);
      for (const p of walkerPoses(g, walkers)) {
        expect(p.frame).toBeGreaterThanOrEqual(0);
        expect(p.frame).toBeLessThan(STRIDE_FRAMES);
        seen.add(p.frame);
      }
    }
    expect([...seen].sort()).toEqual([0, 1, 2, 3, 4, 5, 6, 7]);
  });

  it("are fewer out at night than by day", () => {
    expect(walkerPoses(g, people, 0.35).length).toBeLessThan(walkerPoses(g, people, 1).length);
  });
});
