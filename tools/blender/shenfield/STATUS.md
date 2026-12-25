# Shenfield high street models

Finished 25 Dec 2026. 18 models: Hutton Road from the station to the A1023 (Chelmsford Road / Shenfield Road), the station, the library, the parish hall, the Friends Meeting House, the pub, the cycle shop, and the shop parade on Shenfield Road.

- Rebuild: `bash run.sh sh_ shenfield`, then `python write_notes.py`, then `check.py` (see its first line).
- Checked: every GLB loads, matches its outline, stands on 0 and is under 4,000 triangles.
- Files: `sh_<way>.glb`, `sh_<way>-sources.md`, `manifest.json`, `previews/`, `shenfield.blend`.

## To know

- Mapillary has photos on the A1023 only, none on Hutton Road, so most of Hutton Road uses Commons photos and Street View (viewed only).
- Library (way 93403953): the outline in OpenStreetMap may still be the old library. The new building is modelled on it.
- No open photo was found for four rows: ways 135718379, 224782550, 224782579, 226803870. Their manifest `credit` is null.

## Left out

- No OSM outline: the shop canopy on the Shenfield Motors forecourt, the bus shelters.
- Not shops: houses and flats along Hutton Road (Rockleigh Court 224782413, Clune Court 224782770, houses 227100434-440, 250271490-496, 251381248-251, 226803866-876), platform canopies, the 11 m2 taxi hut 180487364.
- East of the railway bridge (petrol station, Burrows Building, Hutton Junction pub): outside the stretch asked for.
