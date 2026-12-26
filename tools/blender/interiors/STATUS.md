# Church interiors and Brentwood Ursuline High School

Finished 25 Dec 2026. Nine models: two churches you can go into, and seven school buildings. Nothing outside this folder was changed.

- `cathedral_int.glb` (24,979 triangles, 14,337 of them the existing outside) and `stthomas_int.glb` (12,241). Each holds the outside node and a separate node, `CathedralInterior` or `StThomasInterior`.
- `ur_<plot>.glb` for plots the game already has: 410, 30316, 30297, 30289. `ur_new_1` to `ur_new_3` are buildings the game has no outline for; the outlines are in `manifest.json`.
- `manifest.json`: keys `cathedral` and `stthomas` have a `view` with eye, target and yaw. The previews `*_int-view.png` are rendered with exactly that camera at 50 degrees, wide screen (16:9). `*_int-entrance.png` shows the glowing doors outside.
- Rebuild: `bash pv.sh <folder>` (churches), `bash run_ur.sh <folder>` (school), then `write_notes.py <folder with brentwood.json>` and `check.py`.
- Show this credit once if the school goes into the game: "Contains Environment Agency information © Environment Agency and database right, Open Government Licence v3.0". The cathedral keeps its Mapillary photo credits.

## Please know

- Interiors: the open photos found were from 2011, so the insides follow the churches' own websites (looked at, not saved). Furniture sizes and window pictures are guesses. In St Thomas the organ is on the north side, not the south, so that it can be seen.
- St Thomas has chairs, not pews, in the recent photos, so the model has chairs.
- Sixth Form Centre (`ur_new_3`): new in 2026 and on no map or aerial picture I could find. "West of the sports hall" comes from the planning application; the exact place and size are estimates and may be several metres out.
- 30316, 30297 and 30289 lie inside the school's boundary on OpenStreetMap, but no photo or label confirms what they are. Their walls are guesses.
- Plot 410 is the sports hall. The game has it as a shop; the manifest says `civic`.
- The survey puts the real sports hall about 3 m south-east of the game's outline. The model follows the outline.

## Left out

- 408 and 236: already modelled. 236 and the modern block beside it look like flats at 5-7 Eastfield Road, not school buildings.
- 30320, 30321: beside those flats, not school as far as I can tell.
- 30357 and 30337: tiny plots near the courts and field; the height survey shows nothing there.
- 584, 619-623, 638, 639, 661, 390, 397, 30364, 30366, 30377: Brentwood County High School. 548: The Spires.

## Checks

Every GLB was loaded again: triangle counts, ground at 0, height, fit to the outline, node and material names, notes and previews. Both church outsides still contain every original triangle; only the entrance was added.
One small exception: `ur_new_3` stops 0.4 m short of its (estimated) outline on the north side; `check.py` lists it because its limit is 0.3 m.
