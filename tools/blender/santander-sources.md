# Santander, High Street, Brentwood

Model: `public/models/santander.glb` (meshopt-compressed, 2,728 triangles, 33 KB).
Built by `tools/blender/build_santander.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015).

What it shows (and the model follows):

- A bank at ground level with a white fascia (left blank apart from a plain red
  panel), a glazed shopfront wrapping the corner, central doors and red ATM
  machines either side, facing the High Street junction.
- A brick building above with a pale band over the ground floor, sash windows,
  projecting oriel bay windows on the upper frontage, and a parapet roof.

## Footprint and guesses

- Footprint: game plot 844, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 306 m²: a pentagonal outline about
  21 x 25 m. The model builds the outline as a brick prism (parapet about
  8.9 m) with a flat slate roof behind the parapet, the white bank frontage
  wrapping the east and south elevations, red ATM machines, oriel bays and
  sash windows above.
- Estimates: the exact glazing divisions, and the rear elevation.
