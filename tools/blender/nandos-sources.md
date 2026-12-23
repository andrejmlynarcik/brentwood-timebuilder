# Nando's, High Street, Brentwood

Model: `public/models/nandos.glb` (meshopt-compressed, 1,224 triangles, 17 KB).
Built by `tools/blender/build_nandos.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015).

What it shows (and the model follows):

- A restaurant at ground level with a black shopfront, dark fascia (left blank
  here apart from a plain red panel) and a green striped awning, facing
  west/south-west to the High Street junction.
- A colourful geometric patterned cladding panel on the upper west gable
  (modelled as coloured vertical strips), with small dark windows, under a
  pitched slate roof.

## Footprint and guesses

- Footprint: game plot 850, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 219 m²: an irregular outline about
  16 x 25 m. The model builds the outline as a brick prism (eaves about 6.9 m)
  with stepped slate roofs, the black shopfront with awning wrapping the west
  frontage, coloured cladding strips above, and sparser windows elsewhere.
- Estimates: the exact pattern of the gable cladding (approximated with
  coloured strips), and the rear elevation.
