// Checks the walk the game gives the people of public/models/people.glb, on a stand-in with one
// point for each part of the body.
import * as THREE from "three";
import { describe, expect, it } from "vitest";
import { STRIDE_FRAMES } from "@/game/people";
import { poseWalker } from "./walkers";

const HEAD = 0;
const [LEFT_FOOT, RIGHT_FOOT, LEFT_HAND, RIGHT_HAND] = [1, 2, 3, 4];

function standing() {
  const parts = [
    [0, 1.75, 0],
    [0, 0, -0.15],
    [0, 0, 0.15],
    [0, 1, -0.6], // arms held out, as in the file
    [0, 1, 0.6],
    [0, 1.2, -0.42],
    [0, 1.2, 0.42],
  ];
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(parts.flat()), 3));
  g.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(parts.length * 3), 3));
  return g;
}
const posed = (frame: number) => {
  const at = poseWalker(standing(), 0, frame).getAttribute("position");
  return (i: number) => new THREE.Vector3().fromBufferAttribute(at, i);
};

describe("the people's walk", () => {
  it("lets the arms hang and keeps both feet down when standing still", () => {
    const at = posed(STRIDE_FRAMES);
    expect(Math.abs(at(LEFT_HAND).z)).toBeLessThan(0.35);
    expect(at(RIGHT_HAND).z).toBeCloseTo(-at(LEFT_HAND).z, 5);
    expect(at(LEFT_FOOT).y).toBeCloseTo(0, 5);
    expect(at(RIGHT_FOOT).y).toBeCloseTo(0, 5);
  });

  it("puts one foot forward with the opposite arm, then the other", () => {
    for (const [frame, front] of [
      [0, 1],
      [STRIDE_FRAMES / 2, -1],
    ] as const) {
      const at = posed(frame);
      expect((at(LEFT_FOOT).x - at(RIGHT_FOOT).x) * front).toBeGreaterThan(0.4);
      expect((at(RIGHT_HAND).x - at(LEFT_HAND).x) * front).toBeGreaterThan(0.2);
    }
  });

  it("always has a foot on the ground and the head up", () => {
    for (let f = 0; f <= STRIDE_FRAMES; f++) {
      const at = posed(f);
      expect(Math.min(at(LEFT_FOOT).y, at(RIGHT_FOOT).y)).toBeCloseTo(0, 5);
      expect(at(HEAD).y).toBeGreaterThan(1.6);
    }
  });
});
