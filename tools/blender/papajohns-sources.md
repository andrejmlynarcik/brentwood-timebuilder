# Papa John's, High Street, Brentwood

Model: `public/models/papajohns.glb` (meshopt-compressed, 1,522 triangles, 21 KB).
Built by `tools/blender/build_papajohns.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015).

What it shows (and the model follows):

- A takeaway at ground level with a grey fascia (left blank here, without
  lettering, apart from a plain red panel) over a glazed shopfront that wraps
  the north-west corner, with the entrance door on the west return.
- A three-storey red-brick block above: a long horizontal window band on the
  first floor and a row of small square windows on the second, under a flat
  parapet roof.

## Footprint and guesses

- Footprint: game plot 860, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 115 m²: a quadrilateral about
  12 x 20 m. The model builds the outline as a brick prism (parapet about
  9 m) with the glazed corner shopfront and fascia, the first-floor window
  band and second-floor windows, and sparser windows on the east and south
  elevations.
- Estimates: the exact wrap of the shopfront glazing around the corner, and
  the rear elevation.
