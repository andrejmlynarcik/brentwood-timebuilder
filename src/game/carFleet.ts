// The cars, vans and lorries on the roads and in the car parks: which there are, how common and how
// long each is, and its paint. Their models are in public/models/cars.glb, made by tools/cars/build.mjs,
// which reads this file too, so it imports nothing.

export interface CarKind {
  id: string;
  /** Real length, in metres. */
  length: number;
  /** How many of every hundred or so on the road are this one. */
  share: number;
  /** Too long for a parking bay, or too detailed to draw hundreds of: it only drives. */
  roadOnly?: true;
  /** Paint to choose from. Without it, the car keeps the colour it was drawn in. */
  colours?: string[];
}

/** Cars are drawn a little larger than life, so that shapes and lights read from above. */
export const CAR_SCALE = 1.2;

const [WHITE, SILVER, GREY, BLACK] = ["#eef0ef", "#a9afb4", "#5d646a", "#1d1f22"];
const [NAVY, BLUE, RED, GREEN] = ["#1f3350", "#2b62a8", "#a31c22", "#2f5743"];
/** The commonest colours on British and Slovak roads, mostly shades of grey. */
const EVERYDAY = [GREY, BLACK, WHITE, BLUE, SILVER, RED, NAVY];

export const CAR_KINDS: CarKind[] = [
  // Small cars and hatchbacks
  { id: "golf", length: 4.26, share: 8, colours: EVERYDAY },
  { id: "clio", length: 4.06, share: 7, colours: [RED, WHITE, BLUE, GREY, BLACK] },
  { id: "mazda3", length: 4.46, share: 5, colours: [RED, GREY, WHITE, NAVY, BLACK] },
  { id: "mazda2", length: 3.92, share: 5, colours: ["#9fc79a", RED, SILVER, BLUE, WHITE] },
  { id: "ceed", length: 4.31, share: 6 },
  { id: "jazz", length: 3.9, share: 5, colours: [SILVER, BLUE, RED, WHITE, "#3f9a3f"] },
  { id: "compact", length: 3.85, share: 4, colours: ["#4fa3b8", WHITE, RED, GREY, SILVER] },
  { id: "hatchback", length: 4.25, share: 5, colours: [BLUE, SILVER, "#d9a81e", BLACK, WHITE] },
  // Saloons, coupes and estates
  { id: "octavia", length: 4.66, share: 7 },
  { id: "astra", length: 4.7, share: 6, roadOnly: true, colours: [WHITE, WHITE, SILVER] },
  { id: "wagon", length: 4.6, share: 4, colours: [GREY, GREEN, SILVER, NAVY, BLACK] },
  { id: "bmw4", length: 4.64, share: 4 },
  { id: "cruze", length: 4.6, share: 4, colours: [GREY, RED, BLACK, SILVER, NAVY] },
  { id: "sedan", length: 4.65, share: 3, colours: [SILVER, NAVY, BLACK, "#8b7d55", WHITE] },
  { id: "sclass", length: 5.2, share: 2, roadOnly: true },
  { id: "taycan", length: 4.96, share: 2, roadOnly: true, colours: [WHITE, GREY, BLACK, BLUE] },
  { id: "coupe", length: 4.55, share: 1, roadOnly: true, colours: [BLUE, BLACK, RED] },
  { id: "gtr", length: 4.71, share: 1, roadOnly: true, colours: ["#c2560f", WHITE, GREY] },
  { id: "supercar", length: 4.5, share: 0.5, roadOnly: true, colours: [RED, "#d9a81e", BLACK] },
  // Big cars
  { id: "freelander", length: 4.5, share: 4, colours: [BLUE, GREY, WHITE, BLACK, GREEN] },
  {
    id: "rangerover",
    length: 5.05,
    share: 4,
    roadOnly: true,
    colours: [GREEN, BLACK, GREY, WHITE],
  },
  { id: "gclass", length: 4.66, share: 1, roadOnly: true, colours: [BLACK, NAVY, GREY] },
  { id: "offroad", length: 4.2, share: 1, roadOnly: true, colours: [GREEN, BLACK, RED] },
  { id: "suv", length: 5.0, share: 1, roadOnly: true },
  { id: "minivan", length: 4.65, share: 3, colours: [GREY, "#6d1a1c", NAVY, SILVER] },
  { id: "cybertruck", length: 5.68, share: 0.3, roadOnly: true },
  // At work
  { id: "amarok", length: 5.25, share: 1.5, roadOnly: true },
  { id: "pickup", length: 5.3, share: 1, roadOnly: true, colours: [WHITE, GREEN, GREY, BLACK] },
  { id: "connect", length: 4.28, share: 4, colours: [WHITE, RED, GREY, BLUE] },
  { id: "sprinter", length: 5.9, share: 6, roadOnly: true },
  { id: "flatbed", length: 5.6, share: 1, roadOnly: true },
  { id: "fridge", length: 6.2, share: 1, roadOnly: true },
  { id: "boxlorry", length: 7.3, share: 1.5, roadOnly: true },
];

/** The kinds that fit a parking bay. */
export const PARKABLE = CAR_KINDS.filter((k) => !k.roadOnly);

/** The kind a whole number stands for, by how common each is, and a paint for it. */
export function carFor(pick: number, kinds = CAR_KINDS): { kind: number; tint: string } {
  // Scrambled first, so that neighbouring numbers give unlike cars.
  const n = Math.imul(pick + 1, 2654435761) >>> 0;
  let left = ((n >>> 12) / 2 ** 20) * kinds.reduce((sum, k) => sum + k.share, 0);
  let kind = kinds.findIndex((k) => (left -= k.share) < 0);
  if (kind < 0) kind = kinds.length - 1;
  const colours = kinds[kind]?.colours ?? [];
  return { kind, tint: colours[(n & 0xfff) % (colours.length || 1)] ?? "#ffffff" };
}
