# Betfred, High Street, Brentwood

Model: `public/models/betfred.glb` (meshopt-compressed, 1,138 triangles, 16 KB).
Built by `tools/blender/build_betfred.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015).

What it shows (and the model follows):

- A betting shop with a blue fascia band (left blank here apart from a plain
  red panel) over a glazed shopfront with posters and a dark door, facing
  north-west to the High Street.
- A pale-rendered building above with a horizontal strip-window band and small
  square windows under a parapet roof.

## Footprint and guesses

- Footprint: game plot 762, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 117 m²: an irregular outline about
  13 x 16 m. The model builds the outline as a pale render prism (parapet
  about 7.5 m) with a flat slate roof behind the parapet, the blue-fascia
  glazed shopfront with posters, and the strip-window band.
- Estimates: the exact glazing and poster layout, and the rear elevation.
