// Attribution for the map data and the reference photos behind the 3D models.
import { EA_LIDAR_CREDIT, GLB_MODELS } from "./glbModels";
import { SIGN_CREDIT } from "./roadSigns";
import { S7_CREDIT, TRAIN_CREDIT } from "./trains";

const CAR_PACKS = [
  [
    "Orchids Simulator Traffic Car Pack",
    "Oren garage",
    "orchids-simulator-traffic-car-pack-2fc5970d5ba2415fa98ec98b8801e794",
  ],
  [
    "Generic passenger car pack",
    "Comrade1280",
    "generic-passenger-car-pack-20f9af9b8a404d5cb022ac6fe87f21f5",
  ],
  [
    "LowPoly Car Pack (Free)",
    "ehabjundi5",
    "lowpoly-car-pack-free-f431bdea263d4481b52336a68ebd7671",
  ],
  [
    "2019 Opel Astra OPC Tourer",
    "danyildizhs",
    "2019-opel-astra-opc-tourer-458c72c92b4e462b9d90959b64a7b12f",
  ],
  [
    "Range Rover EV",
    "MD Anik Hasan",
    "range-rover-ev-low-poly-game-ready-free-2c852b4bfd3744859cca7fd052e3bcb3",
  ],
];
/** The licence asks for the author, a link and a word on what was changed. */
export const CAR_CREDIT = `Cars, simplified and repainted from ${CAR_PACKS.map(
  ([title, author, page]) =>
    `<a href="https://sketchfab.com/3d-models/${page}" target="_blank" rel="noreferrer">${title} by ${author}</a>`,
).join(", ")}, CC BY 4.0`;
const PEOPLE_CREDIT =
  'People: <a href="https://sketchfab.com/3d-models/citizen-npc-pack-1-character-lowpoly-mobile-711ee48bcf80426bbf98ad01e1b9da1c" target="_blank" rel="noreferrer">Citizen NPC Pack 1 by 00amza</a>, CC BY 4.0, posed for walking';
/** Roads and lamp posts: see tools/roads/build_pack.py. */
const ROAD_CREDIT =
  'Roads and lamp posts adapted from <a href="https://sketchfab.com/3d-models/road-modular-74f74f8569ac410f80266d3f1603bffd" target="_blank" rel="noreferrer">Road Modular</a> by mortalityrexotable (<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noreferrer">CC BY 4.0</a>)';

/** Our own fixed strings, with HTML links to each source. */
export const MODEL_CREDITS: string[] = [
  ...new Set([
    TRAIN_CREDIT,
    CAR_CREDIT,
    SIGN_CREDIT,
    PEOPLE_CREDIT,
    ROAD_CREDIT,
    S7_CREDIT,
    EA_LIDAR_CREDIT,
    ...Object.values(GLB_MODELS).flatMap((m) => (m.credit ? [m.credit] : [])),
  ]),
];
