# Ingatestone outlying places: check against reference imagery, December 2026

Main source: Google satellite view of the Ingatestone outlying sites (viewed Dec 2026) and the game tile outline data. Reference only; no Google image or tile data is kept or redistributed.

All 8 sites built by `build_ingatestone.py` (tiles 24_20 to 26_21) as `igp_<plot id>.glb` in `public/models/`: 3 schools and halls, 1 cafe, and 4 recreation grounds and allotments. Every model is `ok` or `minor`; none is known to be wrong.

Status key: **ok** = shape, height and materials match the aerial view at map scale; **minor** = right shape and colour, small differences (sign wording, ornament simplified, guessed layout or procedural planting).

## Schools, halls and cafe

- **Ingatestone Junior School** (plot 122975): **minor**. Ingatestone Junior School: two-storey flat-roofed brown-brick teaching block with cream-brick upper band, navy INGATESTONE JUNIOR SCHOOL fascia, roof plant and skylights; single-storey cream-brick hall block with HALL fascia and flat roof; tarmac games yard with painted court, small goals and staff parking bays with cars, bike shelter, bins, bench and corner trees. Note: Roof plant, skylights, court markings and parking layout are simplified; rear walls and exact window sizes are inferred from aerial view.
- **Ingatestone Infants School** (plot 123287): **minor**. Ingatestone Infants School: single-storey brown-brick main classroom range with slate gable roof, navy INGATESTONE INFANTS SCHOOL fascia and entrance, cream-brick gabled hall wing at right angles, roof vents, tarmac playground with painted games court and small goals, marked bays with cars, benches, bin and boundary trees. Note: Roof vents, court markings and bay layout are simplified; rear walls and window sizes are inferred from aerial view.
- **Christie Hall** (plot 123060): **ok**. Christie Hall: single-storey pale-rendered hall with long zinc gable roof, three rooflights, green fascia lettered CHRISTIE HALL, glazed entrance and tall windows; tarmac apron along the front, bins, bench and lamp. Note: Roof lights and rear walls are simplified.
- **The Lounge Cafe** (plot 124229): **minor**. The Lounge cafe: single-storey cream-rendered cafe with red clay gable roof, bottle-green fascia reading THE LOUNGE and COFFEE & KITCHEN, green awning, front terrace paving with two picnic tables, flowerbed, bench, bin and trees. Note: Awning, terrace furniture and planting are simplified.

## Recreation grounds and allotments

- **Fair Field** (plot 123769): **minor**. Fair Field: large grass recreation ground with a senior grass football pitch and a 3G pitch on lighter mown surrounds, two wildflower meadow patches in the west and north-west, perimeter tree belt, scattered field trees, four paths linking entrances to the pitches, small play area with swings and sandpit by the north-west corner, benches, bins and lamps. Note: Pitch positions, play equipment, path lines and planting are approximate; pitch markings are simplified.
- **Ingatestone Bowling Club** (plot 124840): **ok**. Ingatestone Bowling Club: bowling green with rink markings, flag and timber ditch surround, perimeter fence and hedge, small flat-roofed green-keeper's store, bench, bin and four corner trees. Note: Rink markings and club furniture are simplified.
- **BMX Track** (plot 124940): **minor**. BMX track: contoured dirt track loop set inside a fenced grass plot, with bumps, berms and start gate, mown infield, bench, bin and corner trees. Note: Track shape, bumps and gate are simplified.
- **Stock Lane Allotments** (plot 124839): **minor**. Stock Lane Allotments: allotment site laid out on a 72-degree grid with rows of soil beds and crop strips, timber sheds, greenhouses, water butts and compost bins, hedge border, internal path grid, notice board, bench and a few trees. Note: Plot grid, shed and crop mix and planting are simplified; individual plot uses are guessed.

## Method

- Geometry: hand-written Blender Python builders in `tools/blender/ingatestone-places/` (`build_ingatestone.py` and the shared low-poly helpers in `tools/blender/outlying-places/opl_core.py`), run headless by `opl_runner.py`.
- One model per plot, origin at the plot centroid on the ground, +X east, +Y north, metres; heights follow the aerial reference and typical storey heights. Extra features outside the tile outline (pitches, car parks, play areas, lakes where tile data has none, and trees) are included where they help the site read at ground level.
- Export: Y-up, single root object, materials prefixed `IGP_`; exports are meshopt-compressed (`--compress meshopt --join false --palette false --simplify false --instance false`), so material names survive.
- Site outline and plot centroid come from the game tiles; building footprints, colour, storeys and signs are read from the aerial view or typical forms for the building type. Where detail could not be read it is guessed and flagged in that model's `igp_<plot id>-sources.md`.
- The exports are in `public/models/igp_<plot id>.glb`, keyed `"#<plot id>"` in `src/game/glbModels.ts`; `manifest.json` lists plot, name, file, origin, triangles and source.
