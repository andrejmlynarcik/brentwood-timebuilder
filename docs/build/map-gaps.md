# Filling the gaps in Bratislava's map

Built in December 2026. The Bratislava map had **533 tiles of the 899 squares** in its grid
(`first [-11, 0]`, `last [19, 28]`): big beige gaps remained in the western hills and the
neighbouring villages (Devínska Nová Ves, Záhorská Bystrica, Lamač), around Rača, Vajnory and
the north-east, and in the south-west across the Morava and Danube. The cause was in
`tools/osm/tiles.py`: for Bratislava a cell was written only if the union of the seven city
district polygons covered its centre or more than 30 % of it (or it was in `city.also`), so land
outside those districts and in the hills was left out even though the Overture extract already
held its roads, water, green space and buildings.

`tools/osm/tiles.py` now writes **every cell in the Bratislava grid** (`if SLOVAK or ...`). The
existing Brentwood logic is untouched. The same wide Overture extract
(`RELEASE 2026-12-16.0`, bbox 16.970–17.181 E, 48.075–48.210 N) was used, so all gaps are filled
from real Overture data, not invented land. Existing plot ids are kept by the script's centroid
matching: **58,114 ids kept, next id 1,074,781**.

## Rebuild

Run with `CITY=bratislava` on the wide extract (`<src>`):

```sh
python tools/osm/tiles.py <src>          # 899 tiles, 24.3 MB, 74,778 plots
bun tools/osm/index.ts
python tools/osm/network.py <src>        # 46 bus lines, 802 stops
bun tools/osm/drives.ts
python tools/osm/bratislava/bridges.py <src>
python tools/osm/flyovers.py <src>
bun tools/osm/lamps.ts                   # 24,466 lamps
bun tools/osm/hidden.ts                  # 1,387 hidden-house spots
bun tools/osm/forecourts.ts
bun tools/osm/carparks.ts
bun tools/osm/search.ts
```

The previous map had 533 tiles and 58,114 plots; the filled grid has **899 tiles, 74,778 plots**
(16,664 new plots, mostly small buildings, garages, gardens and park pieces in the surrounding
municipalities and hills). 192 of the new tiles are outside the seven districts and get the
generic Bratislava look from `slovak.py` (villas in the hills and villages, plain blocks for
larger buildings). The `area` names of the new tiles come from Overture places and the existing
`slovak.AREAS` centres; they are used in the map and search.

Tests: `bratislava.test.ts` now checks that every square of `CITY.grid` for Bratislava
(`first [-11, 0]` to `last [19, 28]`) has a tile file, in addition to the existing checks of
ids, plots and reachable land.

Guesses and notes:

- The grid edge cells reach slightly outside the Overture download bbox in a few corners; those
  cells contain whatever roads/plots the extract has and otherwise just their green base.
- New areas outside Bratislava's seven districts keep the generic Slovak look from
  `tools/osm/slovak.py`, not a hand-picked district look; this was a map-fill change, not a new
  district expansion.
- Rebuilding the network from the now complete tiles added missing roads in the neighbour
  villages; the bus line list came out as 46 lines and 802 stops (the earlier west list had 45
  lines and 739 stops). One of the gained routes is the short DPB line 36 (Strmé vrchy - OC Bory,
  2 buses); `src/game/bratislava/fleet.ts` gives it the common 12 m/articulated buses pending its
  own daily records.
- Replanning 4,908 car parks over the larger map moved the pre-existing reserved bay in front of
  Strečnianska 18 by about 6.4 m east (row 3 of tile 8_5); the Yaris Cross in `parked.ts` and
  `reservedBays.test.ts` used its new centre 17.102669, 48.104488; after the 31 December 2026
  model batches replanned the car parks it returned to 17.102755, 48.104484, and those two files
  were set back to that centre.


## Platforms drawn on roads removed (January 2027)
Some London Underground and other station platforms are mapped at street level in OpenStreetMap on top of drivable roads (Oxford Circus, Victoria, Euston, Tottenham Court Road and many others). The street layer drew them as raised blocks on the carriageway. Platforms whose outline meets a drivable street (road class 0-2) are now left out: the generator `tools/osm/tiles.py` skips them, the tile files were cleaned (250 London, 3 Brentwood-tile and 3 Bratislava-tile platforms removed) and `streetLayer.ts` filters them again at runtime. Derived data rerun: Brentwood 37,635 lamps; London 75,628 lamps, 1,361 hidden spots, 39,999 car park bays in 2,834 of 3,030 car parks; Bratislava 24,462 lamps, 93,611 bays in 4,574 of 4,908 car parks, reserved Yaris bay at [17.102669, 48.104488] (updated in `parked.ts` and `reservedBays.test.ts`).
