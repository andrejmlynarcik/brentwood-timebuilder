import { existsSync, readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { PHOTOS } from "./media";

describe("photos", () => {
  it("are real JPEG files in the repo, not links to another host", () => {
    for (const [id, photo] of Object.entries(PHOTOS)) {
      expect(photo.url, id).toContain(`/src/assets/places/${id}.jpg`);
      const file = `src/assets/places/${id}.jpg`;
      expect(existsSync(file), file).toBe(true);
      expect([...readFileSync(file).subarray(0, 3)], file).toEqual([0xff, 0xd8, 0xff]);
    }
  });
});
