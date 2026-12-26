# Brentwood schools: finished 26 Dec 2026

10 models. `manifest.json` lists them, each has a `sc_<plot>-sources.md`, pictures are in `previews/` (`overview.png` shows all from above, laid out in rows). All stand on the game's own outlines, so there are no `sc_new_` files. The largest has 1,331 triangles.

| School | Plots | Seen |
|---|---|---|
| St Helen's Catholic Infant and Nursery School, Sawyers Hall Lane | 30597 main building, 30600 play canopy, 30598 outbuilding, 30599 fabric canopies | from above only |
| St Thomas of Canterbury C of E Primary School, Sawyers Hall Lane | 1768 school, 299 house at the gate | front, partly behind trees |
| Becket Keys School, Sawyers Hall Lane | 295 Justin Welby Building | well |
| Hogarth Primary School, Riseway | 298 main school, 580 new classroom block | 298 from the road, 580 from above only |
| Beside Hogarth, Riseway | 581 single-storey building | from a distance |

## Names, kinds and places

- **St Helen's Infant**: the current school is on Sawyers Hall Lane, plot 30597. It moved there from Queens Road in February 2009, so the game name "St Helens Catholic Infants School" on tile 14_9 plot 30424 is out of date. That building was not modelled.
- **295 "Justin Welby"** is not a St Thomas building. It is the 2017 sixth-form block of Becket Keys Church of England School, across the road. Suggested name: "Becket Keys School, Justin Welby Building".
- **1768** has no name in the game. The infant and junior schools joined in 2023: "St Thomas of Canterbury C of E Primary School".
- **299** is "civic" in the game but looks like a house.
- **869**: nothing stands there in the 2026 aerial view or in the height survey, so there is no model. It can be removed.
- **298 and 580** have no name in the game: "Hogarth Primary School".
- **581** stands inside the same grounds but is a separate building, probably Munchkins Nursery & Preschool (not confirmed).
- **1767**, next door, is Endeavour Co-operative Academy, not Hogarth. Not modelled.
- 30600 stands between the two St Helen's schools; which one uses it is not known.

## Game heights that look wrong

Game height, then real height from the survey: 1768 11 m, about 3 to 6 m; 298, 580 and 581 11 m, about 3 to 5 m; 295 7.4 m, about 12 to 14 m; 30597, 30598, 30599 and 30600 8 m, about 3 to 7 m; 299 11 m, about 6.7 m.

## Sources

- No open photo from 2015 or later shows any of these buildings, so every `credit` is null. Google Maps was only looked at; no Google image is in this folder, the models or the previews.
- Heights and roof shapes come from Environment Agency LIDAR. If the models go into the game, show this credit once: "Contains Environment Agency information © Environment Agency and database right, Open Government Licence v3.0".
- Rebuild: `blender --background --python build_schools.py`, then `python write_notes.py`. Checks: `check.py`, `check_open.py`.
