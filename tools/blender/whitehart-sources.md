# The White Hart, High Street, Brentwood

Model: `public/models/whitehart.glb` (meshopt-compressed, 11,951 triangles).
Built by `tools/blender/build_whitehart.py` in Blender 5.1, exported as GLB and run through
`gltf-transform optimize --compress meshopt` (glTF-Transform 4.5.1).

## Reference photo

- [The White Hart, Brentwood High Street](https://commons.wikimedia.org/wiki/File:The_White_Hart,_Brentwood_High_Street_-_geograph.org.uk_-_54568.jpg)
  by John Winfield, 17 September 2005, CC BY-SA 2.0 (Geograph 54568). This is the same
  photo the game already shows in the landmark card (`src/game/media.ts`).
- No Mapillary street-level images cover this stretch of the High Street (checked around
  the building: zero images within roughly 200 m), and the Wikimedia Commons category for
  the White Hart holds only the Geograph photo above.

What the photo gives (and the model follows):

- Three storeys. The upper two floors are red brick with 11 sash-window bays on each floor,
  lighter brick soldier-course lintels, stone sills and dark green window boxes with
  greenery (a few pink/white flowers). The windows are white-painted 12-pane sashes; the
  middle-floor window in bay 6 shows red curtains.
- The ground floor is painted white with a black plinth and a white string course below the
  brick. From left to right: three dark-framed sash windows, a wide elliptical carriage
  arch with a white surround and red mat, flanked by two potted palms and two black wall
  lanterns, then two more windows, a doorway with a white classical pilaster/entablature
  surround and dark glazed double doors showing red curtains, then two more windows.
- A stone bed mould and projecting cornice run across the front below a brick parapet with
  stone coping. Black downpipes stand at each end and just right of the arch.
- A black iron bracket at bay 6 carries the hanging black sign board with a white hart
  (white border, hart in white on both faces). A TV aerial stands on the ridge.

## Footprint and guesses

- Footprint: OpenStreetMap way 1396481727 (`amenity=nightclub`, `name=Sugar Hut`),
  (c) OpenStreetMap contributors, ODbL. It has no height or levels tags.
- The rear wing is not visible in the photo. Its two-storey flat-roofed brick mass follows
  the OSM outline; its windows, service doors, roof plant, skylights, stair enclosure and
  the low single-storey tail are estimated.
- Storey heights, window sizes, brick and stone colours, chimney stacks and the hipped
  slate roof behind the parapet are estimated. All the tunable numbers are constants at
  the top of `build_whitehart.py`.
