// Draws the buildings that have no hand-made model with three.js, sharing MapLibre's WebGL
// context. Each map tile is one mesh and one draw call; the shader paints bricks, tiles, windows
// and doors, so a house stays under a few hundred triangles. Loaded lazily with the map.
import type { CustomLayerInterface, Map as MlMap, MercatorCoordinate as MC } from "maplibre-gl";
import * as THREE from "three";
import { tileCentre, type TileId } from "@/game/grid";
import type { DrawnPlot } from "@/game/rules";
import { buildSite } from "./build";
import { MAT, Mesh, UNIT, WIN, type HouseArrays } from "./mesh";
import { metresFrom, survey, type Road } from "./outline";

/** How long to build before letting the browser draw a frame. */
const SLICE_MS = 8;

type MercatorCtor = { fromLngLat: (ll: [number, number], alt?: number) => MC };

export interface HouseTile {
  id: TileId;
  /** Changes when the tile's plots do. */
  size: number;
  /** Everything standing on the tile, and the roads that front doors can face. */
  load: () => { plots: DrawnPlot[]; roads: Road[] };
}

export interface HouseLayer extends CustomLayerInterface {
  /** Draws these tiles and forgets the others. */
  show: (tiles: HouseTile[]) => void;
  /** Only finished buildings are drawn. */
  setBuilt: (built: ReadonlySet<number>) => void;
  /** Darkness from 0 to 1. */
  setDarkness: (d: number) => void;
  /** The share of buildings with their lights on. */
  setLit: (share: number) => void;
}

const vertexShader = /* glsl */ `
in vec4 aPos; in vec4 aNor; in vec2 aUv; in vec4 aCol; in vec4 aCol2; in vec4 aFac;
uniform float uDark;
uniform float uLit;
out vec2 vUv;
flat out vec3 vCol; flat out vec3 vCol2; flat out vec4 vFac; flat out vec4 vMore;
flat out vec3 vLight;
void main() {
  vec3 n = normalize(aNor.xyz);
  vUv = aUv / ${UNIT}.0;
  vCol = pow(aCol.rgb / 255.0, vec3(2.2));
  vCol2 = pow(aCol2.rgb / 255.0, vec3(2.2));
  vFac = vec4(aFac.x / 20.0, aFac.yzw);
  // The same sun and sky as glbLayer.ts, so both kinds of model match.
  vec3 sky = mix(vec3(0.25, 0.22, 0.16), vec3(1.0, 0.94, 0.84), n.z * 0.5 + 0.5) * 2.2;
  sky *= mix(vec3(1.0), vec3(0.24, 0.28, 0.4), uDark);
  float sun = max(0.0, dot(n, normalize(vec3(-0.6, -0.8, 1.0)))) * 1.6 * (1.0 - uDark);
  vLight = (sky + sun) / 3.14159;
  float door = mod(aPos.w, 32.0);
  vMore = vec4(floor(aPos.w / 32.0) - 1.0, max(door, 1.0), aNor.w, aCol.a / 255.0 < uLit ? 1.0 : 0.0);
  gl_Position = projectionMatrix * modelViewMatrix * vec4(aPos.xyz / ${UNIT}.0, 1.0);
}`;

const fragmentShader = /* glsl */ `
precision highp float;
in vec2 vUv;
flat in vec3 vCol; flat in vec3 vCol2; flat in vec4 vFac; flat in vec4 vMore; flat in vec3 vLight;
uniform float uDark;
out vec4 outColor;

float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float px;
/* 1 inside a box centred on c with half size h, softened over a pixel. */
float inBox(vec2 p, vec2 c, vec2 h) {
  vec2 d = (h - abs(p - c)) / px + 0.5;
  return clamp(d.x, 0.0, 1.0) * clamp(d.y, 0.0, 1.0);
}
/* A line of width w each time x passes a multiple of every. */
float lines(float x, float every, float w) {
  float d = abs(fract(x / every + 0.5) - 0.5) * every;
  return clamp((w * 0.5 - d) / px + 0.5, 0.0, 1.0);
}
/* Fades fine detail out before it can shimmer. */
float fine(float size) { return clamp(2.0 - 3.0 * px / size, 0.0, 1.0); }

vec3 doorColour(float r) {
  if (r < 0.2) return vec3(0.30, 0.02, 0.03);
  if (r < 0.4) return vec3(0.02, 0.05, 0.14);
  if (r < 0.58) return vec3(0.02, 0.09, 0.05);
  if (r < 0.72) return vec3(0.015, 0.015, 0.018);
  if (r < 0.86) return vec3(0.75, 0.73, 0.68);
  return vec3(0.28, 0.42, 0.45);
}

vec3 brick(vec3 c, vec2 p) {
  float row = floor(p.y / 0.25);
  vec2 at = vec2(floor(p.x / 0.6 + mod(row, 2.0) * 0.5), row);
  float f = fine(0.3);
  c *= 1.0 + (hash(at) - 0.5) * 0.28 * f;
  float joint = max(lines(p.y, 0.25, 0.035), lines(p.x + mod(row, 2.0) * 0.3, 0.6, 0.035));
  return mix(c, vec3(0.62, 0.56, 0.47), joint * 0.45 * fine(0.25));
}
vec3 tiles(vec3 c, vec2 p, float size) {
  float row = floor(p.y / size);
  vec2 at = vec2(floor(p.x / (size * 0.9) + mod(row, 2.0) * 0.5), row);
  c *= 1.0 + (hash(at) - 0.5) * 0.26 * fine(size);
  float lip = fract(p.y / size);
  return c * (1.0 - 0.32 * smoothstep(0.75, 1.0, 1.0 - lip) * fine(size));
}

void main() {
  vec2 p = vUv;
  px = max(max(fwidth(p.x), fwidth(p.y)), 0.002);
  float bay = max(vFac.x, 0.3);
  int mat = int(vFac.y + 0.5);
  int win = int(vFac.z + 0.5);
  float storeys = vFac.w;
  float seed = vMore.z;
  float lit = vMore.w;
  bool shop = win == ${WIN.shopSash} || win == ${WIN.shopCasement} || win == ${WIN.shopfront};
  bool slovak = win >= ${WIN.tall};
  float rise = 2.7;
  float ground = shop ? 3.3 : 2.7;
  if (slovak) {
    bool town = win == ${WIN.tall} || win == ${WIN.shopTall};
    rise = town ? 3.5 : win == ${WIN.panel} || win == ${WIN.balcony} ? 2.8 : win == ${WIN.curtain} ? 3.6 : 3.2;
    ground = town ? 4.0 : rise;
  }
  bool upper = p.y > ground;

  vec3 c = vCol;
  if (mat == ${MAT.brick}) c = brick(c, p);
  else if (mat == ${MAT.boards}) {
    c *= 1.0 - 0.3 * lines(p.y, 0.3, 0.05) * fine(0.3);
  } else if (mat == ${MAT.brickRender}) c = upper ? vCol2 : brick(c, p);
  else if (mat == ${MAT.brickTile}) c = upper ? tiles(vCol2, p, 0.3) : brick(c, p);
  else if (mat == ${MAT.brickTudor}) {
    if (upper) {
      float beams = max(lines(p.x, 0.75, 0.15), max(inBox(p, vec2(p.x, ground + 0.1), vec2(1.0, 0.1)), lines(p.y - ground - 2.6, 1.3, 0.14)));
      c = mix(vCol2, vec3(0.035, 0.025, 0.02), beams);
    } else c = brick(c, p);
  } else if (mat == ${MAT.stone}) {
    float row = floor(p.y / 0.4);
    c *= 1.0 + (hash(vec2(floor(p.x / 0.8 + mod(row, 2.0) * 0.5), row)) - 0.5) * 0.2 * fine(0.5);
  } else if (mat == ${MAT.cladding}) c *= 1.0 - 0.14 * lines(p.x, 0.6, 0.2) * fine(0.6);
  else if (mat == ${MAT.tile}) c = tiles(c, p, 0.36);
  else if (mat == ${MAT.slate}) c = tiles(c, p, 0.42);
  else if (mat == ${MAT.panel}) {
    // Joints between the panels, and some floors painted in the second colour.
    float floor_ = floor(p.y / 2.8);
    float style = mod(seed, 4.0);
    if (floor_ < 1.0 || (style < 1.5 && mod(floor_ + seed, 5.0) < 1.0)) c = mix(c, vCol2, 0.75);
    c *= 1.0 - 0.13 * max(lines(p.y, 2.8, 0.07), lines(p.x, max(bay, 3.0), 0.06)) * fine(1.2);
  }
  else if (mat == ${MAT.metal}) c *= 1.0 - 0.16 * lines(p.x, 1.0, 0.16) * fine(1.0);

  float glow = 0.0;
  if (win != ${WIN.none} && win != ${WIN.tudorFront}) {
    float i = floor(p.x / bay);
    float s = upper ? 1.0 + floor((p.y - ground) / rise) : 0.0;
    float x = p.x - (i + 0.5) * bay;
    float y = upper ? p.y - ground - (s - 1.0) * rise : p.y;
    vec2 q = vec2(x, y);
    float house = floor(i / vMore.y);
    float pick = hash(vec2(seed + house, 3.0));
    bool door = vMore.x >= 0.0 && s == 0.0 && abs(i - house * vMore.y - vMore.x) < 0.5;
    vec3 white = vec3(0.86, 0.85, 0.80);
    vec3 glass = mix(vec3(0.035, 0.05, 0.065), vec3(0.16, 0.21, 0.25), clamp(y / 3.0 + 0.25 * sin(x * 2.0 + seed), 0.0, 1.0));
    float room = lit * step(0.35, hash(vec2(i + seed, s + 1.0)));
    vec3 warm = mix(vec3(1.0, 0.62, 0.24), vec3(1.0, 0.74, 0.42), hash(vec2(s, i + seed)));

    if (slovak) {
      float w = bay * 0.5;
      bool shops = win == ${WIN.shopTall} || win == ${WIN.shopWide};
      if (shops && s == 0.0) {
        float foot = mod(i, 3.0) == 1.0 ? 0.08 : 0.55;
        vec2 h = vec2(min(w - 0.22, 1.5), (2.95 - foot) * 0.5);
        vec2 mid = vec2(0.0, (2.95 + foot) * 0.5);
        c = mix(c, vCol2 * 0.9, inBox(q, mid, h + 0.14));
        c = mix(c, vec3(0.06, 0.055, 0.05), inBox(q, mid, h));
        float m = inBox(q, mid, h - 0.07) * (1.0 - lines(x, h.x, 0.05));
        c = mix(c, glass * 1.3 + 0.03, m);
        glow = m * lit;
        warm = vec3(1.0, 0.78, 0.5);
      } else if (door) {
        bool big = win == ${WIN.tall};
        vec2 h = big ? vec2(min(w - 0.1, 0.95), 1.55) : vec2(min(w - 0.1, 0.8), 1.15);
        c = mix(c, vCol2, inBox(q, vec2(0.0, h.y), h + 0.16));
        c = mix(c, big ? vec3(0.14, 0.07, 0.035) : vec3(0.10, 0.12, 0.13), inBox(q, vec2(0.0, h.y), h));
        float m = inBox(q, vec2(0.0, h.y * 1.62), vec2(h.x - 0.1, h.y * 0.26));
        c = mix(c, glass, m);
        glow = m * lit;
      } else if (s < storeys) {
        float m = 0.0;
        if (win == ${WIN.tall} || win == ${WIN.shopTall}) {
          vec2 h = vec2(min(0.55, w - 0.28), 0.98);
          vec2 mid = vec2(0.0, 1.75);
          c = mix(c, vCol2, inBox(q, mid, h + 0.15));
          float over = inBox(q, vec2(0.0, mid.y + h.y + 0.36), vec2(h.x + 0.3, 0.08));
          c = mix(c, vCol2 * (s < storeys - 1.0 ? 1.0 : 0.9), over);
          c = mix(c, vCol * 0.62, inBox(q, vec2(0.0, mid.y + h.y + 0.245), vec2(h.x + 0.26, 0.035)) * fine(0.25));
          c = mix(c, vCol2 * 0.86, inBox(q, vec2(0.0, mid.y - h.y - 0.2), vec2(h.x + 0.22, 0.06)));
          c = mix(c, white, inBox(q, mid, h));
          m = inBox(q, mid, h - 0.07);
          m *= 1.0 - max(inBox(q, mid, vec2(0.045, h.y)), inBox(q, vec2(0.0, mid.y + 0.36), vec2(h.x, 0.04)));
        } else if (win == ${WIN.panel}) {
          if (mod(i + floor(seed * 0.5), 4.0) < 1.0 && s > 0.0) {
            // A loggia: a shaded recess behind a painted parapet. Many have been glazed in.
            vec2 h = vec2(w - 0.14, 1.24);
            vec2 mid = vec2(0.0, 1.38);
            float hole = inBox(q, mid, h);
            c = mix(c, vCol * 0.33, hole);
            float inner = inBox(q, vec2(0.0, 1.5), vec2(w - 0.55, 0.95));
            float glazed = step(0.62, hash(vec2(i + seed, s * 3.1)));
            m = mix(inner * 0.9, hole * (1.0 - lines(x, 0.8, 0.07)), glazed);
            c = mix(c, glass, m);
            float rail = inBox(q, vec2(0.0, 0.62), vec2(w - 0.14, 0.5));
            c = mix(c, mix(vCol2, vCol2 * 1.12, step(0.5, hash(vec2(i, seed)))), rail);
            m *= 1.0 - rail;
          } else {
            vec2 h = vec2(min(1.05, w - 0.25), 0.72);
            vec2 mid = vec2(0.0, 1.62);
            c = mix(c, white, inBox(q, mid, h));
            c = mix(c, vCol * 0.6, inBox(q, vec2(0.0, mid.y - h.y - 0.05), vec2(h.x + 0.06, 0.04)) * fine(0.3));
            m = inBox(q, mid, h - 0.07) * (1.0 - lines(x + h.x / 3.0, h.x * 2.0 / 3.0, 0.08));
            float blind = step(0.72, hash(vec2(i * 1.7 + seed, s)));
            c = mix(c, vec3(0.62, 0.58, 0.5), m * blind * step(mid.y, y));
            m *= 1.0 - blind * step(mid.y, y);
          }
        } else if (win == ${WIN.curtain}) {
          float beam = inBox(q, vec2(0.0, 0.2), vec2(w, 0.22));
          float bars = max(lines(p.x, bay, 0.09), beam);
          float sky = 0.55 + 0.45 * sin(p.y * 0.045 + p.x * 0.03 + seed);
          vec3 pane = mix(vCol2 * 0.5, vCol2 * 1.15 + 0.05, sky) * (0.9 + 0.2 * hash(vec2(i, s + seed)));
          c = mix(pane, vCol * 0.75, bars);
          glass = pane;
          m = 1.0 - bars;
        } else if (win == ${WIN.flats}) {
          bool balcony = s > 0.0 && mod(i + mod(seed, 3.0), 2.0) < 1.0;
          vec2 h = vec2(min(w - 0.3, balcony ? 1.5 : 1.0), 1.12);
          vec2 mid = vec2(0.0, 1.3);
          if (balcony) c = mix(c, vCol2, inBox(q, vec2(0.0, 1.5), vec2(w - 0.1, 1.5)));
          c = mix(c, vec3(0.10, 0.11, 0.12), inBox(q, mid, h));
          m = inBox(q, mid, h - 0.06) * (1.0 - lines(x, h.x, 0.06));
          if (balcony) {
            c = mix(c, glass, m);
            float slab = inBox(q, vec2(0.0, 0.08), vec2(w - 0.05, 0.1));
            float rail = inBox(q, vec2(0.0, 0.65), vec2(w - 0.05, 0.47));
            c = mix(c, mix(glass * 1.6, white, 0.35), rail * 0.6);
            c = mix(c, white * 0.92, slab);
            m *= 1.0 - max(rail * 0.5, slab);
          }
        } else if (win == ${WIN.balcony} && s > 0.0 && mod(i + floor(seed * 0.5), 3.0) < 1.0) {
          vec2 mid = vec2(0.0, 1.35);
          c = mix(c, vCol * 0.5, inBox(q, mid, vec2(w - 0.08, 1.3)));
          m = inBox(q, mid, vec2(w - 0.5, 1.1)) * (1.0 - lines(x, w - 0.5, 0.07));
          c = mix(c, glass, m);
          float rail = inBox(q, vec2(0.0, 0.58), vec2(w - 0.08, 0.5));
          c = mix(c, vCol2 * (1.0 - 0.18 * lines(x, 0.3, 0.05) * fine(0.3)), rail);
          c = mix(c, white * 0.85, inBox(q, vec2(0.0, 0.05), vec2(w - 0.02, 0.07)));
          m *= 1.0 - rail;
        } else if (win == ${WIN.ribbon}) {
          vec2 mid = vec2(0.0, 1.82);
          vec2 h = vec2(w - 0.06, 0.68);
          c = mix(c, vCol * 0.86, inBox(q, mid, h + 0.12));
          float bars = max(lines(x + w, max(0.75, bay * 0.5), 0.055), inBox(q, vec2(0.0, mid.y + 0.28), vec2(h.x, 0.035)));
          float pane = inBox(q, mid, h);
          c = mix(c, white * 0.85, pane * bars);
          m = pane * (1.0 - bars);
        } else {
          vec2 h = vec2(min(0.95, w - 0.3), 0.78);
          vec2 mid = vec2(0.0, 1.7);
          c = mix(c, vCol2, inBox(q, mid, h + 0.1));
          c = mix(c, white, inBox(q, mid, h));
          m = inBox(q, mid, h - 0.07) * (1.0 - inBox(q, mid, vec2(0.05, h.y)));
          m *= 1.0 - inBox(q, vec2(0.0, mid.y + 0.38), vec2(h.x, 0.035));
        }
        c = mix(c, glass, win == ${WIN.curtain} ? 0.0 : m * (win == ${WIN.flats} ? 0.6 : 1.0));
        glow = m * room;
      }
    } else if (win == ${WIN.garage}) {
      float m = inBox(q, vec2(0.0, 1.0), vec2(min(bay * 0.5 - 0.2, 1.25), 1.0));
      vec3 d = pick < 0.6 ? white * 0.9 : doorColour(pick);
      c = mix(c, d * (1.0 - 0.25 * lines(p.y, 0.4, 0.05) * fine(0.4)), m);
    } else if (win == ${WIN.roller}) {
      float m = s == 0.0 && p.y < 4.0 && mod(i, 3.0) < 1.5 ? inBox(vec2(x, p.y), vec2(0.0, 1.9), vec2(min(bay * 0.36, 2.0), 1.9)) : 0.0;
      c = mix(c, vec3(0.12, 0.16, 0.22) * (1.0 - 0.3 * lines(p.y, 0.35, 0.06) * fine(0.35)), m);
    } else if (shop && s == 0.0) {
      // Shop window: a low sill, glass, slim posts, and a door in every third part.
      bool way = mod(i, 3.0) == 1.0 || bay * 3.0 > 30.0;
      float foot = way ? 0.1 : 0.5;
      float m = inBox(q, vec2(0.0, (2.7 + foot) * 0.5), vec2(bay * 0.5 - 0.09, (2.7 - foot) * 0.5));
      c = mix(vCol * 0.35 + 0.04, glass * 1.3 + vec3(0.03), m);
      glow = m * max(lit, 0.0);
      warm = vec3(1.0, 0.78, 0.5);
    } else if (door) {
      float around = inBox(q, vec2(0.0, 1.25), vec2(0.66, 1.25));
      float leaf = inBox(q, vec2(0.0, 1.03), vec2(0.48, 1.03));
      float light = inBox(q, vec2(0.0, 2.27), vec2(0.46, 0.13));
      c = mix(c, white, around);
      c = mix(c, doorColour(pick), leaf);
      c = mix(c, glass, light);
      c = mix(c, doorColour(pick) * 0.5, inBox(q, vec2(0.0, 0.7), vec2(0.3, 0.4)) * 0.6 * fine(0.3));
      glow = light * lit;
    } else if (s < storeys && win != ${WIN.shopfront}) {
      vec2 h = vec2(0.5, 0.78); vec2 mid = vec2(0.0, 1.55); // sash
      float bars = 0.0;
      bool sash = win == ${WIN.sash} || win == ${WIN.shopSash};
      if (win == ${WIN.casement} || win == ${WIN.shopCasement}) { h = vec2(0.95, 0.6); mid.y = 1.6; }
      else if (win == ${WIN.small}) { h = vec2(0.55, 0.5); mid.y = 1.6; }
      else if (win == ${WIN.bay}) { h = vec2(bay * 0.5 - 0.07, 0.75); mid.y = 1.6; }
      else if (win == ${WIN.grid}) { h = vec2(bay * 0.38, 0.85); mid.y = 1.7; }
      else if (win == ${WIN.lancet}) { h = vec2(0.5, 1.5); mid.y = 2.6; q.y = p.y; }
      h.x = min(h.x, bay * 0.5 - 0.06);
      float m;
      if (win == ${WIN.lancet}) {
        // Pointed top: the sides lean in over the last metre.
        float lean = max(0.0, q.y - 3.3);
        m = s < 2.0 ? inBox(q, mid, vec2(h.x - lean * lean * 0.55, h.y)) : 0.0;
        c = mix(c, vec3(0.62, 0.58, 0.48), s < 2.0 ? inBox(q, mid, vec2(h.x + 0.16 - lean * lean * 0.55, h.y + 0.16)) : 0.0);
        c = mix(c, glass * vec3(1.1, 0.9, 1.3), m);
        glow = m * lit;
      } else {
        // Stone above and below a sash, a white sill under the rest.
        float lintel = inBox(q, vec2(0.0, mid.y + h.y + 0.12), vec2(h.x + 0.14, 0.12));
        float sill = inBox(q, vec2(0.0, mid.y - h.y - 0.07), vec2(h.x + 0.12, 0.07));
        if (sash) c = mix(c, vec3(0.72, 0.67, 0.55), lintel);
        c = mix(c, sash ? vec3(0.72, 0.67, 0.55) : white, sill);
        float all = inBox(q, mid, h);
        float t = 0.08;
        m = inBox(q, mid, h - t);
        if (sash) bars = max(inBox(q, mid, vec2(h.x, 0.04)), inBox(q, mid, vec2(0.025, h.y)) * fine(0.12));
        else if (win == ${WIN.small}) bars = inBox(q, mid, vec2(0.04, h.y));
        else if (win == ${WIN.grid}) bars = max(lines(x, h.x * 2.0 / 3.0, 0.07), inBox(q, vec2(0.0, mid.y + 0.3), vec2(h.x, 0.035)));
        else {
          bars = lines(x + h.x / 3.0, h.x * 2.0 / 3.0, 0.07);
          bars = max(bars, inBox(q, vec2(0.0, mid.y + h.y * 0.45), vec2(h.x, 0.03)));
        }
        c = mix(c, white, all);
        m *= 1.0 - bars;
        // Curtains at the edges, and the shade of the reveal along the top.
        vec3 inner = glass;
        if (win != ${WIN.grid}) inner = mix(inner, vec3(0.45, 0.42, 0.37), smoothstep(h.x * 0.62, h.x * 0.8, abs(x)) * 0.5);
        inner *= 1.0 - 0.5 * smoothstep(mid.y + h.y - 0.35, mid.y + h.y, y);
        c = mix(c, inner, m);
        glow = m * room;
      }
    }
    c = mix(c * vLight, warm * 0.95, glow * uDark);
  } else c *= vLight;
  outColor = vec4(pow(clamp(c, 0.0, 1.0), vec3(1.0 / 2.2)), 1.0);
}`;

export function createHouseLayer(
  map: MlMap,
  Mercator: MercatorCtor,
  hasOwnModel: (p: DrawnPlot) => boolean,
): HouseLayer {
  const scene = new THREE.Scene();
  scene.matrixWorldAutoUpdate = false;
  const material = new THREE.ShaderMaterial({
    glslVersion: THREE.GLSL3,
    vertexShader,
    fragmentShader,
    uniforms: { uDark: { value: 0 }, uLit: { value: 0 } },
    side: THREE.DoubleSide,
  });

  interface Held {
    size: number;
    mesh: THREE.Mesh;
    all: Uint32Array;
    ranges: HouseArrays["ranges"];
    /** Where the tile is, to skip it when it is out of view. */
    ground: THREE.Sphere;
    /** True when any building on it is finished. */
    any: boolean;
  }
  const held = new Map<TileId, Held>();
  let wanted: HouseTile[] = [];
  let built: ReadonlySet<number> = new Set();
  let timer: ReturnType<typeof setTimeout> | undefined;
  let renderer: THREE.WebGLRenderer | null = null;

  // Mercator units are tiny, so every tile is placed from its own centre by a matrix worked out in
  // double precision.
  const camera = new THREE.Camera(); // stays an identity: the map's matrix goes into each mesh
  const view = new THREE.Matrix4();
  const frustum = new THREE.Frustum();

  const drop = (id: TileId) => {
    const h = held.get(id);
    if (!h) return;
    scene.remove(h.mesh);
    h.mesh.geometry.dispose();
    held.delete(id);
  };

  /** Points the mesh at the triangles of the finished buildings only. */
  const pickBuilt = (h: Held) => {
    const index = h.mesh.geometry.index as THREE.BufferAttribute;
    const to = index.array as Uint32Array;
    let n = 0;
    for (const [id, start, count] of h.ranges) {
      if (!built.has(id)) continue;
      to.set(h.all.subarray(start, start + count), n);
      n += count;
    }
    const range = h.mesh.geometry.drawRange;
    if (n === 0 && range.count === 0) return;
    h.mesh.geometry.setDrawRange(0, n);
    h.any = n > 0;
    index.clearUpdateRanges();
    index.addUpdateRange(0, n);
    index.needsUpdate = true;
  };

  /** Builds a tile's mesh, stopping for breath whenever it has worked for a few milliseconds. */
  function* make(t: HouseTile): Generator<void> {
    const at = tileCentre(t.id);
    const { plots, roads } = t.load();
    const mesh = new Mesh();
    let since = performance.now();
    const sites = survey(
      plots.filter((p) => p.k !== "park"),
      roads,
      at,
    );
    for (const s of sites) {
      if (performance.now() - since > SLICE_MS) {
        yield;
        since = performance.now();
      }
      if (!hasOwnModel(s.plot)) buildSite(mesh, s, at);
    }
    const a = mesh.done();
    const g = new THREE.BufferGeometry();
    const add = (name: string, array: THREE.TypedArray, size: number) => {
      const attr = new THREE.BufferAttribute(array, size);
      attr.onUpload(function (this: { array: THREE.TypedArray | null }) {
        this.array = null; // it lives on the graphics card now
      });
      g.setAttribute(name, attr);
    };
    add("aPos", a.pos, 4);
    add("aNor", a.nor, 4);
    add("aUv", a.uv, 2);
    add("aCol", a.col, 4);
    add("aCol2", a.col2, 4);
    add("aFac", a.fac, 4);
    g.setIndex(new THREE.BufferAttribute(new Uint32Array(a.index.length), 1));
    g.setDrawRange(0, 0);
    const o = Mercator.fromLngLat(at, 0);
    const s = o.meterInMercatorCoordinateUnits();
    const m = new THREE.Mesh(g, material);
    m.matrixAutoUpdate = false;
    // Measured, because metresFrom() and Mercator do not agree on the size of the earth.
    const step = 0.002;
    const corner = Mercator.fromLngLat([at[0] + step, at[1] + step], 0);
    const [east, north] = metresFrom(at)([at[0] + step, at[1] + step]);
    m.matrix
      .makeTranslation(o.x, o.y, 0)
      .scale(new THREE.Vector3((corner.x - o.x) / east, (corner.y - o.y) / north, s));
    m.frustumCulled = false; // render() does it, because the camera here is not a real one
    const h: Held = {
      size: t.size,
      mesh: m,
      all: a.index,
      ranges: a.ranges,
      ground: new THREE.Sphere(new THREE.Vector3(o.x, o.y, 0), 480 * s),
      any: false,
    };
    drop(t.id);
    scene.add(m);
    held.set(t.id, h);
    pickBuilt(h);
  }

  /** Makes the missing tiles a slice at a time, so that the map keeps moving meanwhile. */
  let job: { tile: HouseTile; steps: Generator<void> } | null = null;
  const work = () => {
    timer = undefined;
    if (job && !wanted.some((t) => t.id === job?.tile.id && t.size === job.tile.size)) job = null;
    if (!job) {
      const tile = wanted.find((t) => held.get(t.id)?.size !== t.size);
      if (!tile) return;
      job = { tile, steps: make(tile) };
    }
    if (job.steps.next().done) {
      job = null;
      map.triggerRepaint();
    }
    timer = setTimeout(work, 0);
  };

  return {
    id: "houses",
    type: "custom",
    renderingMode: "3d",
    onAdd(_map, gl) {
      renderer = new THREE.WebGLRenderer({ canvas: map.getCanvas(), context: gl, antialias: true });
      renderer.autoClear = false;
    },
    onRemove() {
      clearTimeout(timer);
      wanted = [];
      for (const id of [...held.keys()]) drop(id);
      material.dispose();
      renderer?.dispose();
      renderer = null;
    },
    render(_gl, args) {
      if (!renderer || held.size === 0) return;
      view.fromArray(args.defaultProjectionData.mainMatrix as unknown as number[]);
      frustum.setFromProjectionMatrix(view);
      for (const { mesh, ground, any } of held.values()) {
        mesh.visible = any && frustum.intersectsSphere(ground);
        if (mesh.visible) mesh.matrixWorld.multiplyMatrices(view, mesh.matrix);
      }
      renderer.resetState();
      renderer.render(scene, camera);
    },
    show(tiles) {
      wanted = tiles;
      const keep = new Set(tiles.map((t) => t.id));
      for (const id of [...held.keys()]) if (!keep.has(id)) drop(id);
      timer ??= setTimeout(work, 0);
    },
    setBuilt(now) {
      built = now;
      for (const h of held.values()) pickBuilt(h);
      map.triggerRepaint();
    },
    setDarkness(d) {
      (material.uniforms["uDark"] as THREE.IUniform<number>).value = d;
      map.triggerRepaint();
    },
    setLit(share) {
      (material.uniforms["uLit"] as THREE.IUniform<number>).value = share;
      map.triggerRepaint();
    },
  };
}
