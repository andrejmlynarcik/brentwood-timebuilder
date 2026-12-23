# Sue Ryder, High Street, Brentwood

Model: `public/models/sueryder.glb` (meshopt-compressed, 2,290 triangles, 28 KB).
Built by `tools/blender/build_sueryder.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015).

What it shows (and the model follows):

- A charity shop at ground level with a blue and white fascia (left blank here),
  a glazed shopfront, a roller-shutter door and an entrance door, facing
  north-east to the High Street.
- A two-storey red-brick building above with sash windows, a pale cornice band
  and a parapet roof.

## Footprint and guesses

- Footprint: game plot 758, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 315 m²: an elongated outline about
  23 x 37 m. The model builds the outline as a brick prism (parapet about
  8 m) with a flat slate roof behind the parapet, the blue/white-fascia glazed
  shopfront with roller shutter along the north-east elevation, and sash
  windows above.
- Estimates: the exact glazing divisions, and the rear elevation.
