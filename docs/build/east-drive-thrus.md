# East-district drive-thru fast food — Nivy, Ružinov

Built in December 2026. Each drive-thru is listed by plot id in
`src/game/bratislava/places.ts` (`BRATISLAVA_DRIVES`) and in
`src/game/food.ts`, which marks the plot `drive: true`, names it, and gives it
the drive-thru trade. Brands are shown by name and colour, never by a drawn
logo.

## Drive-thrus

| Plot | Brand | Name | Place | Model | Tris | Height |
|------|-------|------|-------|-------|------|--------|
| 1041961 | McDonald's | McDonald's Avion | Ružinov | `ba_1041961.glb` | 2,115 | 7.91 m |

## How it is drawn

Brentwood's drive-thrus are drawn by `tools/blender/food/build_food.py` from
`tools/blender/food/sites.json`. The Bratislava branch is not: it is built by
`tools/blender/bratislava/east.py` (`build_mcd()`), the same script as the
eight east landmarks, using the plot's real outline. `build_food.py` is not
run for this branch; its entry in `tools/blender/food/sites.json` is left over
from the first draft and has no effect on the Bratislava model.

The model (`public/models/ba_1041961.glb`, raw export compressed with
`gltf-transform optimize --compress meshopt`) is registered in
`src/game/bratislava/models.ts` as `#1041961` and is drawn through
`GLB_MODELS` instead of the generic building. Its details:

- **Body** — red-brown brick walls 4.55 m high on the real plot outline, a dark
  plinth and a charcoal sill band, as in the street photos of this branch.
- **Roof** — a dark slate-coloured sloped band from the eave up to a flat top
  (eave at 4.55 m, top at 6.3 m), with two grey HVAC units on the flat part.
  White "McDonald's" letters stand on the roof edge facing the customer side
  and the drive-thru lane.
- **Drive-thru side (south-west)** — two hand-out bays projecting from the
  wall, each with a slide-up glazed window, a dark ledge and steel trim, three
  plain windows, white "DRIVE-THRU" and a small "McDonald's" wordmark on the
  brick.
- **Customer side (north-east)** — a glazed shopfront and a projecting glass
  vestibule with mullions and doors, under a dark canopy with a steel front
  edge.
- **Ends** — a shop window on the south-east end; a window, service door and
  yellow bollards on the north-west end.
- **Forecourt signs** — a tall double-sided pylon sign north-west of the
  building at local (−25.2, 13.0) m: red top panel with "McDonald's", yellow
  band with "DRIVE-THRU" in charcoal, and two charcoal menu strips on the
  lower panel. Two low double-sided menu boards stand beside the lane at
  (−14.7, 0.4) m and (−5.8, −12.9) m, each on two posts with a dark menu face
  and a yellow header.

## How it works in the game

- `src/game/food.ts` marks plot 1041961 as `drive: true` and names it
  `McDonald's Avion` as the tile loads.
- `tools/blender/bratislava/east.py` builds the restaurant from the outline;
  the mapped lane on the south-west side was used only to check that the
  pylon and menu boards stay clear of traffic.
- After changing the model: export and compress it, run `register.py`, then
  rerun `bun tools/osm/{index,search,lamps,hidden,forecourts,carparks}.ts`
  with `CITY=bratislava`, because lamps, hidden spots, forecourt cars and car
  park bays all keep clear of GLB footprints.

## Sources

- Plot outline and height from Overture Maps / the map data (via the
  Bratislava tiles); the drive-thru lane is the mapped service lane on the
  south-west side of the plot.
- Drive-thru checked against McDonald's Slovakia's own restaurant list
  (December 2026). Branches without a lane, inside shopping centres, or closed
  are left out.
- Reference photos: the Avion plaza photo by jose1711 via Mapillary (30 July
  2018) and the Avion map data; no close-up free photo of this branch was used.

## Guesses

- The exact positions of the two hand-out bays along the south-west wall, and
  of the pylon and menu boards, are estimated. The chosen spots were checked
  against the mapped lane: each board is about 3.0 m from the lane centre and
  at least 1.8 m from its edge, and the boards and pylon sit about 5.0–5.2 m
  from the south-west wall so that cars on the lane stay clear.
- The "DRIVE-THRU" fascia lettering, the two menu boards, the pylon layout and
  the two roof units are guesses from typical McDonald's drive-thru layouts
  and the plot, not measured from this branch.
