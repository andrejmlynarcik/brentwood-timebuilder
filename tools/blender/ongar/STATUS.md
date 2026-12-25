# Chipping Ongar High Street models

Finished 25 Dec 2026. 16 models, from the Two Brewers at the south end to the houses north of the station.

- Rebuild: `bash run.sh og_ ongar`, then `python write_notes.py`, then `check.py` (see its first line).
- Checked: every GLB loads, matches its outline, stands on 0 and is under 4,000 triangles.
- Files: `og_<way>.glb`, `og_<way>-sources.md`, `manifest.json`, `previews/`, `ongar.blend`.

## To know

- OpenStreetMap has only 24 building outlines in the whole area, so most of the High Street shops could not be made.
- Sainsbury's (23390511) has no open photo; its manifest `credit` is null.
- The library (93525290), the flats (1584513796) and the large brick building (1584513797) are partly hidden by trees or hedges; the hidden parts are guessed.
- The former bank (366012304) is tagged vacant, so it has no shop sign.

## Left out

- No OSM outline: nearly all shops and houses between The Borough and the library, including the timbered building south of the King's Head, the yellow-brick house north of it, the rest of the shop row at Nos 19-21, the Cock Tavern, Livingstone Cottages, the churches of St Helen and the United Reformed Church, and the Tesco Express and Esso.
- Not on the street front: telephone exchange 1176601321, offices 764465417, 1584513792, 1584513793, 1584513794, 1584513798, the signal box 1540813545, and 1263470963 (south of the town).
