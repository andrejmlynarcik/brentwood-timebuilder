# St Thomas of Canterbury Church, Brentwood

Model: `public/models/stthomas.glb` (meshopt-compressed, 16,723 triangles, 180 KB).
Built by `tools/blender/build_stthomas.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference photos

- [St Thomas of Canterbury, Brentwood](https://commons.wikimedia.org/wiki/File:St_Thomas_of_Canterbury,_Brentwood_-_geograph.org.uk_-_2657566.jpg)
  and the neighbouring Geograph views (2657573, 2657627, 2657629) by John Salmon,
  CC BY-SA 2.0 — the west tower from St Thomas Road, the north transept gable with
  its wheel window and three lancets, the aisled nave with clerestory, and the
  churchyard from the south-east.
- [St Thomas of Canterbury Church Tower, Brentwood, Essex](https://commons.wikimedia.org/wiki/File:St_Thomas_of_Canterbury_Church_Tower,_Brentwood,_Essex.jpg)
  by ECetc Church Photos, CC BY 4.0 — close view of the tower front.
- [St Thomas of Canterbury Church, Brentwood](https://commons.wikimedia.org/wiki/File:St_Thomas_of_Canterbury_Church,_Brentwood_-_geograph.org.uk_-_2136157.jpg)
  by Philip Airey, CC BY-SA 2.0 — the photo the game already shows in the landmark
  card (`src/game/media.ts`); it shows the spire over the trees from Saint Thomas
  Road and confirms the spire's height.

What the photos give (and the model follows):

- An 1880s cruciform church by E. C. Lee in knapped flint with pale stone dressings,
  quoins, string courses and diagonal buttresses, under steep red tile roofs.
- The west tower (about 8 x 8 m): a pointed-arched west doorway under a gablet with
  a trefoil, a row of five small arched lights above, a round clock with gold hands
  (about ten to seven in the close-up photo), paired tall louvred belfry openings
  with tracery circles on all four faces, a stone parapet with small slit openings,
  corner pinnacles, and an octagonal stair turret at the back corner.
- A very tall slate broach spire (apex about 33 m including the weathervane, roughly
  1.7 times the tower width above the parapet in the Salmon photos) with louvred
  lucarnes on all four faces and a gold cockerel weathervane.
- Aisled nave with clerestory lancets and two-light aisle windows with circle
  tracery, transepts with three lancets and a wheel window in each gable end, a
  shorter chancel with a similar east window, a small north porch near the tower,
  a vestry on the chancel's north-east side, and a sanctus bellcote over the
  crossing. Gravestones and trees fill the churchyard to the south.

## Footprint and guesses

- Footprint: game plot 193, OpenStreetMap way 148525687 (`building=church`), in
  `public/data/brentwood.json` (OpenStreetMap contributors, ODbL), about 1,230 m².
  The OSM outline is a loose blob that fills the re-entrant corners between the
  arms, so the church masses are placed within it from the plot geometry: tower on
  its north-western tab (front face toward Saint Thomas Road, matching the GPS
  position of the Salmon/ECetc photos), nave running south-east from the tower,
  transepts at the crossing, and the chancel at the far end. The grass churchyard
  slab follows the plot outline exactly.
- Estimates: all heights (tower parapet about 19.5 m, nave ridge about 15 m, spire
  apex about 33 m — the game landmark height of 24 m looks low against the photos),
  the exact bay spacing of aisle and clerestory windows, the south transept arm
  length, the vestry form, the bellcote, the clock's Roman numerals (ticks only),
  and the gravestone positions.
