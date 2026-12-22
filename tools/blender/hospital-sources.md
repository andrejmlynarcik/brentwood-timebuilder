# Brentwood Community Hospital, Crescent Drive, Brentwood

Model: `public/models/hospital.glb` (meshopt-compressed, 12,999 triangles, 138 KB).
Built by `tools/blender/build_hospital.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference photo

- [Brentwood Community Hospital, Brentwood, Essex](https://commons.wikimedia.org/wiki/File:Brentwood_Community_Hospital,_Brentwood,_Essex_-_geograph.org.uk_-_22892.jpg)
  by John Winfield (Geograph 22892), CC BY-SA 2.0. This is the photo the game
  already shows for the plot (`src/game/media.ts`).

What the photo gives (and the model follows):

- The north-east range from its car park: a long two-storey brown-brick building
  with white sash windows on both floors, a continuous stone sill band between the
  floors, and a dark brick plinth.
- A central entrance bay projecting slightly, with stone quoins, three tall upper
  windows, a triangular pediment with stone coping, a flat stone canopy hood on
  brackets over a dark double door, and flanking ground-floor windows.
- A brown tile hipped roof with white-framed dormers in the front slope, one
  centred over the entrance bay.
- Tarmac car park in front with a pale path to the door, roughly marked bays, and
  mature trees and bushes at either end.

## Footprint and guesses

- Footprint: game plot 189, OpenStreetMap way 122850043 (`building=hospital`,
  addr Crescent Drive), in `public/data/brentwood.json` (OpenStreetMap contributors,
  ODbL), about 3,992 m². The outline is the whole bent complex around a courtyard:
  the photographed north-east range (about 88 x 15 m along the Crescent Drive
  frontage), a west range running south from the corner block at the north end, a
  south-east annex, and a small inner wing pointing into the courtyard. Blocks are
  modelled as rotated boxes within the outline with hipped tile roofs throughout;
  the grass slab follows the plot outline exactly.
- The car park slab extends about 19 m north-east of the range frontage toward
  Crescent Drive, with a pale path to the entrance bay.
- Estimates: the heights (eaves about 6.8 m, ridge about 9.4 m), window spacing on
  the unphotographed west range, annex and inner wing, the corner block's pyramidal
  roof, dormer positions on the west range, and tree positions.
