# The Swan, 123 High Street, Brentwood

Model: `public/models/swan.glb` (meshopt-compressed, 5,939 triangles, 69 KB).
Built by `tools/blender/build_swan.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference photo

- [High Street, Brentwood](https://commons.wikimedia.org/wiki/File:High_Street,_Brentwood_-_geograph.org.uk_-_957099.jpg)
  by Martin Addison, CC BY-SA 2.0 (Geograph 957099). This is the photo the game
  already shows in the landmark card (`src/game/media.ts`).

What the photo gives (and the model follows):

- A two-storey red brick pub on the north side of the High Street, with a taller
  modern block immediately to its left (west) and a low two-storey brick parade to
  its right (east).
- A corner entrance at the west end under a small maroon fascia reading "SWAN", with
  an upper sash window above it and a taller stone quoin/pilaster separating it from
  the main frontage.
- On the main frontage: two wide arched ground-floor windows with deep maroon frames
  and white stone arches and surrounds; a maroon fascia reading "THE SWAN" in white
  capitals; two wide upper sash windows with maroon frames and white stone surrounds
  and pilasters.
- Five hanging baskets with pink and white flowers, black wall lanterns, downpipes,
  and a projecting black bracket sign carrying a white swan silhouette.
- A red clay tile roof behind a white stone cornice and brick parapet, with a central
  shaped and stone-coped gable, a brick chimney stack with pale band and terracotta
  pots at the west end, a second stack to the east, and a TV aerial on the ridge.

## Footprint and guesses

- Footprint: the OSM plot in `public/data/brentwood.json` (OpenStreetMap contributors,
  ODbL), about 11.0 m along the High Street frontage by 16.85 m deep. The game plot is
  slightly jogged at the front-left corner; the model follows it directly.
- The plot outline does not record the angled corner splay in the photo, so the west
  bay (door, "SWAN" fascia and upper window) is modelled flat on the frontage line.
- The single photo does not show the rear elevation or the full depth of the roof.
  The side and rear elevations (sash windows, service doors and hipped tile roof) and
  the exact chimney and roof heights are estimated from the visible front and the
  surrounding buildings.
- "THE SWAN" and "SWAN" are built from block letters; the swan sign is a simplified
  silhouette, not a traced logo.
