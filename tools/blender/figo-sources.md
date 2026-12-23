# Figo Brentwood, High Street, Brentwood

Model: `public/models/figobrentwood.glb` (meshopt-compressed, 1,082 triangles, 16 KB).
Built by `tools/blender/build_figo.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015).

What it shows (and the model follows):

- A cream stucco two-storey building on the High Street.
- A restaurant frontage at ground level with cream panelling, glazed doors and
  windows, and dark awnings.
- Tall sash windows with small pediments on the floor above, under a cornice
  parapet roof.

## Footprint and guesses

- Footprint: game plot 765, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 96 m²: an irregular outline about
  15 x 11 m. The model builds the outline as a stucco prism (parapet about
  7 m) with a flat slate roof behind the parapet, the cream restaurant
  frontage with awnings and glazed doors, and pedimented sash windows above.
- Estimates: the exact awning extent and glazing divisions, and the rear
  elevation.
