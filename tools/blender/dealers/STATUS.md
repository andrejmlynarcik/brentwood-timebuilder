# Car dealerships: finished 26 Dec 2026

47 models for 49 names on the list. `manifest.json` lists them, each has a `dl_<plot>-sources.md`, pictures are in `previews/` (`overview.png` shows all from above, laid out in rows). The largest has 1,540 triangles. No cars for sale and no flags are modelled.

## Not modelled

- **41467 Fairmont Sports and Classics**: permanently closed on Google Maps. The game calls the plot "Chelmer Valley Brick Co Ltd".
- **71448 Roneo Prestige**: no listing found. The Oct 2026 street picture shows a door shop, a tyre shop, a cafe and a restaurant there.
- **The Motor Gallery** (guess 140419): it sells by appointment from "Yard 2, Jutsums Lane" and I found no building for it. Plot 140419 is Allen Ford's Transit Service Centre, so the model shows that. Use it as Allen Ford or leave it out.

## The guesses and wrong plots

| Dealer | List | Right plot | How sure |
|---|---|---|---|
| Motoroo | 121723 (guess) | 121723 | sure |
| SKV Motors | 67494 | **67465** | sure, sign seen |
| ET Motor Group | 111971 | **111959** | map pin inside |
| S I Motors | 111379 | **111376** | map pin inside |
| Hunter Motor Group | 144716 | **144717** | next to the map pin |
| Top Value Motors | 120398 | **120401** | next to the map pin; 120398 is the brick building by the road |
| SR Cars | 121729 | **121725** | best reading of the map, not confirmed |
| R D Motors | 70525 (a terraced house) | **70511** | in the Cardrome yard, exact shed not confirmed |
| Comptons Cars & Commercials | 144719 | **no plot: `dl_new_1.glb`** | sign seen |

`dl_new_1` has key null and an outline drawn from the aerial view, accurate to about 1 or 2 m. Inside `plots.json` and `dealers.blend` it is numbered 9002.

## New names

- 91873 Imperials is closed: now **TM UK Trading Ltd**.
- 144702 Reynolds Motor Group is closed: now **nucar**. The game still says Reynolds.
- 125946 "Toomey Citroën" is **Toomey Hyundai**. Google Maps puts Citroën in the big block, 125951.
- 125943 is **Renault and Dacia**.
- 101266: **wlmg MG**. Hyundai was not seen there.
- 23309: now a **Grange Jaguar and Land Rover service centre**. Aston Martin was not seen.
- 23397: only **Kia** was seen, no Ford. The game says "Ford".
- 56313: Glyn Hopkin sells **Nissan, MG, Suzuki and Geely** there.
- 59951: game name "Stellantis &You Fiat Romford"; the big signs are Peugeot, Citroën and DS.

## Wrong names and kinds in the game

- 56972 "Gosnays Engineering Co" is Car Universe. The plot also covers four shops next door.
- 67465 "Proposal Packages" is SKV Motors.
- Kind "home" but used by a dealer: 95466, 24028, 112538, 121723, 121725, 121730, 144717, 70511. 21261 is a real house that a dealer trades from.
- Most others are "generic" or "shop".
- Heights: the game mostly has 6 to 8 m. `build_info.json` has the real height of each model. Far off: 95466, 121723, 121730, 43546, 111376, 144717, 63994, 91873 and 19790 are only 3 to 4 m, 125951, 59951 and 56313 are 10 to 11 m.

## Less certain

- 43546 Drivetime and 121730 Brentwood Motor Company: trading or unit not confirmed, so the sign is blank or left out. 112538 LMC Cars and 21261 Inner Drive have no sign because none was seen.
- Name confirmed but sign design not seen: 95466, 111816, 104626, 24028, 121723, 121725, 120401, 111959, 111376, 144717 and 70511.
- 59932 LEPAS: the front is from a dealer photo; the newest street picture shows the building before its refit.
- 59948 GB Cars: its own sign was not seen, the model has the 2024 signs (Cars Hunt, Approved Used Car Centre).
- 121725 and 121730 are newer than the height survey, so their heights are guessed.

## Sources

- Open photos (Mapillary, CC BY-SA 4.0) were used for 9 models; the credit is in the manifest. For the others `credit` is null.
- Google Maps and Street View were only looked at. No Google image is in this folder, the models or the previews.
- Heights and roof shapes come from Environment Agency LIDAR. If the models go into the game, show this credit once: "Contains Environment Agency information © Environment Agency and database right, Open Government Licence v3.0".
- Rebuild: `blender --background --python build_dealers.py`, then `python write_notes.py`. Checks: `check.py`, `check_open.py`.
