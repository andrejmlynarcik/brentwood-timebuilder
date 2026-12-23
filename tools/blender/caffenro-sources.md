# Caffè Nero, High Street, Brentwood

Model: `public/models/caffenro.glb` (meshopt-compressed, 2,488 triangles, 32 KB).
Built by `tools/blender/build_caffenro.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street) was used as a modelling reference
only and is not redistributed; no photo credit is registered. The imagery is
recent (post-2015) and close enough to show the cafe corner clearly.

What the reference shows and the model follows:

- A three-storey red-brick corner building with a flat roof behind a brick
  parapet.
- Ground floor: a white-painted cafe frontage wrapping the street corner, with
  white corner pilasters, a white cornice band and base course, a deep navy
  fascia panel (left blank here, lettering omitted for a later signage pass) and
  dark-framed glazing with an entrance on each face.
- Two upper storeys of white sash windows with white sills and brick lintels in
  the red brickwork.
- The adjacent white modern block (Marks & Spencer) and the side lane to the
  west are not part of this plot.

## Footprint and guesses

- Footprint: game plot 1029, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 67 m²: a roughly quadrilateral
  corner plot about 6.9 m wide on the High Street frontage and 9.9 m deep along
  the western return.
- The game data gives the block a height of 9 m, so the model has three storeys
  and a parapet around 9.1 m.
- Estimates: the exact glazing divisions and door positions on the two faces,
  the upper window count on the side return, and the east flank and rear
  elevations.
