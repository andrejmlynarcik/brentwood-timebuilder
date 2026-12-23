# The Co-operative Funeralcare, High Street, Brentwood

Model: `public/models/coopfuneralcare.glb` (meshopt-compressed, 994 triangles, 15 KB).
Built by `tools/blender/build_funeralcare.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015). The unit is currently trading as a dessert parlour; the model
follows the building as seen, with the fascia left blank.

What it shows (and the model follows):

- A narrow shop unit with a black fascia band (left blank here) over a glazed
  shopfront with a dark door, facing north-west to the High Street.
- Two further floors of white-painted brick/render above, with sash windows,
  under a parapet roof.

## Footprint and guesses

- Footprint: game plot 766, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 31 m²: a small quadrilateral about
  7 x 7 m. The model builds the outline as a white stucco prism (parapet about
  7.9 m) with the black-fascia glazed shopfront, sash windows above, and sparser
  windows on the side and rear elevations.
- Estimates: the exact glazing divisions, and the rear elevation.
