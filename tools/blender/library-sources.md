# Brentwood Library, Library Hill, Brentwood

Model: `public/models/library.glb` (meshopt-compressed, 3,630 triangles, 42 KB).
Built by `tools/blender/build_library.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

A current Brentwood Connected directory photograph of the library
(brentwoodconnected.co.uk/brentwood-library, uploaded 2024) was used as a modelling
reference only and is not redistributed; no photo credit is registered because that
photograph is not freely licensed. The reference is recent (post-2015).

What the photograph shows (and the model follows):

- A yellow stock-brick library building of three floors plus an attic band under a
  dark pitched slate roof with wide eaves.
- Horizontal strip windows with white frames on each floor of the south-eastern
  frontage, a dark brick plinth, and a recessed entrance with steps at ground level.
- A lower wing to the east and a plain brick side elevation to the west.

## Footprint and guesses

- Footprint: game plot 184, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 1,117 m²: an irregular outline about
  48 x 42 m. The model builds the outline as one stock-brick prism (eaves about
  9.6 m) with a stepped slate roof approximating its hip and ridge, grey plant
  boxes on the roof, strip windows on the south-eastern frontage and side/rear
  elevations, and a concrete apron in front of the entrance. A grass slab follows
  the plot outline.
- Estimates: the exact window spacing (from a low-resolution photograph), the rear
  elevation, and the roof form (modelled as three stepped inset tiers).
