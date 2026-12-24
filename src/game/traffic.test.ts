import { describe, expect, it } from "vitest";
import {
  BUS_STOP_WAIT_S,
  EMPTY_STREET,
  STOP_GAP_M,
  VEHICLE_LEN_M,
  activeVehicles,
  scatterLamps,
  createTraffic,
  newVehicle,
  stepTraffic,
  type LL,
  type StreetData,
  type Vehicle,
  type Traffic,
} from "./traffic";
import { headAspect, type Aspect } from "./signals";

// A straight road of three points about 69 m apart, with something at the middle one.
const line: LL[] = [
  [0.3, 51.62],
  [0.301, 51.62],
  [0.302, 51.62],
];
const roads = [{ cls: 0, line }];
const car = (kind: Vehicle["kind"], s = 30): Vehicle => ({
  ...newVehicle(kind, 0, { to: 1, len: 69.2, cls: 0 }),
  s,
  speed: 11,
});
/** Runs the clock until the lights show this to the first approach. */
const waitFor = (sim: Traffic, show: Aspect) => {
  while (headAspect(sim.graph.signals, 0, sim.t) !== show) sim.t += 0.1;
};

describe("traffic lights", () => {
  // The map marks both stop lines of a crossing, about 14 m apart.
  const road: LL[] = [
    [0.3, 51.62],
    [0.301, 51.62],
    [0.3012, 51.62],
    [0.303, 51.62],
  ];
  const street: StreetData = { ...EMPTY_STREET, signals: [road[1] as LL, road[2] as LL] };
  const start = () => createTraffic([{ cls: 0, line: road }], street, { cars: 0, buses: 0 });

  it.each(["car", "bus"] as const)("hold a %s behind the line on red and let it go on green", (kind) => {
    const sim = start();
    const v = car(kind, 10);
    sim.vehicles.push(v);
    waitFor(sim, "red");
    for (let i = 0; i < 75; i++) stepTraffic(sim, 0.1);
    expect(v.to).toBe(1);
    expect(v.s).toBeCloseTo(v.len - STOP_GAP_M - VEHICLE_LEN_M[kind] / 2, 1);
    waitFor(sim, "green");
    for (let i = 0; i < 60; i++) stepTraffic(sim, 0.1);
    expect(v.from).toBeGreaterThan(0);
  });

  it("only hold traffic coming in, so nobody stops again on the way out", () => {
    const { byLeg } = start().graph.signals;
    expect([...byLeg.keys()].sort()).toEqual(["0>1", "3>2"]);
  });

  it("let a driver who is too close to stop carry on through amber", () => {
    const sim = start();
    const v = car("car", 60);
    sim.vehicles.push(v);
    waitFor(sim, "amber");
    for (let i = 0; i < 20; i++) stepTraffic(sim, 0.1);
    expect(v.from).toBeGreaterThan(0);
  });

  it("make cars queue instead of standing inside each other", () => {
    const sim = start();
    const queue = [car("car", 45), car("car", 25), car("car", 5)];
    sim.vehicles.push(...queue);
    waitFor(sim, "red");
    for (let i = 0; i < 75; i++) stepTraffic(sim, 0.1);
    const [a, b, c] = queue.map((v) => v.s) as [number, number, number];
    expect(a - b).toBeGreaterThan(VEHICLE_LEN_M.car);
    expect(b - c).toBeGreaterThan(VEHICLE_LEN_M.car);
    expect(a - c).toBeLessThan(18);
  });
});

describe("buses", () => {
  it("wait at a bus stop and hold up the cars behind", () => {
    const street: StreetData = { ...EMPTY_STREET, stops: [{ c: [0.301, 51.6201], name: "High Street" }] };
    const sim = createTraffic(roads, street, { cars: 0, buses: 0 });
    const bus = car("bus");
    const other = car("car", 10);
    sim.vehicles.push(bus, other);
    for (let i = 0; i < 80 && bus.wait <= 0; i++) stepTraffic(sim, 0.1);
    for (let i = 0; i < 20; i++) stepTraffic(sim, 0.1);
    expect(bus.from).toBe(1);
    expect(bus.wait).toBeGreaterThan(0);
    expect(bus.wait).toBeLessThanOrEqual(BUS_STOP_WAIT_S);
    expect(bus.s).toBe(0);
    expect(other.to).toBe(1);
    expect(other.speed).toBeLessThan(1);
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
    const sim = createTraffic(roads, street, { cars: 0, buses: 0 });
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

describe("one-way roads", () => {
  it("are only driven the way they run", () => {
    // Two ways round a block, joined to an ordinary road at each end.
    const [a, b, c, d]: LL[] = [[0.299, 51.62], [0.3, 51.62], [0.301, 51.6205], [0.301, 51.6195]];
    const [e, f]: LL[] = [[0.302, 51.62], [0.303, 51.62]];
    const net = [
      { cls: 0, line: [a, b] as LL[] },
      { cls: 0, line: [b, c, e] as LL[], oneWay: true },
      { cls: 0, line: [e, d, b] as LL[], oneWay: true },
      { cls: 0, line: [e, f] as LL[] },
    ];
    const sim = createTraffic(net, EMPTY_STREET, { cars: 6, buses: 0 });
    for (let i = 0; i < 3000; i++) {
      stepTraffic(sim, 0.1);
      for (const v of sim.vehicles)
        expect(sim.graph.adj[v.from]?.find((x) => x.to === v.to)?.wrongWay).toBeUndefined();
    }
  });
});

describe("traffic density", () => {
  it("puts only a share of the vehicles on the road", () => {
    const sim = createTraffic(roads, EMPTY_STREET, { cars: 20, buses: 4 });
    expect(activeVehicles(sim, 1)).toHaveLength(24);
    const quiet = activeVehicles(sim, 0.1);
    expect(quiet.filter((v) => v.kind === "car")).toHaveLength(2);
    expect(quiet.filter((v) => v.kind === "bus")).toHaveLength(1);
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
