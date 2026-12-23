# Specsavers, High Street, Brentwood

Model: `public/models/specsavers.glb` (meshopt-compressed, 1,458 triangles, 20 KB).
Built by `tools/blender/build_specsavers.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015). The optician is a small ground-floor unit in a brick
building on the north side of the High Street; its frontage is distant in the
imagery, so the model is estimated from the footprint and the surrounding
frontages.

What it shows (and the model follows, estimated):

- A shopfront at ground level with a green fascia band (left blank) over
  glazing and a dark door, wrapping the south-east corner facing the High
  Street.
- Brick upper floors with sash windows under a parapet roof.

## Footprint and guesses

- Footprint: game plot 1031, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 70 m²: an irregular outline about
  10 x 15 m. The model builds the outline as a brick prism (parapet about
  7.3 m) with a flat slate roof behind the parapet, the green-fascia glazed
  corner shopfront, and sash windows above.
- Estimates: the exact frontage wrap and glazing divisions (the unit frontage
  is distant in the reference imagery), and the rear elevation.
