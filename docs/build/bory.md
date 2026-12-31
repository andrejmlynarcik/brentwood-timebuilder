# Bory: Bory Mall, Bory hospital and the surrounding buildings

Built on 31 December 2026. `tools/blender/bratislava/bory.py` draws **all 50 non-park buildings
within 400 m of Bory Mall (plot 1062756) or Bory hospital (plot 1062753)**, the fixed list `BORY`
in `nearby_lists.py`. The area is the new Bory district at the north-west edge of the map.

## The two main buildings

- **Bory Mall (`1062756`, 40,228 m², 7.4 m)**: a two-storey cream/grey shopping centre on its
  real large outline, with a dark plinth, a continuous red fascia band, long strip windows,
  glazed shop bays along the long walls, three glazed entrance porches with canopies, two
  **"BORY MALL"** boards on the main fronts, and a flat roof with seven air-handling units and
  solar panels. 2,402 triangles.
- **Nemocnica Bory (`1062753`, 11,761 m², 16.4 m)**: a five-storey white hospital block with
  orange-red and blue accents, ribbon glazing, a glazed main entrance with canopy and
  **"NEMOCNICA BORY"**, plus a raised rooftop helipad pad with a red ring and white H mark.

## The 48 neighbours

- **Retail and services**: Möbelix (`1062747`) with a red **"MOBELIX"** fascia, T.O.P. AUTO
  (`1063226`), AUTOPOLIS Hyundai centre (`1062752`), Calzedonia (`1063211`), Bory 1 (`1062755`),
  Bory 2 (`1063223`), a Bory retail/warehouse unit (`1063216`, `1062741`), two unnamed large
  storage/retail blocks (`1062469`, `1047706`), and thirteen small kiosks/shop units around the
  mall, including a **"DEICHMANN"** unit. The big boxes use the shared `shops.shed()` builder
  (panelled walls, fascia, glazed bays, roof plant); the tiny units get a flat-roofed kiosk model
  with glazing, plinth and a coloured fascia.
- **Apartments**: fourteen modern 4–7 storey blocks along the western edge of Bory
  (`1062470`, `1062474`, `1062730`, `1062731`, `1062732`, `1062734`, `1062737`, `1062738`,
  `1062739`, `1062740`, `1062742`, `1062744`, `1062746`, `1062750`) use the campus builder's
  tower/campus ribbon-window palettes, with flat roofs and roof plant.
- **Small houses and outbuildings**: the older low houses on the southern edge of the Bory
  fields (`1047688`, `1047699`, `1047720`, `1048955`, `1048956`, `1062743`, etc.) get the
  pitched-roof `school_village` house look or a small kiosk model for footprints under 20 m².

## Sources and guesses

- Outlines, heights, classes and names: Overture Maps extract (December 2026), `tiles.py`
  tiles and `nearby_lists.py`. Bory Mall, Bory hospital, Bory 1/2, Möbelix, T.O.P. AUTO,
  Autopolis, Calzedonia and Deichmann names come from the tiles/Overture.
- Reference: Bory Mall and Nemocnica Bory public descriptions and map/satellite footprints
  (shopping centre with a large car park and Bupi playground; the new five-storey hospital with
  a rooftop helipad). No Google or Mapillary image is saved or copied.
- **Guesses:** façade colours and materials, fascia colours and sign sides, entrance positions
  and canopy sizes, the helipad position on the roof, window rhythm, roof plant count, the
  function of the unnamed blocks (`1062469`, `1062741`, `1047706` as retail/storage sheds),
  the exact look of Bory 1/2, and the apartment palettes. The tile heights (3–4.4 m for the
  smallest shops and 13.4–22.4 m for the apartments) are kept.
- Bory hospital is built once by `bory.py`; `hospitals.py` also lists its plot but that copy is
  skipped in the final model directory so the custom hospital model wins.
