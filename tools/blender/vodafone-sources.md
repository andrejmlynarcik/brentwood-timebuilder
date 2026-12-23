# Vodafone, High Street, Brentwood

Model: `public/models/vodafone.glb` (meshopt-compressed, 1,054 triangles, 16 KB).
Built by `tools/blender/build_vodafone.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015) and the block was covered in scaffolding for roof works when
captured; the scaffolding is not modelled.

What the reference shows and the model follows:

- A two-storey red-brick parade block shared with the unit to the west, brick
  parapet and a flat roof behind it.
- Ground floor: dark-framed glazed shopfront with a fascia band; on this plot
  the unit reads as a projecting glazed bay beside a recessed entrance bay.
- One tall upper storey of white sash windows with blinds, one over each bay,
  with white sills and brick lintels.
- The model uses a blank fascia in Vodafone brand red (signage left off for a
  later pass). The fascia board at capture actually carried a restaurant name
  ("The Bowl"); the game plot is named Vodafone, so the brand colour is used.

## Footprint and guesses

- Footprint: game plot 1030, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 56 m²: a narrow wedge with about
  5 m of frontage to the High Street and about 13 m of depth, with a shallow
  recess in the frontage outlined as the entrance bay.
- The game data gives the block a height of 7 m, so the model uses a two-storey
  parapet around 7.3 m.
- Estimates: the exact shopfront division between the projecting and recessed
  bays, window positions on the side and rear elevations, and the rear layout.
