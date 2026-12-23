# HSBC UK, High Street, Brentwood

Model: `public/models/hsbcuk.glb` (meshopt-compressed, 1,932 triangles, 25 KB).
Built by `tools/blender/build_hsbc.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015).

What it shows (and the model follows):

- A bank with a classical stone portico frontage at ground level — stone
  pilasters, a stone entablature with a plain red sign panel (left blank here),
  and glazed openings behind — facing south-west to the High Street.
- A red-brick building above with two rows of sash windows and a cornice
  parapet roof.

## Footprint and guesses

- Footprint: game plot 855, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 286 m²: an irregular outline about
  15 x 32 m. The model builds the outline as a brick prism (parapet about
  9 m) with a flat slate roof behind the parapet, the stone portico wrapping
  the south-west frontage, and sash windows above and on the side elevations.
- Estimates: the exact pilaster spacing and glazing divisions behind the
  portico, and the rear elevation.
