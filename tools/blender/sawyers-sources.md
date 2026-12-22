# Sawyers Church, Sawyers Hall Lane, Brentwood

Model: `public/models/sawyerschurch.glb` (meshopt-compressed, 1,636 triangles, 21 KB).
Built by `tools/blender/build_sawyers.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from Sawyers Hall Lane to the north-east and from
Shenfield Road to the south-west) was used as a modelling reference only and is
not redistributed; no photo credit is registered. The imagery is recent
(post-2015). The church sits behind boundary hedges and walls, so views are
partial: the entrance gable from Sawyers Hall Lane and the vault profile over
the wall from Shenfield Road.

What it shows (and the model follows):

- A modern red-brick church building, two storeys (eaves about 6.8 m).
- A full-height glazed entrance gable facing Sawyers Hall Lane, with a tall
  brick pier at its south-east corner, a horizontal strip window in the brick
  wing to the north-west, and a flat dark roof with a small roof vent over the
  foyer end.
- A grey barrel-vault roof over the worship hall extending south-west, its
  curved profile closing the south-west gable (seen from Shenfield Road).

## Footprint and guesses

- Footprint: game plot 282, OpenStreetMap building way 243825554 ("Sawyers
  Church", building=church), in `public/data/brentwood.json` (OpenStreetMap
  contributors, ODbL), about 642 m²: a rectangle about 34.7 x 18.5 m rotated
  about 31 degrees, filling the plot. The model builds the outline as a brick
  prism with the vault over the south-western two-thirds and a flat foyer roof
  over the north-eastern end, in the proportions seen in the Street View.
- Estimates: the exact split between the vaulted hall and the flat-roofed foyer,
  window spacing on the long side elevations (largely hidden by hedges), and the
  small red sign panel beside the entrance doors (left blank, without lettering).
