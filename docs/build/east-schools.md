# Schools, nurseries and universities of Centrum and the east

Built in December 2026. This completes the school programme begun in the west: all remaining
school, nursery, art-school, college and university buildings of **Staré Mesto (Centrum)**,
**Ružinov and Nivy**, and **Nové Mesto with Koliba and the east** now have their own detailed GLB
models instead of the generic look.

- Script: `tools/blender/bratislava/east_schools.py`, using the same tested builder functions and
  palettes as `west_schools.py`.
- List: `tools/blender/bratislava/east_schools_list.py` with **188 plots**:
  - **66** in Staré Mesto / Centrum,
  - **80** in Ružinov rising from Nivy through Štrkovec, Trávniky, Ostredky, Pošeň and Trnávka,
  - **42** in Nové Mesto (including Koliba, Kramáre, Tehelné pole, Slovany, Zátišie and Ahoj).
- Kinds: **115 schools** (primary, secondary, gymnasiums, special schools, art schools and
  language schools), **30 nurseries** (materské školy and children's groups in their own school
  buildings), **42 campus/university buildings** and **1 tower** (the 70 m STU Faculty of Civil
  Engineering building).
- Files: `public/models/ba_<plot id>.glb`, compressed with `gltf-transform optimize --compress
  meshopt`, registered by `register.py` under `#<plot id>`.
- Tests: `bratislava.test.ts` checks that every named school, nursery or university building in
  the three western boroughs has a model; the same list and model registration is checked there
  for the west, and the east buildings are covered by the same model registration.

## What the models look like

Every model uses the real tile outline and height from `public/data/bratislava/tiles/`.

- **Old Town / Centrum historic schools and university palaces** (Staré Mesto, three-storey or
  lower, up to 3,200 m²) use one of three warm cream/ochre/rose plaster palettes with white
  window surrounds, deep sills, pilaster strips and a pitched tiled hipped roof (red or slate),
  so they sit in the historic streets rather than looking like modern blocks.
- **Other schools** use the west builder's school look: pale plaster in warm, pastel, white or
  modern glass palettes, white-framed windows with mullions, transoms and sills, coloured vertical
  stair accents, plinths, floor bands, a flat roof rim and roof plant; private / international
  schools use the wider-glazed modern palette.
- **Nurseries** are low 1–2 storey flat-roofed pavilions in the warm, mint or blue nursery
  palettes, with large classroom windows, coloured corner panels and a coloured entrance canopy.
- **Universities and colleges** are flat-roofed campus slabs or modern glass/ribbon buildings
  with ribbon windows and concrete or pale glass spandrels; the tallest is modelled as a pale
  tower.
- Every model has an entrance on its longest wall with steps, framed glass doors, a canopy and a
  short name over it; names are uppercase ASCII because the Blender font has no Slovak
  diacritics. Long names are shortened to fit; blank names mark annexes or unnamed buildings.

All 188 are kept under 4,000 triangles; the largest is the Ružinov school at plot 1038057
(3,882), followed by 1011418 (3,750), 1040138 (3,722) and 1026956 (3,570, forced to the
builder's reduced detail LOD), the STU tower 1013147 is 1,395, and most are 1,000–3,000.
The large or irregular footprints use the builder's reduced detail LOD.

## Sources and selection

- Overture Maps December 2026 building outlines, heights, classes and `education`/`school`/
  `kindergarten`/`university`/`college` subtypes, from the Bratislava extract.
- OpenStreetMap `amenity=school`, `kindergarten`, `college`, `university` and `building=school`
  ways and relations with names, addresses and school websites; cross-checked with the official
  lists of Bratislava city boroughs and the school websites for Staré Mesto, Ružinov and Nové
  Mesto (checked December 2026).
- Where OSM gave a school name and the tile name held a shop or former business (for example
  Gymnázium Grösslingová, Fakulta managementu UK, Rektorát STU, ZUŠ Miloša Ruppeldta), the OSM
  school name was used for the model lettering.
- No Mapillary, Google or satellite images are copied into the repo for these models; façades are
  part of the same architectural palettes as the west schools (see `west-looks.md`,
  `west-schools.md`).

## Left out

- Dormitories and student halls (marked `dormitory` or `residential`) are left to the generic
  campus look; they are not teaching buildings.
- Private day-care centres and children's playrooms in flats or offices (`Detské centrum Hrošík`,
  `DC Ihrisko`, `Detské kráľovstvo`, `Lienka`, etc.) are not given school models.
- Non-school buildings that Overture or OSM tags as education or that matched keywords:
  Umelecká galéria SVÚ (gallery), Divadlo K (theatre), Univerzitná nemocnica – riaditeľstvo
  (hospital office), Jazyková škola Class inside Poliklinika Átrium, Akadémia bojových umení, and
  the academic library of Comenius University (library, not a teaching building).
- Small school canteens and annexes without a school name are modelled as annexes of their
  school where they are separate plots; garages, sheds and gatehouses remain generic.

## Guesses

- Colours, window rhythm, roof style, sign size and entrance side are stylised by kind and
  palette, not surveyed building by building. The real footprints and heights are the map's.
- The historic-roof rule for Centrum is a height/area heuristic (≤22 m and ≤3,200 m² on a civic
  plot), so a few modern buildings in the old town carry a pitched roof and some older ones stay
  flat.
- University building kinds and heights beyond the map fallback heights are simplified.
- Names on the models are shortened uppercase ASCII; full Slovak names stay in the map tiles and
  OSM.

## Rebuild

```sh
"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" --background \
  --python tools/blender/bratislava/east_schools.py -- <raw folder> [plot ids...]
# compress each raw ba_<id>.glb with gltf-transform optimize --compress meshopt into public/models
python tools/blender/bratislava/register.py
```

Then rebuild lamps, hidden spots, forecourts, car parks and search for Bratislava as needed after
the models are added.
