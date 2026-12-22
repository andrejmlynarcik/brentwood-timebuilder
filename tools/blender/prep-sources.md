# Brentwood Preparatory School, Middleton Hall Lane, Brentwood

Model: `public/models/prepschool.glb` (meshopt-compressed, 5,846 triangles, 64 KB).
Built by `tools/blender/build_prep.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from Middleton Hall Lane to the west) was used as a
modelling reference only and is not redistributed; no photo credit is registered.
The imagery is recent (post-2015).

What it shows (and the model follows):

- A red-brick school building behind iron railings on Middleton Hall Lane.
- A three-storey southern block with stone quoins, a white cornice band,
  white sash windows on three floors, a parapet roof with brick chimneys, and a
  cream-painted ground-floor bay with large windows and a dark flat roof.
- A lower northern range (two storeys) with steep slate roofs whose brick
  gables face the lane, and tall chimneys.

## Footprint and guesses

- Footprint: game plot 265, OpenStreetMap way 199011569 ("Brentwood Preparatory
  School", building=school), in `public/data/brentwood.json` (OpenStreetMap
  contributors, ODbL), about 1,333 m²: an L-shaped outline about 44 x 43 m around
  a south-eastern courtyard notch. The model builds the outline as a brick prism
  (eaves about 7 m), with a third storey and parapet roof over the southern
  block and east wing (to about 9.3 m, slate roof behind to about 10.2 m),
  stepped slate roofs over the northern range, brick gable triangles on its
  west frontage, and chimneys with pots.
- Estimates: the exact split between the three-storey southern block and the
  two-storey northern range, window spacing on the rear and courtyard
  elevations, and the roof forms behind the parapets (stepped slate tiers).
  The boundary railings and wall along the lane are not modelled.
