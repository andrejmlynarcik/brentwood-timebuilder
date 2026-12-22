# Brentwood Ambulance Station, Merrymeade Chase, Brentwood

Model: `public/models/ambulancestation.glb` (meshopt-compressed, 896 triangles, 13 KB).
Built by `tools/blender/build_ambulance.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from Merrymeade Chase to the east and Sawyers Hall Lane
to the south-west) was used as a modelling reference only and is not
redistributed; no photo credit is registered. The imagery is recent
(post-2015). The station stands among trees and is only glimpsed through them,
with its entrance drive and an NHS sign at the lane junction.

What it shows (and the model follows):

- A single-storey red-brick station building (eaves about 3.6 m) with a flat
  roof and a white fascia band.
- White-framed windows on the south-east elevation.
- Grey roller-shutter vehicle bays (ambulance garages) on the south-east side,
  separated by brick piers.

## Footprint and guesses

- Footprint: game plot 572, OpenStreetMap way 891302809 ("Brentwood Ambulance
  Station", emergency=ambulance_station), in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 338 m²: an irregular chevron-shaped
  outline about 33 x 29 m. The model builds the outline as a brick prism with a
  flat stepped roof, a white fascia band, shutter bays and windows on the
  south-east elevation, sparser windows elsewhere, and a concrete yard apron
  around the building.
- Estimates: window and door positions on the elevations hidden by trees, the
  exact number of shutter bays (two are visible), and the roof plant.
