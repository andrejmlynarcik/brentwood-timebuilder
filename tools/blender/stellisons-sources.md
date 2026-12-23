# Stellisons Euronics, High Street, Brentwood

Model: `public/models/stellisons.glb` (meshopt-compressed, 2,202 triangles, 27 KB).
Built by `tools/blender/build_stellisons.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015).

What it shows (and the model follows):

- An electronics shop at ground level with a blue fascia band (left blank here)
  over roller-shutter doors and glazing, facing north-east to the High Street,
  east of the Sue Ryder shop.
- A two-storey red-brick building above with sash windows, a pale cornice band
  and a parapet roof.

## Footprint and guesses

- Footprint: game plot 759, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 373 m²: a quadrilateral about
  27 x 36 m. The model builds the outline as a brick prism (parapet about
  8 m) with a flat slate roof behind the parapet, the blue-fascia shutter
  shopfront along the north-east elevation, and sash windows above.
- Estimates: the exact shutter layout, and the rear elevation.
