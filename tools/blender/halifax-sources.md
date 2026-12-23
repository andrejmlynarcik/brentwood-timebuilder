# Halifax, High Street, Brentwood

Model: `public/models/halifax.glb` (meshopt-compressed, 4,648 triangles, 55 KB).
Built by `tools/blender/build_halifax.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015) and the parade was covered in scaffolding for roof works when
captured; the scaffolding is not modelled.

What the reference shows for this stretch of the north side, and the model follows:

- A red-brick parade block of the same family as the units to the west: white
  uPVC sash windows, brick lintels and white sills, brick parapet with a flat roof
  behind.
- Ground floor: dark-framed glazed shopfronts under a continuous fascia band.
- The model uses a blank fascia in Halifax brand blue (signage left off for a
  later pass). At capture the fascia board on this stretch read "Nisa plus", so
  the ground-floor layout is matched to the photographed glazed shopfront with a
  central entrance.

## Footprint and guesses

- Footprint: game plot 631, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 224 m²: a deep plot with a set-back
  west bay and a projecting east bay on the street, plus a long rear tail.
- The game data gives the block a height of 9 m, so the model has three storeys
  (two rows of sash windows over the shopfront) and a parapet around 9.1 m.
- Estimates: the exact shopfront division and door positions in the two bays,
  the rear and side window layouts, and the number of windows along the long
  east flank.
