# Coptfold Road Multi-Storey Car Park, Brentwood

Model: `public/models/coptfoldcarpark.glb` (meshopt-compressed, 1,054 triangles, 18 KB).
Built by `tools/blender/build_mscp.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from Coptfold Road to the west) was used as a modelling
reference only and is not redistributed; no photo credit is registered. The
imagery is recent (post-2015).

What it shows (and the model follows):

- A four-deck red-brick multi-storey car park (about 10.8 m to the top deck).
- Broad brick spandrel bands between the decks, with dark open-deck slots and
  pale concrete slab edges at each level.
- A darker ground floor, and a railing round the open top deck.

## Footprint and guesses

- Footprint: game plot 194, OpenStreetMap way 149534355 ("Coptfold Road
  Multi-Storey Car Park", building=parking), in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 2,044 m²: an irregular outline about
  52 x 69 m, long north-south. The model builds the outline as a brick prism
  with dark slot bands and concrete slab edges on every elevation, a darker
  ground floor on the long sides, a vehicle entrance with a plain barrier panel
  at the southern end, stair cores at the north corners, and an asphalt top
  deck with a railing band.
- Estimates: the exact entrance position and barrier layout at the southern
  end, the stair cores (added at the north corners), and parked cars (game
  street furniture, not modelled).
