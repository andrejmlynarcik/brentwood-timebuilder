// Attribution for the map data and the reference photos behind the 3D models.
import { EA_LIDAR_CREDIT, GLB_MODELS } from "./glbModels";
import { SIGN_CREDIT } from "./roadSigns";
import { S7_CREDIT, TRAIN_CREDIT } from "./trains";

const PEOPLE_CREDIT =
  'People: <a href="https://sketchfab.com/3d-models/citizen-npc-pack-1-character-lowpoly-mobile-711ee48bcf80426bbf98ad01e1b9da1c" target="_blank" rel="noreferrer">Citizen NPC Pack 1 by 00amza</a>, CC BY 4.0, posed for walking';
/** Roads and lamp posts: see tools/roads/build_pack.py. */
const ROAD_CREDIT =
  'Roads and lamp posts adapted from <a href="https://sketchfab.com/3d-models/road-modular-74f74f8569ac410f80266d3f1603bffd" target="_blank" rel="noreferrer">Road Modular</a> by mortalityrexotable (<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noreferrer">CC BY 4.0</a>)';

/** Our own fixed strings, with HTML links to each source. */
export const MODEL_CREDITS: string[] = [
  ...new Set([
    TRAIN_CREDIT,
    SIGN_CREDIT,
    PEOPLE_CREDIT,
    ROAD_CREDIT,
    S7_CREDIT,
    EA_LIDAR_CREDIT,
    ...Object.values(GLB_MODELS).flatMap((m) => (m.credit ? [m.credit] : [])),
  ]),
];
