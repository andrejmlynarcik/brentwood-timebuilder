# Greggs, High Street, Brentwood

Model: `public/models/greggs.glb` (meshopt-compressed, 1,060 triangles, 15 KB).
Built by `tools/blender/build_greggs.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015). The bakery is a ground-floor unit in a brick building on
the south side of the High Street; the model is estimated from the footprint
and the surrounding frontages.

What it shows (and the model follows, estimated):

- A shopfront at ground level with a yellow fascia band (left blank) over
  glazing and a dark door, facing north-west to the High Street.
- Brick upper floors with sash windows under a parapet roof.

## Footprint and guesses

- Footprint: game plot 852, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 158 m²: an irregular outline about
  16 x 22 m. The model builds the outline as a brick prism (parapet about
  8.7 m) with a flat slate roof behind the parapet, the yellow-fascia glazed
  shopfront, and sash windows above and on the side elevations.
- Estimates: the exact frontage layout and upper-floor window spacing (the unit
  frontage is distant in the reference imagery), and the rear elevation.
