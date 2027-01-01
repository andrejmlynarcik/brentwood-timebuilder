// Rule: every hand-made model that has an accessible *Interior node must also carry clickable
// entrance (EnterGlass / EnterGlow) and exit (ExitGlass / ExitGlow) door materials, and every
// plot covered by a multi-plot interior model must be aliased so no ordinary house hides it.
import { readFileSync, readdirSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { GLB_PLOT_ALIASES } from "@/game/glbModels";

function glbJson(file: string): { nodes?: { name?: string }[]; materials?: { name?: string }[] } {
  const b = readFileSync(file);
  const len = b.readUInt32LE(12);
  return JSON.parse(b.subarray(20, 20 + len).toString("utf8"));
}

describe("enterable models have a way in and a way out", () => {
  it("gives every model with an *Interior node both entrance and exit door materials", () => {
    const files = readdirSync("public/models").filter((f) => f.endsWith(".glb"));
    const withInterior: string[] = [];
    for (const f of files) {
      let g: ReturnType<typeof glbJson>;
      try {
        g = glbJson(`public/models/${f}`);
      } catch {
        continue;
      }
      const hasInterior = (g.nodes ?? []).some((n) => /Interior$/i.test(n.name ?? ""));
      if (!hasInterior) continue;
      withInterior.push(f);
      const mats = (g.materials ?? []).map((m) => m.name ?? "");
      expect(
        mats.some((n) => /(^|_)Enter(Glass|Glow)$/i.test(n)),
        `${f}: entrance material (EnterGlass/EnterGlow) missing`,
      ).toBe(true);
      expect(
        mats.some((n) => /(^|_)Exit(Glass|Glow)$/i.test(n)),
        `${f}: exit material (ExitGlass/ExitGlow) missing`,
      ).toBe(true);
    }
    expect(withInterior.length).toBeGreaterThan(5);
  }, 60000);

  it("keeps both plots of 8-10 Moorgate under the one enterable model", () => {
    expect(GLB_PLOT_ALIASES[2158520]).toBe(2158518);
    const g = glbJson("public/models/lo_moorgate.glb");
    expect((g.nodes ?? []).some((n) => n.name === "MoorgateLobbyInterior")).toBe(true);
    const mats = (g.materials ?? []).map((m) => m.name ?? "");
    expect(mats.some((n) => /EnterGlass$/i.test(n))).toBe(true);
    expect(mats.some((n) => /ExitGlass$/i.test(n))).toBe(true);
  });
});
