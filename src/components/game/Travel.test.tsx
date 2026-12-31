import { act, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { CITIES, playCity } from "@/game/city";
import Travel from "./Travel";
import TravelScene, {
  BOARD_MS,
  HOLD_MS,
  JOURNEY_MS,
  OFFBOARD_MS,
  isTrainTrip,
} from "./TravelScene";

vi.mock("@/game/city", async (load) => ({
  ...(await load<typeof import("@/game/city")>()),
  playCity: vi.fn(),
}));

beforeEach(() => vi.useFakeTimers());
afterEach(() => {
  vi.useRealTimers();
  vi.mocked(playCity).mockClear();
});

const trips = CITIES.flatMap((from) =>
  CITIES.filter((to) => to !== from).map((to) => ({ from, to })),
);
const brentwood = CITIES.find((c) => c.id === "brentwood")!;
const london = CITIES.find((c) => c.id === "london")!;
const bratislava = CITIES.find((c) => c.id === "bratislava")!;

describe("a trip between cities", () => {
  it.each(trips)("goes from $from.name to $to.name", ({ from, to }) => {
    render(<Travel from={from} to={to} />);
    const train = isTrainTrip(from, to);
    expect(screen.getByText(train ? from.station : from.airport.name)).toBeInTheDocument();
    expect(screen.getByText(train ? to.station : to.airport.name)).toBeInTheDocument();
    expect(screen.getByText(`${train ? "Train to" : "Flying to"} ${to.name}`)).toBeInTheDocument();
    expect(playCity).not.toHaveBeenCalled();
    act(() => vi.runAllTimers());
    expect(playCity).toHaveBeenCalledExactlyOnceWith(to.id);
  });

  it.each(trips)("lands once when skipped on the way to $to.name", ({ from, to }) => {
    render(<Travel from={from} to={to} />);
    fireEvent.click(screen.getByRole("button", { name: "Skip" }));
    fireEvent.keyDown(window, { key: "Escape" });
    act(() => vi.runAllTimers());
    expect(playCity).toHaveBeenCalledExactlyOnceWith(to.id);
  });

  it("shows a passenger boarding, the journey, and the passenger stepping off before the map opens", () => {
    const { container } = render(<Travel from={brentwood} to={london} />);
    // one passenger for the departure platform, one for the arrival platform
    expect(container.querySelectorAll(".pax-board")).toHaveLength(1);
    expect(container.querySelectorAll(".pax-leave")).toHaveLength(1);
    expect(container.querySelectorAll(".veh-door-panel")).toHaveLength(1);
    // act 1: boarding
    expect(screen.getByRole("status")).toHaveTextContent("boarding at Brentwood station");
    act(() => vi.advanceTimersByTime(BOARD_MS));
    // act 2: the ride itself
    expect(screen.getByRole("status")).toHaveTextContent("on the way");
    expect(playCity).not.toHaveBeenCalled();
    act(() => vi.advanceTimersByTime(JOURNEY_MS));
    // act 3: stepping off at the other end
    expect(screen.getByRole("status")).toHaveTextContent("arriving at London Liverpool Street");
    expect(playCity).not.toHaveBeenCalled();
    act(() => vi.advanceTimersByTime(OFFBOARD_MS));
    expect(screen.getByRole("status")).toHaveTextContent("welcome to London");
    expect(playCity).toHaveBeenCalledExactlyOnceWith("london");
  });

  it("reads left to right from the city left behind, by plane and by train", () => {
    // London -> Brentwood is the mirrored rail line, with London beside the departure platform
    const { unmount } = render(<Travel from={london} to={brentwood} />);
    const labels = [...document.querySelectorAll("svg text")].map((t) => t.textContent);
    expect(labels).toContain("LONDON");
    expect(labels).toContain("BRENTWOOD");
    expect(labels).toContain("LONDON → BRENTWOOD");
    expect(screen.getByRole("status")).toHaveTextContent("boarding at London Liverpool Street");
    act(() => vi.advanceTimersByTime(BOARD_MS));
    expect(screen.getByRole("status")).toHaveTextContent("on the way");
    unmount();
    // a flight is in the air between the acts
    render(<Travel from={bratislava} to={london} />);
    expect(screen.getByRole("status")).toHaveTextContent("boarding at Bratislava Airport");
    act(() => vi.advanceTimersByTime(BOARD_MS));
    expect(screen.getByRole("status")).toHaveTextContent("in the air");
  });
});

describe("the map of the next city", () => {
  it("shows its warming progress, then a ready badge", () => {
    const onEnd = vi.fn();
    const warm = { done: 3, total: 12, tilesDone: 1, tilesTotal: 8 };
    const { rerender } = render(
      <TravelScene from={brentwood} to={london} onEnd={onEnd} warm={warm} warmReady={false} />,
    );
    expect(screen.getByText("Getting London ready")).toBeInTheDocument();
    expect(screen.getByText("1/8 tiles")).toBeInTheDocument();
    rerender(<TravelScene from={brentwood} to={london} onEnd={onEnd} warm={warm} warmReady />);
    expect(screen.getByText("✓ London map ready")).toBeInTheDocument();
    expect(screen.queryByText("Getting London ready")).not.toBeInTheDocument();
  });

  it("leaves as soon as the map is warm once the sheet has played", () => {
    const onEnd = vi.fn();
    const warm = { done: 11, total: 12, tilesDone: 8, tilesTotal: 8 };
    const { rerender } = render(
      <TravelScene from={brentwood} to={london} onEnd={onEnd} warm={warm} warmReady={false} />,
    );
    act(() => vi.advanceTimersByTime(BOARD_MS + JOURNEY_MS + OFFBOARD_MS));
    expect(onEnd).not.toHaveBeenCalled();
    rerender(<TravelScene from={brentwood} to={london} onEnd={onEnd} warm={warm} warmReady />);
    expect(onEnd).toHaveBeenCalledTimes(1);
    act(() => vi.advanceTimersByTime(HOLD_MS + 1000));
    expect(onEnd).toHaveBeenCalledTimes(1);
  });

  it("waits only a short grace for a map still arriving, then lands anyway", () => {
    const onEnd = vi.fn();
    const warm = { done: 2, total: 9, tilesDone: 1, tilesTotal: 6 };
    render(
      <TravelScene from={bratislava} to={london} onEnd={onEnd} warm={warm} warmReady={false} />,
    );
    act(() => vi.advanceTimersByTime(BOARD_MS + JOURNEY_MS + OFFBOARD_MS));
    expect(onEnd).not.toHaveBeenCalled();
    // the sheet says the map is just being finished while the passenger waits on the platform
    expect(screen.getByText("Finishing London ready")).toBeInTheDocument();
    expect(screen.getByRole("status")).toHaveTextContent("welcome to London");
    act(() => vi.advanceTimersByTime(HOLD_MS));
    expect(onEnd).toHaveBeenCalledTimes(1);
  });

  it("lands on time when the browser cannot warm its cache", () => {
    const onEnd = vi.fn();
    render(<TravelScene from={brentwood} to={london} onEnd={onEnd} />);
    act(() => vi.advanceTimersByTime(BOARD_MS + JOURNEY_MS + OFFBOARD_MS - 1));
    expect(onEnd).not.toHaveBeenCalled();
    act(() => vi.advanceTimersByTime(1));
    expect(onEnd).toHaveBeenCalledTimes(1);
  });
});
