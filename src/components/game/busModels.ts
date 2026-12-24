// Two buses built in code: a London double-decker and a single-decker for the local routes.
// Same conventions as vehicleModels.ts: metres, Y up, +X forward, +Z to the right.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { VEHICLE_LEN_M } from "@/game/traffic";
import { beam, block, coloured, plain, type Model } from "./vehicleModels";

const LENGTH = VEHICLE_LEN_M.bus;
const HALF = LENGTH / 2;
const WIDE = 1.35; // half the width
const FLOOR = 0.32;
const WHEEL = 0.5;
const AXLES = [HALF - 2.6, -HALF + 2.9];

const BLACK = "#16181a";
const TYRE = "#1c1d1f";
const HUB = "#b9bec4";
const ROOF = "#e9e9e4";
const HEADLIGHT = "#f4f8ff";
const TAIL = "#d3121b";
const BLIND = "#ffb52e";

export function buildBus(doubleDecker: boolean): Model {
  const height = doubleDecker ? 4.55 : 3.1;
  const paint: THREE.BufferGeometry[] = [];
  const glass: THREE.BufferGeometry[] = [];
  const trim: THREE.BufferGeometry[] = [];
  const lamps: THREE.BufferGeometry[] = [];

  paint.push(
    plain(
      new RoundedBoxGeometry(LENGTH, height - FLOOR, WIDE * 2, 3, 0.22).translate(
        0,
        (height + FLOOR) / 2,
        0,
      ),
    ),
  );
  trim.push(coloured(block([0, height, 0], [LENGTH - 0.9, 0.06, WIDE * 1.6]), ROOF));

  // Windows: the lower edge of each row, its height, and where it starts behind the nose.
  const rows = doubleDecker
    ? [
        { y: 1.35, h: 0.95, from: 1.75 },
        { y: 3.0, h: 0.85, from: 0.35 },
      ]
    : [{ y: 1.35, h: 1.05, from: 1.75 }];
  const PANES = 6;
  for (const { y, h, from } of rows) {
    const pitch = (LENGTH - from - 0.4) / PANES;
    for (let i = 0; i < PANES; i++) {
      const x = HALF - from - pitch * (i + 0.5);
      for (const side of [-1, 1])
        glass.push(plain(block([x, y + h / 2, side * WIDE], [pitch - 0.1, h, 0.04])));
    }
    // Front and back windows of the same deck.
    glass.push(
      plain(
        block(
          [HALF, y + h / 2 - (y < 2 ? 0.12 : 0), 0],
          [0.04, h + (y < 2 ? 0.25 : 0), WIDE * 1.72],
        ),
      ),
      plain(block([-HALF, y + h / 2, 0], [0.04, h * 0.8, WIDE * 1.5])),
    );
  }
  // Passenger door by the front on the kerb side, and the driver's window opposite.
  glass.push(
    plain(block([HALF - 0.95, 1.4, -WIDE], [1.15, 1.85, 0.04])),
    plain(block([HALF - 0.95, 1.8, WIDE], [1.1, 0.9, 0.04])),
  );
  trim.push(coloured(block([HALF - 0.95, 1.4, -WIDE - 0.022], [0.06, 1.85, 0.02]), BLACK));

  // Destination blind above the windscreen, dark with a lit panel.
  const blindY = doubleDecker ? 2.68 : 2.72;
  trim.push(coloured(block([HALF, blindY, 0], [0.05, 0.42, WIDE * 1.6]), BLACK));
  lamps.push(coloured(block([HALF + 0.02, blindY, 0], [0.03, 0.22, WIDE * 1.25]), BLIND));

  for (const x of AXLES)
    for (const side of [-1, 1]) {
      const disc = (r: number, depth: number, out: number) =>
        new THREE.CylinderGeometry(r, r, depth, 20)
          .rotateX(Math.PI / 2)
          .translate(x, WHEEL, side * (WIDE + out - depth / 2));
      trim.push(
        coloured(disc(WHEEL * 1.2, 0.3, 0.012), BLACK),
        coloured(disc(WHEEL, 0.3, 0.03), TYRE),
        coloured(disc(WHEEL * 0.55, 0.3, 0.045), HUB),
      );
    }
  trim.push(coloured(block([0, FLOOR, 0], [LENGTH - 0.7, 0.16, WIDE * 1.8]), BLACK));

  for (const side of [-1, 1]) {
    lamps.push(
      coloured(block([HALF, 0.78, side * WIDE * 0.72], [0.05, 0.2, 0.42]), HEADLIGHT),
      coloured(block([-HALF, 1.0, side * WIDE * 0.82], [0.05, 0.42, 0.2]), TAIL),
    );
    trim.push(coloured(block([HALF + 0.12, 2.1, side * (WIDE + 0.12)], [0.1, 0.42, 0.18]), BLACK)); // mirrors
  }
  return {
    paint: mergeGeometries(paint),
    glass: mergeGeometries(glass),
    trim: mergeGeometries(trim),
    lamps: mergeGeometries(lamps),
    beams: beam(HALF),
  };
}
