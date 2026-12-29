# East-district drive-thru fast food — Nivy, Ružinov

Built in December 2026. Each drive-thru is listed by plot id in
`src/game/bratislava/places.ts` (`BRATISLAVA_DRIVES`) and in
`src/game/food.ts`. The model is drawn by `tools/blender/food/build_food.py`
from the plot outline: a pay/collect window beside the lane, a menu board, a
height bar and a tall sign, all by name and colour, never a logo.

## Drive-thrus

| Plot | Brand | Name | Place | Model |
|------|-------|------|-------|-------|
| 1041961 | McDonald's | McDonald's Avion | Ružinov | `ft_1041961.glb` |

## How it works in the game

- `src/game/food.ts` marks plot 1041961 as `drive: true` and names it
  `McDonald's Avion` as the tile loads.
- `tools/blender/food/build_food.py` draws the restaurant from the outline,
  puts the hand-out windows on the wall beside the lane the map has round it,
  and adds the menu board and height bar clear of the lane.
- After adding one: check the chain's own page says this branch has a drive-thru,
  list it in `places.ts` and `sites.json`, build the model, register it, then
  run `bun tools/osm/{index,search,lamps,carparks}.ts`.

## Sources

- Plot outline from Overture Maps / the map data.
- Drive-thru lane checked against McDonald's Slovakia's own restaurant list
  (December 2026). Branches without a lane, inside shopping centres, or closed
  are left out.

## Guesses

- The exact position of the pay window and menu board along the lane is guessed
  from the outline; both sit beside the lane the map draws.
