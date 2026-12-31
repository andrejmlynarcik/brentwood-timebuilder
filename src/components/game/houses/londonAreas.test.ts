import { describe, expect, it } from "vitest";
import type { DrawnPlot } from "@/game/rules";
import { buildSite } from "./build";
import { londonAreaAt, londonAreaOf, londonBlockLook, londonHouseLook, londonStyle } from "./londonAreas";
import { MAT, Mesh, UNIT, WIN, type P2 } from "./mesh";
import { survey } from "./outline";

describe("London architectural areas", () => {
  it("puts each place in its architectural area", () => {
    expect(londonAreaAt([-0.092, 51.515])).toBe("city"); // Bank / City
    expect(londonAreaAt([-0.021, 51.504])).toBe("canary"); // Canary Wharf
    expect(londonAreaAt([-0.1225, 51.5128])).toBe("westend"); // Covent Garden
    expect(londonAreaAt([-0.19, 51.5])).toBe("kensington"); // Kensington
    expect(londonAreaAt([-0.1, 51.5])).toBe("southbank"); // Southwark
    expect(londonAreaAt([-0.06, 51.545])).toBe("inner"); // Hackney
    expect(londonAreaAt([-0.22, 51.49])).toBe("west"); // Hammersmith / Fulham
    expect(londonAreaAt([-0.015, 51.47])).toBe("outer"); // outer south-east
    expect(londonAreaOf({ id: 91477, c: [0.219, 51.565] })).toBeNull(); // Brentwood
    expect(londonAreaOf({ id: 1014374, c: [17.1235, 48.1413] })).toBeNull(); // Bratislava
    expect(londonAreaOf({ id: 2126346, c: [-0.1225, 51.5128] })).toBe("westend"); // London
  });

  it("gives London streets the style mix of their area", () => {
    // rows of terraces
    expect(londonStyle("westend", 5, 1, 0.1)).toBe("victorian");
    expect(londonStyle("kensington", 5, 1, 0.1)).toBe("victorian");
    expect(londonStyle("inner", 5, 1, 0.5)).toBe("victorian");
    expect(londonStyle("inner", 5, 1, 0.9)).toBe("postwar");
    expect(londonStyle("southbank", 5, 1, 0.52)).toBe("postwar");
    // pairs and single houses in the suburbs
    expect(londonStyle("outer", 2, 1, 0.1)).toBe("thirties");
    expect(londonStyle("outer", 1, 1, 0.1)).toBe("thirties");
    expect(londonStyle("outer", 1, 1, 0.9)).toBe("cottage");
    // the City and Canary Wharf are offices and modern blocks, not cottages
    expect(londonStyle("city", 1, 1, 0.1)).toBe("postwar");
    expect(londonStyle("canary", 1, 1, 0.1)).toBe("postwar");
  });

  it("paints the houses with local materials, windows and roofs", () => {
    const tally = (area: Parameters<typeof londonHouseLook>[0], style: Parameters<typeof londonHouseLook>[1]) => {
      const walls: string[] = [];
      const roofs: string[] = [];
      const wins: number[] = [];
      for (let id = 1; id <= 60; id++) {
        const l = londonHouseLook(area, style, id * 97);
        walls.push(String(l.wall.mat));
        roofs.push(String(l.roof.mat));
        wins.push(l.win);
      }
      const count = (a: (string | number)[]) => a.reduce<Record<string, number>>((m, v) => ((m[String(v)] = (m[String(v)] ?? 0) + 1), m), {});
      return { walls: count(walls), roofs: count(roofs), wins: count(wins) };
    };
    const inner = tally("inner", "victorian");
    expect(inner.walls[String(MAT.render)]).toBeLessThan(12); // mostly London stock brick
    expect(inner.walls[String(MAT.brick)]).toBeGreaterThan(40);
    expect(inner.wins[String(WIN.sash)]).toBe(60);
    expect(inner.roofs[String(MAT.slate)]).toBeGreaterThan(50);
    const west = tally("westend", "victorian");
    expect((west.walls[String(MAT.render)] ?? 0) + (west.walls[String(MAT.brick)] ?? 0) + (west.walls[String(MAT.stone)] ?? 0)).toBe(60);
    expect(west.walls[String(MAT.render)]).toBeGreaterThan(15); // stucco and stone terraces
    const outer = tally("outer", "thirties");
    expect(outer.roofs[String(MAT.tile)]).toBe(60);
    expect(outer.wins[String(WIN.casement)]).toBe(60);
    expect((outer.walls[String(MAT.brickRender)] ?? 0) + (outer.walls[String(MAT.brickTile)] ?? 0)).toBeGreaterThan(35);
    const city = londonHouseLook("city", "postwar", 7);
    expect([MAT.stone, MAT.cladding]).toContain(city.wall.mat);
    expect(city.win).toBe(WIN.grid);
    expect(city.roof.mat).toBe(MAT.flat);
    const canary = londonHouseLook("canary", "postwar", 7);
    expect([MAT.cladding, MAT.render, MAT.stone]).toContain(canary.wall.mat);
    expect(canary.win).toBe(WIN.grid);
    expect(canary.roof.mat).toBe(MAT.flat);
  });

  it("gives London blocks area looks for offices, mansions, warehouses and suburbs", () => {
    const r = (v: number) => () => v;
    const city = londonBlockLook("city", "generic", false, r(0.2));
    expect([MAT.stone, MAT.cladding]).toContain(city.wall.mat);
    expect(city.win).toBe(WIN.grid);
    expect(city.roof.mat).toBe(MAT.flat);
    const canary = londonBlockLook("canary", "generic", false, r(0.2));
    expect(canary.wall.mat).toBe(MAT.cladding);
    expect(canary.roof.mat).toBe(MAT.flat);
    const inner = londonBlockLook("inner", "flats", false, r(0.2));
    expect(inner.wall.mat).toBe(MAT.brick);
    expect(inner.win).toBe(WIN.sash);
    expect(inner.roof.mat).toBe(MAT.slate);
    const warehouse = londonBlockLook("southbank", "generic", true, r(0.2));
    expect(warehouse.wall.mat).toBe(MAT.brick);
    expect(warehouse.roof.mat).toBe(MAT.metal);
    expect(londonBlockLook("canary", "generic", true, r(0.2)).wall.mat).toBe(MAT.cladding);
    const outer = londonBlockLook("outer", "flats", false, r(0.2));
    expect(outer.win).toBe(WIN.casement);
    expect([MAT.tile, MAT.slate]).toContain(outer.roof.mat);
    const westend = londonBlockLook("westend", "shop", false, r(0.2));
    expect([WIN.shopSash, WIN.shopCasement]).toContain(westend.win ?? 0);
  });

  it("gives large London offices and stores rows of windows instead of plain shed boxes", () => {
    const build = (c: P2, w: number, d: number, h: number, k: DrawnPlot["k"], id: number, n?: string) => {
      const kx = 111320 * Math.cos((c[1] * Math.PI) / 180);
      const g: P2[] = [
        [c[0], c[1]],
        [c[0] + w / kx, c[1]],
        [c[0] + w / kx, c[1] + d / 110540],
        [c[0], c[1] + d / 110540],
        [c[0], c[1]],
      ];
      const p: DrawnPlot = { id, k, h, a: w * d, c, g, ...(n ? { n } : {}) };
      const m = new Mesh();
      for (const s of survey([p], [], c)) buildSite(m, s, c);
      const a = m.done();
      return new Set(a.fac.filter((_, i) => i % 4 === 2));
    };
    // City office block (1,400 m2, 20 m): grid windows all round, not a blank roller-fronted shed
    const cityOffice = build([-0.092, 51.515], 40, 35, 20, "generic", 2_300_001);
    expect(cityOffice.has(WIN.grid)).toBe(true);
    expect(cityOffice.has(WIN.roller)).toBe(false);
    // City store row: shop windows on the front, not a shed roller
    const cityShop = build([-0.092, 51.515], 40, 30, 20, "shop", 2_300_002);
    expect(cityShop.has(WIN.roller)).toBe(false);
    expect([WIN.shopSash, WIN.shopCasement, WIN.shopfront, WIN.grid].some((w) => cityShop.has(w))).toBe(true);
    // the same big shop in an outer suburb, low at 8 m, stays a big-box shed with its roller front
    const outerShed = build([-0.015, 51.47], 40, 30, 8, "shop", 2_300_003);
    expect(outerShed.has(WIN.shopfront) || outerShed.has(WIN.roller)).toBe(true);
    expect(outerShed.has(WIN.grid)).toBe(false);
    // a named high-street chain (Marks & Spencer: supermarket archetype, blank brick body in models.ts)
    // gets the City's grid windows on its body instead of plain brick
    const mne = build([-0.092, 51.515], 60, 50, 23.7, "shop", 2_300_004, "Marks & Spencer");
    expect(mne.has(WIN.grid)).toBe(true);
  });

  it("builds London houses and blocks from real London plots with roofs and few triangles", () => {
    const places: [P2, number, number, number, DrawnPlot["k"], number?][] = [
      [[-0.092, 51.515], 20, 30, 26, "generic", 2_100_001], // City office block
      [[-0.021, 51.504], 40, 28, 28, "generic", 2_100_002], // Canary Wharf block
      [[-0.13, 51.515], 12, 6.2, 11, "home", 2_100_003], // West End terrace
      [[-0.19, 51.5], 12, 6.5, 12, "home", 2_100_004], // Kensington terrace
      [[-0.06, 51.545], 9, 6.5, 9, "home", 2_100_005], // Hackney house
      [[-0.02, 51.47], 9, 6.5, 8, "home", 2_100_006], // outer suburb house
      [[-0.1, 51.5], 16, 10, 20, "civic", 2_100_007], // Southwark civic hall
      [[-0.1, 51.503], 15, 9, 40, "shop", 2_100_008], // South Bank shop row
    ];
    for (const [c, h, w, d, k, forceId] of places) {
      for (let id = (forceId ?? 2_200_000); id < (forceId ?? 2_200_000) + 6; id++) {
        const kx = 111320 * Math.cos((c[1] * Math.PI) / 180);
        const g: P2[] = [
          [c[0], c[1]],
          [c[0] + w / kx, c[1]],
          [c[0] + w / kx, c[1] + d / 110540],
          [c[0], c[1] + d / 110540],
          [c[0], c[1]],
        ];
        const p: DrawnPlot = { id, k, h, a: w * d, c, g };
        const m = new Mesh();
        for (const s of survey([p], [], c)) buildSite(m, s, c);
        const a = m.done();
        const top = Math.max(...a.pos.filter((_, i) => i % 4 === 2)) / UNIT;
        expect(top, `${k} ${c}`).toBeGreaterThan(4.5);
        expect(top, `${k} ${c}`).toBeLessThan(h + 9);
        expect(a.index.length / 3, `${k} ${c}`).toBeLessThan(420);
      }
    }
  });
});
