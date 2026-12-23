# Zizzi, High Street, Brentwood

Model: `public/models/zizzi.glb` (meshopt-compressed, 1,208 triangles, 18 KB).
Built by `tools/blender/build_zizzi.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street junction) was used as a modelling
reference only and is not redistributed; no photo credit is registered. The
imagery is recent (post-2015). The restaurant is a ground-floor unit in the
modern block on the south side of the High Street; its frontage is distant in
the imagery.

What it shows (and the model follows, estimated from the block's massing):

- A restaurant frontage at ground level wrapping the north-west corner, with a
  dark-green fascia (left blank) and awning over glazing and a dark door.
- Pale rendered upper floors with dark-framed windows and tan panel strips
  under a flat parapet roof.

## Footprint and guesses

- Footprint: game plot 864, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 236 m²: an irregular outline about
  19 x 31 m. The model builds the outline as a rendered prism (parapet about
  10.5 m) with the dark-green glazed shopfront and awning wrapping the corner,
  and dark window rows above.
- Estimates: the exact frontage wrap and glazing divisions (the unit frontage
  is distant in the reference imagery), and the rear elevation.
