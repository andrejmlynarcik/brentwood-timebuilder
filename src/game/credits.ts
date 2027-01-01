// Attribution for the map data and the reference photos behind the 3D models.
import { EA_LIDAR_CREDIT, GLB_MODELS } from "./glbModels";
import { SIGN_CREDIT } from "./roadSigns";
import { TRAIN_CREDIT } from "./trains";

/** Our own fixed strings, with HTML links to each source. */
export const MODEL_CREDITS: string[] = [
  ...new Set([
    TRAIN_CREDIT,
    SIGN_CREDIT,
    EA_LIDAR_CREDIT,
    ...Object.values(GLB_MODELS).flatMap((m) => (m.credit ? [m.credit] : [])),
  ]),
];
