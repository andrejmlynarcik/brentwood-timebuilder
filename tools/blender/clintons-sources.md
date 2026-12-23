# Clintons, High Street, Brentwood

Model: `public/models/clintons.glb` (meshopt-compressed, 2,074 triangles, 26 KB).
Built by `tools/blender/build_clintons.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015). The card shop is a ground-floor unit in a brick building on
the north side of the High Street; its frontage is distant in the imagery, so
the model is estimated from the footprint and the surrounding frontages.

What it shows (and the model follows, estimated):

- A shopfront at ground level with a red fascia band (left blank) over glazing
  and dark doors, wrapping the south corner facing the High Street.
- Brick upper floors with sash windows under a parapet roof.

## Footprint and guesses

- Footprint: game plot 628, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 356 m²: an elongated outline about
  26 x 35 m. The model builds the outline as a brick prism (parapet about
  9 m) with a flat slate roof behind the parapet, the red-fascia glazed
  shopfront wrapping the south corner, and sash windows above.
- Estimates: the exact frontage wrap and glazing divisions (the unit frontage
  is distant in the reference imagery), and the rear elevation.
