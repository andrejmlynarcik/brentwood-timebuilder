// Colour helpers for the map's day and night palettes.
const parse = (hex: string): [number, number, number] => {
  const n = parseInt(hex.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
};

/** Blend two #rrggbb colours: 0 gives a, 1 gives b. */
export function mix(a: string, b: string, t: number): string {
  const x = parse(a);
  const y = parse(b);
  const k = Math.min(1, Math.max(0, t));
  const c = x.map((v, i) => Math.round(v + ((y[i] ?? v) - v) * k));
  return `#${c.map((v) => v.toString(16).padStart(2, "0")).join("")}`;
}

const NIGHT_SHADE = "#121829";
const WINDOW_GLOW = "#ffd98a";
/** A surface colour as it looks on an unlit night. */
export const nightOf = (col: string) => (col.startsWith("#") && col.length === 7 ? mix(col, NIGHT_SHADE, 0.74) : NIGHT_SHADE);
/** A wall colour with the lights on inside. */
export const litOf = (col: string) => (col.startsWith("#") && col.length === 7 ? mix(col, WINDOW_GLOW, 0.72) : WINDOW_GLOW);

/** Map expression: a feature's day colour sliding to its night colour as darkness goes 0 to 1. */
export const dayNight = (d: number, day: unknown, night: unknown) =>
  d <= 0 ? day : d >= 1 ? night : ["interpolate", ["linear"], ["literal", d], 0, day, 1, night];
