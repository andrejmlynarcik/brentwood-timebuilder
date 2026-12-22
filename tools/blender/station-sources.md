# Brentwood Railway Station, Queens Road, Brentwood

Model: `public/models/station.glb` (meshopt-compressed, 4,595 triangles, 54 KB).
Built by `tools/blender/build_station.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference photos

- [Brentwood station 3rd June 2022 01](https://commons.wikimedia.org/wiki/File:Brentwood_station_3rd_June_2022_01.jpg)
  by Sunil060902, CC BY-SA 4.0 — the station entrance from Queens Road (the Wikipedia
  infobox image). This fixes the street (north) frontage and nearly all detailing.
- [Brentwood station 2016](https://commons.wikimedia.org/wiki/File:Brentwood_station_2016.jpg)
  by Smiley.toerist, CC BY-SA 4.0 — the photo the game already shows in the landmark
  card (`src/game/media.ts`). It is an interior platform view; it was used only for
  the platform canopies (white valances, iron brackets) on the south side.
- The 1961 view of Brentwood & Warley station used on Wikipedia, for the general
  arrangement of roofs, chimneys and platform buildings.

What the photos give (and the model follows):

- Red-brick Victorian station buildings (opened 1840, brick buildings of 1842
  extended since) under steep brown tile roofs, with stone-coped gables, stone
  quoins, string courses and tall white-framed windows.
- The east gable bay projecting toward Queens Road with a tall arched centre window
  in a stone surround flanked by two narrower sash windows, and a projecting
  Elizabeth line roundel at the corner.
- A recessed entrance between the gable bays: three wide teal-framed glazed doorways
  under a purple Elizabeth line fascia reading "Brentwood" in white, grey side
  panels, a ticket machine on the forecourt, information/timetable boards, a small
  red box on the wall, and silver crowd railings along the pavement.
- A second gabled bay on the west wing with an Elizabeth line roundel on its gable,
  a smaller gable at the west end, tall brick chimney stacks with stone caps, and a
  tall aerial mast. Black iron railings on a low brick wall along the west front.
- Grey electrical cabinet at the east end of the frontage.

## Footprint and guesses

- Footprint: game plot 186, OpenStreetMap way 121250133 (`building=train_station`),
  in `public/data/brentwood.json` (OpenStreetMap contributors, ODbL), about 177 m²:
  an east block (about 11.5 x 10.3 m) stepped back to a narrower west wing (about
  9 x 6.5 m) at its south side. Platform 4 runs along the south face (OSM platform
  way 121250135 shares the building's south edge), and the tracks lie beyond it.
- The second OSM station building (way 860368319) east of the plot is a separate
  game plot and is not included.
- Estimates: the exact heights of the intersecting roofs (eaves about 5.4 m, main
  ridge about 7.7 m, east gable apex about 8.4 m), the south (platform) elevation
  behind its canopy, the west end wall, the diamond brick pattern near the east
  gable apex (three small dark diamonds), the wording of the notice boards, and the
  small print on the roundel bars. "Brentwood" is built from block letters.
- Forecourt paving extends about 4.7 m north of the east front and along the west
  wing; the platform slab and canopy extend about 5 m south of the building over
  Platform 4.
