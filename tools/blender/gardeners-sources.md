# The Gardeners Arms, 27 Hart Street, Brentwood

Model: `public/models/gardenersarms.glb` (meshopt-compressed, 4,694 triangles, 54 KB).
Built by `tools/blender/build_gardeners.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

The pub front was taken from a 2017 photograph on the Girl Meets Pint pub blog
(girlmeetspint.wordpress.com, "The Gardeners Arms"), used as a modelling reference
only and not redistributed; no photo credit is registered because that photo is not
freely licensed. No freely licensed photograph of the pub was found on Wikimedia
Commons or Geograph in December 2026.

What the reference shows (and the model follows):

- A red-brick corner pub on Hart Street, two storeys under a slate pitched roof
  with a brick chimney stack on the ridge.
- A white dentil cornice below the eaves, stone-framed sash windows on the upper
  floor (with flower boxes under the front windows), and a stone string band.
- A white-rendered ground floor with black pilasters, tall windows with teal
  blinds, a projecting chamfered corner bay wrapping the street corner, and a
  black fascia with gold lettering reading "THE GARDENERS ARMS".
- A side door on the south-west face near the corner.

## Footprint and guesses

- Footprint: game plot 614, OpenStreetMap way 1059887754 (`amenity=pub`, 27 Hart
  Street), in `public/data/brentwood.json` (OpenStreetMap contributors, ODbL),
  about 180 m²: a bent rectangle about 25 m along its north-west to south-east axis
  and about 14 m deep, its south-western corner chamfered by the plot outline.
  The model builds the outline as a brick prism (eaves about 6.4 m) with a stepped
  slate roof approximating its hip, a grass slab following the plot, and the
  chamfered corner bay (built from the plot's south corner point) in white render
  with black pilasters.
- Estimates: the exact window spacing on the side elevations, the rear elevation,
  and the stepped roof form (the reference shows a conventional pitched slate roof
  with a ridge chimney, modelled here as three stepped inset tiers).
