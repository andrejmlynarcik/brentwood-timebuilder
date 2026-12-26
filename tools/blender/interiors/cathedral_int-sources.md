# Brentwood Cathedral (St Mary and St Helen), with interior

Model: `cathedral_int.glb`, 24979 triangles (outside 14457, inside 10522). Same origin and axes as `brentwood-cathedral/cathedral.glb`: (lon, lat) 0.3065106, 51.6196805, ground at 0, Y up, north = -Z. Built by `build_cathedral_int.py`.

Nodes: `BrentwoodCathedral` (outside, unchanged apart from the added entrance) and `CathedralInterior` (inside). Entrance materials: `CAT_EnterGlow`, `CAT_EnterGlass`; exit: `CAT_ExitGlow`, `CAT_ExitGlass`.
Camera: eye [0, 31.5, 21.5], target [0, 0.8, 2.6], yaw 30.2, 50 degree vertical field of view (east = u cos yaw - v sin yaw, north = u sin yaw + v cos yaw, measured from the model origin).

## Sources

- Inside: photos on the cathedral's own website, brentwoodcathedral.org.uk (viewed Dec 2026, uploads of 2022). Viewing reference only, not saved.
- Layout and history: Historic England, National Heritage List entry 1479422, Open Government Licence v3.0.
- The open photos of the inside that I found (Wikimedia Commons) are from 2011, before the 2015 limit, so they were not used.
- Outside: photos by essexboy on Mapillary, 2016, CC BY-SA 4.0, as in `brentwood-cathedral/refs/credits.json`.

## Shown and guessed

- Shown: white hall with Tuscan arcades of five and three bays, Doric entablature, terracotta Stations roundels, round-headed clerestory windows with grilles below, pale stone floor with small slate diamonds, central altar, eight-sided ambo with gilded eagle, bishop's chair in the south arcade, font by the north door, wooden chairs on three sides, aisles with Venetian windows. Behind the south arcade: the older Gothic church with pointed arches, stained glass, choir stalls and the organ.
- Left out for the cutaway: ceiling and dome, north arcade (only the column feet stand), upper north wall, brass chandeliers, stairs and side rooms.
- Guessed: exact size and place of the furniture, number of chairs, patterns in the glass, and most of the Gothic part, which is seen only through the arches. Eight of the fifteen Stations are shown.
- Entrances outside: the great door in the portico and the everyday door by the road corner both have glow and glass, because the portico columns partly hide the great door.
