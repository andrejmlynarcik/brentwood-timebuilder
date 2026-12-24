# Taro, High Street, Brentwood

Model: `public/models/taro.glb` (meshopt-compressed, 2,764 triangles, 34 KB).
Built by `tools/blender/build_taro.py` in Blender 5.1 with the shared
`lowpoly.py` helpers, exported as GLB and run through `gltf-transform optimize
--compress meshopt` (glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street pavement opposite both front
corners) was used as a modelling reference only and is not redistributed; no
photo credit is registered. The imagery is recent (post-2015) and shows the
shopfront and upper facade clearly.

What the reference shows and the model follows:

- A narrow three-storey infill building in the north-side parade, three bays
  wide in brick piers around the shopfront, in buff/yellow-brown brick.
- Two upper storeys, each with two large dark-framed picture windows (two lights
  with an upper transom) and black metal juliet balcony railings across the
  lower half of each window.
- Ground floor: a blank cream fascia board across the shop bay between the brick
  piers (the "太郎 TARO" lettering is omitted for a later signage pass), over a
  pale blue-grey timber shopfront with a central glazed door (small panes over
  panelled base, brass pull and letterbox), two large display windows with
  transom lights over panelled stall risers.
- A black wall lantern and a white menu plaque on the east brick pier, a black
  downpipe at the east corner, and a flat roof behind a brick parapet with grey
  coping.
- The reference also shows the PetsCorner red-brick block to the west (game
  plot 1589, a separate unnamed plot) and the red-brick arched-passage building
  to the east (outside the game plots); neither is part of this model.

## Footprint and guesses

- Footprint: game plot 1590, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 84 m²: a narrow quadrilateral plot
  about 5.8 m wide on the High Street frontage and about 14.7 m deep.
- The game data gives the building a height of 9 m, so the model has three
  storeys with the parapet coping at about 9.1 m.
- Estimates: the east flank above the ground floor (a party wall to the passage
  building in reality, modelled with a few rear windows), the west party wall
  against plot 1589, and the rear elevation with its service door and windows
  are not visible in the reference and are estimated in matching buff brick
  with dark frames; the exact window heights, glazing divisions, and the depth
  of the shopfront and fascia are approximate.
