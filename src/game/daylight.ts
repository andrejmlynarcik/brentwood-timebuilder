// Day and night rules. Pure TypeScript: no React, no map imports. Map colours: dayLayer.ts.
// The clock is counted in game days: 0.25 is 06:00 on the first day, 1.5 is noon on the second.

export const DEFAULT_DAY_MIN = 3;
export const MIN_DAY_MIN = 1;
export const MAX_DAY_MIN = 30;
/** A new town starts at eight in the morning. */
export const START_CLOCK = 8 / 24;

export const SUNRISE_H = 6;
export const SUNSET_H = 19;
/** How long the sky takes to change at each end of the day, in game hours. */
export const TWILIGHT_H = 1.6;

export function clampDayMin(n: number): number {
  return Number.isFinite(n) ? Math.min(MAX_DAY_MIN, Math.max(MIN_DAY_MIN, Math.round(n))) : DEFAULT_DAY_MIN;
}

export const hourOf = (clock: number) => (((clock % 1) + 1) % 1) * 24;
export const dayNumber = (clock: number) => Math.floor(clock) + 1;

const smooth = (x: number) => {
  const t = Math.min(1, Math.max(0, x));
  return t * t * (3 - 2 * t);
};

/** 0 in full daylight, 1 in the middle of the night, sliding through sunrise and sunset. */
export function darkness(hour: number): number {
  const risen = smooth((hour - (SUNRISE_H - TWILIGHT_H / 2)) / TWILIGHT_H);
  const set = smooth((hour - (SUNSET_H - TWILIGHT_H / 2)) / TWILIGHT_H);
  return 1 - risen + set;
}

/** 1 at the middle of sunrise and of sunset, 0 by day and by night: how orange the sky is. */
export function warmth(hour: number): number {
  const d = darkness(hour);
  return 4 * d * (1 - d);
}

export type DayPart = "Night" | "Sunrise" | "Day" | "Sunset";
export function dayPart(hour: number): DayPart {
  const half = TWILIGHT_H / 2;
  if (Math.abs(hour - SUNRISE_H) <= half) return "Sunrise";
  if (Math.abs(hour - SUNSET_H) <= half) return "Sunset";
  return hour > SUNRISE_H && hour < SUNSET_H ? "Day" : "Night";
}

/** The time on a clock face, to the nearest ten minutes. */
export function clockLabel(clock: number): string {
  const mins = (Math.round((hourOf(clock) * 60) / 10) * 10) % 1440;
  return `${String(Math.floor(mins / 60)).padStart(2, "0")}:${String(mins % 60).padStart(2, "0")}`;
}

function curve(points: [number, number][], hour: number): number {
  for (let i = 1; i < points.length; i++) {
    const a = points[i - 1] as [number, number];
    const b = points[i] as [number, number];
    if (hour <= b[0]) return a[1] + ((b[1] - a[1]) * (hour - a[0])) / (b[0] - a[0] || 1);
  }
  return points[points.length - 1]?.[1] ?? 0;
}

/** Share of the town's vehicles on the road: rush hours at 8 and 17, nearly empty at night. */
export function trafficShare(hour: number): number {
  return curve(
    [
      [0, 0.08],
      [5, 0.1],
      [8, 1],
      [10, 0.6],
      [13, 0.7],
      [17, 1],
      [20, 0.45],
      [23, 0.15],
      [24, 0.08],
    ],
    hour,
  );
}

/** Share of the bays in car parks with a car in them: busy through the day, a few left at night. */
export function parkedShare(hour: number): number {
  return curve(
    [
      [0, 0.14],
      [5.5, 0.14],
      [8, 0.6],
      [10, 0.88],
      [15, 0.92],
      [17, 0.8],
      [19, 0.5],
      [22, 0.22],
      [24, 0.14],
    ],
    hour,
  );
}

/** Share of buildings with their lights on: most in the evening, few in the small hours. */
export function litShare(hour: number): number {
  return curve(
    [
      [0, 0.3],
      [4.5, 0.2],
      [6, 0.7],
      [8, 0.5],
      [16, 0.6],
      [18, 0.9],
      [22, 0.9],
      [24, 0.3],
    ],
    hour,
  );
}

/** Rent is paid per game day, so a shorter day pays the same rent in less real time. */
export function rentPerSecond(rentPerDay: number, dayMin: number): number {
  return rentPerDay / (clampDayMin(dayMin) * 60);
}
