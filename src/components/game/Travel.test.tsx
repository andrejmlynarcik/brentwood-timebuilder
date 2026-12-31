import { act, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { CITIES, playCity } from "@/game/city";
import Travel from "./Travel";
import { isTrainTrip } from "./TravelScene";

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
});
