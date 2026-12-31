// How the ordinary buildings of London differ by architectural area: the City's stone and glass
// offices, the West End's stucco and Portland-stone terraces, Kensington's white stucco and red
// brick mansion blocks, the South Bank's brick, concrete and riverside glass, the inner boroughs'
// London stock brick terraces, the western riverside's red brick and stucco, Canary Wharf's glass
// and cladding, and the outer suburbs' 1930s brick semis and post-war houses. Worked out from the
// plot's place when drawing, so the tiles stay as they are. Sources and guesses:
// docs/build/london-looks.md. Pure TypeScript: no three.js and no map imports.
import type { DrawnPlot } from "@/game/rules";
import { MAT, WIN, type Skin, type Win } from "./mesh";

export type LondonArea =
  | "city"
  | "canary"
  | "westend"
  | "kensington"
  | "southbank"
  | "inner"
  | "west"
  | "outer";

export type LondonStyle = "victorian" | "thirties" | "postwar" | "tudor" | "cottage";

// Coarse areas in lng/lat: the first ring that contains the building gives its area, anything
// left is the outer suburbs. Checked in order: City, Canary Wharf, West End, Kensington, South Bank,
// inner north/east, western riverside.
type Ring = readonly (readonly [number, number])[];

const CITY: Ring = [
  [-0.1145, 51.5095],
  [-0.1085, 51.508],
  [-0.0945, 51.5082],
  [-0.0795, 51.5092],
  [-0.072, 51.512],
  [-0.0715, 51.521],
  [-0.0805, 51.524],
  [-0.093, 51.525],
  [-0.105, 51.524],
  [-0.114, 51.518],
];
const CANARY: Ring = [
  [-0.04, 51.509],
  [-0.004, 51.509],
  [-0.004, 51.486],
  [-0.01, 51.48],
  [-0.022, 51.48],
  [-0.031, 51.486],
  [-0.038, 51.496],
];
const WESTEND: Ring = [
  [-0.155, 51.494],
  [-0.125, 51.494],
  [-0.112, 51.498],
  [-0.112, 51.53],
  [-0.132, 51.53],
  [-0.155, 51.528],
];
const KENSINGTON: Ring = [
  [-0.215, 51.492],
  [-0.178, 51.488],
  [-0.16, 51.495],
  [-0.155, 51.505],
  [-0.155, 51.532],
  [-0.185, 51.535],
  [-0.215, 51.525],
];
const SOUTHBANK: Ring = [
  [-0.123, 51.488],
  [-0.122, 51.496],
  [-0.118, 51.504],
  [-0.108, 51.509],
  [-0.088, 51.508],
  [-0.072, 51.504],
  [-0.05, 51.5],
  [-0.035, 51.486],
  [-0.07, 51.477],
  [-0.1, 51.477],
];
const INNER: Ring = [
  [-0.16, 51.53],
  [-0.135, 51.56],
  [-0.04, 51.56],
  [-0.03, 51.535],
  [-0.02, 51.525],
  [-0.025, 51.508],
  [-0.045, 51.504],
  [-0.07, 51.504],
  [-0.078, 51.51],
  [-0.112, 51.508],
  [-0.112, 51.53],
];
const WEST: Ring = [
  [-0.245, 51.47],
  [-0.215, 51.47],
  [-0.195, 51.46],
  [-0.135, 51.46],
  [-0.13, 51.475],
  [-0.16, 51.485],
  [-0.18, 51.49],
  [-0.215, 51.492],
  [-0.245, 51.488],
];

function inside(p: readonly [number, number], ring: Ring): boolean {
  let hit = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, yi] = ring[i] as [number, number];
    const [xj, yj] = ring[j] as [number, number];
    if (yi > p[1] !== yj > p[1] && p[0] < ((xj - xi) * (p[1] - yi)) / (yj - yi) + xi) hit = !hit;
  }
  return hit;
}

/** The London architectural area of a place. */
export function londonAreaAt([lng, lat]: readonly [number, number]): LondonArea {
  const p = [lng, lat] as const;
  if (inside(p, CITY)) return "city";
  if (inside(p, CANARY)) return "canary";
  if (inside(p, WESTEND)) return "westend";
  if (inside(p, KENSINGTON)) return "kensington";
  if (inside(p, SOUTHBANK)) return "southbank";
  if (inside(p, INNER)) return "inner";
  if (inside(p, WEST)) return "west";
  return "outer";
}

/** London plots carry ids from 2,000,000 (Brentwood is below 1,000,000, Bratislava 1,000,000-1,999,999). */
export function londonAreaOf(p: Pick<DrawnPlot, "id" | "c">): LondonArea | null {
  return p.id >= 2_000_000 ? londonAreaAt(p.c) : null;
}

// --------------------------------------------------------------------------------------------- palettes
const STOCK = ["#b7a074", "#c2ab7f", "#a9926a", "#ad9872", "#c8b083"]; // London stock brick
const REDBRICK = ["#9c5a45", "#a8674f", "#8f5444", "#a5543f", "#b0694f"];
const STUCCO = ["#f4f0e6", "#efe8d8", "#f7f4ec", "#e9e1cf", "#f1ebdd"];
const PORTLAND = ["#e6dfd0", "#ded6c4", "#d4cbb8", "#ece6d8"];
const CONCRETE = ["#c9c5bb", "#b9b5ab", "#a7a39a", "#d4d0c6", "#b0aca2"];
const GLASSY = ["#8fa3ad", "#6f8b99", "#a7b6bd", "#7f99a6", "#526d7c", "#b9c4c8"];
const SLATE = ["#5c636c", "#666a70", "#525a64", "#4e555e"];
const TILE = ["#8a4c3e", "#955a46", "#7d4a3e", "#74493e"];
const PALE_TILE = ["#b06248", "#a4553f", "#bf7556"];

type Rand = (salt: number) => number;
const pick = <T,>(list: readonly T[], r: number): T =>
  list[Math.min(list.length - 1, Math.floor(r * list.length))] as T;

function weighted<T>(list: readonly [T, number][], r: number): T {
  let left = r;
  for (const [v, share] of list) if ((left -= share) < 0) return v;
  return list[0]?.[0] as T;
}

/** Street style shares of a London area: most of a street shares its look, as with British houses. */
export function londonStyle(
  area: LondonArea,
  joined: number,
  units: number,
  r: number,
): LondonStyle {
  const row = joined >= 3 || units >= 3;
  const pair = joined === 2 || units === 2;
  switch (area) {
    case "city":
      return row ? weighted([["postwar", 0.75], ["victorian", 0.25]], r) : weighted([["postwar", 0.7], ["victorian", 0.3]], r);
    case "canary":
      return row ? weighted([["postwar", 0.7], ["victorian", 0.3]], r) : weighted([["postwar", 0.8], ["victorian", 0.2]], r);
    case "westend":
      if (row) return weighted([["victorian", 0.85], ["postwar", 0.15]], r);
      if (pair) return weighted([["victorian", 0.8], ["thirties", 0.1], ["postwar", 0.1]], r);
      return weighted([["victorian", 0.45], ["thirties", 0.2], ["postwar", 0.2], ["tudor", 0.1], ["cottage", 0.05]], r);
    case "kensington":
      if (row) return weighted([["victorian", 0.9], ["postwar", 0.1]], r);
      if (pair) return weighted([["victorian", 0.8], ["thirties", 0.15], ["postwar", 0.05]], r);
      return weighted([["victorian", 0.55], ["thirties", 0.2], ["postwar", 0.15], ["tudor", 0.05], ["cottage", 0.05]], r);
    case "southbank":
      if (row) return weighted([["victorian", 0.45], ["postwar", 0.55]], r);
      if (pair) return weighted([["thirties", 0.4], ["postwar", 0.4], ["victorian", 0.2]], r);
      return weighted([["thirties", 0.3], ["postwar", 0.35], ["victorian", 0.25], ["tudor", 0.05], ["cottage", 0.05]], r);
    case "inner":
      if (row) return weighted([["victorian", 0.8], ["postwar", 0.2]], r);
      if (pair) return weighted([["victorian", 0.55], ["thirties", 0.3], ["postwar", 0.15]], r);
      return weighted([["victorian", 0.4], ["thirties", 0.3], ["postwar", 0.2], ["tudor", 0.07], ["cottage", 0.03]], r);
    case "west":
      if (row) return weighted([["victorian", 0.75], ["postwar", 0.25]], r);
      if (pair) return weighted([["victorian", 0.55], ["thirties", 0.35], ["postwar", 0.1]], r);
      return weighted([["victorian", 0.35], ["thirties", 0.35], ["postwar", 0.15], ["tudor", 0.1], ["cottage", 0.05]], r);
    case "outer":
      if (row) return weighted([["victorian", 0.45], ["postwar", 0.55]], r);
      if (pair) return weighted([["thirties", 0.7], ["postwar", 0.18], ["victorian", 0.12]], r);
      return weighted([["thirties", 0.45], ["postwar", 0.24], ["tudor", 0.15], ["cottage", 0.1], ["victorian", 0.06]], r);
  }
}

export interface LondonLook {
  wall: Skin;
  win: Win;
  roof: Skin;
  slope: number;
  hip: boolean;
}

/** The wall, windows and roof of a London house of a given area and style. */
export function londonHouseLook(area: LondonArea, style: LondonStyle, id: number): LondonLook {
  const r = (salt: number) => {
    let x = Math.imul(id + 1, 374761393) ^ Math.imul(salt + 11, 668265263);
    x = Math.imul(x ^ (x >>> 13), 1274126177);
    return ((x ^ (x >>> 16)) >>> 0) / 4294967296;
  };
  const stock = () => pick(STOCK, r(4));
  const red = () => pick(REDBRICK, r(4));
  const stucco = () => pick(STUCCO, r(4));
  const slate = (): Skin => ({ col: pick(SLATE, r(5)), mat: MAT.slate });
  const tile = (cols = TILE): Skin => ({ col: pick(cols, r(5)), mat: MAT.tile });
  if (area === "city" || area === "canary") {
    if (style === "victorian" || style === "tudor" || style === "cottage" || style === "thirties")
      return {
        wall: area === "city"
          ? { col: pick(PORTLAND, r(4)), mat: MAT.stone }
          : { col: pick(GLASSY, r(4)), mat: MAT.cladding },
        win: WIN.grid,
        roof: { col: area === "city" ? pick(SLATE, r(5)) : "#7a8388", mat: area === "city" ? MAT.slate : MAT.metal },
        slope: area === "city" ? 0.32 : 0.22,
        hip: false,
      };
    return {
      wall: area === "city"
        ? { col: pick(PORTLAND, r(4)), mat: r(3) < 0.65 ? MAT.stone : MAT.cladding }
        : { col: pick(GLASSY, r(4)), mat: r(3) < 0.6 ? MAT.cladding : MAT.render },
      win: WIN.grid,
      roof: { col: area === "city" ? "#cfc8b8" : "#8b9296", mat: MAT.flat },
      slope: 0.26,
      hip: false,
    };
  }
  switch (style) {
    case "victorian": {
      if (area === "westend" || area === "kensington") {
        const stuccoed = r(3) < (area === "kensington" ? 0.68 : 0.55);
        const stone = area === "westend" && r(3) < 0.2;
        return {
          wall: stuccoed
            ? { col: stucco(), mat: MAT.render }
            : stone
              ? { col: pick(PORTLAND, r(4)), mat: MAT.stone }
              : { col: area === "kensington" ? red() : r(3) < 0.5 ? stock() : red(), mat: MAT.brick },
          win: WIN.sash,
          roof: slate(),
          slope: 0.72,
          hip: false,
        };
      }
      if (area === "inner") {
        const render = r(3) < 0.12;
        return {
          wall: render ? { col: stucco(), mat: MAT.render } : { col: r(3) < 0.85 ? stock() : red(), mat: MAT.brick },
          win: WIN.sash,
          roof: slate(),
          slope: 0.7,
          hip: false,
        };
      }
      if (area === "southbank") {
        return {
          wall: r(3) < 0.8 ? { col: red(), mat: MAT.brick } : { col: stucco(), mat: MAT.render },
          win: WIN.sash,
          roof: r(3) < 0.7 ? slate() : { col: pick(CONCRETE, r(5)), mat: MAT.flat },
          slope: 0.6,
          hip: false,
        };
      }
      if (area === "west") {
        const stuccoed = r(3) < 0.3;
        return {
          wall: stuccoed ? { col: stucco(), mat: MAT.render } : { col: r(3) < 0.55 ? red() : stock(), mat: MAT.brick },
          win: WIN.sash,
          roof: slate(),
          slope: 0.72,
          hip: false,
        };
      }
      // outer London: mostly red brick and yellow stock terraces, sometimes rendered
      const render = r(3) < 0.22;
      return {
        wall: render ? { col: stucco(), mat: MAT.render } : { col: r(3) < 0.6 ? red() : stock(), mat: MAT.brick },
        win: WIN.sash,
        roof: slate(),
        slope: 0.72,
        hip: false,
      };
    }
    case "thirties": {
      const kind = r(3);
      const brickCols = area === "inner" && kind <= 0.85 ? STOCK : area === "west" || area === "outer" ? REDBRICK : area === "southbank" ? REDBRICK : [...REDBRICK, ...STOCK];
      return {
        wall: {
          col: chooseKind(kind, brickCols, r(4)),
          col2: pick(kind > 0.6 ? ["#9a5744", "#8f4f3f", "#a5664d", ...STUCCO.slice(0, 2)] : STUCCO, r(6)),
          mat: kind > 0.85 ? MAT.render : kind > 0.6 ? MAT.brickTile : MAT.brickRender,
        },
        win: WIN.casement,
        roof: tile(area === "outer" || area === "west" ? TILE : [...TILE, ...PALE_TILE]),
        slope: 0.85,
        hip: r(7) < 0.75,
      };
    }
    case "tudor":
      return {
        wall: {
          col: area === "inner" ? stock() : red(),
          col2: pick(r(6) < 0.5 ? STUCCO : ["#9a5744", "#8f4f3f", "#a5664d"], r(8)),
          mat: r(3) < 0.6 ? MAT.brickTudor : MAT.brickTile,
        },
        win: WIN.casement,
        roof: tile(),
        slope: 0.95,
        hip: r(7) < 0.35,
      };
    case "cottage":
      return {
        wall: { col: stucco(), mat: r(3) < 0.5 ? MAT.boards : MAT.render },
        win: WIN.small,
        roof: tile(),
        slope: 1,
        hip: r(7) < 0.2,
      };
    case "postwar": {
      if (area === "westend" || area === "kensington") {
        return {
          wall: { col: r(3) < 0.5 ? pick(PORTLAND, r(4)) : stucco(), mat: r(3) < 0.6 ? MAT.stone : MAT.render },
          win: r(3) < 0.5 ? WIN.sash : WIN.grid,
          roof: { col: "#5d6369", mat: MAT.flat },
          slope: 0.34,
          hip: false,
        };
      }
      if (area === "southbank") {
        const concrete = r(3) < 0.55;
        return {
          wall: concrete
            ? { col: pick(CONCRETE, r(4)), mat: MAT.render }
            : { col: r(3) < 0.5 ? stock() : red(), mat: MAT.brick },
          win: r(3) < 0.55 ? WIN.grid : WIN.casement,
          roof: { col: pick(CONCRETE, r(5)), mat: MAT.flat },
          slope: 0.36,
          hip: false,
        };
      }
      if (area === "inner")
        return {
          wall: { col: r(3) < 0.6 ? stock() : pick(CONCRETE, r(4)), mat: r(3) < 0.6 ? MAT.brickRender : MAT.render },
          win: WIN.casement,
          roof: { col: pick(CONCRETE, r(5)), mat: r(3) < 0.5 ? MAT.tile : MAT.flat },
          slope: 0.5,
          hip: false,
        };
      // west and outer: pebbledash/buff brick houses with concrete tiles
      return {
        wall: {
          col: r(3) < 0.45 ? pick(["#d9d2c2", "#cfc8b8", "#ddd6c6"], r(4)) : pick([...STOCK.slice(0, 3), ...REDBRICK.slice(0, 3)], r(4)),
          mat: r(3) < 0.45 ? MAT.render : MAT.brickRender,
          col2: pick(STUCCO, r(6)),
        },
        win: WIN.casement,
        roof: { col: pick(CONCRETE, r(5)), mat: MAT.tile },
        slope: 0.6,
        hip: false,
      };
    }
  }
}

function chooseKind(kind: number, cols: readonly string[], r: number) {
  return kind > 0.85 ? pick(STUCCO, r) : pick(cols, r);
}

/** The look of a London plain block (shop, flats, civic or generic): wall, windows and roof. */
export function londonBlockLook(
  area: LondonArea,
  kind: "shop" | "flats" | "civic" | "generic",
  shed: boolean,
  r: Rand,
): LondonLook {
  const stock = () => pick(STOCK, r(4));
  const red = () => pick(REDBRICK, r(4));
  const stucco = () => pick(STUCCO, r(4));
  const stone = () => pick(PORTLAND, r(4));
  const concrete = () => pick(CONCRETE, r(4));
  const glassy = () => pick(GLASSY, r(4));
  const slate = (): Skin => ({ col: pick(SLATE, r(7)), mat: MAT.slate });
  const tile = (): Skin => ({ col: pick(TILE, r(7)), mat: MAT.tile });
  if (shed) {
    // big shops, works and warehouses
    const wall: Skin =
      area === "city" || area === "canary"
        ? { col: glassy(), mat: MAT.cladding }
        : area === "inner" || area === "southbank"
          ? { col: r(4) < 0.6 ? stock() : red(), mat: MAT.brick }
          : area === "westend" || area === "kensington"
            ? { col: r(4) < 0.5 ? stone() : red(), mat: r(4) < 0.5 ? MAT.stone : MAT.brick }
            : { col: pick(["#8f999f", "#a7aca8", "#7d8a86", "#b3b0a6"], r(4)), mat: MAT.cladding };
    return {
      wall,
      win: kind === "shop" ? WIN.shopfront : WIN.roller,
      roof: area === "city" || area === "canary" ? { col: "#8b9296", mat: MAT.metal } : { col: "#9aa1a4", mat: MAT.metal },
      slope: 0.16,
      hip: false,
    };
  }
  switch (area) {
    case "city":
      return {
        wall: {
          col: r(3) < 0.7 ? stone() : glassy(),
          mat: r(3) < 0.7 ? MAT.stone : MAT.cladding,
        },
        win: kind === "shop" ? (r(5) < 0.5 ? WIN.shopSash : WIN.shopfront) : WIN.grid,
        roof: { col: "#cfc8b8", mat: MAT.flat },
        slope: 0.24,
        hip: false,
      };
    case "canary":
      return {
        wall: {
          col: glassy(),
          mat: kind === "civic" ? MAT.cladding : r(3) < 0.65 ? MAT.cladding : MAT.render,
        },
        win: kind === "shop" ? WIN.shopfront : WIN.grid,
        roof: { col: "#8b9296", mat: MAT.flat },
        slope: 0.22,
        hip: false,
      };
    case "westend":
      return {
        wall:
          kind === "shop"
            ? r(3) < 0.55
              ? { col: r(4) < 0.5 ? stucco() : stone(), mat: r(4) < 0.5 ? MAT.render : MAT.stone }
              : { col: r(4) < 0.6 ? red() : stock(), mat: MAT.brick }
            : kind === "civic"
              ? { col: r(4) < 0.6 ? stone() : stucco(), mat: r(4) < 0.6 ? MAT.stone : MAT.render }
              : { col: r(4) < 0.5 ? stucco() : r(4) < 0.7 ? stone() : red(), mat: r(4) < 0.5 ? MAT.render : r(4) < 0.7 ? MAT.stone : MAT.brick },
        win: kind === "shop" ? (r(5) < 0.6 ? WIN.shopSash : WIN.shopCasement) : r(5) < 0.65 ? WIN.sash : WIN.grid,
        roof: r(7) < 0.55 ? slate() : { col: "#5d6369", mat: MAT.flat },
        slope: 0.65,
        hip: r(11) < 0.25,
      };
    case "kensington":
      return {
        wall:
          kind === "shop"
            ? { col: r(4) < 0.55 ? red() : stock(), mat: MAT.brick }
            : kind === "civic"
              ? { col: r(4) < 0.6 ? red() : stone(), mat: r(4) < 0.6 ? MAT.brick : MAT.stone }
              : { col: r(4) < 0.45 ? stucco() : r(4) < 0.75 ? red() : stone(), mat: r(4) < 0.45 ? MAT.render : r(4) < 0.75 ? MAT.brick : MAT.stone },
        win: kind === "shop" ? (r(5) < 0.55 ? WIN.shopSash : WIN.shopCasement) : r(5) < 0.6 ? WIN.sash : WIN.grid,
        roof: r(7) < 0.6 ? slate() : { col: "#5d6369", mat: MAT.flat },
        slope: 0.65,
        hip: r(11) < 0.3,
      };
    case "southbank":
      return {
        wall:
          kind === "shop"
            ? { col: red(), mat: MAT.brick }
            : kind === "civic"
              ? r(4) < 0.55
                ? { col: red(), mat: MAT.brick }
                : { col: concrete(), mat: MAT.render }
              : r(4) < 0.45
                ? { col: concrete(), mat: MAT.render }
                : { col: r(4) < 0.7 ? red() : stock(), mat: MAT.brick },
        win: kind === "shop" ? (r(5) < 0.5 ? WIN.shopSash : WIN.shopfront) : r(5) < 0.5 ? WIN.grid : WIN.casement,
        roof: r(7) < 0.5 ? { col: concrete(), mat: MAT.flat } : r(7) < 0.75 ? slate() : tile(),
        slope: 0.55,
        hip: r(11) < 0.2,
      };
    case "inner":
      return {
        wall:
          kind === "civic"
            ? r(4) < 0.55
              ? { col: stock(), mat: MAT.brick }
              : { col: red(), mat: MAT.brick }
            : kind === "shop"
              ? r(4) < 0.7
                ? { col: stock(), mat: MAT.brick }
                : { col: r(4) < 0.6 ? red() : stucco(), mat: r(4) < 0.6 ? MAT.brick : MAT.render }
              : r(4) < 0.72
                ? { col: stock(), mat: MAT.brick }
                : r(4) < 0.85
                  ? { col: red(), mat: MAT.brickRender, col2: pick(STUCCO, r(6)) }
                  : { col: concrete(), mat: MAT.render },
        win: kind === "shop" ? (r(5) < 0.6 ? WIN.shopSash : WIN.shopCasement) : r(5) < 0.55 ? WIN.sash : r(5) < 0.85 ? WIN.casement : WIN.grid,
        roof: r(7) < 0.72 ? slate() : { col: "#5d6369", mat: MAT.flat },
        slope: 0.68,
        hip: r(11) < 0.15,
      };
    case "west":
      return {
        wall:
          kind === "shop"
            ? r(4) < 0.6
              ? { col: r(4) < 0.55 ? red() : stock(), mat: MAT.brick }
              : { col: stucco(), mat: MAT.render }
            : kind === "civic"
              ? { col: red(), mat: MAT.brick }
              : r(4) < 0.45
                ? { col: red(), mat: MAT.brick }
                : r(4) < 0.7
                  ? { col: stock(), mat: MAT.brick }
                  : { col: r(4) < 0.6 ? stucco() : concrete(), mat: MAT.render },
        win: kind === "shop" ? (r(5) < 0.55 ? WIN.shopSash : WIN.shopCasement) : r(5) < 0.5 ? WIN.sash : WIN.casement,
        roof: r(7) < 0.55 ? slate() : tile(),
        slope: 0.66,
        hip: r(11) < 0.25,
      };
    default: // outer suburbs
      return {
        wall:
          kind === "shop"
            ? r(4) < 0.55
              ? { col: r(4) < 0.6 ? red() : stock(), mat: MAT.brick }
              : { col: stucco(), mat: MAT.render }
            : kind === "civic"
              ? { col: red(), mat: MAT.brick }
              : {
                  col: r(4) < 0.5 ? red() : stock(),
                  col2: pick(STUCCO, r(6)),
                  mat: r(3) < 0.3 ? MAT.brickRender : r(3) < 0.45 ? MAT.render : MAT.brick,
                },
        win: kind === "shop" ? (r(5) < 0.5 ? WIN.shopSash : WIN.shopCasement) : r(5) < 0.55 ? WIN.casement : kind === "flats" ? WIN.casement : r(5) < 0.5 ? WIN.sash : WIN.grid,
        roof: r(7) < 0.55 ? tile() : slate(),
        slope: 0.7,
        hip: r(11) < 0.55,
      };
  }
}
