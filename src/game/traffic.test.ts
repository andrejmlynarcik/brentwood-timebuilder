import { describe, expect, it } from "vitest";
import {
  EMPTY_STREET,
  STOP_GAP_M,
  activeVehicles,
  scatterLamps,
  createTraffic,
  signalPhase,
  stepTraffic,
  type LL,
  type StreetData,
  type Vehicle,
} from "./traffic";

// A straight road of three points about 69 m apart, with something at the middle one.
const line: LL[] = [
  [0.3, 51.62],
  [0.301, 51.62],
  [0.302, 51.62],
];
const roads = [{ cls: 0, line }];
const car = (kind: Vehicle["kind"]): Vehicle => ({
  kind,
  from: 0,
  to: 1,
  s: 30,
  len: 69.2,
  cls: 0,
  pace: 1,
  wait: 0,
  tint: 0,
});

describe("traffic lights", () => {
  it("go green, amber, red and round again", () => {
    expect([0, 9, 10, 11, 12, 23, 24].map((t) => signalPhase(0, t))).toEqual([0, 0, 1, 1, 2, 2, 0]);
  });

  it("hold a car at a red light and let it go on green", () => {
    const street: StreetData = { ...EMPTY_STREET, signals: [line[1] as LL] };
    const sim = createTraffic(roads, street, { cars: 0, buses: false });
    const v = car("car");
    sim.vehicles.push(v);
    sim.t = 12; // light 0 is red from 12 s to 24 s
    for (let i = 0; i < 100; i++) stepTraffic(sim, 0.1);
    expect(v.to).toBe(1);
    expect(v.s).toBeCloseTo(v.len - STOP_GAP_M, 5);
    for (let i = 0; i < 40; i++) stepTraffic(sim, 0.1); // now 26 s: green again
    expect(v.from).toBe(1);
  });
});

describe("trains", () => {
  it("call at the station before carrying on", () => {
    const track: LL[] = [
      [0.28, 51.613],
      [0.32, 51.613],
    ];
    const street: StreetData = {
      ...EMPTY_STREET,
      tracks: [track],
      station: { c: [0.3, 51.6131], name: "Brentwood", line: "Elizabeth" },
    };
    const sim = createTraffic(roads, street, { cars: 0, buses: false });
    const train = sim.trains[0]!;
    let stoppedAt: number | null = null;
    for (let i = 0; i < 1200 && stoppedAt === null; i++) {
      stepTraffic(sim, 0.1);
      if (train.wait > 0 && train.called) stoppedAt = train.s;
    }
    // The station is 20 km * 0.02 / ... = 1384 m along; the train's middle stops level with it.
    expect(stoppedAt).toBeCloseTo(1384 + 55, 0);
  });
});

describe("traffic density", () => {
  it("puts only a share of the cars on the road", () => {
    const sim = createTraffic(roads, EMPTY_STREET, { cars: 20, buses: false });
    expect(activeVehicles(sim, 1)).toHaveLength(20);
    expect(activeVehicles(sim, 0.1)).toHaveLength(2);
  });
});

describe("scattered street lamps", () => {
  it("stand beside the road, the same every time, and leave room for real lamps", () => {
    const lamps = scatterLamps(roads, []);
    expect(lamps.length).toBeGreaterThanOrEqual(2);
    expect(scatterLamps(roads, [])).toEqual(lamps);
    for (const p of lamps) expect(Math.abs(p[1] - 51.62) * 110540).toBeCloseTo(7.5, 3);
    expect(scatterLamps(roads, lamps)).toHaveLength(0);
  });
});
