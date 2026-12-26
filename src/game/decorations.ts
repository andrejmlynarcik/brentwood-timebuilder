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
  // 28 Regent Way: light-up bows under two upstairs windows, one above the canopy over the front
  // door and one above the bay.
  { kind: "bow", plotId: 28994, at: [2.953, 3.08, 7.035], facing: -21.86, width: 0.82 },
  { kind: "bow", plotId: 28994, at: [6.702, 3.12, 9.078], facing: -21.86, width: 0.82 },
];
