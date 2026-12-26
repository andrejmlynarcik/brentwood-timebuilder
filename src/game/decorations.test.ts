import { expect, it } from "vitest";
import { DECORATIONS } from "./decorations";
import { GLB_MODELS } from "./glbModels";

it.each(DECORATIONS)("the $kind at $at hangs on a hand-made building", ({ plotId }) => {
  expect(GLB_MODELS[`#${plotId}`]).toBeDefined();
});
