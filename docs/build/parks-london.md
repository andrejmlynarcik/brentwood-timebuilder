# Other councils' parks and the top five London parks (second parks batch)

This batch extends the Brentwood-area park models with **one GLB per named multi-plot park**,
anchored at the park's main (largest) plot centre: 13 parks of the other councils inside the
Brentwood-area tiles, and the top five London parks inside the available London tiles.

Everything is drawn by the same generator (`tools/blender/brentwood/parks.py`, now refactored into
`draw_features` / `draw_park` / `draw_group`) from the real park plot outlines, the OSM-mapped
features inside them (`tools/blender/brentwood/parks_groups.py`, ODbL, ~1 m) and the Street View
pictures of the parks (reference only — no imagery saved or shipped).

## How they are built and registered

- `parks_groups.py` holds `GROUPS` (park name, city, main plot, every plot of the park, sign,
  path surface) and `OSM_GROUPS` (mapped paths, pitches, playgrounds, car parks, water, woods,
  fences/hedges/walls, named buildings, trees).
- `blender -b --python tools/blender/brentwood/parks.py -- <raw> GROUPS` builds all 18 group GLBs.
  Brentwood-council-area parks become `park_<main>.glb`; London parks become `lo_park_<main>.glb`.
  Each is compressed with `gltf-transform optimize --compress meshopt`.
- `python tools/blender/brentwood/register_parks.py` registers all `park_*.glb` in
  `src/game/glbModels.ts` (now 55 park entries: 42 single-plot + 13 council parks) and writes
  `GLB_PLOT_ALIASES` so every other plot of a group park is aliased to its main plot (173 aliases
  for 18 parks, plus the existing 8-10 Moorgate alias). The park GLB is therefore shown when any
  part of the park is built.
- `python tools/blender/london/register.py` gained a block for `lo_park_*.glb` and now registers
  them in `src/game/london/models.ts` keyed `#<main plot>` (373 models, was 368);
  `src/game/london/london.test.ts` expects 276 plot-keyed models and accepts the `park_` prefix.
- `src/game/parks.test.ts` checks the council parks (registry, file, anchor at main plot centre,
  aliases), the five London parks (same, via `LONDON_MODELS`, plus size window), and that Norsey
  Wood and Mill Meadows keep their existing Billericay-batch `btp_*` models instead of duplicates.

## Other councils' parks (13 GLBs)

| Park | Main plot (GLB) | Plots covered | Features drawn |
| --- | --- | --- | --- |
| Harrow Lodge Park | 76392 (`park_76392.glb`) | 8 | 10 pitches (football/soccer), 4 playgrounds, 7 car parks, Lakeview Palace café building, wooded valley tree cover, paths, fences |
| Bedfords Park | 74342 (`park_74342.glb`) | 8 | 11 ponds/tarns, 4 woods, 2 car parks, Bedfords Park Visitor Centre (café style), fence, wall, paths |
| Havering Country Park | 62466 (`park_62466.glb`) | 11 | 2 ponds, wood, fence, paths |
| Hornchurch Country Park | 85066 (`park_85066.glb`) | 10 | Ingrebourne Valley Visitor Centre (café style), 2 playgrounds, car park, 10 woods, 12 mapped trees, 7 fences, paths |
| Little Belhus Country Park | 143256 (`park_143256.glb`) | 4 | 3 ponds, 2 car parks, wood, paths |
| Dagnam Park | 20778 (`park_20778.glb`) | 9 | 8 ponds, 14 woods, 5 trees, 2 car parks, meadow, paths |
| Hutton Country Park | 41862 (`park_41862.glb`) | 11 | 32 woods, 45 trees, pond, car park, fences, paths |
| Cely Woods | 143046 (`park_143046.glb`) | 4 | 12 woods, car park, paths |
| Pages Wood | 20903 (`park_20903.glb`) | 30 | 2 forest/wood parcels, tree, car park, paths |
| Harold Court Woods | 21046 (`park_21046.glb`) | 7 | forest parcel (tree cover), meadow, paths |
| Tyler's Common | 21839 (`park_21839.glb`) | 4 | 2 forest parcels, wood, pond, car park, paths |
| Barrack Wood | 29760 (`park_29760.glb`) | 3 | wood parcel (tree cover) |
| Hainault Forest | 140038 (`park_140038.glb`) | 5 | pond, woodland tree cover over the park plots |

**Norsey Wood** (main plot 53768) and **Mill Meadows Nature Reserve** (51232) already had models
from the Billericay batch (`btp_*.glb` per plot), so they were left untouched: no duplicate group
models were created for them (their entries in the group data are skipped).

The generator gained the pieces these parks needed: a café style (cream walls, wide glazed serving
front, shallow pitched roof), separate tennis/padel court rendering (blue or dark-green surface,
white court lines, net), cricket (mown pitch strip, stumps and bails), rugby (H posts and crossbar,
10 m lines), wall barriers, wood parcels under 90 m² drawn as a single tree, and mapped tree nodes.

## Top five London parks (5 GLBs)

| Park | Main plot (GLB) | Plots covered | Features drawn |
| --- | --- | --- | --- |
| Hyde Park | 2078105 (`lo_park_2078105.glb`) | 12 | The Serpentine and Long Water plus other ponds, 38 wood parcels, mapped trees (capped at 600 of 1,567), 3 playgrounds, tennis/bowls/padel/netball/equestrian pitches, 5 car parks, 4 walls, 14 fences, 4 hedges, 9 gates, paths |
| The Regent's Park | 2088618 (`lo_park_2088618.glb`) | 32 | Boating lake and ponds, 24 woods, mapped trees (550), 3 playgrounds, 49 pitches (soccer, tennis, cricket, rugby, padel, softball, athletics, multi), Broad Walk and Holme Green bandstands (octagonal timber), The Hub and Boathouse café buildings, toilets, garden/meadow, 31 fences, 17 hedges, 9 fountains, paths |
| Kensington Gardens | 2062831 (`lo_park_2062831.glb`) | 11 | Round Pond and The Long Water (red-brown tarmac paths), 42 woods, mapped trees (432), 2 playgrounds, The Band Stand, toilets, 19 fences, 8 walls, 6 hedges, fountains, paths |
| Hampstead Heath | 2082394 (`lo_park_2082394.glb`) | 11 | 9 ponds (Highgate ponds, Vale of Health, Viaduct Pond, Whitestone Pond), 14 woods, mapped trees (124), 5 playgrounds, 10 tennis courts, athletics/cricket/bowls/boules pitches, Parliament Hill Bandstand, 2 car parks, 19 fences, walls, paths |
| Victoria Park | 2214049 (`lo_park_2214049.glb`) | 11 | Boating lake and ponds, 25 woods, mapped trees (750, capped 600), 2 playgrounds, 9 soccer and 3 cricket pitches, 4 tennis courts, bowls, skate park, athletics, The Hub café building (café style), 3 toilets, 2 car parks, 28 fences, 9 hedges, 3 walls, paths |

Bandstands are drawn as octagonal timber bandstands (stone plinth, eight cream posts, rails and
frieze, pointed roof with iron finial) following the Broad Walk bandstand seen on the Street View;
café buildings use the cream/glass café style; London paths are drawn as grey tarmac, except
Kensington Gardens' reddish-brown tarmac.

A green park notice board (`HYDE PARK`, `THE REGENT'S PARK`, …) stands at the start of the longest
mapped path inside each park.

## Street View references (viewed January 2027, reference only)

- **Hyde Park** — Park Lane at 51.50761, -0.15376 (red bus lane, railings, grass and tall plane
  trees along the park edge); park path at 51.50934, -0.15728 (plane trees, dark green mesh
  compound fence, black barrel litter bins, green Royal Parks signs, tarmac path).
- **The Regent's Park** — Outer Circle at 51.52911, -0.15354 (red tarmac road, clipped beech hedges,
  railings); Broad Walk at 51.53071, -0.14964 (wide grey tarmac walk, mature tree rows, octagonal
  timber bandstand with pointed roof, benches and black bins).
- **Kensington Gardens** — 51.50897, -0.17697 and 51.50456, -0.17619 (reddish-brown tarmac paths,
  grass, mature autumn trees, railings).
- **Hampstead Heath** — pond edge at 51.55947, -0.16627 (large natural pond, pale green willow bank,
  wooden post-and-rail fence with green signs, gravel path, barrel bin); Parliament Hill fields
  edge at 51.56093, -0.17317 (open mown grass fields, wooded edges, red-brown tarmac path beside
  bracken/scrub).
- **Little Belhus Country Park** — 51.52256, 0.28151 (open rough grassland/scrub at the park edge).
- **Hutton Country Park** — 51.63864, 0.35818 (car park entrance with wooden height barrier,
  white notice board, hooped metal rails and trees).
- **Barrack Wood** — 51.59976, 0.30697 (country lane through dense mixed woodland, leaf litter
  and wooden posts).

Street View capture was attempted at 20 points; points inside parks with no panorama (Victoria
Park paths, Hornchurch, Bedfords, Dagnam, Havering, Norsey Wood, Pages Wood, Harrow Lodge, and
King George's earlier) returned no panorama and their layouts are from the mapped features only.
No Street View or Mapillary image is stored in the repository.

## Sizes and checks

- Council park GLBs: 18 KB (Pages Wood) to 776 KB (Dagnam Park).
- London park GLBs: 500 KB (Hampstead Heath), 956 KB (Victoria Park), 1,127 KB (The Regent's Park),
  1,249 KB (Hyde Park), 1,250 KB (Kensington Gardens).
- `tsc --noEmit` clean; full test suite passes (parks.test.ts now 7 tests); London tests updated
  for the five extra plot-keyed models.
