# Central Brentwood, first batch

Finished 25 Dec 2026. All 86 plots on the list have a model, built on the game's own outlines. None was skipped.

- Files: `bc_<plot>.glb`, `bc_<plot>-sources.md`, `manifest.json`, `previews/` (one picture per plot and `overview.png`), `core.blend`.
- Rebuild: `bash run.sh bc_ core`, then `python write_notes.py`, then `check.py` (options in its first line). The models are in `build_core1.py`, `build_core2.py` and `parts.py`.
- Largest model: 3,707 triangles (200, Becket House). All others are under 3,000.
- 24 models have open photos. The other 62 use Google Street View as a modelling reference only (nothing saved in this folder); their manifest `credit` is null.
- Heights and roof shapes were measured from Environment Agency LIDAR. If the models go into the game, show this credit once: "Contains Environment Agency information © Environment Agency and database right, Open Government Licence v3.0".

## Not seen, or seen badly

- 283 (Homehurst House): behind hedges on every side. Size and roof are measured; walls and windows are a guess.
- 1026 (behind Queen's Road): not seen. Size and roof are measured; the rest is a guess.
- 251 (main school building): hidden by trees from the road, seen only from the air.
- 243, 244, 247, 248, 249, 250, 577, 785 (Brentwood School): seen mostly from the air, so ground floors are partly guessed.
- 196 (South Street, west side): only the south gable was seen clearly.
- 213 (Clergy House): seen only partly.
- Terraces 195, 198, 208, 1103-1117 and 1119-1128: the style is right, but the order of door and wall colours may differ from house to house.

## Outline does not match what is there

- 1746: newer than the LIDAR survey (which shows open ground). Street View of Oct 2026 shows a five-storey block of flats here. Its height is judged from the storeys. The real corners are rounded; the outline is a sharp triangle, so the model stops about 1 m short of the points.
- 207: the real outbuilding stands about 2 m west of the outline.
- 198: only the eastern (road) half is a full-height terrace; the western half is low rear additions, modelled that way.
- 243: the west half is newer than the LIDAR survey; modelled from the 2022 aerial view.
- 219: one outline covers two buildings on two streets with a yard between; modelled as two.
- 252: the photo shows more zigzag gables than fit on this outline. The real building may run on past it.
- 201: the street slopes; the model stands on flat ground.

## Game heights that look wrong

| Plot | Game | Model |
|---|---|---|
| 200 Becket House | 7 m | 38 m tower, 26 m wing |
| 272 Telephone Exchange | 9 m | 27 m, 31 m with roof plant |
| 408 Ursuline school | 8 m | 11 to 17 m |
| 1746 flats | 8 m | 16 m |
| 1766 Coptfold House | 7 m | 12 to 13 m |
| 236 Eastfield Road | 8 m | 10 to 13 m |
| 251 main school | 11 m | 12 m roof, 15 m with chimneys and turret |
| 848 Dental Surgery | 11 m | 6 m |
| 849 corner shop | 9 m | 6 m |
| 583 Academy House | 13 m | 10 m |

## Game names and types that look wrong

- 849 "Landons Solicitors": the sign in Aug 2025 is "the pink parachute" (Alpine windows in 2019).
- 1723 "The Kitchen Express": right, but the outline also holds Serenity Spa.
- 785 Memorial Hall (a school hall), 210 Cathedral House, 211 Cathedral Parish Hall and 272 Telephone Exchange are marked as shops. They are not shops.
- 200 Becket House is a tower of flats and is marked as home, which is right; only its height is wrong.
- 1766 Coptfold House looks like an office block, but is marked as home. It may have been converted; not checked.
