# NatWest, High Street, Brentwood

Model: `public/models/natwest.glb` (meshopt-compressed, 1,554 triangles, 21 KB).
Built by `tools/blender/build_natwest.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015). The bank frontage is just out of frame in the fetched
imagery, so the model is estimated from the footprint and the neighbouring bank
frontages.

What the model follows (estimated):

- A bank frontage at ground level with a stone surround, a purple fascia band
  (left blank) over glazing, a central door and a purple ATM machine, facing
  south to the High Street.
- Brick upper floors with sash windows under a parapet roof.

## Footprint and guesses

- Footprint: game plot 1028, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 177 m²: a quadrilateral about
  18 x 13 m. The model builds the outline as a brick prism (parapet about
  9 m) with a flat slate roof behind the parapet, the stone-surround purple
  bank frontage, and sash windows above.
- Estimates: the exact frontage layout (the bank frontage is out of frame in
  the reference imagery), and the rear elevation.
