import { expect, it } from "vitest";
import { BRIDGES, bridgeGround, onGround, roadHeight } from "./bridges";

it("leaves a city without bridges as it was", () => {
  const line: [number, number][] = [
    [0.3, 51.6],
    [0.31, 51.61],
  ];
  expect(BRIDGES).toEqual([]);
  expect(bridgeGround()).toEqual([]);
  expect(onGround(line, 0)).toEqual([line]);
  expect(roadHeight([0.3, 51.6], 1, 0, 0)).toEqual({ z: 0, climb: 0 });
});
