# Shenfield, Ingatestone and Chipping Ongar town blocks

Finished 25 Dec 2026. All 148 plots on the list have a model built on the game's own outline: Shenfield 69, Ingatestone 69, Ongar 10. None was skipped.

- Files: `tb_<plot>.glb`, `tb_<plot>-sources.md`, `manifest.json`, `previews/` (one picture per plot, and `overview.png` with the three towns side by side: Shenfield, Ingatestone, Ongar), `towns.blend`.
- Rebuild: `bash run.sh tb_ towns`, then `python write_notes.py`, then `check.py` and `check_open.py` (usage in their first lines). The models are in `build_sh.py`, `build_ig.py`, `build_og.py`, `houses.py` and `parts.py`. `run.sh` needs a Python with pillow; its path is set in `env.sh` and points to a temporary folder.
- Largest model: 3,059 triangles (124000).
- 11 models, all on Shenfield Green, have open photos to credit. The other 137 use Google Street View as a viewing reference only, or were not seen at all; no Google image is in this folder and their manifest `credit` is null.
- Aerial pictures would not load (they came back black), so nothing was checked from the air.
- Heights and roof shapes come from Environment Agency LIDAR, except where noted. If the models go into the game, show this credit once: "Contains Environment Agency information © Environment Agency and database right, Open Government Licence v3.0".

## Not seen, or seen badly

- Not seen in any photo (walls, windows, doors and colours are guesses): 34017, 123967, 123981, 123986, 123990, 124019, 124025, 124029, 123910, 123871, 124004, 123941, 123915, 103142, 103117, 100776, 100766.
- Seen only from a distance, so most details are guesses: 123997, 123897, 123993, 124008, 123879, 124014, 123864, 124013, 123999, 123846, 123911, 123959, 123927, 123892, 123930, 123906, 123935, 124003, 123942, 123901, 123963.
- Seen only partly: 34020, 34007, 33995, 34083, 34090, 32697, 32687, 32681, 123936, 123966, 123940, 123924, 124022, 100765.
- Seen only in street view from 2009, older than your 2015 limit, because nothing newer was found: 34023, 123951, 123920, 123895, 123899, 123888, 123880, 123866. For 34023 a 2024 view shows one side.
- 34027: the house seen may be the neighbour.
- 34036: photographed in March 2025 with the ground floor still behind a building fence.
- Rear sides are mostly guessed. Each sources file says what.

## May be gone

- None found, but with no aerial pictures I could not check the plots that were not seen from a road.

## Newer than the height survey

- 34036 was rebuilt in 2024-25. The height is from the old house.
- 34016 looks larger in the photo than in the survey (5.2 m). Modelled 6.4 m.
- 123927, 123930, 123935, 123942, 123959, 123963 (Crown Mews): the survey shows no houses yet. Heights are judged from storeys.
- 123941, 124004: the survey shows no clear building, only trees or open ground. The models are guesses.
- 124020: hidden by trees in the survey.
- 103117: the survey shows a building only on the south half.

## Outline does not match what is there

All models fill the game outline, so in these places they differ from the real building:

- 34055: the real garage stands about 3 m further west.
- 32646: the real building stands about 2 m further west.
- 123879: the real house stands about 5 m south-west of the outline.
- 34007, 34020: the real garages leave a 2 to 3 m strip open on the east side.
- 32668: the south-west corner of the outline is low or open; the model fills it at full height.
- 34018: the flat garage was seen at the east end, but the outline has room for it only at the west end.

## Game names that look out of date

| Plot | Game name | Seen now |
|---|---|---|
| 123976 | Stones Bar/Cafe | a doctors' surgery, The New Folly, in OpenStreetMap |
| 124019 | Bernice Hair Fashions | not seen; the survey shows only a low outbuilding |

## Game types that look wrong

- "home", but garages or outbuildings: 34007, 34020, 34017, 34055, 34083, 32674, 32682, 123864, 123871, 123894, 123903, 123910, 123966, 123990, 123997, 124020, and probably 123941.
- "home", but a bar: 123928 (Stones).
- "shop", but a doctors' surgery: 123976.
- "home", but blocks of flats: 33999, 34023, 34081, 32646, 32651, 32654, 32659, 32668, 123956, 123992, 123993, 123999, 124000, 124005, 124011, 124013, 124016, 124021, 124024, 100757.
- "generic", but homes: 123933 (pair of houses), 124003 (flats), 124008 (flats).

## Game heights that look wrong

Model heights include chimneys. Listed: 3 m or more too low in the game, or about 2 m or more too high.

| Plot | Game | Model |
|---|---|---|
| 124003 Summerfields flats | 6 m | 11.4 m |
| 34071 Pair of houses | 7 m | 12.1 m |
| 124000 Millers Mews | 7 m | 12.0 m |
| 123992 Bell Mead flats | 8.2 m | 12.7 m |
| 124029 The Old Folly | 7 m | 11.1 m |
| 123951 3 Market Place | 7 m | 10.9 m |
| 124013 Summerfields flats | 7.4 m | 11.2 m |
| 123993 Summerfields flats | 7.4 m | 11.1 m |
| 34035 House | 7 m | 10.6 m |
| 34048 House | 7 m | 10.4 m |
| 34034 House | 7 m | 10.4 m |
| 100757 Terrace, Bansons Mews | 7 m | 10.4 m |
| 34041 House | 7 m | 10.2 m |
| 123920 Chapel House, 13 Market Place | 7 m | 10.2 m |
| 34056 134 Hutton Road | 7 m | 10.1 m |
| 34064 House | 7 m | 10.1 m |
| 32688 Pair of houses | 7 m | 10.1 m |
| 123933 Pair of houses | 6 m | 9.1 m |
| 123990 Garages | 7 m | 2.5 m |
| 124020 Garages | 7 m | 2.6 m |
| 32674 Garages | 7 m | 2.7 m |
| 124019 Outbuilding | 8 m | 4.0 m |
| 34083 Outbuilding | 7 m | 3.2 m |
| 123871 Outbuilding | 7 m | 3.3 m |
| 123966 Garages | 7 m | 3.4 m |
| 123986 Rear building | 7 m | 3.8 m |
| 123864 Garages and sheds | 7 m | 4.0 m |
| 123910 Outbuilding | 7 m | 4.2 m |
| 103142 Rear building behind 197 High Street | 7 m | 4.2 m |
| 34017 Garage | 7 m | 4.3 m |
| 34055 Garage | 7 m | 4.4 m |
| 123903 Garages | 7 m | 4.5 m |
| 123894 67 High Street, garages | 7 m | 4.5 m |
| 32682 Garages | 7 m | 4.8 m |
| 123941 Garages | 7 m | 4.8 m |
| 100765 Low brick building | 7 m | 4.9 m |
| 34020 Garages behind Clune Court | 7 m | 5.0 m |
| 34007 Garages behind Clune Court | 7 m | 5.0 m |
| 100753 Small brick building | 7 m | 5.0 m |
| 100766 Building | 7 m | 5.0 m |

## Checks

- Every GLB was loaded again and compared with the outline, manifest and notes: 148 of 148 pass (triangle count, ground at 0, at most 1.6 m over and 0.3 m short of the outline's outer limits).
- Rays straight down inside every outline found no holes in roofs.
- Every preview was looked at, as small pictures on contact sheets.
