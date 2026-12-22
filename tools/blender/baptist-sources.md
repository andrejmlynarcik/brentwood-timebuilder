# Brentwood Baptist Church, Library Hill, Brentwood

Model: `public/models/baptistchurch.glb` (meshopt-compressed, 1,794 triangles, 22 KB).
Built by `tools/blender/build_baptist.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery on Library Hill (accessed December 2026 via the
Street View thumbnail service) was used as a modelling reference only and is not
redistributed; no photo credit is registered. The imagery is recent (post-2015).

What it shows (and the model follows):

- A two-storey red-brick church hall behind a tall dark brick boundary wall with a
  stone coping and buttresses, seen from Library Hill.
- White sash windows on the upper floor of the frontage and a small barred
  ground-floor window.
- A projecting red-brick porch with a round arch band and dark pointed doorway
  partway along the frontage.
- A slate pitched roof (modelled as three stepped inset tiers) with a brick
  chimney stack and pot at the north end.

## Footprint and guesses

- Footprint: game plot 215, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 316 m²: an irregular outline about
  24 x 29 m. The model builds the outline as a brick prism (eaves about 6.8 m)
  with the stepped slate roof, and a boundary wall (about 2.2 m high with stone
  coping) along the Library Hill frontage edges, offset outward from the plot line.
- Estimates: window spacing on the side and rear elevations, the exact porch
  position (placed partway along the frontage from the Street View), and the roof
  form (stepped tiers approximating the pitched slate roof seen over the wall).
