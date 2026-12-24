# Royal Mail delivery office, St Thomas Road, Brentwood

Model: `public/models/royalmaildelivery.glb` (meshopt-compressed, 5,412 triangles,
61 KB). Built by `tools/blender/build_royalmaildelivery.py` in Blender 5.1 with
the shared `lowpoly.py` helpers, exported as GLB and run through
`gltf-transform optimize --compress meshopt` (glTF-Transform 4.5.1).

## Reference

Current Google Street View imagery (©2026, accessed December 2026 via the Street
View thumbnail service, from St Thomas Road and 55 Alfred Road) was used as a
modelling reference only and is not redistributed; no photo credit is
registered. Panos read: 22 St Thomas Rd, 13 St Thomas Rd, 26 St Thomas Rd and
55 Alfred Rd. A 360 indoor sphere at Balgores (black) and the church views were
not used for the building.

What the reference shows and the model follows:

- The delivery office is a tall single-storey red-brick depot on the south side
  of the High Street sorting-office site, set between St Thomas Road (east) and
  the service yards off Alfred Road (west). It has a flat roof behind a brick
  parapet with a grey concrete coping, about 6 m high.
- East frontage onto St Thomas Road / the churchyard: two end bays with tall
  white multi-pane windows (two lights, deep glazing grid, shallow brick arches
  and pale stone sills). The south end bay has two small square cream louvre
  vents stacked beside the window.
- Between the end bays, a central entrance bay under a projecting pale concrete
  band: a red door with cream surround, blank pale notice sheet, small blue
  door plate and steel push plate; an air grille and a blue circular Delivery
  Office roundel above; two galvanised access rails flanking the door; and
  three white-framed windows with projecting top lights.
- A black downpipe at the north-east corner and another near the south corner.
- The other sides (south yard, west service yard, north High Street yard) are
  service elevations: shallow brick pilasters, a high row of small multi-pane
  windows, roller-shutter loading doors, grey service doors with copings, a
  large louvre grille, blank white and red notice boards and black downpipes.
  The long brick hall with high small windows seen through the Alfred Road
  yard gates matches this treatment.
- Signage: all lettering and logos are omitted for a later signage pass — the
  door notice, notice boards and roundel are blank, and the roundel is a plain
  blue disc with white rings.

## Footprint and guesses

- Footprint: OSM way 1144103086 (name "Royal Mail", amenity post_depot,
  building yes; OpenStreetMap contributors, ODbL), which is game plot 634 in
  `public/data/brentwood.json`: 547 m², a 31.7 m by 17.4 m parallelogram. The
  model uses the plot outline directly, with the origin at the plot centre
  (51.619884, 0.303907).
- The game data lists a height of 11 m; the Street View imagery clearly shows
  a single-storey hall about 6 m to the parapet, so the model follows the
  reference (parapet 5.86 m, coping 6.02 m, rooftop plant to 6.72 m).
- Estimates: the south, west and north elevations and the roof plant are not
  visible in full in the reference (the east frontage is seen clearly) and are
  estimated in matching red brick with high windows, loading doors and blank
  notice boards; the exact window grid, door furniture and brick colour are
  approximate.
