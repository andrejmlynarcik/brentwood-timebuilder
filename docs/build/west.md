# West districts: Karlova Ves, Dúbravka and Devín

Added in December 2026. Bratislava's map grew west of the Old Town with three boroughs:
**Bratislava-Karlova Ves**, **Bratislava-Dúbravka** and **Devín** (Overture's localadmin area is called
just `Devín`). The existing grid origin, steps and column/row numbering did not move: the map gained
negative columns and northern rows, so old tiles and saved games keep their ids.

## Map data and grid

- `src/game/city.ts`: Bratislava grid `first: [-11, 0]`, `last: [19, 28]`; west 17.0474, south
  48.078, steps 0.0067° lon and 0.0045° lat unchanged.
- `tools/osm/cities.py`: `cols=range(-11, 20)`, `rows=range(0, 29)`, `bbox=(16.970, 48.075,
  17.181, 48.210)`, `districts` adds `Bratislava-Karlova Ves`, `Bratislava-Dúbravka`, `Devín`;
  `flyover_extra=((17.0393359, 48.1949441),)` for Nejedlého over the sunken service road in northern
  Dúbravka, a crossing the Overture lines do not meet at but the drawn roads cross.
- `tools/osm/tiles.py`: the district lookup takes only `localadmin` areas, because Overture also has
  a smaller `macrohood` called Devín with the same name.
- `tools/osm/slovak.py`: new AREAS for Karlova Ves, Dlhé diely, Kútiky, Riviéra, Botanická záhrada,
  Patrónka, Staré Grunty, Dúbravka, Záluhy, Bory, Devín and Devínska Kobyla, so tile names use the
  local neighbourhoods.
- Overture extract downloaded with `RELEASE = "2026-12-16.0"` over the wider bbox:
  `python tools/osm/overture_download.py <folder>` (about 68,000 buildings, 59,000 road segments,
  23,700 places in the extract).
- Rebuilt in the order of GAME_RULES.md §13:
  `tiles.py` → **533 tiles, 19.5 MB, 58,114 plots** (212 new tile files, 23 old ones updated);
  `lines.py` (with new western hubs and route list) → **45 lines, 739 stops** in
  `src/game/bratislava/busLines.json`; `network.py` → 10,497 roads, 52,544 points, 618 signals,
  576 kB; `drives.ts` → 45 bus lines, 653 kB; `index.ts`; `bridges.py`; `flyovers.py` → 218 kB;
  `lamps.ts` → 20,073 lamps; `hidden.ts` → 1,032 spots; `forecourts.ts`; `carparks.py` +
  `carparks.ts` → 4,908 car parks, 93,770 bays; `search.ts`.
- `tools/osm/network.py`: the old special case that dropped every stop west of 17.0915° and north of
  48.1595° (roads by Patrónka and Hroboňova used to lead off the map) is gone; tram lines 4 and 9
  now terminate at Pri kríži and Kútiky without being joined into one impossible round trip, and
  trolleybus 47 runs its two directions separately (its trip joining had dropped the return leg).
- `src/game/buses.ts` (`startBuses`): Bratislava's lines set off a little apart (phase by line
  number), so two lines that share tracks (here tram 4 and tram 9) no longer start on the same spot.
- Rebuilt car parks with the wider Overture extract first moved the reserved bay in front of
  Strečnianska 18 by 6.4 m east; after the west shops, businesses and forecourts were added it
  stood at 17.102669, 48.104488, and after the 100 west school and university models were added
  and `carparks.ts` ran again it moved to its original corner place (row 3, bay 0 of tile `8_5` at
  17.102755, 48.104484), with two ordinary bays left in its row. `src/game/parked.ts` and
  `reservedBays.test.ts` follow that bay, and the red Yaris Cross stands in it.

## Ordinary buildings (area looks)

`src/components/game/houses/slovakAreas.ts` first used east-neighbourhood circles with misplaced
western centres (Riviéra, Staré Grunty, Botanická záhrada and Kútiky pointed to empty land west of
Dlhé diely), so old Karlova Ves flats, the university campus and Dúbravka were drawn as generic
estate blocks. The west now has its own district looks, tested in `slovakAreas.test.ts` and
described with sources and guesses in `docs/build/west-looks.md`:

| Area | Look |
| --- | --- |
| Devín (old village) | `h` old village house: low white/cream/ochre/pink houses under steep red tile roofs |
| Dúbravka estate | `w` 4–5 storey warm walk-ups, `d` 6–8 storey yellow/cream hipped-roof blocks, `b` 9+ storey panel towers, `v` family houses, `c` large public buildings |
| Záluhy | `n` new glass-balcony flats, `v` family houses, `c` public buildings, `g` glass offices |
| Dlhé diely | `e` 1987–93 pastel panel blocks with joints, bands and loggias; `k` family houses on the slopes |
| Old Karlova Ves and Kútiky | `r` flat-roofed pale walk-ups with coloured balconies, `n` 10+ storey flats, `k` hillside family houses |
| Riviéra and Botanická záhrada | `n` new flats, `k` family houses, `c` large university/public buildings, `g` glass offices |
| Staré Grunty and Mlynská dolina | `c` campus and research slabs with continuous ribbon windows (`WIN.ribbon`), `n` smaller modern flats, halls as `c`/`n` |

The three boroughs are bounded by simplified Overture outlines; only buildings inside them get the
western looks, so Kramáre, Patrónka and the Old Town keep their earlier looks. Dlhé diely uses its
OSM boundary; the other areas use real neighbourhood centres from OSM. These are choices by architectural
area, not a façade-by-façade survey; boundary buildings and individual Dúbravka blocks may differ.
All 100 schools, nurseries and university buildings of the three boroughs now have detailed GLBs
instead of the generic look (see `docs/build/west-schools.md`), so their plots drop out of the
generic drawing by themselves.

## Landmarks

Five new landmarks, each with a hand model, a Wikimedia Commons photo with credit, a checked story
and aliases in `tools/osm/bratislava/extra_names.json`. Models are drawn by
`tools/blender/bratislava/west.py` and registered as `ba_devincastle.glb`, `ba_botanicka.glb`,
`ba_zoo.glb`, `ba_kozma.glb`, `ba_duchsvaty.glb` (971 models after registering).

| id | plot | district | model | tris | photo (Commons) |
| --- | --- | --- | --- | --- | --- |
| `devincastle` | 1042534 | Devín | Devín Castle | 3,226 | `File:Devínsky hrad01.jpg`, Lure, CC BY-SA 3.0 |
| `botanicka` | 1053833 | Karlova Ves | Botanical Garden of the Comenius University | 3,549 | `File:Botanic Garden of Comenius University.jpg`, Pelex, CC BY-SA 4.0 |
| `zoo` | 1000620 | Karlova Ves | Bratislava Zoo | 2,909 | `File:Bratislava ZOO - Entrance.jpg`, Matus.ant, CC BY 4.0 |
| `kozma` | 1045479 | Dúbravka | Church of Sts Cosmas and Damian | 1,191 | `File:SG1L6527.jpg`, Pascal23, CC BY-SA 3.0 |
| `duchsvaty` | 1048442 | Dúbravka | Church of the Holy Spirit | 1,900 | `File:Kostol ducha sv.jpg`, Digital nick~commonswiki, Public domain |

What each model shows (and what is guessed):

- **Devín Castle** on park plot 1042534 (134-point outline, 12,456 m²): grass park on the real
  outline with paths and 24 trees, the rock crag in three strata at the castle's real place, upper
  curtain walls with merlons and gaps, the palace ruin with dark windows, inner wall and well, a
  round corner tower and a square tower, the Maiden Tower on its rock needle joined by a low wall,
  the long lower curtain wall with two square towers, and a cream visitor house with timber gallery
  and hipped tile roof marked "HRAD DEVÍN". Guessed: the exact position and height of every wall,
  the crag's shape, the visitor house and paths; the real castle is a much larger ruin complex on a
  212 m cliff.
- **Botanical Garden** on plot 1053833 (the comb-shaped conservatory building, 991 m²): the long
  spine range, five glazed wings north, the central lantern, the southern pavilion, pale glass
  walls on stone plinths, white frames and glass gable roofs with ribs, the red entrance posts and
  green banner "BOTANICKÁ ZÁHRADA UK", red iron fence panels and flower beds. Guessed: the number
  of glasshouse wings, heights and roof pitches; the real conservatory roofs are a mixture of
  ridges and domes. The photo shows the garden's main gate (in the same street).
- **Bratislava Zoo** on entrance park plot 1000620 (2,237 m² long strip): paved strip with path,
  four steel posts with diagonal braces carrying the beam and cut-out steel silhouettes of a big
  cat, antelope, giraffe and elephant, turnstiles, the cream ticket house with plinth, brown hipped
  roof and dormer, ticket windows, doors, "ZOO BRATISLAVA" sign, information board, benches, timber
  fence panels, flower beds and 15 trees. Guessed: exact gate span and animal silhouettes (the
  photo shows a giraffe, antelope, bear/rhino-like animals and a big cat), house size and details,
  path and fence layout. The close photo of the entrance was the main reference.
- **Church of Sts Cosmas and Damian** on civic plot 1045479 (382 m²): elliptical yellow nave with
  twenty-four-sided walls, stone plinth, white pilasters and cornice, three-stage grey-green oval
  roof; tower at the front with white corner pilasters and string courses, arched white portal
  with dark wooden door, oval window, belfry openings, clock, big dark eight-sided bell-shaped roof,
  lantern with golden slits, small onion cap and gold cross; low yellow sacristy with tiled roof.
  Guessed: the exact roof profile, tower height (22.4 m in the model) and the side wall details;
  the real church is oriented differently in our plot frame.
- **Church of the Holy Spirit** on civic plot 1048442 (890 m²): paved forecourt with red and pale
  bands, white round nave with plinth, cornice and golden slit windows, large grey metal domed roof
  in six rings, lantern drum with golden windows and bell roof with cross, the sweeping 30 m sail
  roof with a gold cross at its peak (as a 1.1 m thick silver fin in the a-z plane), gold dove
  plaque over the south entrance, flat canopy, piers and glass doors, low east pastoral wing with
  single-pitch metal roof and windows, link, hedges and five trees. Guessed: the sweep curve of the
  sail, its thickness and position, the wing layout and sizes; the real roof is a thin curved shell
  rising from the church body.
- Plot outlines for the models are the real Overture outlines; the castle, conservatory and church
  models are fitted inside them, with small departures allowed for overhanging eaves and roofs.

Stories are in `src/game/bratislava/landmarks.ts`; sources noted above each are en/sk Wikipedia
(Devín Castle, Botanical Garden, ZOO Bratislava, Church of Sts Cosmas and Damian, Church of the
Holy Spirit) and the Zahrada/ZOO sites, checked December 2026. Photos were downloaded from Wikimedia
Commons at 800 px wide (600 px for the portrait church photo) into
`src/assets/places/bratislava/` and credited in `src/game/bratislava/photos.ts`. Esri World
Imagery was used as a reference for the Botanical Garden conservatory and the Zoo entrance, and
the Zoo's own / Šálka kávy style photo references were only used to understand the gate; none is
saved in the repo except the Commons pictures listed above.

## Public transport in the west

`tools/osm/bratislava/lines.py` now lists the western lines found from OSM relations at new hubs
(Hrad Devín, Kútiky, Pri kríži, Patrónka, Zoo, OC Bory, Dlhé diely, Dúbravská cesta, Slovanské nábr.,
Švantnerova, Televízia): bus lines 20, 21, 23, 25, 26, 29, 30, 35, 36, 43, 63, 129 and 192 and
trolleybus lines 32 and 45, plus the existing lines that cross the west (37, 39, 42, 44, 47, 50, 60,
61, 70, 71, 72, 78, 80, 83, 84, 87, 88, 90, 91, 92, 93, 94, 98, 99, 147). Route 36 (OC Bory –
Strmé vŕšky) had fewer than three on-map stops and is omitted. `src/game/bratislava/fleet.ts` adds
`LINE_STOCK` entries for the new lines; their vehicle types are the common DPB types for each kind
of line (bus: SOR NS 18/NB 18/Otakar Kent/Urbanway; trolleybus: Škoda 27Tr/31Tr), not yet checked
against imhd.sk daily records as the existing lines were. This is a guess and should be corrected
when the daily records are checked.

## Rules checked and still left out

Done: the real Overture map with all streets, buildings, parks, water and rail; tile index, network,
bridges, flyovers, lamps, hidden houses, forecourts, car parks and search rebuilt; ordinary
building looks by neighbourhood (above); five complete landmarks; 15 new real bus/trolleybus lines;
pedestrians need no change — `people.ts` walks the pavements of every road in the loaded network,
so the new streets have them at once; 14 supermarkets and department stores plus 26 pubs, 12
garages, 7 car dealers and 6 petrol stations with models and names, listed in `places.ts` and
rebuilt through index, forecourts, lamps, hidden houses, car parks and search (`docs/build/west-trades.md`).

Still left out (to be honest about GAME_RULES.md §8):

- **Football grounds:** FK Dúbravka and the other western clubs in `leagues.ts` still have no named
  ground or entry in `CLUBS` (`football.ts`); the east districts have the same gap.
- The exact vehicle types on the newer lines (including line 36, now included) use the common DPB
  types for each kind pending imhd.sk daily records; all Bratislava lines are now listed in
  `docs/build/bratislava-lines.md`.
- **Council services:** schools and churches in the west are named in Slovak on the tiles, so the
  council's English-name list does not count them (existing known limitation).
- Bars and restaurants inside hotels, malls, offices or other businesses are not modelled as pubs;
  small unnamed workshops, car washes, detailing firms and a few Overture candidates without a
  stand-alone plot were left out of the west trade lists (see `docs/build/west-trades.md`).
- The base map of the three boroughs is complete, but unnamed ordinary buildings remain the
  generic neighbourhood looks rather than one-off hand models.
