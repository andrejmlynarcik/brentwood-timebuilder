import { existsSync, readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { GLB_MODELS } from "./glbModels";

// The UK models added on 31 December 2026: hospitals/health centres (ukmed_) and big stores
// (ukshop_). Bratislava is the other city's test file; this one runs for Brentwood.
describe("UK hospitals and big stores", () => {
  it("models every hospital and health centre in the fixed UK list", () => {
    const source = readFileSync("tools/blender/uk_hospitals.py", "utf8");
    const ids = [...source.matchAll(/^ {4}(\d+): \("[^"]*", "(?:brick|white)"/gm)].map((m) => Number(m[1]));
    expect(ids).toHaveLength(14);
    for (const id of ids) {
      const m = GLB_MODELS[`#${id}`];
      expect(m, String(id)).toBeDefined();
      expect(m!.url, String(id)).toBe(`/models/ukmed_${id}.glb`);
      expect(existsSync(`public${m!.url}`), m!.url).toBe(true);
    }
  });

  it("models every big store in the fixed UK store list", () => {
    const source = readFileSync("tools/blender/uk_stores.py", "utf8");
    const ids = [...source.matchAll(/^ {4}(\d+): \("(?:shed|grocery|mall)", "/gm)].map((m) => Number(m[1]));
    expect(ids).toHaveLength(43);
    for (const id of ids) {
      const m = GLB_MODELS[`#${id}`];
      expect(m, String(id)).toBeDefined();
      expect(m!.url, String(id)).toBe(`/models/ukshop_${id}.glb`);
      expect(existsSync(`public${m!.url}`), m!.url).toBe(true);
    }
  });

  it("models every remaining UK government building in the fixed list", () => {
    const source = readFileSync("tools/blender/uk_government.py", "utf8");
    const ids = [...source.matchAll(/^ {4}(\d+): \("[^"]*", "(?:police|court|fire|crown)", /gm)].map((m) => Number(m[1]));
    expect(ids).toHaveLength(5);
    for (const id of ids) {
      const m = GLB_MODELS[`#${id}`];
      expect(m, String(id)).toBeDefined();
      expect(m!.url, String(id)).toBe(`/models/ukgov_${id}.glb`);
      expect(existsSync(`public${m!.url}`), m!.url).toBe(true);
    }
  });
});
