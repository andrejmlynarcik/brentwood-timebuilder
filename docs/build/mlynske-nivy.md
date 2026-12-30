# The Mlynské nivy quarter between Most Apollo and BBC V

Built in December 2026. The office and residential buildings that stand from
Košická and Landererova street by Most Apollo up to Bratislava Business Center V
inclusive, on Mlynské nivy. They are hand-made GLBs in the same pass as the
riverfront and the lake: real plot outlines and heights from the map tiles,
looks from Mapillary and Street View photos (reference only, none saved or
shipped). Drawn by `tools/blender/bratislava/mlynske.py`; models are
`public/models/ba_<plot id>.glb`, keyed `#<plot id>` in `models.ts`.

## Models

| Key | Plot | Name in the map data | Top (m) | Look |
|-----|------|----------------------|---------|------|
| klingerka | 1015576 | Klingerka Bratislava (P) | 106.4 | slender terracotta-and-white tower, white loggia parapets, grey podium with terracotta columns |
| landererova12 | 1015547 | Landererova 12 | 49.4 | terracotta office with a dense white window grid and a tall base |
| dyards_a | 1015564 | (Downtown Yards) | 33.2 | pale residential tower, windows and balconies with glass rails |
| dyards_b | 1015565 | (Downtown Yards) | 27.7 | the same, lower |
| dyards_c | 1015568 | (Downtown Yards) | 24.2 | the same, lower |
| dyards_5 | 1015567 | Downtown Yards 5 | 22.4 | pale flats, fewer balconies |
| dyards_low | 1015566 | (Downtown Yards) | 11.5 | low pale block with ribbon windows |
| bcb | 1024104 | Business Center Bratislava | 28.4 | blue glass with white floor bands and orange vertical accents |
| themill | 1026399 | The Mill | 57.7 | blue glass, white mullions and fins, crown band |
| discovery | 1024098 | Discovery Residence | 70.4 | tall white residential tower, glass balconies |
| mlyn44 | 1024101 | (Mlynské nivy 44) | 27.2 | white grid slab on a dark shop base |
| bbci | 1026773 | Bratislava Business Center I | 16.8 | pale grid office |
| bbciplus | 1026778 | Bratislava Business Center I Plus | 20.9 | pale grid office |
| bbciii | 1024622 | Bratislava Business Center III | 19.4 | pale grid office |
| bbciv | 1024607 | Bratislava Business Center IV | 23.4 | pale grid office |
| bbcv | 1026419 | Bratislava Business Center V | 32.4 | pale grey panel grid with blue-glass accents |
| seps | 1026450 | Slovenská elektrizačná prenosová sústava | 22.4 | pale grid office |
| apollo2_a … apollo2_d, apollo2_f, apollo2_g | 1024428, 1024452, 1024501, 1024545, 1024427, 1024079 | Apollo II - A … D, F, G | 29–34 | pale frame grid with blue-grey glass and dark shop base |
| apollo2_e, apollo2_h | 1024516, 1024089 | Apollo II - E, H | 63.8, 65.3 | blue-glass towers with white bands, mullions and fins |
| foodgarden | 1024325 | Food Garden Apollo | 24.3 | grey clad block, glazed food hall, green fascia with orange "FOOD GARDEN" |

26 models, each under 4,000 triangles in raw form (`klingerka` 3,798, `bbc v`
3,667, `landerova12` 3,995; the smallest is `bcb` at 493).

## Sources

- Outlines, heights, names: `public/data/bratislava/tiles` (Overture Maps).
- Mapillary photos (looked at, not kept): jose1711 and istefanos 2018–2019
  (Landererova 12, the white panel blocks by BBC V, the older Mlynské nivy
  buildings), moon4 2025-03-05 along Plynárenská and Mlynské nivy (white grid
  slabs, glass offices, the curved glass corner), mapfool and hajty 2024–2025
  (Klingerka area, mostly building site), istefanos 2021.
- Google Street View (looked at in the browser, March 2026; imagery March–April
  2025): Pribinova and Prístavná (Klingerka: terracotta stripes and white
  loggias), 15 Prievozská (Apollo II curtain walls), 6 Prievozská (grey slab
  and glass-and-orange offices), 46 Mlynské nivy and 44 Mlynské nivy (white
  grid slabs, white bands with orange panels), 6 Plynárenská.

## Guesses

- The four builders (`grid`, `glass`, `homes` and `klingerka`) give every
  building of a family the same pattern with its own colours, floor height and
  bay width. Exact window counts, pier widths, spandrel heights and roof plant
  are chosen to read well, not surveyed.
- Which Apollo II parts have orange accent strips (`apollo2_*`), the orange
  accents on `bcb`, and the accent bays on `bbcv` are impressions from the
  photos; not every facade has been seen up close.
- Klingerka's tower footprint is taken as 40 % of the plot's long side and 56 %
  of its short side on the axis of the podium outline; the real tower stands on
  a smaller part of the podium. Its crown is a simple pale-glass cap.
- The Mill and Discovery Residence were finished after most Mapillary photos
  of the street; their heights come from the map, their glass and balcony looks
  from the 2025 street photos and the earlier 2018–2019 views of the site.
- "FOOD GARDEN" lettering is placed on the longest wall facing the camera; the
  real sign is on the Prievozská front.
- Roofs are flat with rim parapets and simple air units, as none of these
  buildings has a roof that can be seen from the street.

## Not in this batch

The small old houses and sheds south of Mlynské nivy (Mlynské nivy 20–40, the
`home v` and low `generic f` plots), the parking decks and service buildings
(`1026412`, `1026422`, `1026427`, `1026429`, `1026475`, `1026442`, `1026776`),
and the three taller blocks at `1026769`, `1026781`, `1026812` in Ružová dolina
remain drawn by the generic code (`slovak.ts` / `slovakAreas.ts`).
