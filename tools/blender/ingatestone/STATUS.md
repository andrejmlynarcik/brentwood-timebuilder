# Ingatestone High Street models

Finished 25 Dec 2026. 44 models: both sides of the High Street from the library to the Community Association, the Market Place shelter, and the parish church.

- Rebuild: `bash run.sh ig_ ingatestone`, then `python write_notes.py`, then `check.py` (see its first line).
- Checked: every GLB loads, matches its outline, stands on 0 and is under 4,000 triangles.
- Files: `ig_<way>.glb`, `ig_<way>-sources.md`, `manifest.json`, `previews/`, `ingatestone.blend`.

## To know

- Mapillary has photos on the A12 bypass only, none on the High Street. 15 models have open photos (Commons); the other 29 use Street View (viewed only), and their manifest `credit` is null.
- The Star (141009800) and Beresfords (158681159) were behind scaffolding in Street View, so their upper parts are guessed.
- Way 191925338 is named Shadforths in OpenStreetMap. By position and size it is the timbered house next to that pharmacy, so it is modelled as the house.
- The Manse (139781464) is hidden from the High Street by trees; it was seen from Norton Road.
- Way 158681152 (The Warehouse) is seen only partly from the street.

## Left out

- No OSM outline: the cream, green and brick houses between No. 112 and the bridal shop, the white pair next to it, the shops from Market Place to the timbered house (including Shadforths pharmacy and Period Homes), the pink shops (Michael's) opposite the churchyard, the red and cream houses between Nicholson's and the United Reformed Church, and the building next to Budgens.
- Outline does not fit what stands there: 191925352 (long thin shape near the Nirvana restaurant).
- Not on the street front: 146138173, 158681133, 139781426, 158681163, 158681168, 158681134, 158681171 and other rear buildings; terraces in Norton Road.
