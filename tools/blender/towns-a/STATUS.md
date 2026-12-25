# Romford, Hornchurch and Upminster town blocks

Finished 25 Dec 2026. All 80 plots on the list have a model built on the game's own outline: Romford 11, Hornchurch 29, Upminster 40. None was skipped.

- Files: `ta_<plot>.glb`, `ta_<plot>-sources.md`, `manifest.json`, `previews/` (one picture per plot, and `overview.png` with the three towns side by side: Romford, Hornchurch, Upminster), `towns.blend`.
- Rebuild: `bash run.sh ta_ towns`, then `python write_notes.py`, then `check.py` and `check_open.py` (usage in their first lines). The models are in `build_rf.py`, `build_hc.py`, `build_up.py` and `parts.py`. `run.sh` needs a Python with pillow; its path is set in `env.sh` and points to a temporary folder.
- Largest model: 3,825 triangles (64231). All others are under 2,300.
- 15 models have open photos to credit. The other 65 use Google Street View or its aerial view as a viewing reference only; no Google image is in this folder and their manifest `credit` is null. Mapillary had no photos of Hornchurch, and none of the Commons photos checked shows a Hornchurch plot clearly.
- Heights and roof shapes come from Environment Agency LIDAR, except where noted. If the models go into the game, show this credit once: "Contains Environment Agency information © Environment Agency and database right, Open Government Licence v3.0".

## Not seen, or seen badly

- Not seen at all (only size, height and roof are real): 101906, 102186, 102196.
- Seen only from the air, so walls, windows, doors and wall colours are guesses: 91176, 91202, 91291, 101913, 101984, 102140, 102142, 102165, 102169, 102195, 102217, 102222, 102234, 102250, 102274.
- Seen only partly or at a distance: 64228, 67887, 91193, 102151, 102154 (hall and links from the air), 102158, 102171.
- Bungalows whose fronts were not clearly seen and follow their neighbours: 91151, 91169, 91197, 91206.
- Rear sides are mostly guessed. Each sources file says what.

## May be gone

- 91272 (Langtons School): the survey shows a low 2.6 m structure, but the newer aerial view shows only a playground. Modelled as a low open shelter. Please check whether you want it at all.

## Newer than the height survey

- 64231 and 64242: the survey shows open ground. Heights are judged from storeys, so they could be a few metres out.
- 101984: the survey shows only the north-east part.
- 67902: the hotel floors look partly newer than the survey. Modelled 14.6 to 15.2 m; the survey also shows a strip up to about 19 m on the north-east side, which is not modelled.

## Outline does not match what is there

All models fill the game outline, so in these places they differ from the real building:

- 64006: the real building stands about 4 to 5 m further east.
- 67630: the real west part stops about 3 to 4 m short of the outline's north edge.
- 64267: the south end of the outline is open ground. Modelled as a walled yard (a guess).
- 91240: the outline is larger than the building at the rounded north end.
- 101843: the real building stands about 2 m further east.
- 102217: the real wing is narrower than the outline.
- 91185, 91187, 91189, 91190, 91197: the houses are shorter than the outline at the back. Filled with a low rear extension.
- 91282 and 102255: one outline covers a whole school with its yards. The yards are modelled as flat ground.
- No matching building in OpenStreetMap: 64228, 67887, 91176, 91202, 91272, 101906, 102165, 102169, 102186, 102196, 102222.

## Game names that look out of date

| Plot | Game name | Seen now |
|---|---|---|
| 64267 | The Bitter End (Now Better End) | a food shop (May 2026) |
| 67630 | The Fragrance Boutique | a whole block of shops and flats, Brewery Walk |
| 67902 | B&M | B&M with a Premier Inn hotel above |
| 102266 | Gibsons Chartered Surveyors | gold and jewellery shop |
| 102281 | Hairs & Graces | ColourHut |
| 102297 | Elektra | Istanbul Barbers |
| 102302 | Cafe Le Raj | A Latte of Fun |

## Game types that look wrong

- "home", but not a house: 64228 (kiosk), 67887, 91176, 101906, 102186 and 102196 (outbuildings or sheds), 101843 (public toilets), 102151, 102158 and 102178 (halls), 102165 (hut), 102169 (garages), 102222 (canopy).
- 64234 "generic": a multi-storey car park.
- 64006, 64231, 64242, 91242, 91311, 101913, 102217 "home": blocks of flats, not single houses.

## Game heights that look wrong

Model heights include chimneys and roof plant.

| Plot | Game | Model |
|---|---|---|
| 64231 New flats and tower | 7 m | 37.4 m |
| 64242 New flats | 7 m | 26.0 m |
| 64006 The Brewery flats | 7 m | 16.4 m |
| 64267 The Better End building | 8 m | 15.6 m |
| 67902 B&M and Premier Inn | 8 m | 15.2 m |
| 91277 Grey-fronted offices and shops | 8 m | 13.4 m |
| 91282 Langtons Schools | 8 m | 12.2 m |
| 67630 Shops and flats | 10.8 m | 14.8 m |
| 64234 Angel Way car park | 11 m | 15.0 m |
| 102302 167 St Mary's Lane, A Latte of Fun, St Mary's Lane, Upminster | 8 m | 11.9 m |
| 102298 Natural Balance | 8 m | 11.9 m |
| 102294 St Mary's Dental Care | 8 m | 11.9 m |
| 102289 Suprema Bathroom & Tiles | 8 m | 11.9 m |
| 102283 Masala Grill | 8 m | 11.9 m |
| 102281 157 St Mary's Lane, ColourHut, St Mary's Lane, Upminster | 8 m | 11.9 m |
| 102313 Pair of houses | 7 m | 10.6 m |
| 102287 Panchem Pharmacy | 8 m | 11.6 m |
| 102142 St Laurence House | 7 m | 10.6 m |
| 67900 Church House | 8 m | 11.4 m |
| 102301 Hi Hao | 8 m | 11.1 m |
| 91219 10 Woodfield Way, Woodfield Way, Hornchurch | 7 m | 9.9 m |
| 102291 White three-storey cafe building | 8 m | 10.8 m |
| 91239 Walled brick building | 8 m | 5.6 m |
| 102158 Low hall | 7 m | 4.4 m |
| 102151 Low hall | 7 m | 4.4 m |
| 91193 Low L-shaped building | 8 m | 5.3 m |
| 102312 Shell shop | 8 m | 5.2 m |
| 91223 Brick shed | 8 m | 4.9 m |
| 102234 Old school block | 8 m | 4.8 m |
| 102250 Rear building | 8 m | 4.7 m |
| 102274 Low school building | 8 m | 4.6 m |
| 102254 Co-op Funeralcare | 8 m | 4.2 m |
| 102196 Rear shed | 7 m | 3.2 m |
| 64228 Red-framed kiosk | 7 m | 3.0 m |
| 102222 Canopy and shed | 7 m | 3.0 m |
| 91291 School hall | 8 m | 3.9 m |
| 102186 Garden shed | 7 m | 2.9 m |
| 101984 Modern classroom | 8 m | 3.9 m |
| 91176 Outbuilding | 7 m | 2.7 m |
| 91240 Single-storey clinic | 8 m | 3.5 m |
| 102169 Garages | 7 m | 2.5 m |
| 101906 Rear shed | 7 m | 2.5 m |
| 102314 Shell shop store | 8 m | 3.2 m |
| 91202 Garden pavilion | 8 m | 2.7 m |
| 91272 School shelter | 8 m | 2.6 m |

The bungalows in Victor Gardens and Woodfield Way are 7 m in the game; their ridges are really 5 to 6 m.

## Checks

- Every GLB was loaded again and compared with the outline, manifest and notes: 80 of 80 pass (triangle count, ground at 0, at most 1.6 m over and 0.3 m short of the outline's outer limits).
- Rays straight down inside every outline found no holes in roofs.
- Every preview was looked at, as small pictures on contact sheets.
