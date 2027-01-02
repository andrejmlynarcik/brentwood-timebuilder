# Tyršovo námestie, the Einsteinova high-rises and the Šustekova terrace slab (Petržalka)

Built in December 2026. This batch adds the riverside square at the Petržalka end of Most SNP,
the high-rise cluster along Einsteinova toward the D1 motorway, and the first hand-made sample
of Petržalka's panel slabs with a long terrace podium (the Šustekova block).

## Landmarks (own card, story and photo)

| id | plot | name | height | model | triangles | compressed |
| --- | --- | --- | --- | --- | --- | --- |
| `tyrsovo` | 1012486 | Tyršovo námestie | 8 m | `ba_tyrsovo.glb` | 10,604 | 96 kB |
| `ebc` | 1012506 | Einsteinova Business Center | 56 m | `ba_ebc.glb` | 2,649 | 30 kB |
| `spectrum` | 1012465 | Spectrum Tower | 67 m | `ba_spectrum.glb` | 3,088 | 36 kB |
| `fuxova` | 1012474 | Fuxova Residences | 78 m | `ba_fuxova.glb` | 11,134 | 121 kB |
| `vodotika` | 1014139 | Vodotika | 64 m | `ba_vodotika.glb` | 16,757 | 182 kB |

- **Plots and anchor.** Each landmark stands on its existing tile plot; `at` is the plot centre
  (checked by `bratislava.test.ts`). No tile was rebuilt. The square uses park plot 1012486
  (`Tyršovo nábrežie`, 10,315 m²), so no building or road is displaced.
- **Stories.** See the comment above each entry in `src/game/bratislava/landmarks.ts`. Sources:
  sk.wikipedia.org (`Tyršovo nábrežie (Bratislava)`, `Sad Janka Kráľa`, `TatraCity`),
  en.wikipedia.org (`List of tallest buildings in Bratislava`), sieberttalas.com and
  kancelarie.sk (Einsteinova Business Center, Krasovského 14: 18 floors, 2018, ~21,000 m²),
  spectrumtower.sk, jtre.sk (`byty-fuxova`: 24 floors, 75–78 m, 2018) and bratislavskenoviny.sk
  ("Ktoré sú najvyššie paneláky…", 6 Feb 2020: Vodotika 64.3 m, 20 floors; Fuxova 75 m, 23
  floors; Tatra City 72 m, 19 floors). The square's story is checked against the OSM features
  at Tyršovo nábrežie (parking Tyršák 1 and 2, Tyršák beach, Divadlo Aréna) and the park's
  history.
- **No duplicate.** `twins()` passes: names, stories and positions are all distinct. Plot
  1012465 was previously drawn as the "Ministerstvo školstva SR" government model, a false
  Overture/OSM match at Spectrum Tower; it was removed from `GOV_SK`/`GOV_NAMES`
  (`tools/blender/bratislava/gov_lists.py`), its old `ba_1012465.glb` deleted and
  `docs/build/government.md` corrected from 93 to 92 institutions. The landmark count in
  `public/data/bratislava/tiles/index.json` was updated by `bun tools/osm/index.ts`.

## Photos (`src/assets/places/bratislava/`, credited in `photos.ts`)

| id | file | author / licence | Commons page |
| --- | --- | --- | --- |
| `tyrsovo` | `tyrsovo.jpg` | Paul Korecky, CC BY-SA 2.0 | `File:2017-06-15 SK Bratislava I & Bratislava V, Dunaj, Tyršovo nábrežie (50141711416).jpg` |
| `ebc` | `ebc.jpg` | Wizzard, CC BY-SA 4.0 | `File:Einsteinova Business Center 01.jpg` |
| `spectrum` | `spectrum.jpg` | Wizzard, Public domain | `File:Tatra City final 1.jpg` |
| `fuxova` | `fuxova.jpg` | Wizzard, CC BY-SA 4.0 | `File:Tatra City Einsteinova.jpg` |
| `vodotika` | `vodotika.jpg` | Wizzard, CC BY-SA 4.0 | `File:Bosákova 02.jpg` |

All five were downloaded as 960 px Wikimedia thumbnails. Model reference photos (not shipped):
`Einsteinova Business Center 02.jpg`, `Tatra City final 2.jpg`, `Tatra City Einsteinova.jpg`,
`Bosákova 02.jpg`, `Bosákova 03.jpg`, and the user's drone photo of the Šustekova slab.

## Models

Built by `tools/blender/bratislava/petrzalka.py` (square, towers, EBC block) and
`tools/blender/bratislava/sustekova.py` (panel terrace slab sample). All are flat-colour
low-poly meshes drawn from the real tile outlines and exported with `kit.export`, then
compressed with `gltf-transform optimize --compress meshopt`.

### Tyršovo námestie (`tyrsovo`, plot 1012486), `petrzalka.py: tyrsovo()`

Drawn on the 190 × 62 m park plot: a paved plaza on the real outline with two-colour paving
bands, a round stone fountain with water disc and eight jets, the Danube promenade on the north
edge (balustrade posts, glass panels, handrail, lamps, six benches, an avenue of trees), four
flower beds, an information board "TYRŠOVO NÁMESTIE", three flagpoles with the Slovak
tricolour, a bus shelter with glass back wall, bench, timetable board and bus-stop pole, five
bicycle stands, litter bins, a pétanque court with timber kerbs and boules, the Tyršák sand
beach with seven parasols and loungers, two beach volleyball courts with nets, a wooden beach
bar with a "TYRŠÁK" sign and pennants, and the Tyršák car park apron to the south (two rows of
bays, planted islands with trees, payment machine, EV charger, hedge and lamps), with nine
simple visitors. The model reaches beyond the park plot only where the real car park lies
(south apron, no building plots). The bus shelter position, paving pattern and furniture are
designed from OSM features and the square's use, not surveyed.

### Einsteinova Business Center (`ebc`, plot 1012506), `petrzalka.py: tower_ebc()`

55.4 m, 18 floors (Overture height): dark blue-grey curtain wall with pale spandrel bands,
slim mullions, scattered lit/blind panels, a double-height recessed glazed lobby with dark piers
and a steel canopy, flat roof with plant, mast and an "EINSTEINOVA BUSINESS CENTER" board.

The rest of the EBC block (not landmarks; keyed by plot id in `models.ts`):

- `ba_1012453.glb` — the long white-tiled office slab (21.9 m, 85 × 40 m footprint): glazed
  arcade, four ribbon-window floors, white piers, tile seams, flat roof with vents and solar
  panels, "EINSTEINOVA BUSINESS CENTER" sign and entrance portal on its south front. 3,554
  triangles, 36 kB.
- `ba_1012507.glb` — the low glazed café/entrance pavilion (4.2 m) with a floating steel roof
  slab and "TAKEOFF COFFEE" sign. 488 triangles, 11 kB.
- `ba_1012524.glb` — Polyfunkčný dom Krasovského 13 (24.2 m, 7 floors): cream walls, shop
  arcade, loggias with glass balustrades, terracotta accent strips, roof terrace with white
  penthouse and plant. 3,697 triangles, 44 kB.

### Spectrum Tower (`spectrum`, plot 1012465), `petrzalka.py: spectrum()`

67 m, 20 floors (Overture 67 m / 19 floors; sources 72 m / 20 floors): a dark glass
curtain-wall base of three storeys above a recessed lobby with dark columns, a projecting white
collar, then a white upper body of 14 floors whose dark window strips appear in an irregular
"barcode" pattern, vertical panel joints, a projecting white cornice, recessed glazed penthouse,
mast and a "SPECTRUM TOWER" board on the short south end. 3,088 triangles, 36 kB.

### Fuxova Residences (`fuxova`, plot 1012474), `petrzalka.py: fuxova()`

78 m, 24 floors (Overture 78 m / 24 floors): white residential tower on its real bent plan, with
a glazed double-height lobby, continuous projecting balcony slabs and blue glass balustrades on
both long facades, glazed balcony doors and enclosed loggias behind them, slim white fins, end
walls with two stacked windows per floor, main entrance portal with canopy and "FUXOVA
RESIDENCES" sign, white parapet, penthouse, terrace planters and roof plant. 11,134 triangles,
121 kB (the balconies repeat on 23 floors).

### Vodotika (`vodotika`, plot 1014139), `petrzalka.py: vodotika()`

64.3 m, 20 floors (source 64.3 m / 20 floors; Overture 58 m / 18 floors, tile h 51.3 m — the
model uses the source height): cream tower on its real 13-point outline, two-storey shopping
base with glazed shopfronts, sign fascias, orange band and ribbon windows, 18 residential
floors with projecting balconies, glass balustrades and scattered pastel infill panels, a dark
glazed centre strip on the long walls, stacked rounded glass-balcony turrets on the two
southern corners, a white roof parapet, pergola, plant and "VODOTIKA" board. 16,757 triangles,
182 kB.

### Šustekova panel terrace slab sample (`sustekova.py`)

The sample is the south-east slab row on Šustekova (tall sections 1014084, 1014085, 1014086,
1014087) with its long podium 1014081. They are ordinary hand-made models keyed by plot id
("#1014084" etc.), not landmarks, so they have no cards.

- Tall sections: 43.4 m each (16 storeys: 4 m base + 14 floors of 2.8 m), built on each real
  16.5 × 26 m outline. Both long facades carry a projecting white slab at every floor, loggia
  bays with orange parapet panels on the first residential floor and pastel panels (cream most
  often, then pink, blue, green, yellow, peach, white, lilac) above, dark/blue glazing and
  balcony doors behind them, and white pilasters between bays. The end walls have two stacked
  windows per floor and white corner piers. The base has service doors, small barred windows,
  an orange band and a grey plinth. Roof: white parapet, lift machine rooms coloured orange,
  cream/peach, pink and yellow along the row (as in the drone photo), vents and a mast.
  4,036–4,064 triangles and 48–49 kB each.
- Podium 1014081: 4.4 m high on its rounded-ended 13 × 110 m outline: grey plinth, 4 of 10 bays
  are roller garage doors with steel lintels, the others small shops with glazing, doors, sign
  boards (generic Slovak shop names: POTRAVINY, TABAK, KVETINY, NOVINY, LEKÁREŇ…), coloured
  awnings and white fascia. The roof is a paved terrace with a white parapet and trim, three
  stair bulkheads rising toward the slab, planters with hedges, four potted trees, a timber
  pergola with table and benches, two drying racks and four solar collectors. 5,032 triangles,
  44 kB.
- To replace another block of this kind later: add its tall plot ids with part index 0..n-1 to
  `SLABS` in `tools/blender/bratislava/sustekova.py` (and its podium plot ids to `PODIUMS`),
  rebuild those files, compress them into `public/models/` and rerun `register.py`, then the
  derived tools below. Each section is drawn from its own plot, and patterns use the part
  index so colours vary along the row.

## Guesses and simplifications

- Tower heights: EBC 55.4 m (Overture), Spectrum 67 m (Overture; sources say 72 m),
  Fuxova 78 m (Overture; JTRE says 75 m), Vodotika 64.3 m (Bratislavské noviny; Overture gives
  58 m and the tile says 51.3 m). Floor counts and facade rhythms are approximated from the
  reference photos.
- The real Spectrum Tower has a larger, more sculpted overhang and a patchier window pattern;
  the model keeps its dark glass base, white body, barcode strips and top cornice.
- Vodotika's rounded corner balconies are stacked cylinders around the two southern corners;
  the model does not reproduce every notch of the residential floors.
- Tyršovo námestie: furniture, tree species, the number of parking bays (25 per row) and the
  beach bar are chosen to fit the plot and the OSM outlines; the bus shelter, pétanque court
  and signs are plausible additions, not surveyed.
- Šustekova: the real slab's balcony glazing, exact pastel panel placement and shop names are
  guessed from the drone photo; the podium's rounded outline follows the Overture footprint.
  The model follows the tiles, which split the slab into four adjacent sections.

## Rebuilding

```
# 1. raw GLBs (Blender 5.1)
blender --background --python tools/blender/bratislava/petrzalka.py -- <raw folder>
blender --background --python tools/blender/bratislava/sustekova.py -- <raw folder>

# 2. compress into public/models (gltf-transform 4.x CLI)
gltf-transform optimize <raw>/ba_<name>.glb public/models/ba_<name>.glb --compress meshopt

# 3. register models (writes src/game/bratislava/models.ts)
python tools/blender/bratislava/register.py

# 4. derived data for Bratislava (CITY=bratislava)
bun tools/osm/index.ts      # tile landmark counts in tiles/index.json
bun tools/osm/search.ts     # search.json (new landmark names)
bun tools/osm/lamps.ts
bun tools/osm/hidden.ts
bun tools/osm/forecourts.ts
bun tools/osm/carparks.ts
```

Rerunning `lamps.ts` and `carparks.ts` for Bratislava shifted the bays in the car park in front
of Strečnianska 18 (tile 8_5), so the red Toyota Yaris Cross in `src/game/parked.ts` and the
coordinates in `src/game/reservedBays.test.ts` were moved to the new first bay
([17.102669, 48.104488], heading 93.73°).

## Terrace blocks across Petržalka (December 2026, second pass)

After scanning Petržalka for every long low podium (`y = "f"`, 3.8–6 m high, 250+ m², long
strip) standing under a tall panel slab row, `sustekova.py` now draws **41 slab sections and
14 podiums** (55 GLBs) with the same terrace generator:

- Šustekova: the original south-east row (1014084–87, podium 1014081) plus the south-west row
  (1014074–77, podium 1014079), north-west row (1014177–80, podiums 1014182 and 1014183) and
  north-east row (1014188–93, podium 1014186).
- Osuského / Farského (48 m slabs): rows 1010704–21 and 1010729–42 with the four 5 m garage
  podium strips 1010706, 1010717, 1010731, 1010740.
- Macharova / Lúky (46.4 m slabs): rows 1007727–30 and 1007732–45 with podiums 1007733 and
  1007742; Lúky slabs 1010065–82 and 1010070 with podiums 1010076, 1010085, 1010116.
- **Less colour, scattered at random:** the pastel parapets and the orange accent are muted
  (dusty blue, sage, sand, blush, peach, lilac); the parapet table is now mostly cream, white
  and grey (10 of 18) with occasional pastels picked by the deterministic hash per bay and
  floor, so colour is spread randomly rather than set in bands. The tower height follows each
  plot (`H = s["h"]`, 43.4/46.4/48.0 m) with 12–16 floors; the podium height follows its plot
  (4.4–5.0 m).

## Budatínska 77, the street and its pubs (Petržalka, Lúky)

**Budatínska 77 and its neighbours look like every other concrete panel block of Petržalka.**
Both Budatínska-specific looks tried earlier (scattered dusty pastel panels per bay in PR #107,
then one pale plaster per block in PR #112) are reverted, and the row is no longer given a
custom terrace-slab model either: the nine-storey row (Budatínska 67, 69, 71, 73, 75, **77**,
79, 81, 83 = plots 1005182, 1007670, 1007669, 1007671, 1007673, 1007676, 1007679, 1007680,
1007684), the taller 63 and 65/A behind it (1007672, 1007674) and the five lower Lietavská
blocks (1007567, 1007572, 1007575, 1007577, 1007583) have **no custom GLB**: they are drawn by
the game's standard concrete panel-block model (`slovak.ts`, `y = "p"`), the same tan/brown
panel blocks with a regular grid of windows, a dark ground floor and the lift box on the roof as
the rest of the estate. Their old `ba_<plot>.glb` files were deleted. `sustekova.py` is back to
its 55 terrace-slab models (Šustekova, Osuského, Macharova, Lúky).

`tools/blender/bratislava/budatinska.py` now only draws the services beside them:

- **Café Baluarte** at Budatínska 75 (plot 1007675): a low glazed café pavilion with dark
  fascia, "BALUARTE" board, canvas awning and pavement terrace (tables, chairs, two parasols).
- **Národný bezpečnostný úrad** (Budatínska 30, plot 1005262): stone-and-glass office block with
  vertical fins, glazed entrance, canopy, flagpole, roof plant and the office name.
- The **bakery/retail building** (plot 1005181, "PRVÁ BRATISLAVSKÁ PEKÁRENSKÁ" board) and the
  garages, kiosks and low service buildings 1007549, 1005259, 1005252, 1005260, 1005263,
  1007551 and TS 665 (1007677).

**The other buildings and pubs along Budatínska street.** Every plot within about 50 m of the
named Budatínska road (from Panónska cesta north to the Danube embankment) was checked again by
its tile record (`k`, `y`, height, area) and footprint. Every tall block along the street is a
panel block (`y = "p"`): the 28.4 m and 40.4 m slabs, and also the four shorter panel blocks
1005249 (22.1 m), 1005254 (17.4 m, 3,143 m²), 1005236 (26.0 m) and 1005232 (28.7 m) — **none of
them has a custom GLB**; they all draw as the game's standard concrete panel blocks. The
remaining non-panel plots (low pavilions, commercial and technical buildings) are drawn by
`tools/blender/bratislava/budatinska_street.py` as **14 `ba_<plot>.glb` models** at their tile
heights:

- **Bars and restaurants along the street** (`draw_bar`): **Mister Sushi / Vietnamské bistro**
  (Budatínska 10/12, plot 1005228, 3.0 m: dark green fascia, big warm-lit windows, lit name and
  roof box sign), **Matchball** (1005327, 3.4 m: charcoal sports bar with coral neon letters),
  **Biliardový klub Predator** (1005314, 4.6 m, Budatínska 3328/1A: dark club front with neon
  sign) and **McDonald's** (1005311, 6.3 m, Panónska cesta 27 by Budatínska: cream render, red
  fascia and yellow/red canopy bands, big windows). The Moet restaurant's house (1005249) is one
  of the default panel blocks.
- **Low commercial and service buildings** (`draw_mid`): **Unipharma** (1005242, 7.9 m, blue
  fascia and shop sign), **Bytové družstvo Petržalka** (1005373, 7.2 m) and TS-1792 (1005264,
  7.4 m).
- **Small technical buildings, garages and kiosks** (`draw_low`): 1005258, TS-667 (1005257),
  TS 695 (1005234), TS-619 (1005230), TS-668 (1005312), 1007779 and the little house at 1005325,
  with roller or service doors, small windows and their little box signs.

Colours, signs and shopfronts follow the latest Street View pictures (reference only) and the
OpenStreetMap names; outlines and heights are the Overture tiles. Bars, fascias and roof signs
are representative summaries, not surveyed elevations.


## Terrace podium roof terraces (Street View / geometry review, December 2026)

An automated footprint check of every model changed in the last three days found that the 14
terrace podium GLBs in `sustekova.py` placed their roof furniture (stair bulkheads, planters,
trees, pergola, clothes racks, solar panels) at fixed north-south metre offsets from the plot
centre. On the east-west podiums (Osusk?ho/Farsk?ho, Macharova, L?ky, and the shorter ?ustekova
podiums) that threw parts of the roof terrace up to 47 m outside the real outline, across the
street and neighbouring plots. The whole roof terrace is now laid out in each podium's own
long-axis frame and scaled to its actual length and width, so it stays inside the outline. All 14
podium GLBs were rebuilt; Bratislava derived data was rerun (24,462 lamps, 93,635 bays in 4,574
of 4,908 car parks) and the reserved Yaris bay at Stre?nianska 18 is at [17.102669, 48.104488]
(heading 93.73).


## Street View review: Baluarte and NBU on Budat?nska (January 2027)

Checked against the latest Google Street View on Budat?nska (viewed January 2027, reference only):
- **Caf? Baluarte (1007675)** is a compact single-storey kiosk pavilion with a dark flat roof and
  overhang, a dark fascia with green **BALUARTE CAFE** letters, a rust-brown vertical-slat wall
  with a white notice board and a white-framed kiosk front with windows, serving hatch and glass
  door. The cream canvas awning, parasols and table terrace of the first draft are not there and
  were removed. Rebuilt `ba_1007675.glb`.
- **NB? (1005262)** is a dark-blue panelled three-storey podium with long white-framed ribbon
  windows carrying a set-back white/grey tower of about ten storeys with rows of recessed loggias
  and blue vertical accent strips. The first draft's all-glass generic office with a huge roof
  sign was not this building. Rebuilt `ba_1005262.glb`.


## Budat?nska toward Tesco (January 2027)
The 19 remaining panel-block plots between NB?/Baluarte and OC Gal?ria/Tesco were added to the
terrace-slab list in `sustekova.py` and built one by one from the captured Street View panoramas:
1007676, 1007673, 1007671, 1007669, 1007670, 1007672, 1005254, 1005249, 1005261, 1005255,
1005251, 1005250, 1005239, 1005253, 1005240, 1005313, 1005318, 1005321, 1005324. Registry 2,061 models; Bratislava data rerun (93,617 bays in 4,574 of 4,908 car parks; reserved Yaris bay at
[17.102669, 48.104488]).

## Additional terrace slabs and AAA AUTO (January 2027)
The terrace generator in `sustekova.py` was extended to 17 more mapped address plots: Bohrova 3/5
(1005834, 1005832), Blagoevova 22/24 (1015416, 1015424), Fedinova 2/4 (1008040), Gessayova 43
(1010497) and Rovniankova 2-16 (1010416, 1010407, 1010396, 1010382, 1010381, 1010380, 1010388,
1010379, 1010387, 1010378, 1010389); Znievska 13/15/17/19 were already the 1007732/36/41/45
terrace row. Registry now 2,061 models.

**AAA AUTO on Panonska cesta (plot 1005222)** was added from the January 2027 Street View
(`tools/blender/bratislava/aaa.py`, `ba_1005222.glb`): white-and-blue glazed two-storey showroom
pavilion with blue AAA AUTO lettering, deep blue fascia/canopy on slim posts, red door panel,
three blue AAA AUTO flag banners on poles and dark metal front fence.


## Budat?nska stretch correction (January 2027)

The first attempt to model the remaining Budat?nska panel blocks toward Tesco put 19 plots
(1007676, 1007673, 1007671, 1007669, 1007670, 1007672, 1005254, 1005249, 1005261, 1005255,
1005251, 1005250, 1005239, 1005253, 1005240, 1005313, 1005318, 1005321, 1005324) through the
terrace-slab generator. Checking the Google Street View panorama on Budat?nska (January 2027,
reference only) shows they are ordinary concrete panel blocks (grey/cream slabs with plain
windows, some ground-floor shops), not pastel terrace slabs. Those 19 custom GLBs were removed
so the plots use the game's standard concrete panel-block model again; the terrace slabs stay on
the mapped addresses (?ustekova, Osusk?ho, Macharova, L?ky, Bohrova, Blagoevova, Fedinova,
Gessayova, Rovniankova, Znievska).


## Budat?nska 18?20, Restaurant Moet, Yoga v dennom ?ivote (plot 1005249)
Rebuilt from the January 2027 Street View (`tools/blender/bratislava/budatinska1820.py`, `ba_1005249.glb`): orange-brown timber-clad low commercial frontage with glazed shopfronts and **RESTAURANT MOET** / **YOGA V DENNOM ?IVOTE** signs under a white/grey residential slab on pilotis with rows of windows, loggias and a flat roof. Added to `BRATISLAVA_NAMES`; registry 2,061 models.


## Budat?nska 24, Malina potraviny (plot 1005254)
Rebuilt from the January 2027 Google Street View (reference only) with `tools/blender/bratislava/budatinska24.py` (`ba_1005254.glb`): the long bent 17.4 m residential slab next to Moet (1005249), with a grey ground-floor band of glazed shopfronts under dark fascias, a salmon-orange first-floor band with a white joint grid, tall white-framed windows and a cream fascia cap, and a white panel block above with rows of windows and recessed loggias under a flat roof. At the south-east corner the **Malina** grocery store: charcoal fascia with white "malina" lettering and the pink berry logo, glazed shopfront with red kick panels, promo posters and a double glass door, a white "malina" sign board on the orange band above, a blue parking "P" sign on a pole and a white corner column. Added to `BRATISLAVA_NAMES`; registry now 2,062 models. Bratislava data rerun (24,462 lamps; 93,611 bays in 4,574 of 4,908 car parks); the reserved Yaris bay at Stre?nianska 18 returned to [17.102755, 48.104484] (heading 93.73), updated in `src/game/parked.ts` and `src/game/reservedBays.test.ts`.


## OLO and ?pep waste companies (January 2027)
Bratislava's waste collection and recycling companies are now purchasable businesses (flag `waste`, list `BRATISLAVA_WASTE` in `places.ts`, kind `waste` in `economy.ts`):
- **OLO (plot 1042099, Iv?nska cesta 22, 10.4 m)**: `tools/blender/bratislava/olo.py`, `ba_1042099.glb` (20 KB meshopt). From the January 2027 Google Street View and satellite view (reference only): a three-storey flat-roofed head office/customer centre with pale grey panel cladding and ribbon windows on the top floor, warm yellow lower two floors with regular white-framed windows, a tall yellow tower element proud of the south-west front carrying the dark stacked letters O L O above the glazed double entrance, projecting cornice slab and flat roof with hatches/vents. Added to `BRATISLAVA_WASTE` and `BRATISLAVA_NAMES`.
- **?pep likvid?cia odpadu (plot 1071421, 7.5 m)**: `tools/blender/bratislava/spep.py`, `ba_1071421.glb` (16 KB meshopt). From the January 2027 satellite and Street View (reference only): long single-storey grey corrugated-steel shed with shallow gable roof, pale roof-light strips, roller shutter doors, yellow door jamb strips and a green ?PEP sign board.
Both give the council one free garbage team once built and earn from waste-collection contracts when run. Registry now **2,064 models**. Bratislava data rerun (24,462 lamps, 1,387 hidden spots, 474 forecourt cars, 93,611 bays in 4,574 of 4,908 car parks); the reserved Yaris bay at Stre?nianska 18 is back at [17.102755, 48.104484] (heading 93.73), updated in `src/game/parked.ts` and `src/game/reservedBays.test.ts`.


## Remaining roadside objects along Petrzalka's main roads (January 2027)

All remaining unmodelled objects directly fronting a class-0 main road inside the Petr?alka
district boundary are now hand-built models: **104 plots**, each a `ba_<plot>.glb` keyed
`"#<plot>"` in `src/game/bratislava/models.ts` (registry **2,212 models**). The set covers every
unmodelled plot whose outline comes within 20 m of a main-road centreline or whose centroid is
within 22 m, along 23 main-road lines ? Pan?nska cesta, Rusovsk? cesta, Bratsk?, Kutl?kova,
Mamateyova, Vy?ehradsk?, Jant?rov? cesta, Viedensk? cesta, Einsteinova, Betliarska, Osusk?ho,
Dolnozemsk? cesta, Jir?skova, Romanova, Most SNP, N?mestie hrani?iarov, Furdekova, Paj?t?nska,
Krasovsk?ho, ?ustekova, Bos?kova, Budat?nska and the unnamed class-0 road segments around Dvory, Dra?diak,
Kop?any, Incheba, L?ky and Lido.

The 148 models total **2.26 MB compressed** and were built with
`tools/blender/bratislava/bratislava_roads.py` from the real tile outlines and Google Street View
imagery (viewed January 2027, reference only; no Street View or Mapillary picture is saved or
shipped). Each building's style, walls, trim, roof, doors, shopfront, sign and visible fascia
name were recorded in `tools/blender/bratislava/bratislava_roads.json`:

- **Low flat-roof objects** (61 `low`): garages with roller doors, technical buildings with
  their `TS-?` labels (TS-1120, TS-1403, TS-1554, TS-1757, TS-1877, TS 650), workshop sheds,
  small utility boxes and low service buildings in white, cream, grey, green, brick and wood
  colours as seen in Street View. The garages on Pan?nska cesta have blue doors; the low
  buildings on Rusovsk? cesta and Jant?rov? cesta carry red roof edges/trim.
- **Kiosks and small shops** (15 `kiosk`, 10 `shop`): the kiosk row at N?mestie hrani?iarov and
  Osusk?ho (white/yellow kiosks with red and blue fascias), the wooden Kutl?kova kiosk, the
  newsstand-style kiosks, OMV on Einsteinova, and the low shops and pavilions along Mamateyova,
  Bos?kova and Einsteinova.
- **Family houses and garden buildings** (16 `house`): the old low houses along Viedensk? cesta
  (Kapitulsk? dvor / Star? Petr?alka), Rusovsk? cesta, Pan?nska cesta and the garden houses
  around Kutl?kova and Dra?diak, with cream, yellow, green and pink render and red or grey
  pitched roofs and chimneys.
- **Commercial, office and civic buildings** (25 `office`): the long mint-green panel office at
  1008217; the long pale-green ribbon-window factories on Bratsk? cesta; the grey-and-white
  ribbon block on Pan?nska cesta; the honey perforated-metal DORSIS commercial building
  (1005577, 22.4 m); the glass VZP building (1008201, 27.5 m); the Kraj supermarket
  (1010422, dark-blue fascia with "modern? Slovensk? potraviny" front); the V?EM university
  building on Furdekova (1014050, white ribbon windows with salmon-red vertical panels and
  V?EM entrance sign); the modern beige apartment block on Antolsk? (1013674); the
  pastries/bakery Kv?skov building on ?ustekova (1014071, cream walls, red tiled roof and
  "KVASOK TRADICNA PEKAREN" sign); the Mamateyova retail building (1015293, cream wall, orange
  band, shop arcade and canopy).
- **Renovated panel blocks** (19 `panel`): the pink-and-white panel row on Vy?ehradsk?
  (1007498, 1007500, 1007502), the white block with orange/red/yellow graffiti base and
  panels (1008272), the beige panel block with ground-floor shop arcade ERWIN/RAJ (1008093),
  the tall cream/colour-panel block with graffiti base and external stair (1010142, 46.4 m),
  and the grey/white block with yellow-red-green top panels and orange-framed windows
  (1010165, 11.1 m).
- **Special roadside structures**: the open concrete Romanova parking deck (1010341, marked
  PARKOVISKO, with parked cars on the upper deck) and the Nonstop Ob?erstvenie building
  bridging Mamateyova (1015279, open road passage under enclosed upper storeys on piers,
  preserving the road passage the map allows).

Guesses and simplifications: the outlines and heights are the game tiles and Overture/Osm
records; where Street View showed only trees or a fence (for example Kutl?kova 1013833/1013838/
1013839/1013843 and Dra?diak 1013841) the model keeps the plot's low building volume and colour
without inventing signs. The parking deck cars, roof plant and interior of the passage are
simplified; shop signs are limited to the fascia names legible in Street View or the OpenStreetMap
names, and blank fascias are left blank rather than invented.


### Set-back frontage objects added in the continuation (January 2027)

The follow-up pass added the **44** remaining frontage objects whose footprints lie 15?20 m from
the main-road centreline, bringing the batch to 148 models. Among them are the larger names the
first pass left out:

- **EINPARK Offices** (1005862, Einsteinova, 23.7 m): dark grey granite/glass office base and
  blue-glass curtain wall with EINPARK entrance sign.
- **Atrium** (1010749) and the RAVAK/glass block (1010733) on Einsteinova (23.0?30.3 m): fully
  glazed curtain-wall shopping/office blocks with dark fascia, white mullions and canopy, RAVAK
  red fascia sign.
- **Vysok? ?kola mana?mentu / City University** (1005454, Pan?nska cesta, 16.2 m): grey and
  white panel ribbon building with blue side accents and ground-floor CARSEN/shop fronts.
- **Dom kult?ry Zrkadlov? H?j** (1010403, Romanova, 10.7 m): white/grey banded cultural centre
  with large glazed entrance, red columns/sign and DOM KULTURY fascia.
- **Zimn? ?tadi?n HC Petr?alka 2010** (1015306, Mamateyova, 7.3 m): large low arena volume
  behind its tree screen, white/grey ribbon walls and blue-framed glazing.
- **MONACO** (1000027, Viedensk? cesta, 7.2 m): the red-and-gold casino/restaurant with grey
  pitched roof, gold-trimmed red bays and MONACO lettering.
- **PEK SNACK Ovsi?te** (1015285), **Select** (1005567, the OMV station shop), **Fresh corner**
  (1008213), **Viva** (1010693, dark grey pavilion with wood-slat bands), **Kraj**-style shops
  and garages, plus the modern glass corner block 1013677, the 1970s-80s panel row on
  Vy?ehradsk?/Romanova/Pan?nska/Budat?nska and the low houses and garages of Star? Petr?alka.

The continuation follows the same Street View review (January 2027, reference only) and the same
guesses: hidden buildings behind trees/screens keep their plot volume and visible colours, and
blank fascias stay blank. The 44 new GLBs add **0.98 MB** compressed (total 2.26 MB for 148
models).

Derived Bratislava data rerun after the batch: 24,462 lamps, 1,387 hidden spots, 474 forecourt cars and 93,602 bays in 4,574 of 4,908 car parks. The reserved bay in front of Stre?nianska 18 ended at [17.102755, 48.104484] (heading 93.73), matching `src/game/parked.ts` and `src/game/reservedBays.test.ts`.


## Remaining roadside shops, offices and services across all Bratislava districts (January 2027)

After Petr?alka, the same main-road review was extended to the whole Bratislava map. The generator
`tools/blender/bratislava/bratislava_roads.py` (renamed from `petrzalka_roads.py`) and its manifest
`bratislava_roads.json` now hold **561 plots**: the 148 Petr?alka objects above plus **413**
remaining non-residential roadside objects along class-0 main roads in all Bratislava districts.
Registry is now **2,625 models**.

### Scope and the rules followed

- **Included:** every unmodelled plot of kind `shop`, `civic` or `generic` whose outline comes
  within 20 m of a class-0 main-road centreline (or centroid within 22 m) anywhere in Bratislava:
  **413 plots across 44 areas and 90 road labels** (141 with an OpenStreetMap name, 133 with a
  fascia label, the rest left blank). They are 274 commercial/office/civic blocks (ribbon-window,
  grid-window and glass-curtain-wall styles), 92 low shops and **47 low flat-roof service/garage
  objects**.
- **Left to the standard shader, as GAME_RULES.md requires:** ordinary family houses
  (`home`, `y = v`), concrete panel blocks (`y = p`/`t`), and the tiny garden/road sheds
  (`small`, mostly 10?30 m?, height 3?4.4 m) that are drawn by `slovak.ts` and `slovakAreas.ts`.
  This is why the 413 are not every frontage plot in the city: the custom GLBs cover the
  non-residential roadside objects, not the thousands of houses and panel blocks the standard
  looks already draw. (The first 148 Petr?alka plots were requested as all remaining objects and
  include the named special structures there: the parking deck, the road passage, renovated
  panel blocks and the small kiosks/garages.)
- **Sources:** every plot was faced from the nearest Street View panorama (captured as temporary
  thumbnails, viewed January 2027, reference only; no Street View or Mapillary picture is saved,
  committed or shipped). Outlines and heights are the Bratislava tiles/Overture; building type
  (`kind`, `y`) comes from the map data. The manifest records per plot the style, walls, trim,
  roof, glazing, shopfront and fascia label. Named places (Westend Gate, Westend Plazza,
  Tatracentrum, Euroveum, Hotel Tatra, River Park 1/2, Twin City, Zwirn 2, Slovensk? sporite??a,
  Kerametal BC, Hurbanove kas?rne, Karma, Star? M?siar, Dom kult?ry Dev?n, Malaga Shop, etc.)
  follow the visible massing/colours of their Street View; unnamed plots have blank fascias.
- **Guesses and simplifications:** facade rhythms, exact floor counts, roof plant and shop
  layouts are representative summaries; where Street View was blocked by vehicles, trees or
  fencing the plot's map height, kind and the visible dominant colour set the style. One huge
  Kapitulsk? dvor compound (plot 1060683, 64,803 m?, h 9) is a white ribbon-window building on
  its large mapped footprint, not a surveyed elevation.

### Derived data after the full batch

Bratislava data was rerun: `index.ts`, `search.ts`, `lamps.ts` (**24,459 lamps**), `hidden.ts`
(**1,387** hidden spots), `forecourts.ts` (474 cars) and `carparks.ts` (**93,581 bays in 4,573 of
4,908 car parks**). The reserved bay in front of Stre?nianska 18 ended at
**[17.102755, 48.104484]** (heading 93.73), matching `src/game/parked.ts` and
`src/game/reservedBays.test.ts`. All 413 new GLBs are meshopt-compressed: **9.64 MB** (3.6?283.8
KB each); the 561-model batch totals 11.9 MB.
