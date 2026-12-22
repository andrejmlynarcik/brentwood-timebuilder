# Brentwood Fire Station, North Road, Brentwood

Model: `public/models/firestation.glb` (meshopt-compressed, 4,148 triangles, 46 KB).
Built by `tools/blender/build_firestation.py` in Blender 5.1 with the shared
`lowpoly.py` helpers, exported as GLB and run through `gltf-transform optimize
--compress meshopt` (glTF-Transform 4.5.1).

## Reference photo

- [Fire Station, Brentwood, Essex](https://commons.wikimedia.org/wiki/File:Fire_Station,_Brentwood,_Essex_-_geograph.org.uk_-_32618.jpg)
  by John Winfield (Geograph 32618), CC BY-SA 2.0. This is the photo the game
  already shows for the plot (`src/game/media.ts`).

What the photo gives (and the model follows):

- A grey concrete fire station on North Road with flat roofs and a dark fascia band
  below the parapet.
- Three bright red sectional appliance doors with gridded windows (four columns by
  four rows) and horizontal section lines, separated by concrete piers, under the
  dark fascia of the bay block.
- A square concrete tower rising behind the bay block, with a vertical strip of
  three dark windows on its south face and a flat cap slab.
- A projecting two-storey admin block to the west: concrete frame fins, tall upper
  windows with open top vent lights, a glazed entrance at the east end under a dark
  canopy hood with brown spandrel panels below the side windows, a small red box on
  the wall by the door, and an aerial mast on the roof.
- Concrete apron in front of the bay doors, grass to the west, and bushes at the
  south-east corner.

## Footprint and guesses

- Footprint: game plot 297, OpenStreetMap way 500681334, in
  `public/data/brentwood.json` (OpenStreetMap contributors, ODbL), about 437 m²:
  a west admin block about 18 x 15 m projecting about 2 m further south than the
  east bay block (about 14 x 12 m). The model builds the outline as one concrete
  prism (eaves about 6.6 m, parapet to about 7.4 m) with the tower (top about
  13.5 m) rising through the bay block's roof.
- The concrete apron extends about 12 m south of the bay doors toward North Road.
- Estimates: the exact tower position (behind the bay block, slightly east of its
  centre, from the photo), window spacing on the side and rear elevations, roof
  plant boxes, and the cropped block visible at the right edge of the photo (the
  east end of the bay block, modelled with side windows and a personnel door).
