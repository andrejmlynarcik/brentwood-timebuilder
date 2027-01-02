import { readFileSync } from "node:fs";
import { describe, expect, it, vi } from "vitest";

vi.hoisted(() => {
  process.env["CITY"] = "bratislava";
});
import { BUS_ROUTES, BUS_STOPS, typesOn } from "@/game/buses";
import { isTrolleybus } from "@/game/bratislava/fleet";
import {
  KX,
  KY,
  TRAM,
  activeVehicles,
  createTraffic,
  networkFrom,
  setBusFleet,
  type LL,
} from "@/game/traffic";
import { easeTurn, tallAngle } from "./rideCamera";
import { shelterAt } from "./streetLayer";

const net = networkFrom(
  JSON.parse(readFileSync("public/data/bratislava/network.json", "utf8")) as never,
);
const sim = createTraffic(net, { cars: 0, buses: false });

describe("riding along", () => {
  it("turns the short way round, and gets there", () => {
    const near = (3 * Math.PI) / 2 + 1.2;
    expect(easeTurn(0.1, near, 0.1)).toBeLessThan(0.1);
    expect(Math.cos(easeTurn(0.1, near, 10) - near)).toBeCloseTo(1);
  });

  it("shows enough of the street on a phone held either way", () => {
    expect(tallAngle(390, 844)).toBe(75);
    expect(tallAngle(844, 390)).toBe(45);
  });

  it("keeps the vehicle on the road at hours when few others run", () => {
    setBusFleet(sim, Object.fromEntries(BUS_ROUTES.map((r) => [r.no, r.buses])));
    const last = sim.buses.filter((b) => b.vehicle).sort((a, b) => b.rank - a.rank)[0]!;
    expect(activeVehicles(sim, 0.1)).not.toContain(last.vehicle);
    sim.ridden = last;
    expect(activeVehicles(sim, 0.1)).toContain(last.vehicle);
  });

  it("tells trolleybuses from buses and trams", () => {
    const wired = BUS_ROUTES.filter((r) => typesOn(r).some(isTrolleybus));
    expect(wired.map((r) => r.no)).toEqual(expect.arrayContaining(["32", "44", "71", "72"]));
    expect(wired.some((r) => r.tram || !typesOn(r).every(isTrolleybus))).toBe(false);
  });
});

it("has no bus shelter standing where trams run", () => {
  const { graph } = sim;
  const tracks = graph.adj.flatMap((edges, from) =>
    edges.flatMap((e) => (e.cls === TRAM ? [[graph.pos[from]!, graph.pos[e.to]!]] : [])),
  ) as [LL, LL][];
  const stops = [...BUS_STOPS.values()];
  const shelters = stops.flatMap((s) => shelterAt(graph, s.c) ?? []);
  expect(shelters.length).toBeGreaterThan(stops.length * 0.9);
  const inTheWay = shelters.filter(({ c }) => {
    const [x, y] = [(c[0] - graph.origin[0]) * KX, (c[1] - graph.origin[1]) * KY];
    return tracks.some(([a, b]) => {
      const [dx, dy] = [b[0] - a[0], b[1] - a[1]];
      const f = ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy || 1);
      const t = Math.min(1, Math.max(0, f));
      return Math.hypot(a[0] + dx * t - x, a[1] + dy * t - y) < 1.5;
    });
  });
  expect(inTheWay).toEqual([]);
});
