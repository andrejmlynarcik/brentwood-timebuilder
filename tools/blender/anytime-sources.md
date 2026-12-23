# Anytime Fitness, High Street, Brentwood

Model: `public/models/anytimefitness.glb` (meshopt-compressed, 3,583 triangles, 42 KB).
Built by `tools/blender/build_anytime.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015).

What it shows (and the model follows):

- A ground-floor gym unit with a grey fascia band (left blank here, without
  lettering) over a glazed shopfront with a central door, facing south-west to
  the High Street.
- The unit sits in a three-storey red-brick residential block with steep pitched
  slate roofs (brick gables to the frontage) and two rows of white sash windows
  above the shopfront.

## Footprint and guesses

- Footprint: game plot 858, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 627 m²: an irregular outline about
  30 x 44 m. The model builds the outline as a brick prism (eaves about 8.6 m)
  with stepped slate roofs, brick gable triangles on the frontage, chimneys,
  the glazed gym frontage with fascia and door, and sash windows on the upper
  floors of the frontage and sparser windows elsewhere.
- Estimates: the exact frontage extent of the gym unit within the block, window
  spacing on side/rear elevations, and the roof form behind the front gables
  (stepped slate tiers).
