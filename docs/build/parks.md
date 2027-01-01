# Brentwood-area parks (first batch)

Hand-built park models for the named parks of Brentwood borough and the country parks around it,
following the rule that parks are drawn **only from Street View pictures and the mapped land**
(OpenStreetMap / the game's own tile outlines) — no invented features, and no Google or Mapillary
imagery saved, copied or shipped.

## How they are built

- `tools/blender/brentwood/parks.py` draws every park GLB (`park_<plot id>.glb`) anchored at its
  park plot's centre (`c`), on the real plot outline.
- `tools/blender/brentwood/parks_osm.py` holds the OSM-mapped features inside those plots,
  rounded to about a metre (ODbL): footpaths, tracks and service roads; football/soccer pitches,
  the bowls green, basketball court and skate park; playgrounds; car parks; ponds; woodland; fences
  and hedges; the Thorndon visitor centre, its toilets, the Gruffalo Trail area and the South Weald
  cricket pavilion.
- Each GLB is compressed with `gltf-transform optimize --compress meshopt` into
  `public/models/park_<plot id>.glb`, registered by `tools/blender/brentwood/register_parks.py`
  in `src/game/glbModels.ts` (keyed `#<plot id>`, anchored at the plot centre), and checked by
  `src/game/parks.test.ts`.
- What the Street View pictures show is used for the look of the things that are visible; where a
  park interior is not visible from any public road the equipment/layout follows the mapped
  features and nothing extra is added.

## Street View references (viewed January 2027, reference only)

- **Thorndon Country Park visitor centre and car park** — panoramas at 51.59923, 0.31984 and
  51.59951, 0.31980. The centre is a dark red-brown timber barn with a steep grey pitched roof,
  a gabled front carrying a colourful mural band, a gable window over glazed doors and timber notice
  boards on posts out front; the large tarmac car park in front is painted with yellow bay letters,
  arrows and blue accessibility signs, ringed by tall pines and oaks.
- **Warley Playing Fields playground and car park** — 51.60263, 0.29844 and 51.60499, 0.29978.
  The playground stands behind a low dark hoop-top railing along Warley Hill, with blue and yellow
  climbing frames, swings and springers under trees; the car park is bayed tarmac with metal railings,
  hedges and thuja conifers.
- **Warley Gap** — 51.59652, 0.29938. A narrow lane winding through dense beech/oak woodland with
  leaf litter and warning signs (the wooded parcels at Warley Gap and Little Warley Common are
  scattered with broadleaf trees and a few conifers).
- **Little Warley Common** — Bird Lane / Warley Gap at 51.59038, 0.29993. Tree-lined lane, wooden
  post-and-rail fencing and a blue community-forest sign.
- **South Weald Cricket Club** — Sandpit Lane at 51.62863, 0.27911. Lane beside the ground with a
  hedgerow, mature oaks and the ground's fence and gate; the pavilion itself is not visible from the
  lane.
- **King George's Playing Fields** — public roads around the fields: King George Close
  (51.58555, 0.16731, railings, trees and the green boundary fence), Beaufort Close
  (51.58418, 0.16374) and Susan Close (51.58469, 0.16453). The fields are enclosed behind the
  retail park and houses, so their interior is modelled from the mapped features: two playgrounds,
  the skate park, basketball court, bowls green, ten football/soccer pitches, paths, the car park
  and boundary fences.

No Street View or Mapillary image is stored in the repository; only the GLB geometry is kept.

## What was built

| Park | Plots | Model contents |
| --- | --- | --- |
| North Thorndon Country Park | 27932, 29749, 29759, 29768, 30718, 30721, 30735, 30737, 30739, 30749, 31303, 31307, 31321, 31324, 31336, 31355, 32819, 32841, 32857, 32858, 32872, 32874, 32891, 34732, 34746 | 31321: timber visitor centre with gable mural/glazing and notice boards, WC block, car park with bay lines and kerb, two ponds with pale rims, 25 paths/tracks, fences, hedges, the Gruffalo Trail timber archway, carved posts and sign. 29759/29768/31303/30735/29749/30718/30721/30737/30739/30749/31307: mapped paths, woods and pond (29768), trees over the wooded parcels. Other Thorndon parcels get woodland tree cover. |
| King George's Playing Fields | 60373, 56978 | 60373: both playgrounds (bark safety surface, timber edging, swings, slide unit, springers, climber, roundabout), skate park bowls and rail, basketball court with markings and hoop, bowls green, ten striped football/soccer pitches with lines, centre circles, boxes and goals, car park with bay lines, mapped paths, boundary fences. 56978: its two mapped paths. |
| South Weald Cricket Club | 23796 | Cricket pavilion on its mapped footprint: cream walls, green-painted veranda posts and fascia, grey pitched roof, `SOUTH WEALD CRICKET CLUB` board. |
| Warley Playing Fields | 27931, 28070 | 27931: six striped pitches, playground with swings/slide/springers and bark surface, woodland tree scatter and mapped path. 28070: four mapped paths. |
| Little Warley Common & Warley Gap | 27800, 27822, 27827, 27846, 29698 | Mapped paths, wooded areas, tree scatter. |
| Warley Hall Wood | 115472, 115487, 116654, 116656 | Mapped wood polygons and tree cover over the wooded parcels. |
| Brentwood Acres Park | 29755 | Small fenced-in bark playground with swing bay, slide, springer and timber edging. |

Plots left without a park GLB in this pass: slivers and parcels with no mapped feature to draw
(56565, 27941, 29771, 24754, 24180, 24208, 23801, 116632, the Old Thorndon Pastures and the
remaining unnamed recreation plots) — the game keeps drawing their green ground outline.

## Checks

- `python -m py_compile tools/blender/brentwood/parks.py` clean.
- All park GLBs meshopt-compressed; sizes stay well under the 1.2 MB test limit.
- `src/game/parks.test.ts` checks registry entries, files, anchors at plot centres, compression
  presence/size and that no image files are stored with the park builders.
