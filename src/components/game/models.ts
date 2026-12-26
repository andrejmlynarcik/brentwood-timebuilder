// Models put together from parts (walls, roofs, towers, signs) for landmarks and for buildings
// whose name gives away what they are. Ordinary houses and shops are made in houses/build.ts,
// which also turns these parts into triangles.
import { landmarkById } from "@/game/landmarks";
import type { DrawnPlot, Plot } from "@/game/rules";
import { MAT, WIN, type Skin } from "./houses/mesh";

type Ring = [number, number][];
export interface Part {
  ring: Ring;
  b: number; // base height in metres
  t: number; // top height in metres
  col: string;
  body: 0 | 1; // 1 for the ground-floor footprint
  /** A roof over the whole footprint: pitched from b up to t, or flat behind a low parapet. */
  roof?: "hip" | "gable" | "flat";
  /** Tapers to this fraction of its width at the top, for spires. */
  taper?: number;
  skin?: Partial<Skin>;
}

/** Buildings without parts of their own are made as one of these. */
export type Common = Exclude<Plot["k"], "park" | "landmark"> | "flats";

const SLATE = "#5b6068";
const STONE = "#cfc6b0";
const STONE_DARK = "#a59c86";
const FLAT = "#8e8a80";

const STONEWORK: Partial<Skin> = { mat: MAT.stone };
const CHURCH: Partial<Skin> = { mat: MAT.stone, win: WIN.lancet, bay: 3.6 };
const INN: Partial<Skin> = { mat: MAT.render, win: WIN.sash, bay: 2.6 };
const BRICK_GRID: Partial<Skin> = { mat: MAT.brick, win: WIN.grid, bay: 3.4 };
const BRICK_SASH: Partial<Skin> = { mat: MAT.brick, win: WIN.sash, bay: 2.8 };

const pick = <T,>(arr: T[], id: number, salt = 0): T => arr[(((id + salt) * 2654435761) >>> 0) % arr.length] as T;
const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));

/** A local metre frame aligned with the footprint's longest wall. */
function frame(g: Ring) {
  const [lon0, lat0] = g[0] ?? [0, 0];
  const kx = 111320 * Math.cos((lat0 * Math.PI) / 180);
  const ky = 110540;
  const m = g.map(([x, y]) => [(x - lon0) * kx, (y - lat0) * ky] as [number, number]);
  let ang = 0;
  let best = -1;
  for (let i = 1; i < m.length; i++) {
    const a = m[i - 1]!;
    const b = m[i]!;
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (d > best) {
      best = d;
      ang = Math.atan2(b[1] - a[1], b[0] - a[0]);
    }
  }
  const cos = Math.cos(ang);
  const sin = Math.sin(ang);
  const uv = m.map(([x, y]) => [x * cos + y * sin, -x * sin + y * cos] as [number, number]);
  let u0 = Infinity, u1 = -Infinity, v0 = Infinity, v1 = -Infinity;
  for (const [u, v] of uv) {
    u0 = Math.min(u0, u); u1 = Math.max(u1, u);
    v0 = Math.min(v0, v); v1 = Math.max(v1, v);
  }
  const cu = (u0 + u1) / 2;
  const cv = (v0 + v1) / 2;
  const L = Math.max(0.5, u1 - u0);
  const W = Math.max(0.5, v1 - v0);
  const back = (u: number, v: number): [number, number] => [
    lon0 + (u * cos - v * sin) / kx,
    lat0 + (u * sin + v * cos) / ky,
  ];
  return {
    L,
    W,
    /** The footprint scaled about its centre. */
    scaled: (su: number, sv: number): Ring => uv.map(([u, v]) => back(cu + (u - cu) * su, cv + (v - cv) * sv)),
    /** The footprint pulled in by d metres on every side. */
    inset(d: number): Ring {
      return this.scaled(Math.max(0.04, (L - 2 * d) / L), Math.max(0.04, (W - 2 * d) / W));
    },
    /** A rectangle (or n-gon) centred du, dv metres from the footprint centre. */
    box: (du: number, dv: number, hu: number, hv: number, sides = 4): Ring => {
      const out: Ring = [];
      for (let i = 0; i <= sides; i++) {
        const a = Math.PI / sides + (i * 2 * Math.PI) / sides;
        const r = sides === 4 ? Math.SQRT2 : 1;
        out.push(back(cu + du + Math.cos(a) * hu * r, cv + dv + Math.sin(a) * hv * r));
      }
      return out;
    },
  };
}

type Frame = ReturnType<typeof frame>;

const roofSkin = (col: string): Partial<Skin> => ({ mat: col === SLATE ? MAT.slate : MAT.tile });

const pitched = (roof: "hip" | "gable") => (f: Frame, from: number, col: string, height?: number): Part => ({
  ring: f.scaled(1, 1),
  b: from,
  t: from + (height ?? clamp(Math.min(f.L, f.W) * 0.4, 1.2, 4.5)),
  col,
  body: 0,
  roof,
  skin: roofSkin(col),
});
const hipRoof = pitched("hip");
/** A ridged roof with upright ends. */
const gableRoof = pitched("gable");

const flatRoof = (f: Frame, from: number, col = FLAT): Part => ({ ring: f.inset(0.7), b: from, t: from + 0.5, col, body: 0, roof: "flat", skin: { mat: MAT.flat } });

/** A tapering tower or spire. */
const spire = (f: Frame, du: number, dv: number, half: number, from: number, to: number, col: string, sides = 4): Part => ({
  ring: f.box(du, dv, half, half, sides),
  b: from,
  t: to,
  col,
  body: 0,
  taper: 0.04,
  skin: roofSkin(col),
});

function landmark(p: DrawnPlot, f: Frame): Part[] | Common {
  const h = p.h;
  const body = (t: number, col: string, skin?: Partial<Skin>): Part => ({ ring: p.g, b: 0, t, col, body: 1, ...(skin && { skin }) });
  const box = (du: number, dv: number, hu: number, hv: number, b: number, t: number, col: string, sides = 4): Part => ({
    ring: f.box(du, dv, hu, hv, sides),
    b,
    t,
    col,
    body: 0,
  });
  const ex = f.L / 2;
  const ey = f.W / 2;
  switch (p.lm) {
    case "chapel": // roofless ruin: low walls with broken corner piers
      return [
        body(1.2, STONE_DARK, STONEWORK),
        { ring: f.inset(0.9), b: 0, t: 0.3, col: "#b9c28f", body: 0 },
        box(-ex + 1, -ey + 1, 1, 1, 0, h, STONE),
        box(-ex + 1, ey - 1, 1, 1, 0, h * 0.75, STONE),
        box(ex - 1, ey - 1, 1, 1, 0, h * 0.5, STONE),
        box(-ex + 1, 0, 0.6, ey - 1, 0, h * 0.6, STONE),
      ];
    case "hunter": // obelisk on a stepped base
      return [
        body(0.6, STONE_DARK),
        { ring: f.inset(Math.min(f.L, f.W) * 0.15), b: 0.6, t: 1.4, col: STONE, body: 0 },
        spire(f, 0, 0, Math.min(f.L, f.W) * 0.2, 1.4, h, "#b8ad93"),
      ];
    case "whitehart":
    case "swan":
      return [
        body(h - 3.5, "#f4efe2", INN),
        { ring: f.scaled(1.02, 1.02), b: 2.8, t: 3.3, col: "#3a342a", body: 0 },
        hipRoof(f, h - 3.5, "#8a4a36", 3.5),
        box(-ex * 0.5, 0, 0.5, 0.5, h - 3.5, h + 1.2, "#a8472f"),
        box(ex * 0.5, 0, 0.5, 0.5, h - 3.5, h + 1.2, "#a8472f"),
      ];
    case "school":
      return [
        body(h - 4, "#b5553f", BRICK_GRID),
        hipRoof(f, h - 4, SLATE, 4),
        box(0, 0, 3, 3, 0, h + 5, "#c46a50"),
        box(0, 0, 3.4, 3.4, h + 5, h + 5.6, STONE),
        spire(f, 0, 0, 2.2, h + 5.6, h + 9, "#6f9a8c", 8),
      ];
    case "station":
    case "shenfieldstation":
    case "ingatestonestation":
    case "ongarstation":
    case "haroldwoodstation":
    case "gideaparkstation":
    case "romfordstation":
    case "elmparkstation":
      return [
        body(h - 2.5, "#c4a077", BRICK_SASH),
        { ring: f.scaled(1.04, 1.25), b: 3.4, t: 3.8, col: "#f4efe2", body: 0 },
        hipRoof(f, h - 2.5, SLATE, 2.5),
        box(0, 0, 1.6, 1.6, h - 2.5, h + 2, "#d9b08c"),
        box(0, 0, 1.9, 1.9, h + 2, h + 2.5, SLATE),
      ];
    case "stthomas": {
      const nave = 11;
      const tu = -ex + 3.5;
      return [
        body(nave, STONE, CHURCH),
        hipRoof(f, nave, "#7a5a4a", 6),
        box(tu, 0, 3.2, 3.2, 0, 20, STONE_DARK),
        spire(f, tu, 0, 3, 20, h + 22, SLATE, 8),
      ];
    }
    case "cathedral": {
      const r = Math.min(f.L, f.W) * 0.16;
      return [
        body(h - 8, "#eadfc4"),
        { ring: f.scaled(1.02, 1.02), b: h - 8.6, t: h - 8, col: "#fbf6ea", body: 0 },
        hipRoof(f, h - 8, "#8a8f96", 2.5),
        box(0, 0, r * 1.5, r * 1.5, h - 8, h - 4.5, "#eadfc4"),
        box(0, 0, r, r, h - 4.5, h - 1.5, "#fbf6ea", 8),
        spire(f, 0, 0, r * 0.9, h - 1.5, h + 2.5, "#7f8b93", 8),
      ];
    }
    case "townhall":
      return [
        body(h - 4, "#b5553f", BRICK_GRID),
        flatRoof(f, h - 4, STONE),
        box(0, 0, f.L * 0.18, f.W * 0.3, h - 4, h - 1, "#c46a50"),
        box(0, -ey * 0.6, 2.4, 2.4, 0, h + 6, "#b5553f"),
        box(0, -ey * 0.6, 2.7, 2.7, h + 6, h + 6.6, STONE),
        spire(f, 0, -ey * 0.6, 1.8, h + 6.6, h + 10, "#6f9a8c", 8),
      ];
    case "baytree":
      return [
        body(h - 2, "#c9a67c", { mat: MAT.brick, win: WIN.shopCasement, bay: 4 }),
        { ring: f.scaled(1.01, 1.01), b: 3.2, t: 4, col: "#5f7c8c", body: 0 },
        flatRoof(f, h - 2),
        box(-ex * 0.4, 0, f.L * 0.12, f.W * 0.2, h - 2, h + 1.5, "#bfd3da"),
        box(ex * 0.35, ey * 0.2, f.L * 0.1, f.W * 0.15, h - 2, h, "#9b907d"),
      ];
    case "theatre": {
      // barrel roof: steps narrow across the short side only
      const parts: Part[] = [body(h - 3, "#e8cf6a")];
      for (let k = 0; k < 5; k++) {
        const s = 1.04 - k * 0.2;
        parts.push({ ring: f.L > f.W ? f.scaled(1.04, s) : f.scaled(s, 1.04), b: h - 3 + k * 0.6, t: h - 2.4 + k * 0.6, col: "#56606b", body: 0 });
      }
      parts.push(box(0, 0, f.L * 0.2, f.W * 0.2, h - 3, h + 2.5, "#3f5f9a"));
      return parts;
    }
    case "windmill": {
      // smock mill: brick base, eight tapering sides, a cap and four sails
      const r = Math.min(f.L, f.W) * 0.4;
      const parts: Part[] = [body(0.6, STONE_DARK), box(0, 0, r, r, 0, 3, "#a8472f", 8)];
      for (let k = 0; k < 5; k++) {
        const s = r * (0.92 - k * 0.09);
        parts.push(box(0, 0, s, s, 3 + (k * (h - 5)) / 5, 3 + ((k + 1) * (h - 5)) / 5, "#f4efe2", 8));
      }
      const face = -r * 0.75;
      parts.push(
        box(0, 0, r * 0.55, r * 0.55, h - 2, h, "#3a342a", 8),
        box(0, face, 0.35, 0.15, h - 8, h + 6, "#fbf6ea"),
        box(0, face, 7, 0.15, h - 1.35, h - 0.65, "#fbf6ea"),
      );
      return parts;
    }
    case "tithebarn":
      return [body(3, "#4a4036", { mat: MAT.boards }), gableRoof(f, 3, "#a08a5c", h - 3)];
    case "epen": // earth banks round two parking bays, open to one side
      return [
        body(0.2, "#a9a294"),
        box(0, ey - 1.5, ex, 1.5, 0, h, "#8f9c66"),
        ...[-ex + 1.5, 0, ex - 1.5].map((du) => box(du, 0, 1.5, ey, 0, h, "#8f9c66")),
      ];
    case "churchhouse":
    case "ship":
    case "deersrest":
      return named("pub", p, f);
    case "harehall": // stone front with columns
      return named("bank", p, f);
    case "fairkytes":
    case "grange":
      return "home";
    case "oldchapel":
      return "civic";
    default:
      return modelOf({ ...p, k: "civic", n: landmarkById(p.lm)?.name ?? "" });
  }
}


/** Thin slabs wrapped round the walls at every storey. */
function floorBands(f: Frame, h: number, col: string, storey = 3): Part[] {
  const out: Part[] = [];
  for (let z = storey; z < h - 0.6; z += storey) out.push({ ring: f.scaled(1.025, 1.025), b: z - 0.25, t: z + 0.15, col, body: 0 });
  return out;
}

type Archetype =
  | "church" | "pub" | "supermarket" | "carpark" | "health" | "fire" | "school" | "bank"
  | "fastfood" | "hotel" | "library" | "depot" | "court" | "gym";

const ARCHETYPES: [RegExp, Archetype | "flats"][] = [
  [/car park|parking/i, "carpark"],
  [/games area|football area|tennis|courts$/i, "court"],
  [/church|chapel|convent|parish hall/i, "church"],
  [/fire station/i, "fire"],
  [/hospital|surgery|hospice|ambulance|dental|wellness|care home/i, "health"],
  [/library/i, "library"],
  [/arms$|rising sun|merchant|spread eagle|brave nelson|carvery|^the house$|rumours|teriss bar/i, "pub"],
  [/^sainsbury's$|marks & spencer|iceland|superstore|tesco|nisa|robert dyas|mini market/i, "supermarket"],
  [/bank|halifax|hsbc|natwest|santander|building society/i, "bank"],
  [/mcdonald|kfc|nando|greggs|papa john|fish and chips|kitchen express/i, "fastfood"],
  [/premier inn|hotel/i, "hotel"],
  [/puregym|anytime fitness|sports hall|sports block$/i, "gym"],
  [/royal mail|telephone exchange/i, "depot"],
  [/school|drapers' academy|lime academy|park academy|block|building$|hall$|cafeteria|justin welby/i, "school"],
  [/court|house$|almshouses|lodge|the beeches|the spires|the square|sf way|ravenscourt/i, "flats"],
];

/** The model family for a named building, if its name gives it away. */
export function archetypeFor(p: Pick<Plot, "n" | "k">): Archetype | "flats" | undefined {
  if (!p.n || p.k === "park" || p.k === "landmark") return undefined;
  for (const [re, a] of ARCHETYPES) if (re.test(p.n)) return a;
  return undefined;
}

function named(kind: Archetype, p: DrawnPlot, f: Frame): Part[] {
  const h = Math.max(3.5, p.h);
  const small = Math.min(f.L, f.W);
  const ex = f.L / 2;
  const ey = f.W / 2;
  const body = (t: number, col: string, skin?: Partial<Skin>): Part => ({ ring: p.g, b: 0, t, col, body: 1, ...(skin && { skin }) });
  const box = (du: number, dv: number, hu: number, hv: number, b: number, t: number, col: string, sides = 4): Part => ({
    ring: f.box(du, dv, hu, hv, sides), b, t, col, body: 0,
  });
  switch (kind) {
    case "church": {
      const nave = Math.max(5, h);
      const roofH = clamp(small * 0.45, 2.5, 7);
      const tw = clamp(small * 0.22, 1.6, 3.5);
      const tu = -ex + tw + 0.3;
      return [
        body(nave, pick([STONE, "#b9b3a4", "#b0705a"], p.id), pick([CHURCH, CHURCH, { ...CHURCH, mat: MAT.brick }], p.id)),
        gableRoof(f, nave, "#7a5a4a", roofH),
        box(tu, 0, tw, tw, 0, nave + roofH + 3, STONE_DARK),
        box(tu, 0, tw + 0.3, tw + 0.3, nave + roofH + 3, nave + roofH + 3.5, STONE),
        spire(f, tu, 0, tw * 0.9, nave + roofH + 3.5, nave + roofH + 3.5 + tw * 3.2, SLATE, 8),
      ];
    }
    case "pub": {
      const eaves = Math.max(4.5, h - 2.5);
      return [
        body(eaves, "#f4efe2", INN),
        { ring: f.scaled(1.02, 1.02), b: 2.7, t: 3.1, col: "#2f2a22", body: 0 },
        { ring: f.scaled(1.02, 1.02), b: eaves - 0.3, t: eaves, col: "#2f2a22", body: 0 },
        hipRoof(f, eaves, "#8a4a36", clamp(small * 0.35, 1.5, 3.5)),
        box(-ex * 0.55, 0, 0.5, 0.5, eaves, eaves + 4.6, "#a8472f"),
        box(ex * 0.55, 0, 0.5, 0.5, eaves, eaves + 4.6, "#a8472f"),
        // hanging sign on a post
        box(0, -ey - 1.2, 0.12, 0.12, 0, 3.6, "#2f2a22"),
        box(0, -ey - 1.2, 0.6, 0.1, 2.6, 3.6, "#dba646"),
      ];
    }
    case "supermarket": {
      const wallH = Math.max(6, h);
      const sign = pick(["#e8762c", "#2f6b4f", "#c4302b", "#2f5fa8"], p.id, 5);
      const parts: Part[] = [
        body(wallH, "#a8694f", { mat: MAT.brick }),
        { ring: f.scaled(1.015, 1.015), b: 0, t: 3, col: "#4d5c66", body: 0 },
        { ring: f.scaled(1.03, 1.03), b: wallH - 1.6, t: wallH - 0.4, col: sign, body: 0 },
        gableRoof(f, wallH, "#aeb4b8", clamp(small * 0.12, 1, 3)),
        box(0, -ey - 1, Math.min(4, ex * 0.4), 1.2, 3, 3.4, sign),
      ];
      if (small > 20) parts.push(box(ex * 0.5, ey * 0.4, 2.5, 1.5, wallH, wallH + 2.5, "#a39d90"));
      return parts;
    }
    case "carpark": {
      const top = Math.max(9, h);
      const parts: Part[] = [body(top, "#55524d")];
      for (let z = 0; z < top - 0.5; z += 3) parts.push({ ring: f.scaled(1.03, 1.03), b: z + 1.9, t: z + 3, col: "#cfcabd", body: 0 });
      parts.push(box(-ex + 2, -ey + 2, 2, 2, 0, top + 3, "#8e8a80"));
      parts.push(box(ex * 0.3, 0, 0.9, 1.8, top, top + 1.4, "#c4573f"));
      parts.push(box(-ex * 0.2, ey * 0.4, 0.9, 1.8, top, top + 1.4, "#3f5f9a"));
      return parts;
    }
    case "health": {
      const cross = clamp(small * 0.12, 0.8, 2.2);
      return [
        body(h, "#b98a68", { mat: MAT.brick, win: WIN.casement, bay: 3.2 }),
        { ring: f.scaled(1.02, 1.02), b: 2.8, t: 3.4, col: "#3f8f7a", body: 0 },
        ...floorBands(f, h, "#bfd3da", 3.4).slice(1),
        flatRoof(f, h, "#9aa3a6"),
        box(0, 0, cross * 3, cross, h + 0.5, h + 0.9, "#3f8f7a"),
        box(0, 0, cross, cross * 3, h + 0.5, h + 0.9, "#3f8f7a"),
      ];
    }
    case "fire": {
      const bays = 4;
      const parts: Part[] = [body(h, "#b5553f", BRICK_GRID), flatRoof(f, h, "#6b6f78")];
      for (let i = 0; i < bays; i++) {
        const du = (-ex * 0.7) + (i * ex * 1.4) / (bays - 1);
        parts.push(box(du, -ey - 0.15, ex * 0.14, 0.2, 0, 4, "#f4efe2"));
      }
      parts.push(box(ex - 1.8, ey - 1.8, 1.6, 1.6, 0, h + 9, "#c9584c"));
      parts.push(box(ex - 1.8, ey - 1.8, 1.9, 1.9, h + 9, h + 9.5, "#f4efe2"));
      return parts;
    }
    case "school": {
      const wall = pick(["#b5553f", "#c46a50", "#c9a184"], p.id);
      return [
        body(h, wall, BRICK_GRID),
        flatRoof(f, h, SLATE),
        // glazed clerestory along the ridge, where the outline is plain enough to have a middle
        ...(p.g.length > 7 ? [] : [
        { ring: f.L >= f.W ? f.scaled(0.8, 0.3) : f.scaled(0.3, 0.8), b: h + 0.5, t: h + 2, col: "#bfd3da", body: 0 as const },
        { ring: f.L >= f.W ? f.scaled(0.84, 0.36) : f.scaled(0.36, 0.84), b: h + 2, t: h + 2.4, col: SLATE, body: 0 as const },
        ]),
        box(-ex * 0.7, 0, 0.6, 0.6, h, h + 3.5, wall),
      ];
    }
    case "bank": {
      const parts: Part[] = [
        body(h, "#ddd3bd", { mat: MAT.stone, win: WIN.sash, bay: 2.8 }),
        { ring: f.scaled(1.03, 1.03), b: h - 1, t: h - 0.4, col: "#f3ecda", body: 0 },
        gableRoof(f, h, "#bdb39c", clamp(small * 0.15, 1, 2.2)),
      ];
      const n = clamp(Math.round(f.L / 3), 2, 6);
      for (let i = 0; i < n; i++) {
        const du = n === 1 ? 0 : -ex * 0.8 + (i * ex * 1.6) / (n - 1);
        parts.push(box(du, -ey - 0.5, 0.3, 0.3, 0, h - 1, "#f3ecda", 8));
      }
      parts.push(box(0, -ey - 0.5, ex * 0.9, 0.6, 0, 0.4, "#bdb39c"));
      return parts;
    }
    case "fastfood": {
      const sign = pick(["#d62f2f", "#e8a21c", "#1f5f9a", "#b0302a"], p.id, 2);
      return [
        body(h, "#b5785a", { mat: MAT.brick, win: WIN.shopfront, bay: 3 }),
        { ring: f.scaled(1.03, 1.03), b: 2.8, t: 3.8, col: sign, body: 0 },
        flatRoof(f, h, "#7d7468"),
        box(ex * 0.3, 0, 0.8, 0.8, h + 0.5, h + 1.6, "#a39d90"),
        // totem sign by the door
        box(-ex - 1, -ey - 1, 0.15, 0.15, 0, h + 3, "#55524d"),
        box(-ex - 1, -ey - 1, 0.9, 0.15, h + 1.4, h + 3, sign),
      ];
    }
    case "hotel": {
      const top = Math.max(10, h);
      return [
        body(top, "#c9a67c", { mat: MAT.brick, win: WIN.small, bay: 2.8 }),
        flatRoof(f, top, "#7d7468"),
        { ring: f.scaled(0.6, 0.6), b: top + 0.5, t: top + 3, col: "#c9bfa6", body: 0 },
        { ring: f.scaled(0.66, 0.66), b: top + 3, t: top + 3.4, col: "#6a4c7d", body: 0 },
        box(0, -ey - 1, Math.min(3, ex * 0.4), 1, 3, 3.4, "#6a4c7d"),
      ];
    }
    case "library":
      return [
        body(h, "#a8694f", BRICK_GRID),
        { ring: f.scaled(1.06, 1.06), b: h, t: h + 0.5, col: "#5f7c8c", body: 0 },
        { ring: f.scaled(0.4, 0.4), b: h + 0.5, t: h + 2.2, col: "#e8f0f2", body: 0 },
      ];
    case "depot":
      return [
        body(h, "#a8573f", { mat: MAT.brick, win: WIN.roller, bay: 5 }),
        { ring: f.scaled(1.02, 1.02), b: 0, t: 1.2, col: "#6b6f78", body: 0 },
        gableRoof(f, h, "#9aa3a6", clamp(small * 0.1, 0.8, 2)),
        spire(f, ex * 0.6, ey * 0.5, 0.5, h, h + 12, "#d6d3cc"),
      ];
    case "gym":
      return [
        body(h, "#6f7a84", { mat: MAT.cladding }),
        { ring: f.scaled(1.02, 1.02), b: 0.4, t: 3.2, col: "#bfd3da", body: 0 },
        { ring: f.scaled(1.03, 1.03), b: h - 1.2, t: h - 0.3, col: pick(["#e8a21c", "#7a4a8c", "#2aa7a0"], p.id), body: 0 },
        gableRoof(f, h, "#8e959b", clamp(small * 0.12, 1, 2.5)),
      ];
    case "court": {
      // open-air pitch: coloured surface behind a wire fence
      const post = (du: number, dv: number) => box(du, dv, 0.15, 0.15, 0, 4, "#8e959b");
      return [
        body(0.15, "#4f8f6a"),
        { ring: f.inset(1), b: 0.15, t: 0.25, col: "#6fae84", body: 0 },
        post(-ex, -ey), post(ex, -ey), post(-ex, ey), post(ex, ey),
        box(0, -ey, ex, 0.06, 2.6, 2.8, "#8e959b"),
        box(0, ey, ex, 0.06, 2.6, 2.8, "#8e959b"),
        box(0, 0, 0.08, ey * 0.9, 0.25, 1.1, "#f4efe2"),
      ];
    }
  }
}

/** The parts of a plot's model, or the common kind of building to make it as. */
export function modelOf(p: DrawnPlot): Part[] | Common {
  if (p.k === "park") return [];
  if (p.k === "landmark") return landmark(p, frame(p.g));
  const arch = archetypeFor(p);
  if (arch === "flats") return arch;
  return arch ? named(arch, p, frame(p.g)) : p.k;
}
