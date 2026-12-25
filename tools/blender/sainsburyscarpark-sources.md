# Sainsbury's Customer Parking, 51 William Hunter Way, Brentwood (plot 386)

Model: `public/models/sainsburyscarpark.glb` (meshopt-compressed, about 501 KB,
46,854 triangles, one root node `SainsburysCarpark`). Built by
`tools/blender/build_sainsburyscarpark.py` in Blender with the shared
`lowpoly.py` `Model` helpers, exported as GLB and run through
`gltf-transform optimize --compress meshopt --join false --flatten false
--palette false` (glTF-Transform 4.5.1). It is registered in
`src/game/glbModels.ts` as "Sainsbury's Customer Parking" and has no
interactive geometry (no interior node, no clickable portals).

## Reference

The following were used as modelling reference only and are not redistributed;
no photo credit is registered.

- Current Google satellite imagery (z20 tiles, accessed December 2026) of the
  east lot, south lot and south-east lobe, viewed through annotated east/north
  and rotated site-frame (s, t) crops to read bay spacing, hatch bands, aisle
  arrows, crossings, trolley shelters, lamps and the parked cars.
- Esri World Imagery aerial of the same area (older foliage, same layout) as a
  cross-check.
- OpenStreetMap way 1107018762, name "Sainsbury's Customer Parking", supplied
  the plot outline and centroid (51.622127, 0.303666); the model uses the game's
  plot 386 polygon as the base ground.

All lettering and logos are omitted: the sign totems and bay signs are blank
brand-coloured panels (orange, blue and white), and the store is left to the
separate Sainsbury's model.

## Frame and placement

The car park is built in the same rotated 30-degree site frame as the
Sainsbury's superstore (`build_sainsburys.py`): metres in (s, t), +s running
ENE along the long axis of the store, +t running NNW. Local (0, 0) is the
store's plot centre and the model anchor is the centroid of plot 386, so the
frame origin sits at east -76.715 m, north +15.473 m from the anchor (the
centroid is at s = 58.70, t = -51.76 in store coordinates). Ground is z = 0 and
the tarmac top is z = 0.07 m.

The OSM outline is the base ground polygon, with the north-east edge replaced
by the visible physical boundary line from (79.4, 19.5) to (92.9, -44.7) (the
OSM line runs about 2-3 m west of the fence at the north end) and a short
extension east of the OSM line under the walkway canopy. The store's east wall
is at s ~ 53.8 and its south frontage at t ~ -45.3; both come from the
Sainsbury's model, so the tarmac on this model simply runs up to them.

## What the model contains (all in store-frame s, t metres)

- **East lot** (s 53.8..93, t -45..19.5): bay row along the store wall with
  mouths at s = 56.2, 2.4 m bays running from t = 9.1 down to -41.3; the
  zigzag cross-hatch band between wall and mouths; the glass-roofed trolley
  shelter at s 58.2..60.9, t 14.2..19.2 with nested blue trolleys; five bays
  along the north fence (t 13.6..19.35) and the small hatched corner beside
  them; the central back-to-back block s 67.9..77.75, t -4.35..-42.75 (2.4 m
  rows, shared back line at s = 72.85, west bays facing the west aisle, east
  bays facing the east aisle); the cross-hatched spine widening down-right of
  it and the hatched kite/arrowhead at its top; the painted dashed turning
  circle centred (69.3, 8.0), radii 6.0 m and 3.0 m; lane arrows; the angled
  bay row along the boundary line B with bay dividers at about +17 degrees from
  +s, 4.8 m deep, 2.4 m wide along the boundary; and the east-west road band
  at t -45.25..-43.85 with two zebra crossings (s 61.8..67.3 and
  80.7..85.25) and hatched panels either side.
- **South lot** (s -1.7..53.8, t -45.3..-79.6): hatched pedestrian band
  along the store frontage (open at the crossing); a single row of bays
  against the frontage (mouths t = -46.65, heads t = -51.4, 2.3 m bays) with a
  zebra crossing at s 26.15..29.05 running from the frontage across the bay
  row, aisle and into the central block; the back-to-back central block
  t -56.4..-68.1 with cross-hatched top and bottom bands, cross-hatched west
  and east end caps and a cross-hatched walk-through band at s 26.0..29.2,
  divided into west and east bay fields by that band, shared double centre
  line at t = -62.2/-62.4; a glass-roofed trolley shelter on the block at
  (47.3, -64.6); aisle arrows in the two drive aisles (t ~ -53.7 and -70.8);
  and the bottom row of bays behind a kerb, hedge and railing (mouths
  t = -73.0, heads t = -78.05, 2.42 m bays).
- **South-east lobe** (s 47..101, t -45..-101): the block rows continue south
  from below the long glass trolley shelter at (73.0, -47.3) as a back-to-back
  block s 67.4..77.3 with a cross-hatched spine s 77.4..79.25 on its east
  side; aisle 2 (s 79.4..85.15) with dashed centre line and up/down arrows;
  the east bay column s 85.15..90.0 facing a raised pavement (s 90.2..94.0)
  and the long glazed barrel-vault walkway canopy on paired steel columns
  (roof s 95.5..101.2, t -45.0..-95.8, eave 3.35 m, ridge 4.2 m) with a low
  hedge planter strip between pavement and canopy; the cross-hatched bottom
  band t -93.9..-96.2 closing the rows; the west group of bays at the south
  lot's east end (s 47.5..59.5): two double rows of bays pointing +/-t with
  cross-hatched top, mid and east bands, and a lower single row; aisle 1
  arrows and dashed centre lines; the grass embankment with hedge and trees
  along the bottom edge.
- **Boundaries and furniture**: grass verge with trees along the north fence
  (behind a dark steel railing) and on the north-east verge outside the
  boundary fence; railings along the north and north-east boundaries and the
  east footway; steel lamp columns along the fence, frontage band, south kerb,
  walkway and embankment; bollards at the walkway kerb and crossing ends;
  blank blue/orange totems and small blue bay signs; hedges, bushes and low
  trees; 99 parked and standing low-poly cars in white, silver, grey, black,
  blue, red and cream.

## Simplifications and guesses

- Bay counts, hatch patterns and car colours are read from the aerial imagery
  at a level of accuracy of roughly half a metre; exact stall counts vary by
  one or two where foliage, shadows or image resolution made the lines
  ambiguous.
- The diagonal spine and a few oddly shaped bays in the east lot were simplified
  to straight rectangular rows with a widening spine; the south-east lobe rows
  start just south of the long trolley shelter.
- The small trolley shelter bay at the far south-west corner of the store
  frontage lies mostly outside plot 386 (it belongs with the store forecourt)
  and is not modelled here.
- Parked cars are generic low-poly shapes (a saloon and a taller variant) with
  colours chosen to match the aerial image; no registrations or badges.
- Building heights, wall / kerb details, exact tree species and individual
  trolley counts are approximations chosen to read correctly at game zoom.
