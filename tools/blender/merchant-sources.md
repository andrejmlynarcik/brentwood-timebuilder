# The Merchant, 125-127 High Street, Brentwood

Model: `public/models/merchant.glb` (meshopt-compressed, 2,024 triangles, 26 KB).
Built by `tools/blender/build_merchant.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference photo

- [High Street, Brentwood](https://commons.wikimedia.org/wiki/File:High_Street,_Brentwood_-_geograph.org.uk_-_957099.jpg)
  by Martin Addison (Geograph 957099), CC BY-SA 2.0 — the same photograph used for
  The Swan model. This building stands immediately west of The Swan (they share a
  party wall in OpenStreetMap ways 1059891477 and 1059891478) and appears at the
  left edge of Addison's photograph.

What the photo gives (and the model follows):

- A three-storey stone-clad block with large white-framed windows on both upper
  floors, separated by vertical red-brown panels.
- A flat parapet roof with a stone coping.
- A timber-framed ground-floor shopfront (dark wood doors and glazing bars) under
  a plain white fascia band at street level.

## Footprint and guesses

- Footprint: game plot 615, OpenStreetMap way 1059891477 (`amenity=pub`, 125-127
  High Street), in `public/data/brentwood.json` (OpenStreetMap contributors, ODbL),
  about 272 m²: a pentagon about 21 x 21 m whose eastern edge is the shared party
  wall with The Swan. The model builds the outline as a rendered prism (eaves
  about 8.8 m) with a flat roof, parapet and plant boxes.
- Estimates: the current tenant's signage (the fascia is left blank, as the shop
  shown in the 2008 photograph has since changed), the exact window spacing on the
  upper floors (counted from the photograph's left edge), and the side and rear
  elevations, which are not visible in the photograph.
