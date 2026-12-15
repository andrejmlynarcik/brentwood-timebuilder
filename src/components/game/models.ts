// Procedural 3D models: every plot becomes a stack of extruded parts (walls, roof steps,
// chimneys, towers) that the map draws with one fill-extrusion layer.
import type { Plot } from "@/game/rules";

type Ring = [number, number][];
export interface Part {
  ring: Ring;
  b: number; // base height in metres
  t: number; // top height in metres
  col: string;
  body: 0 | 1; // 1 for the ground-floor footprint
}

const WALLS = ["#e9dcc0", "#d9b08c", "#c98f6b", "#efe6d2", "#b9805f"];
const HOME_ROOFS = ["#c4573f", "#a8472f", "#8c5a48", "#6b6f78"];
const SLATE = "#5b6068";
const STONE = "#cfc6b0";
const STONE_DARK = "#a59c86";
const FLAT = "#8e8a80";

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

function hipRoof(f: Frame, from: number, col: string, height?: number, steps = 4): Part[] {
  const m = Math.min(f.L, f.W);
  const h = height ?? clamp(m * 0.4, 1.2, 4.5);
  const out: Part[] = [];
  for (let k = 0; k < steps; k++) {
    out.push({
      ring: f.inset(((m / 2) * (k + 0.4)) / steps),
      b: from + (h * k) / steps,
      t: from + (h * (k + 1)) / steps,
      col,
      body: 0,
    });
  }
  return out;
}

const flatRoof = (f: Frame, from: number, col = FLAT): Part => ({ ring: f.inset(0.7), b: from, t: from + 0.5, col, body: 0 });

/** A tapering tower or spire made of stacked boxes. */
function spire(f: Frame, du: number, dv: number, half: number, from: number, to: number, col: string, sides = 4): Part[] {
  const out: Part[] = [];
  const n = 5;
  for (let k = 0; k < n; k++) {
    const r = half * (1 - k / n);
    out.push({ ring: f.box(du, dv, r, r, sides), b: from + ((to - from) * k) / n, t: from + ((to - from) * (k + 1)) / n, col, body: 0 });
  }
  return out;
}

function landmark(p: Plot, f: Frame): Part[] {
  const h = p.h;
  const body = (t: number, col: string): Part => ({ ring: p.g, b: 0, t, col, body: 1 });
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
        body(1.2, STONE_DARK),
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
        ...spire(f, 0, 0, Math.min(f.L, f.W) * 0.2, 1.4, h, "#b8ad93"),
      ];
    case "whitehart":
    case "swan":
      return [
        body(h - 3.5, "#f4efe2"),
        { ring: f.scaled(1.02, 1.02), b: 2.8, t: 3.3, col: "#3a342a", body: 0 },
        ...hipRoof(f, h - 3.5, "#8a4a36", 3.5),
        box(-ex * 0.5, 0, 0.5, 0.5, h - 3.5, h + 1.2, "#a8472f"),
        box(ex * 0.5, 0, 0.5, 0.5, h - 3.5, h + 1.2, "#a8472f"),
      ];
    case "school":
      return [
        body(h - 4, "#b5553f"),
        ...hipRoof(f, h - 4, SLATE, 4),
        box(0, 0, 3, 3, 0, h + 5, "#c46a50"),
        box(0, 0, 3.4, 3.4, h + 5, h + 5.6, STONE),
        ...spire(f, 0, 0, 2.2, h + 5.6, h + 9, "#6f9a8c", 8),
      ];
    case "station":
      return [
        body(h - 2.5, "#d9b08c"),
        { ring: f.scaled(1.04, 1.25), b: 3.4, t: 3.8, col: "#f4efe2", body: 0 },
        ...hipRoof(f, h - 2.5, SLATE, 2.5),
        box(0, 0, 1.6, 1.6, h - 2.5, h + 2, "#d9b08c"),
        box(0, 0, 1.9, 1.9, h + 2, h + 2.5, SLATE),
      ];
    case "stthomas": {
      const nave = 11;
      const tu = -ex + 3.5;
      return [
        body(nave, STONE),
        ...hipRoof(f, nave, "#7a5a4a", 6, 5),
        box(tu, 0, 3.2, 3.2, 0, 20, STONE_DARK),
        ...spire(f, tu, 0, 3, 20, h + 22, SLATE, 8),
      ];
    }
    case "cathedral": {
      const r = Math.min(f.L, f.W) * 0.16;
      return [
        body(h - 8, "#eadfc4"),
        { ring: f.scaled(1.02, 1.02), b: h - 8.6, t: h - 8, col: "#fbf6ea", body: 0 },
        ...hipRoof(f, h - 8, "#8a8f96", 2.5, 3),
        box(0, 0, r * 1.5, r * 1.5, h - 8, h - 4.5, "#eadfc4"),
        box(0, 0, r, r, h - 4.5, h - 1.5, "#fbf6ea", 8),
        ...spire(f, 0, 0, r * 0.9, h - 1.5, h + 2.5, "#7f8b93", 8),
      ];
    }
    case "townhall":
      return [
        body(h - 4, "#b5553f"),
        flatRoof(f, h - 4, STONE),
        box(0, 0, f.L * 0.18, f.W * 0.3, h - 4, h - 1, "#c46a50"),
        box(0, -ey * 0.6, 2.4, 2.4, 0, h + 6, "#b5553f"),
        box(0, -ey * 0.6, 2.7, 2.7, h + 6, h + 6.6, STONE),
        ...spire(f, 0, -ey * 0.6, 1.8, h + 6.6, h + 10, "#6f9a8c", 8),
      ];
    case "baytree":
      return [
        body(h - 2, "#d9cdb4"),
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
    default:
      return [body(h, STONE), flatRoof(f, h)];
  }
}

/** All extruded parts for one plot. The first part is always the footprint. */
export function buildModel(p: Plot): Part[] {
  const f = frame(p.g);
  if (p.k === "landmark") return landmark(p, f);
  const h = Math.max(3, p.h);
  const small = Math.min(f.L, f.W);
  const body = (t: number, col: string): Part => ({ ring: p.g, b: 0, t, col, body: 1 });
  const plant = (from: number): Part => ({
    ring: f.box(f.L * 0.15, 0, clamp(f.L * 0.12, 1, 5), clamp(f.W * 0.15, 1, 4)),
    b: from,
    t: from + 1.8,
    col: "#a39d90",
    body: 0,
  });

  if (p.k === "home") {
    const wall = pick(WALLS, p.id);
    if (p.a > 600 || small > 16) return [body(h, wall), flatRoof(f, h, "#7d7468"), plant(h + 0.5)];
    const roofH = clamp(small * 0.4, 1.2, 4.5);
    const eaves = Math.max(2.4, h - roofH);
    return [
      body(eaves, wall),
      ...hipRoof(f, eaves, pick(HOME_ROOFS, p.id, 7), roofH),
      { ring: f.box(f.L * 0.22, 0, 0.45, 0.45), b: eaves, t: eaves + roofH + 1, col: "#8c5a48", body: 0 },
    ];
  }
  if (p.k === "shop") {
    // shopfront: glass-dark ground floor band, coloured fascia sign, flat roof
    const parts: Part[] = [
      body(h, pick(["#efe6d2", "#e3d2b4", "#d9b08c"], p.id)),
      { ring: f.scaled(1 + 0.5 / f.L, 1 + 0.5 / f.W), b: 2.7, t: 3.5, col: pick(["#dba646", "#c4573f", "#3f7f6a", "#3f5f9a", "#7a4a8c"], p.id, 3), body: 0 },
      flatRoof(f, h),
    ];
    if (p.a > 300) parts.push(plant(h + 0.5));
    return parts;
  }
  if (p.k === "civic") {
    const wall = pick(["#cfc6b0", "#c9a184", "#d8d2c4"], p.id);
    if (small < 14) return [body(h - 2.5, wall), ...hipRoof(f, h - 2.5, "#5f7c8c", 2.5, 3)];
    return [
      body(h, wall),
      flatRoof(f, h, "#5f7c8c"),
      { ring: f.scaled(0.45, 0.45), b: h, t: h + 2.5, col: wall, body: 0 },
      { ring: f.scaled(0.5, 0.5), b: h + 2.5, t: h + 3, col: "#5f7c8c", body: 0 },
    ];
  }
  if (p.k === "small") {
    return [body(Math.max(2, h - 1), "#b9a98c"), ...hipRoof(f, Math.max(2, h - 1), "#7d7468", 1, 2)];
  }
  const wall = pick(["#b8704f", "#c98f6b", "#d6c3a0", "#a9a294"], p.id);
  if (small < 12) {
    const roofH = clamp(small * 0.35, 1.2, 3.5);
    const eaves = Math.max(2.4, h - roofH);
    return [body(eaves, wall), ...hipRoof(f, eaves, SLATE, roofH, 3)];
  }
  return [body(h, wall), flatRoof(f, h), plant(h + 0.5)];
}
