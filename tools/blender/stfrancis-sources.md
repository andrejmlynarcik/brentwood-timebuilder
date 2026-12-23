# St Francis Hospice, High Street, Brentwood

Model: `public/models/stfrancishospice.glb` (meshopt-compressed, 1,874 triangles, 24 KB).
Built by `tools/blender/build_stfrancis.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015).

What it shows (and the model follows):

- A pale shopfront at ground level facing south to the High Street, with a blank
  fascia, a poster window, a white side door and a recessed entrance with
  glazing (the unit is currently vacant and signed "VIRGO").
- A dark glazed frontage on the west return.
- A three-storey red-brick block above with two rows of sash windows under a
  parapet roof.

## Footprint and guesses

- Footprint: game plot 843, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 192 m²: an irregular outline about
  15 x 23 m. The model builds the outline as a brick prism (parapet about
  9 m) with a flat slate roof behind the parapet, the pale shopfront on the
  south elevation, the dark glazed west frontage, and sash windows above.
- Estimates: the exact recess of the entrance and glazing divisions, and the
  rear elevation.
