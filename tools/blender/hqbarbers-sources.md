# HQ Barbers Station, High Street, Brentwood

Model: `public/models/hqbarbers.glb` (meshopt-compressed, 818 triangles, 13 KB).
Built by `tools/blender/build_hqbarbers.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street junction) was used as a modelling
reference only and is not redistributed; no photo credit is registered. The
imagery is recent (post-2015). The barber's is a ground-floor unit in the block
on the south side of the junction; its frontage is distant in the imagery.

What it shows (and the model follows, estimated from the block's massing):

- A shopfront at ground level with a black fascia band (left blank apart from a
  plain gold panel) over glazing and a dark door, facing north-west.
- Pale rendered upper floors with dark-framed windows under a flat parapet roof.

## Footprint and guesses

- Footprint: game plot 1657, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 74 m²: a pentagonal outline about
  10 x 12 m. The model builds the outline as a rendered prism (parapet about
  8.9 m) with the black-fascia glazed shopfront and window rows above.
- Estimates: the exact frontage layout and upper-floor window spacing (the unit
  frontage is distant in the reference imagery), and the rear elevation.
