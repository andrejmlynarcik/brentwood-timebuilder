# KFC, High Street, Brentwood

Model: `public/models/kfc.glb` (meshopt-compressed, 3,378 triangles, 41 KB).
Built by `tools/blender/build_kfc.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015) and the parade was covered in scaffolding for roof works when
captured; the scaffolding is not modelled.

What the reference shows for this end of the north-side parade, and the model follows:

- The same red-brick parade family as the Halifax and Vodafone units to the west:
  white uPVC sash windows in two upper rows with brick lintels and white sills,
  brick parapet with a flat roof behind.
- Ground floor: dark-framed glazed shopfronts under a continuous fascia band.
- The model uses a blank fascia in KFC brand red (signage left off for a later
  pass), with a glazed west bay and a projecting east entrance bay carrying the
  double door.

## Footprint and guesses

- Footprint: game plot 632, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 247 m²: a deep plot with a set-back
  west bay (about 7.5 m of frontage) and a projecting east entrance bay (about
  4 m), an alley flank to the south-west, a party wall on the east shared with
  plot 641, and a 12.6 m rear.
- The game data gives the block a height of 9 m, so the model has three storeys
  (two rows of sash windows over the shopfront) and a parapet around 9.1 m.
- Estimates: the exact shopfront division, door and window positions (the unit
  frontage itself is not clearly resolved in the reference imagery), and the
  rear, side and alley elevations.
