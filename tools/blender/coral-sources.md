# Coral, High Street, Brentwood

Model: `public/models/coral.glb` (meshopt-compressed, 856 triangles, 14 KB).
Built by `tools/blender/build_coral.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street junction) was used as a modelling
reference only and is not redistributed; no photo credit is registered. The
imagery is recent (post-2015).

What it shows (and the model follows):

- A betting shop at ground level with a blue fascia band (left blank here apart
  from a plain yellow panel) over a glazed shopfront with a dark door, facing
  north-west to the High Street.
- The unit sits in a modern pale-rendered block with tan panel strips and
  dark-framed windows on the floors above, under a flat parapet roof.

## Footprint and guesses

- Footprint: game plot 851, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 183 m²: an irregular outline about
  23 x 14 m. The model builds the outline as a rendered prism (parapet about
  10.5 m) with a flat slate roof behind the parapet, the blue-fascia glazed
  shopfront, tan panel strips and dark window rows above.
- Estimates: the exact frontage layout within the block, and the rear
  elevation.
