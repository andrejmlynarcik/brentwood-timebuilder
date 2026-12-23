# St Helen's Catholic Junior School, Sawyers Hall Lane, Brentwood

Model: `public/models/sthelensjuniorschool.glb` (meshopt-compressed, 5,284 triangles, 59 KB).
Built by `tools/blender/build_sthelens.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from Sawyers Hall Lane) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015).

What it shows (and the model follows):

- A low-rise red-brick school campus behind the lane gates: single-storey
  teaching blocks with dark pitched roofs and rows of white windows.
- A gabled entrance building facing the lane with a yellow sign panel (left
  blank here, without lettering) over the doors.

## Footprint and guesses

- Footprint: OpenStreetMap way 169276108 (the school building outline, about
  2,070 m², centroid 0.303309, 51.628612 — OpenStreetMap contributors, ODbL). The
  building was missing from the original game plan (no plot covered it), so it
  was appended to `public/data/brentwood.json` as a new civic plot (id 1772,
  appended at the end of the plots array so existing plot ids and saved games
  are unaffected). The model builds the outline as a single-storey brick prism
  (eaves about 3.4 m) with stepped slate roofs shrinking toward the centre,
  window rows on all elevations, entrance doors with a plain gold sign panel on
  the lane-facing side, roof chimneys and a concrete apron.
- Estimates: window spacing on the rear elevations, the exact roof forms
  (stepped shrinking tiers approximating the pitched roofs), and the sign
  lettering (left as a blank panel).
