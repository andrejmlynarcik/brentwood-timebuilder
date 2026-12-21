# Ruins of the Chapel of St Thomas a Becket, High Street, Brentwood

Model: `public/models/chapel.glb` (meshopt-compressed, 2,058 triangles, 25 KB).
Built by `tools/blender/build_chapel.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference photo

- [St Thomas Chapel, Brentwood - Ruin](https://commons.wikimedia.org/wiki/File:St_Thomas_Chapel,_Brentwood_-_Ruin_-_geograph.org.uk_-_2657554.jpg)
  by John Salmon, CC BY-SA 2.0 (Geograph 2657554). This is the photo the game already
  shows in the landmark card (`src/game/media.ts`).

What the photo gives (and the model follows):

- A tall, broken wall of flint and rubble with pale stone courses, a gable-like peak on
  the left, red brick patching on the lower right and a brick buttress at the right end.
- A black iron railing on a low plinth in front, with spear points, stouter standards
  and white lettering along the rail.
- Brick piers with pale stone caps at the ends of the railing.
- A yellow parking notice on a grey post in front of the wall, and ivy over the brick
  patch.
- High Street runs along the north side of the plot, so the railing faces +Y.

## Footprint and guesses

- Footprint: the 12 m square OSM plot in `public/data/brentwood.json` (OpenStreetMap
  contributors, ODbL).
- The exact extent of the surviving foundations, the return walls and the height of
  the broken wall are estimated from the photo. The chapel's former plan is not known
  from the single view, so only the standing wall, west return and a low south fragment
  are modelled.
- The 1861 plaque text is suggested by light dashes on a dark strip; it is not legible
  enough in the photo to transcribe in full.
