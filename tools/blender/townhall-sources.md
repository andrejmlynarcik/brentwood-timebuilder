# Brentwood Town Hall, Ingrave Road, Brentwood

Model: `public/models/townhall.glb` (meshopt-compressed, 19,447 triangles, 213 KB).
Built by `tools/blender/build_townhall.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference photos

- [Brentwood Town Hall 2023](https://commons.wikimedia.org/wiki/File:Brentwood_Town_Hall_2023.jpg)
  by Richard Kelly, CC BY-SA 4.0. This is the photo the game already shows in the
  landmark card (`src/game/media.ts`). The Commons page gives the camera position
  (51.618690, 0.307920), which is 12 m north-east of the north-west head of the
  building — that fixes the long north-east side as the front.
- [The Town Hall, Brentwood](https://commons.wikimedia.org/wiki/File:The_Town_Hall,_Brentwood_-_geograph.org.uk_-_927657.jpg)
  (Geograph 927657) and the older Wikipedia image of the hall from Ingrave Road, used
  for the south-east block, which is mostly out of frame in the 2023 photo.

What the photos give (and the model follows):

- A 1957 red-brick civic building (`building:levels=4` in OSM) with white-framed sash
  windows, pale stone string courses and copings, and flat parapet roofs with brick
  chimney stacks, rooflights and plant boxes.
- The four-storey north-west head: deep green double doors in a buff stone surround
  with an elliptical arch, up three brick steps between low brick cheek walls with
  stone caps and potted plants; tall ground-floor windows either side; a stone balcony
  on corbels with a black iron railing and the borough coat of arms (cream shield,
  red flowers) in the centre; tall French windows behind the balcony and two more
  sash floors above. Kelly's separate coat-of-arms photo (same morning) confirms the
  crest position.
- The three-storey wing running south-east from the head: a glazed ground-floor
  entrance behind a flat white canopy on square white columns (a later addition —
  older photos show plain brickwork there), a pale panelled band with tall windows on
  the first floor, smaller windows above, a projecting clock bay at the far end, and
  three flagpoles, concrete benches and a litter bin on the brick-paved forecourt.
- The south-east foot block: three storeys under a steep brown-tiled hipped roof with
  dormers, white sash windows, and an arched doorway up brick steps on its north-east
  face with a blue notice board beside it (Geograph 927657).

## Footprint and guesses

- Footprint: game plot 191, OpenStreetMap way 147246389 (`building:civic`,
  `building:levels=4`), in `public/data/brentwood.json` (OpenStreetMap contributors,
  ODbL), about 1,617 m². The L-shaped plan decomposes into the wing (46 x 19 m), the
  taller NW head (14 x 21 m, projecting 5 m toward Ingrave Road) and the SE foot block
  (15 x 30 m, projecting 10 m), all modelled as overlapping brick boxes so the
  exterior follows the OSM outline.
- The forecourt paving extends about 21 m north-east of the wing front,
  over the game ground toward Ingrave Road, with a pale band, benches, flagpoles,
  planters, shrubs and low-poly trees.
- Estimates: the exact bay spacing and window sizes (counted from the photos), the
  rear (south-west) elevation, the NW end wall, the SE end wall, the roof plant, the
  shallow wing roof behind its parapet, the dormer positions on the SE block, the
  wording of the notice boards and posters, and the detailed painting of the coat of
  arms (a cream shield, dark charges and red flowers).
