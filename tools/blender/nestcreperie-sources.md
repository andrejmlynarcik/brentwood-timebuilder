# Nest Crêperie, High Street, Brentwood

Model: `public/models/nestcreperie.glb` (meshopt-compressed, 4,897 triangles, 59 KB).
Built by `tools/blender/build_nestcreperie.py` in Blender 5.1 with the shared
`lowpoly.py` helpers, exported as GLB and run through `gltf-transform optimize
--compress meshopt` (glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from the High Street and from the New Road corner) was
used as a modelling reference only and is not redistributed; no photo credit is
registered. The imagery is recent (post-2015) and close enough to show the house
clearly.

What the reference shows and the model follows:

- A two-storey red-brick Georgian house at the corner of New Road and the High
  Street, with a brown/terracotta tiled hipped roof, two white two-light dormers
  and a brick chimney, behind a low brick parapet with grey stone coping.
- A pale grey/cream dentil cornice band at first-floor lintel level returns round
  the corners and projects over the bay.
- High Street front (facing north-north-east): a canted white-painted timber bay
  at the east end with small-pane windows on both floors and brick panels above
  and below; two white six-over-six sash windows on the first floor; on the
  ground floor a small white three-by-three casement under a segmental brick
  arch, a dark-green front door in a white classical doorcase with pilasters,
  entablature and triangular pediment, and a wide white three-light casement at
  the west end under a white timber canopy. A black iron wall-tie bracket sits
  between the bay and the first-floor sashes. The cream stone plinth has a cellar
  vent grille.
- New Road side (facing west-south-west): red brick over a cream plinth; near
  the north corner a white two-light casement below a dark enamel street-name
  plate (left blank here, lettering omitted for a later signage pass); a tall
  blocked former opening with a brick arch head and stone sill; farther south a
  blind arched recess with brick voussoirs, stone springers and keystone, and a
  white two-light first-floor casement above it.
- There is no shop fascia on this house, so no brand lettering is modelled.
- Street furniture in the reference (black bin, lamp post with hanging basket)
  and the chapel yard railings at the south end are not part of the building
  model.

## Footprint and guesses

- Footprint: game plot 202, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 63 m²: a quadrilateral plot about
  9.4 m wide on the High Street frontage, 9.5 m along the chapel-yard side and
  about 6.6–6.7 m deep at the ends.
- The game data gives the building a height of 9 m, so the model's eaves are at
  6.0 m with the parapet to 6.1 m and the ridge and chimney pots reaching about
  9.6 m.
- Estimates: the rear (south, chapel-yard) and east (Baytree Centre plaza)
  elevations, which are not visible in the reference, are given matching white
  casements and sashes in the same brick; the exact glazing divisions of the
  dormers and the upper floor of the bay, and the precise depth of the bay and
  the rear roof overhang, are approximate.
