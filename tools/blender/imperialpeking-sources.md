# Imperial Peking, High Street, Brentwood

Model: `public/models/imperialpeking.glb` (meshopt-compressed, 660 triangles, 11 KB).
Built by `tools/blender/build_imperialpeking.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015).

What it shows (and the model follows):

- A cafe frontage at ground level with a dark fascia band (left blank here) over
  glazing and a dark door, facing south to the High Street (the unit is
  currently trading as a coffee shop in the imagery).
- A grey-brick block above with dark-framed windows on the upper floors under a
  flat parapet roof.

## Footprint and guesses

- Footprint: game plot 388, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 189 m²: a quadrilateral about
  18 x 17 m. The model builds the outline as a grey-brick prism (parapet about
  9.9 m) with a flat slate roof behind the parapet, the dark-fascia glazed
  shopfront, and dark window rows above.
- Estimates: the exact glazing divisions, and the rear elevation.
