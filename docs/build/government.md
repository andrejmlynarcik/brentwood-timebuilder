# Comenius University at Šafárikovo námestie, the Ministry of Interior, the Palace of Justice and government institutions in every town

Built on 31 December 2026. This batch fills the last plain university/government objects and
makes **every government institution building in every town** a modelled building, not a generic
block. The rule is recorded in `GAME_RULES.md`.

## Šafárikovo námestie / Ministry of Interior / Palace of Justice

`tools/blender/bratislava/safarikovo.py` draws **57 remaining non-park buildings within 130 m of**
the Comenius University academic library at Šafárikovo námestie (`1012640`), the Ministry of
Interior (`1012569`) and the Palace of Justice (`1014673`), the fixed list `SAFARIKOVO` in
`gov_lists.py`. The existing models in the area are skipped: Justičný palác (`ba_1014673.glb`,
from `history.py`), Filozofická fakulta UK `1012556`, Coburgov palác `1012734`, the art gallery
`1012742` and others.

- **Comenius University / Academic Library at Šafárikovo námestie (`1012640`, 4,772 m², 16.6 m)**:
  a custom three-storey classical palace block on its real outline: cream/ochre plaster,
  rusticated plinth, floor bands, rows of tall framed windows with sills and pediments, pilaster
  strips, deep cornice, hipped red tile roof and a columned central entrance carrying
  **"UNIVERZITA KOMENSKEHO"**. 3,951 triangles, top 20.1 m with the roof (the map height 16.6 m
  is the eaves).
- **Ministry of Interior of the Slovak Republic (`1012569`, 2,540 m², 17.3 m)**: a custom modern
  government office block with pale stone piers and spandrels, blue ribbon glazing, a recessed
  glazed entrance under a flat canopy, roof plant and **"MINISTERSTVO VNUTRA SR"** on the front.
- **Justičný palác (`1014673`, 13.6 m)**: already modelled by `history.py` (pale-yellow court
  palace with courtyard, slate roofs, chimneys and copper cupola); it is the anchor of the
  eastern part of the radius and is not rebuilt here.
- **Surrounding buildings (54 more)**: old town houses and shops use `core.py` after their
  Overture shapes were added to `shapes.json` by `add_shapes.py`; the modern apartment blocks
  and hotels (including **Hotel Krym** `1012656`) and department store `1012575` (**PEEK &
  CLOPPENBURG**) use the campus/tower builder; tiny kiosks get a flat-roofed hut.

## All remaining Bratislava government institutions (92 plots)

`tools/blender/bratislava/institutions.py` draws the remaining 92 unmodelled state/public
institution plots (`GOV_SK` in `gov_lists.py`, names in `GOV_NAMES`). They come from Overture
`government_office`, `courthouse`, `police_station` and `fire_station` places, matched to tile
plots, crossed with Slovak names in the tiles:

- **Ministries and state offices**: finance, transport, foreign affairs, justice, culture,
  health, agriculture, education, defence, tourism and sport, work/social affairs, government
  agencies (statistics, anti-monopoly/public procurement, nuclear supervision, financial
  administration, customs, tax offices, cadastre/geodesy, metrology, state treasury, state
  material reserves, public health, drug control, etc.).
- **Courts and prosecution**: Najvyšší súd SR `1008873`, Mestské súdy Bratislava II/III/IV,
  Okresný súd Bratislava V, Okresná prokuratúra Bratislava IV, Justičný palác (already in
  `history.py`).
- **Police, fire and rescue**: Prezídium Policajného zboru SR, Krajské/Okresné riaditeľstvo PZ,
  dopravné inšpektoráty, cudzinecká polícia, železničná polícia, obecná/mestská polícia, hasičské
  a záchranné zbory HS 1/HS 5, DHZO Ružinov, Operačné stredisko záchrannej zdravotnej služby.
- **Municipal offices**: Staré Mesto, Nové Mesto, Ružinov, Petržalka, Dúbravka, Karlova Ves,
  Lamač, Devín, Bratislavský samosprávny kraj, Magistrát hl. mesta SR, Úrad práce, Sociálna
  poisťovňa a pobočky, Štátna pokladnica, klientske centrum/Okresný úrad.

Palettes: courts (cream historic with pitched tile roof where low), police (blue-grey),
fire (red-grey), ministries/offices (white/blue or cream stone); tall offices use the tower kind.
All are under about 4,000 triangles except a few large ministry/hospital-type blocks, and the
names are short ASCII capitals.

## UK towns (5 remaining government buildings)

`tools/blender/uk_government.py` models the five unmodelled government/civic plots on the
Brentwood map: **Laindon Traffic Police HQ** (`137869`), **Romford County Court** (`73470`),
**Romford Fire Station** (`68796`), the second **Fire Station** (`127495`) and **Crown
Buildings** (`67951`). They use the civic-block drawing shared with `uk_hospitals.py`, with
police/court/fire/crown palettes and their names over the entrance; files `ukgov_<plot>.glb`,
keyed `#<plot>` in `glbModels.ts`. Existing models for Brentwood Town Hall, Brentwood Library
and Fire Station, Havering Town Hall, Romford/Hornchurch libraries, police stations, fire
stations, magistrates' court and the other town halls/civic buildings are not duplicated.

## Sources and guesses

- Outlines, heights, use classes and names: Overture Maps December 2026 (`building.parquet`,
  `place.parquet` with `government_office`, `courthouse`, `police_station`, `fire_station`),
  `public/data/bratislava/tiles` and `public/data/tiles` / `src/game/plotNames.ts` for the UK.
- **Guesses:** palace/ministry façades, window rhythm, pilasters, cornices, roof pitches,
  entrance portals, canopy sizes, roof plant, signs and palette choices are typical
  architectural impressions, not surveys of each building. The "UNIVERZITA KOMENSKEHO" sign is
  placed on the longest wall of the academic library/UK plot; the map tile names it *Akademická
  knižnica UK*, and the real university buildings at Šafárikovo námestie share the block.
  Whether a small office is one or several floors, and whether a government body occupies a
  mixed-use building (e.g. ministry floors above shops), is simplified. Foreign embassies,
  cemeteries, research institutes of SAV, state-owned companies and Austrian border
  fire/police stations are not part of this government-institution list.

After replanning the Bratislava car parks with these models the reserved bay in front of
Strečnianska 18 sits at 17.102755, 48.104484; `parked.ts` and `reservedBays.test.ts` use it.
