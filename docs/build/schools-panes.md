# Deeper window panes on the Petrzalka schools and nurseries

Built in December 2026. Seen behind the Yaris on Strecnianska, the school at
1007683 (Skola pre nadane deti, 17.102903, 48.103989) broke up into dark and
light triangles at a distance: its window panes (the `School` look from
`schools.py`, here the `own_plan` one) stood only 2 to 5 cm in front of the
frames and walls, and the depth buffer can no longer tell them apart from
60 m away.

`School` in `tools/blender/bratislava/schools.py` subclasses `House` and draws
every pane (`pane()`) `DEEP = 3.0` times further out than in other models:
frames at 15 cm, glass at 21 cm, plinths 12 to 15 cm, entrance glass 39 cm,
and so on (up to 1.6 cm between frame and glass becomes 5.8 cm; wall to glass
17.5 cm). All 68 entries of `SCHOOLS` in `landmarks_list.py` were rebuilt
with it (44 schools and all 24 nurseries; the nurseries keep the Strecnianska
2 look from `nursery()`), compressed with `gltf-transform optimize --compress
meshopt`, and registered (966 models, positions unchanged).

Notes: the panes stand a little prouder than before, which shows only at
close range; the look, colours, names and footprints are unchanged. No tiles,
landmarks or photos changed.
