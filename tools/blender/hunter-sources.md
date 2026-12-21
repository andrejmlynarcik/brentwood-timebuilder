# William Hunter Memorial, Shenfield Road, Brentwood

Model: `public/models/hunter.glb` (meshopt-compressed, 246 triangles, 8 KB).
Built by `tools/blender/build_hunter.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference photo

- [The William Hunter Memorial, Brentwood, Essex](https://commons.wikimedia.org/wiki/File:The_William_Hunter_Memorial,_Brentwood,_Essex_-_geograph.org.uk_-_34065.jpg)
  by John Winfield, 2005, CC BY-SA 2.0 (Geograph 34065). This is the photo the game
  already shows in the landmark card (`src/game/media.ts`).

What the photo gives (and the model follows):

- A tall pink granite obelisk on three grey granite steps.
- A square pedestal with a projecting base and cornice, and inscribed panels on its
  faces, carrying a tapering shaft and a pyramidal point.
- The memorial stands on the grass in front of Brentwood Town Hall, facing the road.

## Footprint and guesses

- Footprint: the square OSM plot in `public/data/brentwood.json` (OpenStreetMap
  contributors, ODbL), about 4.4 m across.
- The exact inscription text is not legible in the 640 x 480 photo, so the panels
  carry raised dark lines suggesting the lettering rather than a transcription.
- The total height is set to 9 m to match the landmark's height; the photo has no scale.
