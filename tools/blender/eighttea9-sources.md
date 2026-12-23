# EightTea9, High Street, Brentwood

Model: `public/models/eighttea9.glb` (meshopt-compressed, 652 triangles, 11 KB).
Built by `tools/blender/build_eighttea9.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015). The shop is a small ground-floor unit in a brick building
on the north side of the High Street; the model is estimated from the footprint
and the surrounding frontages.

What it shows (and the model follows, estimated):

- A narrow shopfront at ground level with a pale fascia band (left blank) over
  glazing and a dark door, facing south to the High Street.
- Brick upper floors with sash windows under a parapet roof.

## Footprint and guesses

- Footprint: game plot 856, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 56 m²: a pentagonal outline about
  8 x 14 m. The model builds the outline as a brick prism (parapet about
  8.7 m) with the pale-fascia glazed shopfront, sash windows above, and sparser
  windows on the side elevations.
- Estimates: the exact frontage layout and upper-floor window spacing (the unit
  frontage is distant in the reference imagery), and the rear elevation.
