# Royal Mail Brentwood Delivery Office (sorting office), High Street, Brentwood

Model: `public/models/royalmail.glb` (meshopt-compressed, 3,362 triangles, 39 KB).
Built by `tools/blender/build_royalmail.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference photo

- [Brentwood Sorting Office](https://www.geograph.org.uk/photo/50647) by John
  Winfield (Geograph 50647), CC BY-SA 2.0, taken 8 September 2005 from the street
  corner south-east of the building.
- Current Google Street View imagery (©2026, accessed December 2026 via the Street
  View thumbnail service) was used to check the signage: the red Royal Mail sign
  high on the west face is still in place and unchanged. That imagery is used as a
  modelling reference only and is not redistributed; no photo credit is registered
  for it.

What the photo gives (and the model follows):

- A two-storey red-brick main block with a slate pitched roof (brick gables with
  stone coping), a prominent white stone cornice band and sill band, a dark brick
  plinth, and rows of tall narrow white windows — upper floor tall sashes all round,
  ground-floor windows with open top vents on the front.
- A tall brick chimney stack with an aerial at the back-west corner of the main
  block, beside the west gable.
- A red Royal Mail sign high on the west face, and a glazed aluminium corner door
  at the south-west corner of the main block.
- A single-storey wing extending west from the main block with a mono-pitch grey
  roof sloping down toward the yard, roller shutter doors and a red staff door on
  its front, behind a tarmac yard.
- A brick boundary wall with iron railings along the yard frontage, red notice
  signs, and a red pedestrian gate beside the main block's corner door.

## Footprint and guesses

- Footprint: game plot 633, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 772 m² — a rectangle about 28 x 27 m
  rotated 25 degrees, at the High Street / Saint Thomas Road corner. The main
  block (about 12 x 26 m, eaves about 6.6 m, ridge about 9.4 m) fills the east end;
  the wing (about 16 x 10 m) and the yard fill the west end. The grass-free yard
  slab covers the western half of the plot.
- Estimates: the exact window spacing (counted from the photo), the rear (north)
  elevation windows, the wing's back wall, and the Royal Mail sign's lettering
  (a red board with a gold crown block). Parked vehicles in the yard are game
  street furniture and are not modelled.
