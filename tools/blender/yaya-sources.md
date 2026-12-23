# YAYA, High Street, Brentwood

Model: `public/models/yaya.glb` (meshopt-compressed, 1,050 triangles, 16 KB).
Built by `tools/blender/build_yaya.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015).

What it shows (and the model follows):

- A shop unit at ground level with a coloured fascia band (left blank here,
  without lettering) over a glazed shopfront with a dark door, facing
  north-west to the High Street, east of the Figo restaurant.
- Red-brick upper floors with white sash windows under a parapet roof.

## Footprint and guesses

- Footprint: game plot 764, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 50 m²: an irregular outline about
  9 x 9 m. The model builds the outline as a brick prism (parapet about
  7.7 m) with the glazed shopfront and coloured fascia, sash windows on the
  two floors above, and sparser windows on the side and rear elevations.
- Estimates: the exact fascia colour extent and glazing divisions, and the
  rear elevation.
