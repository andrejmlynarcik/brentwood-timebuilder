# Harold Hill, Harold Wood and Gidea Park

Finished 26 Dec 2026. All 255 plots on the list have a model built on the game's own outline: landmarks 6, Hilldene and Farnham Road 70, Harold Wood 13, Gidea Park station 41, Heath Park Road 31, Main Road 55, Gallows Corner 15, rest of Harold Hill 12, Harold Park and the hospital site 12. None was skipped.

- Files: `hg_<plot>.glb`, `hg_<plot>-sources.md`, `manifest.json`, `previews/` (one picture per plot, and `overview.png`: top row Hilldene, Main Road, Gidea Park station; bottom row Heath Park Road, Harold Wood, and the scattered plots set out in rows), `harold.blend`.
- Rebuild: `bash run.sh build front over`, then `python write_notes.py` and `python write_status.py`, then `check.py` and `check_open.py` (usage in their first lines). The models are in the `build_*.py` files, `hgparts.py`, `houses.py` and `parts.py`. `run.sh` needs a Python with pillow; its path is set in `env.sh` and points to a temporary folder.
- Largest model: 3,518 triangles (11039).
- 115 models have open photos (or, for Hare Hall, an old engraving) to credit in `credit`. The other 140 have no open photo from 2015 or later, and their `credit` is null.
- Google Street View was viewed, as a reference only, for the plots without open photos. 128 models were shaped and coloured after what it shows (images of 2024 to 2026, except 78979 and 78983: 2008). No Google image is in this folder, in the models or in the previews. The Claude app keeps its own screenshots in its session folder; they were not touched.
- Heights and roof shapes come from Environment Agency LIDAR. If the models go into the game, show this credit once: "Contains Environment Agency information © Environment Agency and database right, Open Government Licence v3.0".

## Changed later on 26 Dec 2026

- 79186 The Archers, 79193, 79195 and 79196 Meteor: redrawn with the shop front on Main Road (facing about 337 degrees, north-north-west). They faced the back before.
- 79193 and 79195: the 2026 photos show VA Clinic on 79195. 79193, next to the gap, has a blank pale sign.
- 83655 is now Gusto (black front), 83658 webuyanycar (green front). Sign bands are blank.
- 79188 Radhuni, 79189 Elliot Dean and 79190 Ice Man: in these files the shop front still faces the back (about 159 degrees, away from Main Road). Versions with the front on Main Road are in `alt_front_main_road/`, same names, made by `build_alt.py`. If the game already turns these three, keep the old files; if not, use the new ones.
- The files from before are in `old_20261226/`.

## Not seen, or seen badly

Not seen, or not well enough to use, in open photos or Street View (behind trees, fences or other buildings, or no pictures from the road). Outline, height and roof shape are real; walls, windows, doors, signs and colours are mostly guesses (13 plots):

- Landmarks (1): 11039.
- Gidea Park station (2): 83734, 84079.
- Main Road (6): 78936, 78949, 78989, 78990, 79191, 79200.
- Gallows Corner (1): 13712.
- Rest of Harold Hill (1): 16431.
- Harold Park and the hospital site (2): 16210, 16264.

- Seen on Street View only partly, or the match of shop to plot is not certain (10 plots): 13751, 13752, 78979, 78983, 83658, 83722, 83853, 83857, 83877, 84078.
- Seen well on Street View, no open photo (118 plots): 12198, 14104, 14138, 14226, 14291, 14296, 14299, 14300, 14301, 14304, 14305, 14308, 14309, 14312, 14313, 14314, 14315, 14316, 14317, 14318, 14319, 14320, 14322, 14323, 14324, 14326, 14328, 14330, 14331, 14332, 14333, 14337, 14338, 14340, 14343, 14344, 14348, 14350, 14353, 14354, 14355, 14357, 14360, 14361, 14363, 14368, 14372, 16262, 18377, 18395, 18414, 18461, 18490, 18496, 18513, 18533, 18541, 18555, 18583, 21291, 78972, 83443, 83446, 83447, 83448, 83449, 83452, 83454, 83480, 83627, 83630, 83634, 83645, 83648, 83652, 83655, 83672, 83675, 83676, 83684, 83686, 83690, 83691, 83694, 83706, 83710, 83713, 83714, 83715, 83716, 83717, 83729, 83754, 83787, 83798, 83805, 83813, 83830, 83838, 83847, 83856, 83865, 83871, 83873, 83874, 83876, 83884, 83886, 83890, 83895, 83920, 83926, 83931, 83933, 83938, 83942, 83949, 84113. On Farnham Road and Chippenham Road the shops were matched to plots by their order along the street.
- 16431 (fire station in the game): from Spilsby Road only a pale-grey clad wall with a red band was seen, which may be another building. The model still is a brick fire station.
- 13712: an image of 2017 shows a window showroom (Window Tech Trade) at the entrance, not Charles Ceramics.
- 78979, 78983: today's shop signs are not confirmed.
- Open photos show only a part, or from a distance (20 plots): 11807, 12118, 13522, 13722, 13948, 17040, 19232, 19326, 21248, 21266, 21314, 21316, 21339, 21354, 78940, 78951, 79178, 84088, 84090, 84092.
- 11039 Hare Hall: the front follows an old public-domain engraving and the Wikipedia text. 18377 The Grange follows the Historic England list entry.
- Rear sides are mostly guessed. Each sources file says what.

## May be gone

- 78931 (192 Main Road): corner building closed behind a building fence in 2026. It may be rebuilt or pulled down.
- Hilldene and Farnham Road: the council has plans to rebuild parts. The models show the parades as they are in the photos of 2025 and 2026.
- The plots that were not seen could not be checked.

## Newer than the height survey

- None found: the survey shows a building on every plot.

## Outline does not match what is there

- 16210 (Harold Wood Polyclinic): the outline is one rectangle of 90 x 42 m. The survey shows a smaller low building with an 8 m block in the north. The model fills the outline.
- 11039 (Hare Hall) and 16264 (university campus): the outline covers open courtyards. The models leave them open.
- 14965, 78951, 83913: eaves, bays or steps reach up to 2.1 m outside the outline, as on the real buildings.

## Game names that look out of date

| Plot | Game name | There now |
|---|---|---|
| 11807 | Next | Next, Halfords and Furniture Village |
| 13522 | Tile Giant | open again under a turquoise sign that could not be read; no Tile Giant sign |
| 13539 | Topps Tiles Romford - Superstore | Jollyes and Topps Tiles |
| 13712 | Charles Ceramics | Window Tech Trade in 2017 |
| 13752 | Curry Pot | Units off Bryant Avenue |
| 14104 | Chinaman | Industrial units |
| 14238 | Shoe Doc 2 | Anderson's Bakery |
| 14309 | Somerfield | a single-storey row of shops, half with shutters down, no supermarket |
| 14314 | Jesse Foods | The Drinks Seller |
| 14316 | The Drinks Seller | Omar Halal Meats |
| 14319 | Blooming Lovely | Robert Parish |
| 14330 | Pee Jay 2 | Imperial |
| 14337 | Toyhouse | Pizza shop |
| 14338 | TGF Pizza | Ladbrokes |
| 14344 | H Bomb Fireworks | Shop with stairs to the flats |
| 14350 | Stop N Munch | Nails and beauty shop |
| 14371 | The Barbers | Furniture Shop 4 Sale |
| 14374 | fishnchickn Harold Hill | Saint Francis Hospice shop |
| 18452 | Bladez Barbers Haroldwood | Nisa Local and Images (OpenStreetMap) |
| 18490 | M & E Solutions | Post Office parade |
| 18513 | Rainbow Trust | Williams Bakery parade |
| 19326 | St Paul's Harold Hill | may be the hall or priest's house of the church next door; OpenStreetMap has St Paul's elsewhere |
| 21291 | Almant Hair and Beauty | a pair of houses |
| 21314 | Londis Harold Park | a house; the name belongs to the shop of the Esso filling station nearby |
| 78920 | Gidea Park Food and Wine | closed, shutter down |
| 78972 | Swanky Hairdresser | Low shop behind the corner |
| 78981 | R & J Darvill & Son | Core Club |
| 79177 | Ped's Pizza | dark shop front with another name, not readable |
| 79184 | Different Beauty | Highwood Opticians |
| 79187 | The Unicorn | Harvester Gidea Park |
| 79193 | Ellie's Finishing Touches | Shop with a blank pale sign, next to VA Clinic |
| 79195 | Property Maintenance Essex | VA Clinic |
| 79199 | American Golf | Co-op Food |
| 83627 | Balgores Natural Therapy Centre | Osteopathy practice |
| 83652 | Personal Vapour | Vape shop |
| 83655 | UK's Cafe | Gusto |
| 83658 | We Buy Any Car | webuyanycar |
| 83675 | Fish Bar Balgores | Incoo Kebab & Chicken |
| 83684 | Nurture Chiropractor | Shop, changing hands |
| 83694 | Williams | Corner shop |
| 83714 | Ca La Mama | Florist and greengrocer |
| 83722 | Dwellings | C.Do Sushi |
| 83847 | Tigerlily | Elysium |
| 83857 | Ginger Spice | Shops |
| 83871 | Heath Park Barbers | Gentle Touch |
| 83873 | MegaSun Tanning | SunShine Co. |
| 83884 | Wheeler Family Butchers | Hawkins & Sons |
| 83886 | Star Wine and Foodsq | Corner shop |
| 83926 | Polar Home Improvements | Shop |
| 83931 | Yemi Success Services | House |
| 83933 | Mariangelos | Sushi Park |
| 83942 | Station Kebab | Yebaba |
| 83949 | Booze Express | Corner food shop |
| 84437 | Pridmore | Jennings Bet |

- 79193, 79195, 79196: the order of the shop names in the game does not match the signs seen.
- "(OpenStreetMap)" means the name comes from the map, not from a photo. Names on Farnham Road, Chippenham Road, Harold Wood, Gidea Park and Heath Park were read on Street View (2024 to 2026); a few are descriptions because the sign could not be read.

## Game types that look wrong

- "home", but shops: 83926, 83933, 83938, 83942, 83949.
- "shop", but houses: 21339 and 21291 (pairs), 21314, 83853, 83931.
- "shop", but industrial units: 14104. Flats without shops: 21266.
- "shop", but garages or outbuildings: 14226, 78990, 79191, 84079, 78972.
- "civic", but low garages or outbuildings: 78936, 78949.
- "generic", but homes: 18395, 18583, 83754. "generic", but a supermarket: 17025 (Lidl).

## Game heights that look wrong

Model heights include chimneys. Listed: 3 m or more too low in the game, or about 2 m or more too high.

- Hilldene and Farnham Road: 66 plots are 8 m in the game and 11.8 to 14.6 m in the models (four floors): 14225, 14232, 14236, 14238, 14244, 14251, 14254, 14260, 14264, 14271, 14277, 14282, 14286, 14291, 14293, 14296, 14299, 14300, 14301, 14305, 14308, 14312, 14313, 14314, 14315, 14316, 14317, 14318, 14319, 14320, 14321, 14322, 14323, 14324, 14326, 14328, 14330, 14331, 14332, 14333, 14336, 14337, 14338, 14339, 14340, 14342, 14343, 14344, 14346, 14348, 14349, 14350, 14352, 14353, 14354, 14355, 14356, 14357, 14360, 14361, 14363, 14364, 14368, 14371, 14372, 14374.

| Plot | Game | Model |
|---|---|---|
| 18377 The Grange | 6 m | 14.1 m |
| 79205 St Michael and All Angels | 8 m | 15.5 m |
| 84090 Dogaholic | 8 m | 14.9 m |
| 84095 Gidea Park Dry Cleaners | 8 m | 14.9 m |
| 11039 Hare Hall (Royal Liberty School) | 8 m | 14.6 m |
| 79178 Romford Golf Club | 6 m | 12.6 m |
| 78966 Wing Hing | 8 m | 14.2 m |
| 78976 Elegance of Gidea Park | 8 m | 14.2 m |
| 83710 Londis | 8 m | 13.6 m |
| 83714 Florist and greengrocer | 8 m | 13.6 m |
| 83717 Essex Barbers | 8 m | 13.6 m |
| 21266 Flats | 8 m | 13.1 m |
| 83933 Sushi Park | 7 m | 12.1 m |
| 83942 Yebaba | 7 m | 12.1 m |
| 18583 Maisonettes | 6.2 m | 11.1 m |
| 84088 Pin-Ups | 8 m | 12.7 m |
| 84092 Gidea Park Laundry | 8 m | 12.7 m |
| 18513 Williams Bakery parade | 8 m | 12.6 m |
| 18461 Launderette and shop | 8 m | 12.4 m |
| 78973 Main Road Dry Cleaners | 8 m | 12.4 m |
| 78981 Core Club | 8 m | 12.4 m |
| 78986 Charles Stratton | 8 m | 12.4 m |
| 18533 Nicky News | 8 m | 12.2 m |
| 83913 The Drill | 8 m | 12.2 m |
| 14138 Shops | 8 m | 12.1 m |
| 83706 Gidea Park Newsagents | 8 m | 12.1 m |
| 83713 The Injury Clinic | 8 m | 12.1 m |
| 83715 Joe & Jam | 8 m | 12.1 m |
| 83716 Gradans Hardware | 8 m | 12.1 m |
| 83722 C.Do Sushi | 8 m | 12.1 m |
| 83787 Heaven and Earth | 8 m | 12.1 m |
| 83798 Love Laundry | 8 m | 12.1 m |
| 83805 Smokin Griddle | 8 m | 12.1 m |
| 78951 Gidea Park Preparatory School | 8 m | 11.8 m |
| 83949 Corner food shop | 7 m | 10.8 m |
| 83938 Great Wall | 7 m | 10.7 m |
| 84078 Block next to the square | 8 m | 11.6 m |
| 12118 St Dominic's Church | 8 m | 11.5 m |
| 19316 Most Holy Redeemer Catholic Church | 8 m | 11.5 m |
| 84424 Nisa Local and Post Office | 8 m | 11.4 m |
| 84432 Picture Frame Gallery | 8 m | 11.4 m |
| 84437 Jennings Bet | 8 m | 11.4 m |
| 18490 Post Office parade | 8 m | 11.2 m |
| 84421 Gidea Park MicroPub | 8 m | 11.2 m |
| 17012 myplace | 8.8 m | 11.9 m |
| 79176 William H Brown | 8 m | 11.1 m |
| 79177 Shop, formerly Ped's Pizza | 8 m | 11.1 m |
| 79180 Kings Barber | 8 m | 11.1 m |
| 79181 Costa | 8 m | 11.1 m |
| 79182 Beresfords | 8 m | 11.1 m |
| 79183 Brick Lane Bagel Co | 8 m | 11.1 m |
| 79184 Highwood Opticians | 8 m | 11.1 m |
| 78990 Garage | 8 m | 2.7 m |
| 78940 Low building | 8 m | 3.1 m |
| 83672 Balgores Best Kebab | 8 m | 3.2 m |
| 83675 Incoo Kebab & Chicken | 8 m | 3.2 m |
| 83676 Chillies | 8 m | 3.2 m |
| 14304 Shops | 8 m | 3.3 m |
| 14309 Shops | 8 m | 3.3 m |
| 14226 Garage | 8 m | 3.4 m |
| 84079 Small building | 8 m | 3.4 m |
| 79200 Long low building | 8 m | 3.6 m |
| 78936 Garages | 8 m | 3.7 m |
| 79193 Shop next to VA Clinic | 8 m | 4.1 m |
| 79195 VA Clinic | 8 m | 4.1 m |
| 79196 Meteor | 8 m | 4.1 m |
| 78949 Garage | 8 m | 4.2 m |
| 83729 Gidea Park Library | 8 m | 4.6 m |
| 13585 McDonald's | 8 m | 4.7 m |
| 79191 Garage | 8 m | 4.7 m |
| 13751 Low school-like building | 8 m | 5.0 m |
| 11771 KFC | 8 m | 5.3 m |
| 78972 Low shop behind the corner | 8 m | 5.3 m |
| 18578 Harold Wood Library | 8 m | 5.4 m |
| 19339 The Petersfield Centre | 6.5 m | 4.1 m |
| 14231 Harold Hill Evangelical Church | 8 m | 6.0 m |

## Checks

- Every GLB was loaded again and compared with the outline, manifest and notes (triangle count, ground at 0, at most 1.6 m over and 0.3 m short of the outline's outer limits): 252 of 255 pass, and the other three are the ones with eaves or bays listed above.
- Rays straight down inside every outline found no holes in roofs, apart from the two real courtyards.
- Every preview was looked at, front and rear, as small pictures on contact sheets.
