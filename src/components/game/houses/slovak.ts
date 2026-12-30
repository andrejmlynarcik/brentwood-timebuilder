// Builds the ordinary buildings of Bratislava from map outlines: the panel blocks of Petržalka,
// tenements and town houses, villas, plain flat-roofed blocks, new flats and glass offices. Which
// one a plot is comes with the map data, as the letter `y` (tools/osm/slovak.py), and in Ružinov and
// Nové Mesto also from the neighbourhood (slovakAreas.ts).
// Pure TypeScript: no three.js and no map imports.
import type { DrawnPlot } from "@/game/rules";
import { box, chance, choose, chimney, dirOf, on, parapet, roofOver } from "./build";
import { MAT, WIN, type Mesh, type P2, type Skin, type Win } from "./mesh";
import { area, frontOf, inset, sides, type Edge, type Site } from "./outline";
import { floorsIn, lookAt, quarterAt, type Look } from "./slovakAreas";

/** Height of the ground floor and of each floor above. The shader draws windows by the same. */
const FLOORS: Record<Look, [ground: number, upper: number]> = {
  p: [2.8, 2.8],
  f: [3.2, 3.2],
  m: [3.2, 3.2],
  g: [3.6, 3.6],
  t: [4, 3.5],
  o: [4, 3.5],
  v: [3.2, 3.2],
  w: [3.2, 3.2],
  b: [2.8, 2.8],
  k: [3.2, 3.2],
  r: [2.8, 2.8],
  e: [2.8, 2.8],
  d: [2.8, 2.8],
  c: [3.2, 3.2],
  n: [3.2, 3.2],
  h: [3.2, 3.2],
};
const floorsOf = (p: DrawnPlot, y: Look) =>
  y === "g" ? Math.max(1, Math.round((p.h - 1.4) / 3.5)) : floorsIn(p.h);
/** How high the walls stand, without a roof or parapet. */
export function wallsOf(p: DrawnPlot): number {
  const y = lookAt(p);
  const [ground, upper] = FLOORS[y];
  // Villas and town houses are measured to the ridge, so a floor fewer looks right.
  const n = floorsOf(p, y);
  return ground + (Math.max(1, n) - 1) * upper + 0.2;
}

// Most of Petržalka has been wrapped in insulation and painted since the 2000s.
const PANEL: [wall: string, accent: string][] = [
  ["#ece4d2", "#d98a4a"],
  ["#f0ead8", "#c9563c"],
  ["#e9e2c6", "#d9b13f"],
  ["#dfe6da", "#6f9f62"],
  ["#e3e8ea", "#5a86ad"],
  ["#efe3d3", "#b5794f"],
  ["#e6e4de", "#8a8f94"],
  ["#f2e6c4", "#e0a03a"],
  ["#dcdedb", "#4f7f86"],
  ["#cfcabd", "#b3ac9b"], // still bare concrete
];
// Blocks of Ružinov: white or pale walls, and balconies in one strong colour.
const ESTATE: [wall: string, balcony: string][] = [
  ["#efede6", "#b8432f"],
  ["#f1eee4", "#d9772f"],
  ["#e6e4dd", "#a83a35"],
  ["#dfe1df", "#7f8b92"],
  ["#eee6d3", "#c98a3c"],
  ["#f0ede5", "#8fa03f"],
];
// Those of Trnávka and Prievoz were repainted in warmer colours.
const REPAINTED: [wall: string, balcony: string][] = [
  ["#e6c9bd", "#a8433f"],
  ["#d9bfa8", "#8a4f3a"],
  ["#f0e2b8", "#d29a3a"],
  ["#efe9dc", "#93a84a"],
];
/** Old grey and beige render of the 1950s, some of it painted since. */
const WALKUPS = [
  "#b9b2a3",
  "#c8c0ae",
  "#d3cab6",
  "#aaa598",
  "#e2d9c4",
  "#dcc9b4",
  "#e8e4da",
  "#c9d0bd",
];
// West districts, chosen from Mapillary and satellite views of the neighbourhoods (docs/build/west-looks.md).
// Dúbravka: warm yellow and cream plaster, dark balcony rails.
const DUBRAVKA: [wall: string, rail: string][] = [
  ["#e8d28a", "#bd9a56"],
  ["#ead8a0", "#c9aa68"],
  ["#f0e0b4", "#cfb27c"],
  ["#e7c985", "#b98c4c"],
  ["#f1e4c4", "#d0b88e"],
  ["#e5d090", "#c39a58"],
];
// Dlhé diely: insulated panel blocks of the late 1980s and 1990s, in pastel colours with bands and loggias.
const DLHE: [wall: string, accent: string][] = [
  ["#f2e3b3", "#d39a36"],
  ["#f1d7c8", "#c86f52"],
  ["#eef0ef", "#7f96a6"],
  ["#e6ece6", "#6f9a78"],
  ["#f4eadb", "#b7845a"],
  ["#efd7e0", "#b56a88"],
  ["#e9e3d7", "#9a8c78"],
  ["#f4e6c7", "#d48b3b"],
];
// Old Karlova Ves and Kútiky: pale flat-roofed blocks with one bright accent (balconies or stairs).
const KV_WALKUPS: [wall: string, accent: string][] = [
  ["#f0eee8", "#d0663c"],
  ["#e9e5dc", "#c14f3a"],
  ["#f1edf4", "#7566a4"],
  ["#e5ebee", "#4f85a8"],
  ["#f3ecd9", "#d39a38"],
  ["#e7e3dc", "#7f8a7f"],
  ["#f3e9dc", "#b36a4a"],
];
// Riviéra, Botanická záhrada, Záluhy and the newer blocks: pale render and brown, grey or green accents.
const NEWFLATS: [wall: string, accent: string][] = [
  ["#f2efe9", "#8e7760"],
  ["#e5e1d8", "#6b6f73"],
  ["#d9d6d0", "#a98b6d"],
  ["#f1e6d8", "#b17754"],
  ["#e6e9e8", "#70838c"],
  ["#efe7da", "#a88e6a"],
  ["#ded6ca", "#8c7464"],
];
// University campus and public buildings of the west: pale concrete or render with ribbon glass.
const CAMPUS: [wall: string, glass: string][] = [
  ["#eae7e0", "#4f6672"],
  ["#dcd9d0", "#5b7480"],
  ["#e9e1d2", "#536b72"],
  ["#d7dde0", "#48606b"],
  ["#e4d6cd", "#566e78"],
  ["#dad8c7", "#506872"],
  ["#cfd4cf", "#4b636e"],
];
// Devín: old village houses in white, cream, ochre and pale pink, under red tile roofs.
const VILLAGE = [
  "#f4efe2",
  "#eadfc8",
  "#f1e3c6",
  "#e8c9a8",
  "#e3b7a4",
  "#f5e6c8",
  "#dfd5bb",
  "#f0dcc9",
];
const PASTELS = [
  "#f6dc8f",
  "#efc877",
  "#f8ecc8",
  "#efbd92",
  "#e2e6b4",
  "#faf4e6",
  "#eacbae",
  "#c5dcc0",
  "#efc9bd",
  "#dcd6c2",
];
const GREYS = ["#d8d3c5", "#c9c3b4", "#e4dfd2", "#bfb9aa", "#d9cdb8"];
const MOULDING = ["#f7f3e8", "#efe9da", "#fbf8f0"];
const RED_TILES = ["#a3553d", "#b1604a", "#96503c", "#a96a4e"];
const DARK_TILES = ["#6d5a50", "#5f5f62", "#7a5748"];
/** Flat roofs: gravel, pale sheet and weathered felt. */
const ROOFING = ["#a8a499", "#b7b5ae", "#9c9a94", "#aaa294"];
const TIN = ["#7f8f86", "#8a8d8c", "#6f7478"];
const GLASS = ["#5e7684", "#4f6672", "#6b8190", "#54707a"];
const SIGNS = ["#2f4f45", "#1f3a5f", "#7a2430", "#35353a", "#8a6a2f", "#e9e2d0"];

export function slovakSite(m: Mesh, s: Site): void {
  const { plot } = s;
  const y = lookAt(plot);
  const quarter = quarterAt(plot.c);
  const own = (salt: number) => chance(plot.id, salt);
  const [ground, upper] = FLOORS[y];
  const storeys = Math.min(60, floorsOf(plot, y));
  const z = ground + (storeys - 1) * upper + 0.2;
  const front = frontOf(s);
  const size = area(s.ring);
  const shop = plot.k === "shop";
  // In the villages of Trnávka and Prievoz and on the hill, the rest are new houses with flat roofs.
  const tiled = quarter === "village" ? (y === "h" ? 0.94 : 0.85) : y === "k" ? 0.6 : 0.75;
  const pitched =
    (y === "t" ||
      y === "o" ||
      y === "w" ||
      y === "d" ||
      y === "h" ||
      ((y === "v" || y === "k") && own(1) < tiled)) &&
    size < 1600;
  const modern = y === "k" && !pitched;

  let wall: Skin;
  let win: Win;
  let every = 3; // metres from window to window
  if (y === "p") {
    const [col, col2] = choose(PANEL, chance(s.group, 2));
    wall = { col, col2, mat: MAT.panel };
    win = WIN.panel;
    every = 3.6;
  } else if (y === "e") {
    const [col, col2] = choose(DLHE, own(2));
    wall = { col, col2, mat: MAT.panel };
    win = WIN.panel;
    every = 3.4;
  } else if (y === "b") {
    const [col, col2] = choose(quarter === "village" ? REPAINTED : ESTATE, chance(s.group, 2));
    wall = { col, col2, mat: MAT.render };
    win = WIN.balcony;
    every = 3.6;
  } else if (y === "w") {
    const walks = quarter === "dubravka" ? DUBRAVKA.map(([c]) => c) : WALKUPS;
    wall = { col: choose(walks, chance(s.group, 2)), col2: "#efeadd", mat: MAT.render };
    win = WIN.plainWide;
    every = 3.1;
  } else if (y === "d") {
    const [col, col2] = choose(DUBRAVKA, own(2));
    wall = { col, col2, mat: MAT.render };
    win = WIN.balcony;
    every = 3.4;
  } else if (y === "r") {
    const [col, col2] = choose(KV_WALKUPS, chance(s.group, 2));
    wall = { col, col2, mat: MAT.render };
    win = WIN.balcony;
    every = 3.2;
  } else if (y === "n") {
    const [col, col2] = choose(NEWFLATS, own(2));
    wall = { col, col2, mat: MAT.render };
    win = WIN.flats;
    every = 3.6;
  } else if (y === "c") {
    const [col, col2] = choose(CAMPUS, own(2));
    wall = { col, col2, mat: MAT.cladding };
    win = WIN.ribbon;
    every = 2.4;
  } else if (y === "h") {
    wall = { col: choose(VILLAGE, own(2)), col2: "#f3ecdc", mat: MAT.render };
    win = WIN.plainWide;
    every = 3.3;
  } else if (modern) {
    wall = {
      col: choose(["#f3f1ec", "#e3e0d8", "#c9c6bf", "#efe6d6"], own(2)),
      col2: choose(["#9a7350", "#6b6f73", "#7d6a58"], own(3)),
      mat: MAT.render,
    };
    win = WIN.flats;
    every = 3.8;
  } else if (y === "g") {
    wall = {
      col: choose(["#c9ccd0", "#e2e2de", "#8d949a"], own(2)),
      col2: choose(GLASS, own(3)),
      mat: MAT.plain,
    };
    win = WIN.curtain;
    every = 1.8;
  } else if (y === "m") {
    const cols = ["#f1efe9", "#e4dfd4", "#cfc8bb", "#f4f2ee"];
    wall = {
      col: choose(cols, own(2)),
      col2: choose(["#8b6a4c", "#6b6f73", "#b99a72", "#4e565c"], own(3)),
      mat: MAT.render,
    };
    win = WIN.flats;
    every = 3.8;
  } else if (y === "f") {
    wall = { col: choose(GREYS, own(2)), col2: "#f1ede2", mat: MAT.render };
    win = WIN.plainWide;
    every = 3.2;
  } else {
    wall = { col: choose(PASTELS, own(2)), col2: choose(MOULDING, own(3)), mat: MAT.render };
    const villa = y === "v" || y === "k";
    win = villa ? WIN.plainWide : WIN.tall;
    every = villa ? 3.4 : 2.6;
  }

  const top = pitched ? z : z + 0.7;
  const slab = y === "p" || y === "b" || y === "e" || y === "r" || y === "n" || y === "c";
  for (const e of s.edges) {
    const isFront = e === front;
    const facing = front ? e.n[0] * front.n[0] + e.n[1] * front.n[1] : 0;
    const blind = e.party || e.w < 2.2 || (slab && e.w < 14 && Math.abs(facing) < 0.5);
    const n = Math.max(1, Math.round(e.w / every));
    const shopping = shop && facing > 0.5 && (y === "t" || y === "o" || y === "f" || y === "w");
    m.wall(e.a, e.b, 0, top, {
      ...wall,
      storeys,
      win: blind
        ? WIN.none
        : shopping
          ? y === "f" || y === "w"
            ? WIN.shopWide
            : WIN.shopTall
          : win,
      bay: e.w / n,
      ...(!shopping &&
        (isFront || (slab && Math.abs(facing) > 0.5)) && {
          door: Math.min(6, Math.floor(n / 2)),
          period: Math.min(31, slab ? 7 : Math.max(n, 7)),
        }),
    });
    if (e.party || e.w < 2.2) continue;
    if (y === "t" || y === "o") {
      // A cornice under the roof, and a ledge over the ground floor of the grander houses.
      const ledge = (at: number, high: number, out: number) =>
        box(m, on(e, e.w / 2, out / 2), dirOf(e), e.w / 2 + 0.05, out / 2, at - high, at, {
          col: wall.col2 ?? wall.col,
          mat: MAT.plain,
        });
      if (facing > -0.5) ledge(z, 0.45, 0.4);
      if (facing > 0.5 && storeys > 2) ledge(ground + 0.05, 0.2, 0.18);
    }
    if (y === "w" && isFront)
      // One small balcony a floor beside each stairway.
      for (let u = 5; u < e.w - 2; u += 14)
        for (let f = 1; f < storeys; f++)
          box(
            m,
            on(e, u, 0.45),
            dirOf(e),
            1.25,
            0.45,
            ground + (f - 1) * upper,
            ground + (f - 1) * upper + 1,
            {
              col: choose(["#d8d2c4", "#c9b98f", "#b9b4a8"], chance(s.group, 11)),
              mat: MAT.plain,
            },
          );
    if (shopping && isFront)
      box(m, on(e, e.w / 2, 0.1), dirOf(e), e.w / 2 - 0.3, 0.1, 3.05, 3.5, {
        col: choose(SIGNS, own(8)),
        mat: MAT.plain,
      });
  }

  if (pitched) {
    const joined = s.edges.find((e) => e.party && e.w > 5);
    const red =
      own(5) <
      (y === "h"
        ? 0.94
        : y === "o" || y === "w" || y === "d" || quarter === "village"
          ? 0.92
          : 0.68);
    const roof = roofOver(
      m,
      s,
      z,
      joined && y !== "v" && y !== "k" ? joined.n : null,
      {
        roof: red
          ? { col: choose(RED_TILES, own(6)), mat: MAT.tile }
          : own(7) < 0.5
            ? { col: choose(DARK_TILES, own(6)), mat: MAT.tile }
            : { col: choose(TIN, own(6)), mat: MAT.metal },
        slope:
          y === "w"
            ? 0.55
            : y === "d"
              ? 0.5
              : y === "h"
                ? 0.78
                : y === "v" || y === "k"
                  ? 0.7
                  : 0.82,
        hip:
          y === "h"
            ? own(9) < 0.45
            : y === "v" || y === "k" || y === "w" || y === "d"
              ? true
              : own(9) < 0.5,
      },
      { ...wall, storeys },
      y === "v" || y === "k" || y === "w" || y === "d" || y === "h" ? 4 : 5.5,
    );
    if (roof && y !== "d") {
      const [a, b, , d] = roof.rect;
      const [L] = sides(roof.rect);
      const u: P2 = [(b[0] - a[0]) / L, (b[1] - a[1]) / L];
      const spots = L > 14 ? [0.25, 0.72] : [0.35];
      for (const f of spots) {
        const at: P2 = [(a[0] + d[0]) / 2 + u[0] * L * f, (a[1] + d[1]) / 2 + u[1] * L * f];
        chimney(m, at, u, z + roof.rise * 0.4, z + roof.rise + 0.8, "#b9ab97", 0);
      }
    }
    return;
  }

  parapet(m, s.ring, top, y === "g" || y === "c" ? "#9aa1a6" : "#cfcabd", choose(ROOFING, own(10)));
  if (modern && size > 110) {
    // A smaller top floor behind a terrace.
    const ring = inset(s.ring, 2.2);
    if (area(ring) > 30) {
      ring.forEach((a, i) => {
        const b = ring[(i + 1) % ring.length] as P2;
        const w = Math.hypot(b[0] - a[0], b[1] - a[1]);
        const n = Math.max(1, Math.round(w / every));
        m.wall(a, b, top - 0.4, top + 2.5, {
          ...wall,
          col: wall.col2 ?? wall.col,
          win: WIN.none,
          bay: w / n,
        });
      });
      m.lid(ring, top + 2.5, { col: "#b7b5ae", mat: MAT.flat });
    }
    return;
  }
  // What stands on a flat roof: lift housings on the panel blocks, one over each stairway.
  const along = s.edges.reduce<Edge | null>((best, e) => (!best || e.w > best.w ? e : best), null);
  if (!along || size < 180 || storeys < 3) return;
  const deep = size / along.w;
  const every_ = slab ? 25 : 60;
  const count = Math.max(1, Math.round(along.w / every_));
  if (deep < 5) return;
  for (let i = 0; i < count; i++) {
    const at = on(along, (along.w * (i + 0.5)) / count, -Math.min(deep / 2, 8));
    const wide = slab ? 2.6 : 3.4;
    box(m, at, dirOf(along), wide, Math.min(2, deep / 3), top - 0.4, top + 2.3, {
      col: slab ? wall.col : "#a9aaa6",
      mat: slab ? MAT.render : MAT.cladding,
    });
  }
  if (slab)
    // A flat canopy over each front door.
    for (const e of s.edges) {
      const facing = front ? Math.abs(e.n[0] * front.n[0] + e.n[1] * front.n[1]) : 0;
      if (e.party || e.w < 14 || facing < 0.5 || (e !== front && own(12) < 0.5)) continue;
      const n = Math.max(1, Math.round(e.w / every));
      const w = e.w / n;
      const door = Math.min(6, Math.floor(n / 2));
      for (let k = door; k < n; k += 7)
        box(m, on(e, (k + 0.5) * w, 0.8), dirOf(e), 1.7, 0.8, 2.6, 2.8, {
          col: "#d9d6cc",
          mat: MAT.plain,
        });
    }
}
