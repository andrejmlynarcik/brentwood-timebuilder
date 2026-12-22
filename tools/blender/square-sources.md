# The Square, Hart Street / High Street, Brentwood

Model: `public/models/square.glb` (meshopt-compressed, 4,156 triangles, 47 KB).
Built by `tools/blender/build_square.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

A current Rightmove listing photograph for an apartment in the building
(rightmove.co.uk/properties/96483849) was used as a modelling reference only and is
not redistributed; no photo credit is registered because that photograph is not
freely licensed. The reference is recent (post-2015).

What the photograph shows (and the model follows):

- A three-storey grey-brown brick block: ground-floor restaurant shopfront (dark
  framed glazing under a plain dark fascia), and two upper floors of white sash
  windows with red brick surrounds and gauged arches, stone sills and a continuous
  stone string band.
- A red brick cornice band below the flat parapet roof.

## Footprint and guesses

- Footprint: game plot 831, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 396 m²: an L-shaped strip about 37 m
  along its north-west to south-east axis and about 24 m across, its south-eastern
  edges forming the High Street frontage. The model builds the outline as one
  grey-brown brick prism (eaves about 9.6 m) with a flat roof, parapet and stone
  coping, grey plant boxes and a vent on the roof.
- The street-level tenant fascia is modelled blank (no lettering) following the
  current rule for later signage updates; the dark double doors are centred on the
  main south-eastern frontage.
- Estimates: window spacing on the side and rear elevations, and the roof plant
  positions. The building's taller rear portion (the plot's game height is 17 m)
  is not differentiated; the whole block is modelled at the photographed
  three-storey height.
