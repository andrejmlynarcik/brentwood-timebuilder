// Hand-made 3D models (GLB) that replace a landmark's procedural model once it is built.
// Pure data: no React, no map imports.

export interface GlbModel {
  url: string; // served from public/
  at: [number, number]; // lng, lat of the model origin (footprint centre, ground level)
  rotation: number; // degrees clockwise from north; 0 when the file already faces north
  credit: string; // reference photos the model was made from, shown in the map attribution
}

// Keyed by landmark id.
export const GLB_MODELS: Record<string, GlbModel> = {
  cathedral: {
    url: "/models/cathedral.glb",
    at: [0.3065106, 51.6196805],
    rotation: 0,
    // Mapillary images 767575897234820, 162019075757807, 169483515084606, 1900522843429216,
    // 1942241759267610, 958443694907223 (captured 2016-05-03). South and west sides,
    // including the Gothic tower, are estimated from Historic England's listing text.
    credit:
      'Cathedral model based on <a href="https://www.mapillary.com/app/?pKey=767575897234820" target="_blank" rel="noreferrer">Mapillary photos by essexboy</a>, CC BY-SA 4.0',
  },
};
