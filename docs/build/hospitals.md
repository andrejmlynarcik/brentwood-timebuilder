# Hospital buildings of Bratislava and the UK towns

Built on 31 December 2026, and made a standing rule in `GAME_RULES.md`: **every hospital building
in every town gets its own detailed model, not the generic house/school/campus code.**

## Bratislava (`tools/blender/bratislava/hospitals.py`)

63 plots (`nearby_lists.HOSPITALS`): every tile plot matched to an Overture building classed
`hospital` or `medical`, plus the unclassified service pavilions of the Kramáre and NOÚ campus.
Bory hospital (`1062753`) is drawn by `bory.py` instead and skipped here.

- **Kramáre and NOÚ**: the large pavilions and blocks around Limbová and Klenová, including
  `1016143` **"NEMOCNICA KRAMARE"**, `1016046` **"NUSCH"**, `1016366` **"NARODNY ONKOLOGICKY
  USTAV"**, `1016373` **"PAVILON RADIACNEJ ONKOLOGIE"**, `1016558` **"PAVILON M"**, `1016082`
  **"BLOK A"** (40.4 m tower), `1016088` **"NEMOCNICNA LEKAREN"**, `1016050` **"DIAGNOSTICKE
  CENTRUM"**, parking `1016098`, service pavilions `1016101`, `1016106`, `1016110`, `1016114`,
  and `1002955` **"BLOK D"**.
- **Ružinov**: `1028802` **"FAKULTNA NEMOCNICA RUZINOV"** (18,872 m², the largest hospital
  footprint in the batch, LOD fallback), `1028481` **"PAVILON D"**, `1031078`.
- **Petržalka / Nemocnica sv. Cyrila a Metoda**: blocks A, B, D, E, H and the main block
  `1011999` **"NEMOCNICA SV. CYRILA A METODA"**, plus nearby polyclinics.
- **Staré Mesto, Milosrdní bratia and clinics**: `1008708` **"UNB NEMOCNICA STARE MESTO"**,
  `1011287` **"ONKOLOGICKY USTAV SV. ALZBETY"**, `1012756` **"BEZRUCOVA OFFICES"**,
  `1013169` **"UNIVERZITNA NEMOCNICA BRATISLAVA"**, `1013351` **"POLIKLINIKA MYTNA"**,
  `1006231` **"NEMOCNICA KOCH"**, `1008754` **"CHIRURGICKE CENTRUM"**.
- **Other sites**: Nemocnica AGEL `1001322`, Železničná nemocnica `1020372`, ortopedická
  nemocnica `1021834`, Poliklinika Šustekova `1014168`, Strečnianska `1007838`, Tehelná
  `1022700`, ProCare Betliarska/Central, AGEL Clinic, Mlynská dolina, Lamač, Drieňová,
  Rovniakova, Asklepios, Poliklinika Mýtna and the remaining Overture hospital/medical plots.
- Look: the west/east campus builder (`west_schools.build_school`) with four hospital palettes
  (`hospital_white`, `hospital_cream`, `hospital_grey`, `hospital_pink`), ribbon windows,
  orange-red/blue accents, flat roofs and roof plant. Tall blocks use the `tower` kind; the main
  sites carry their names over the entrance in ASCII capitals. 63 raw files `ba_<plot>.glb`,
  all under about 4,400 triangles (most 500–2,500); two large towers reach about 4,300–4,400.

## UK towns (`tools/blender/uk_hospitals.py`)

14 plots in `src/game/glbModels.ts` as `#<plot>` with `ukmed_<plot>.glb`:

| Plot | Building | Notes |
|---|---|---|
| 25805 | Hartswood Hospital (Spire), Warley | brick hospital block, flat roof with plant |
| 69773 | St Francis Hospice, Havering-atte-Bower | white hospice block |
| 67421 | Queen's Hospital annex, Romford | annex beside the existing `#63735` main hospital model |
| 121171 / 121172 | Orsett Hospital | brick hospital block and annex |
| 112982, 106325, 79674, 91316, 81458, 126869, 73067, 142003, 138960 | Deal Tree, Cranham, Rosewood, Westland, Elm Park, Langdon Hills, Romford Community Health, Wood Lane and Noakbridge health/medical centres | two-storey brick or white clinics with entrance canopies and names |

Already modelled before this batch and not duplicated: Brentwood Community Hospital
(`br_hospital.glb`), Nuffield Health Brentwood (`nuffield.glb`), Queen's Hospital main block
(`#63735`), Harold Wood Polyclinic (`#16210`, `#16262`), Harold Hill Medical Centre (`#17040`),
Ongar War Memorial Medical Centre (`#143119`) and several small named clinics.

Look: British brick or white-rendered two-storey blocks on the real tile outline, sash-style
framed windows, a flat roof with trim rim and plant, a glazed double-door entrance, a flat
canopy and a blue or white name board.

Guesses: the building storeys come from the tile heights (6–10 m); whether each small centre is
one or two storeys, its brick/white palette, window rhythm, canopy and sign side are typical
rather than surveyed. The Overture/OSM names supply the signs. Hartswood, St Francis and
Orsett are placed by their tile names/coordinates; Orsett's two blocks are treated as the
hospital and its annex. Basildon University Hospital is outside the Brentwood tile coverage
and no plot exists for it.
