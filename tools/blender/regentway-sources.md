# Regent Way / Ongar Road buildings, Brentwood

40 hand-made models in `public/models/regentway_<plotid>.glb` (meshopt-compressed,
about 900–2,000 triangles and 8–35 KB each), built by
`tools/blender/build_regentway.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1). The script builds every plot in the Regent Way cluster
from its outline in `public/data/brentwood.json` in one headless pass.

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from Regent Way) was used as a modelling reference only
and is not redistributed; no photo credit is registered. The imagery is recent
(post-2015).

What it shows (and the models follow):

- Red-brick two-storey semi-detached houses with pitched dark slate roofs and
  white sash windows (the Ongar Road houses, plots 435, 1603–1654).
- Red-brick flats blocks of two storeys under pitched roofs, with white sash
  windows and a round window in the gable (plots 875, 876, 877).
- Single-storey red-brick bungalows with dark pitched roofs (plots
  1599–1601, 1620–1623).
- The two surgeries already named in the game data (Highwood Surgery 285 and
  The Brambles Surgery 434) as brick two-storey clinics with a plain sign panel.

## Footprints, names and guesses

- Footprints: the game plots themselves (OpenStreetMap, ODbL), matched 1:1 to
  the OSM building ways in the Regent Way / Ongar Road block. Each model builds
  its plot outline as a brick prism with a stepped slate/tile pitched roof,
  white sash windows, a front door on the street-facing elevation (the edge
  nearest the Regent Way loop or Ongar Road), and a chimney stack.
- Names: the game plots were unnamed `home` plots. Their `n` names in
  `public/data/brentwood.json` were completed from OSM `addr:housenumber` /
  `addr:street` (for example "244 Ongar Road"); the three flats blocks and
  seven bungalows have no OSM numbers and are named "Regent Way flats 1–3" and
  "Regent Way bungalow A–G". Plot ids are unchanged, so saved games are
  unaffected; the GLB registry is keyed by these names.
- Estimates: door and window positions on side/rear elevations, the exact
  frontage of each house (taken as the long edge nearest the road), and the
  surgeries' elevations (modelled as generic brick clinics with a blank sign
  panel). Boundary fences and parked cars are not modelled.

## Redo (Ongar Road houses)

The 28 numbered Ongar Road houses were rebuilt in Blender with
`tools/blender/build_ongar.py`: north frontages to Ongar Road with entrance
porches, brick gable triangles front and back, true lofted gable roofs, ridge
chimneys and varied brick/render finishes, replacing the first-pass stepped
roof models.

The flats blocks, bungalows and surgeries were then rebuilt the same way with
`tools/blender/build_regent2.py`: lofted gable roofs with brick gable plates
(flats, surgeries), porches, a small gable window on the flats blocks, blank
sign panels on the surgeries, and bungalows with side-gable roofs and plain
slate ends.

The remaining east-section frontage buildings on Ongar Road (plots 1726-1729, 1693, 1694-1701, 574, 769, 770, 771) are documented in `tools/blender/ongar3-sources.md` and built by `tools/blender/ongar3/build_ongar3.py`.
