import { readFileSync, readdirSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { GLB_MODELS } from "./glbModels";

// Shop names are added to finished models by tools/signs/signs.py. Replacing or
// recompressing a model drops them without a warning, so check they are still there.
const files = readdirSync("tools/signs").filter((f) => f.endsWith(".json") && f !== "glyphs.json");
const urls = new Set(Object.values(GLB_MODELS).map((m) => m.url));

describe.each(files)("shop names in %s", (file) => {
  const models = Object.keys(JSON.parse(readFileSync(`tools/signs/${file}`, "utf8")));

  it.each(models)("%s is in the game and carries its names", (model) => {
    expect(urls.has(`/models/${model}`)).toBe(true);
    const data = readFileSync(`public/models/${model}`);
    const gltf = JSON.parse(data.toString("utf8", 20, 20 + data.readUInt32LE(12)));
    expect(gltf.nodes.map((n: { name?: string }) => n.name)).toContain("Signs");
    expect(gltf.buffers[0].byteLength).toBe(data.length - 28 - data.readUInt32LE(12));
  });
});
