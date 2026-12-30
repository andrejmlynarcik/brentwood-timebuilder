# Petržalka nurseries rebuilt in the Strečnianska 2 look

Built in December 2026. All 24 nurseries of `SCHOOLS` in
`tools/blender/bratislava/landmarks_list.py` (`NURSERIES` in `schools.py`:
1005822, 1010154, 1007602, 1010585, 1007911, 1008088, 1007798, 1007903,
1010726, 1008293, 1007588, 1011953, 1008266, 1014201, 1012367, 1010504,
1015389, 1013925, 1013968, 1012371, 1012050, 1010399, 1013607, 1011865) were
rebuilt with `nursery()` in `tools/blender/bratislava/schools.py`, the look of
the nursery at Strečnianska 2 (plot 1007798): low flat-roofed courtyard
building, mint classroom walls, brick-red ground band, ribbon windows with
pale frames and piers, dark-green end walls, white entrance canopy and roof
units. Their shipped `ba_<plot>.glb` files had still been the older
school-look builds.

Rebuild: `blender --background --python tools/blender/bratislava/schools.py -- <raw> <ids…>`
(then gltf-transform optimize --compress meshopt and register.py).
Models are 5–6.5 m high and 600–1,400 triangles each. Names and positions are
unchanged; no tile, landmark or photo changed.
