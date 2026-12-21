# Brentwood School, Ingrave Road side of Brentwood

Model: `public/models/school.glb` (meshopt-compressed, 20,671 triangles, 228 KB).
Built by `tools/blender/build_school.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference photo

- [Brentwood School (Essex)](https://commons.wikimedia.org/wiki/File:Brentwood_School_(Essex).jpg)
  by John Winfield, CC BY-SA 2.0. This is the photo the game already shows in the
  landmark card (`src/game/media.ts`).

What the photo gives (and the model follows):

- A long red-brick Victorian school seen behind black iron railings and a row of
  mature trees.
- A central tower: pale stone ground stage with an arched entrance and columns, a
  tall stone-framed arched window above, a red-brick clock stage with round clocks,
  a pale stone belfry with open arches and a bell, and an octagonal stone cupola with
  an ogee slate cap, finial and weathervane.
- Gabled brick wings either side of the tower, with pale stone-mullioned windows on
  three floors, stone string courses, a steep blue-grey slate roof and tall brick
  chimney stacks with terracotta pots.
- Black iron railings on a low wall with brick piers and a central gate, and a pale
  yellow banner reading "OPEN MORNING" tied to the railings to the right of the gate.

## Footprint and guesses

- Footprint: the large rotated square OSM plot in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 34.7 m along the south-west frontage by
  36.2 m deep. The nearest road (Ingrave Road) is to the south-west, so that edge is
  used as the frontage.
- The game plot is much larger than the footprint of the photographed building. The
  model fills it with a 33.2 x 23.7 m school set behind a 4.8 m railed forecourt with
  grass, a central path, four low-poly trees and the banner; the rear of the plot is
  left as open ground.
- The photo is a single frontal view partly screened by trees. The rear elevation, the
  left and right side elevations, the exact number of bays, the roof and chimney
  heights, the tower's depth and the wording of the small print on the banner are
  estimated. "OPEN MORNING" is built from block letters.
