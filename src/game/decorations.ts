// Ornaments hung on hand-made buildings. glbLayer.ts puts them up with the building they belong
// to and lights them after dark. No React, no map imports.

export interface Decoration {
  kind: "bow";
  plotId: number;
  /** Middle of its back, in metres from the building's origin: east, up, south. */
  at: [number, number, number];
  /** Which way it faces, in degrees anticlockwise from south. */
  facing: number;
  width: number; // metres
}

export const DECORATIONS: Decoration[] = [
  // 28 Regent Way: light-up bows on the panel under the bay window, and on the brick between
  // the front door and the bay.
  { kind: "bow", plotId: 28994, at: [6.508, 0.4, 9.578], facing: -21.86, width: 0.82 },
  { kind: "bow", plotId: 28994, at: [4.004, 1.35, 7.478], facing: -21.86, width: 0.95 },
];
