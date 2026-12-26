# St Thomas of Canterbury church, with interior

Model: `stthomas_int.glb`, 12241 triangles (outside 1912, inside 10329). Same origin and axes as `brentwood-rest/br_stthomas.glb`: (lon, lat) 0.304627, 51.61967, ground at 0, Y up, north = -Z. Built by `build_stthomas_int.py`.

Nodes: `br_stthomas` (outside, unchanged apart from the added entrance) and `StThomasInterior` (inside). Entrance materials: `STT_EnterGlow`, `STT_EnterGlass`; exit: `STT_ExitGlow`, `STT_ExitGlass`.
Camera: eye [-22, -13.2, 18.5], target [1.1, 8.0, 2.2], yaw 24.4, 50 degree vertical field of view (east = u cos yaw - v sin yaw, north = u sin yaw + v cos yaw, measured from the model origin).

## Sources

- Inside: photos on the church's own website, st-thomas.org.uk (viewed Dec 2026, uploads of 2021 and 2026). Viewing reference only, not saved.
- The open photos of the inside that I found (Wikimedia Commons) are from 2011, before the 2015 limit. One was looked at only to confirm that there is a pulpit.
- Outside: see `brentwood-rest/br_stthomas-sources.md`.

## Shown and guessed

- Shown: tall nave of seven bays with golden stone pointed arches on round piers, paired clerestory windows, feet of the dark roof timbers, chancel arch, choir stalls, organ, black and gold iron screens, altar, tall gilded reredos under three stained-glass windows, nave altar on red carpet, pulpit, tiled aisle, and the marble font with its iron cover by the west door.
- Seats are light wooden chairs with dark red seats, not pews: that is what the recent photos show.
- Left out for the cutaway: roof, south arcade (only the pier feet stand), south wall, upper west wall and west window, wall above the chancel arch.
- Changed so it can be seen: the organ stands on the north side of the chancel; the real one is on the south side.
- Guessed: sizes (the inside is fitted to the existing outside model), window pictures, pulpit shape and place, small furniture.
- Entrance outside: a glowing door in the west wall of the nave, which was blank in the existing model.
