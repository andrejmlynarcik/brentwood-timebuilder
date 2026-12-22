# Brentwood United Reformed Church, Library Hill, Brentwood

Model: `public/models/urc.glb` (meshopt-compressed, 3,027 triangles, 39 KB).
Built by `tools/blender/build_urc.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference photo

- [Brentwood United Reformed Church](https://commons.wikimedia.org/wiki/File:Brentwood_United_Reformed_Church_-_geograph.org.uk_-_7381477.jpg)
  by Stephen McKay (Geograph 7381477), CC BY-SA 2.0. This is the photo the game
  already shows for the plot (`src/game/media.ts`).

What the photo gives (and the model follows):

- A tall stock-brick (yellow-brown) church hall with a steep slate pitched roof and
  a plain brick gable end with white bargeboard coping facing the lawn, with a small
  vent near the apex.
- A faceted polygonal glazed lantern with white mullions and a conical slate cap
  rising from the hall's south wall above the entrance wing.
- A single-storey entrance wing projecting south from the hall, with a hipped slate
  roof, blue double doors with vertical glazing bars in a stone surround (the lintel
  is inscribed "UNITED REFORMED CHURCH"), and white multi-pane grid windows either
  side.
- A small east side wing with a round-arched white window, and round-arched windows
  along the hall's west wall.
- Lawn in front with a path to the door, a bench, two lamp posts, bushes by the
  entrance, and bare winter trees.

## Footprint and guesses

- Footprint: game plot 221, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 270 m². The hall (about 16 x 17 m,
  eaves about 7.6 m, ridge about 12.2 m) runs north-north-east from behind the
  entrance wing; the wing (about 14 m wide along its diagonal frontage, projecting
  about 7 m south-west of the hall) is built as a prism on its outline points with
  a stepped slate roof approximating its hip. The grass slab follows the plot
  outline; the path runs about 15 m south-west from the doors toward Library Hill.
- Estimates: the hall's exact length and the north gable (plain, with a stone cross
  finial), the west wall bump, the inscribed lintel lettering (modelled as a plain
  stone lintel), the number of side windows, and tree positions.
