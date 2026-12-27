# Herongate outlying places: check against reference imagery, December 2026

Main source: Google satellite view of the Herongate outlying sites (viewed Dec 2026) and the game tile outline data. Reference only; no Google image or tile data is kept or redistributed.

All 7 sites built by `build_herongate.py` (tiles 20_3 to 24_3) as `hrp_<plot id>.glb` in `public/models/`: 2 shops and the Methodist church, 2 sports grounds, a village green and woodland. Every model is `ok` or `minor`; none is known to be wrong.

Status key: **ok** = shape, height and materials match the aerial view at map scale; **minor** = right shape and colour, small differences (sign wording, ornament simplified, guessed layout or procedural planting).

## Shops and church

- **Herongate Cycles** (plot 38837): **ok**. Herongate Cycles: single-storey pale-rendered shop with red clay gable roof, cycle-blue fascia lettered HERONGATE CYCLES, glazed shopfront with posters and side windows; tarmac front strip, three cycle hoop racks, bollards and bin. Note: Shopfront and cycle racks are simplified.
- **Herongate Store** (plot 38775): **ok**. Herongate Store: single-storey cream-rendered shop with red clay gable roof and brick chimney, bottle-green fascia lettered HERONGATE STORE, glazed front with posters and side windows; tarmac front strip, flowerbed, bench, bin and two trees. Note: Shopfront details are simplified.
- **St Andrew's Methodist Church** (plot 38680): **minor**. St Andrew's Methodist Church: two staggered cream-rendered gabled ranges with slate roofs and zinc vents, blue fascia lettered ST ANDREW'S METHODIST CHURCH, central blue double doors with stone canopy; tarmac forecourt strip and bollards. Note: Window layout and rear walls are simplified; the two ranges follow aerial view.

## Sports grounds and green

- **Herongate Athletic FC** (plot 41510): **minor**. Herongate Athletic FC: football ground with a full-size grass pitch and a smaller 3G training pitch on mown surrounds, flat-roofed pale clubhouse with blue fascia lettered HERONGATE ATHLETIC FC and roof unit, car park with cars, tarmac drive, paths, benches, bins, lamps and scattered trees. Note: Pitch positions, parking layout and tree planting are approximate; markings are simplified.
- **Herongate Athletic FC Playing Fields** (plot 40382): **minor**. Herongate Athletic FC playing fields: full-size grass football pitch on a mown surround, three wildflower areas, four paths, perimeter tree line, scattered park trees, benches, bins and lamps. Note: Pitch position, wildflower patches, path lines and planting are approximate.
- **The Green** (plot 40384): **minor**. The Green: long narrow village green with a winding spine path, three wildflower patches, scattered trees, six benches beside the path, three bins and four lamps. Note: Path line, patch positions, planting and furniture are approximate.

## Woodland

- **Herongate Wood** (plot 122638): **minor**. Herongate Wood: ancient woodland with five rides and four flower glades, a dense canopy of oaks, birches, conifers and tall trees, understorey shrubs and benches, lamps and bins along the rides. Note: Tree, shrub and glade positions are procedural; ride lines, benches, lamps and bins are approximate.

## Method

- Geometry: hand-written Blender Python builders in `tools/blender/herongate-places/` (`build_herongate.py` and the shared low-poly helpers in `tools/blender/outlying-places/opl_core.py`), run headless by `opl_runner.py`.
- One model per plot, origin at the plot centroid on the ground, +X east, +Y north, metres; heights follow the aerial reference and typical storey heights. Extra features outside the tile outline (pitches, car parks, play areas, lakes where tile data has none, and trees) are included where they help the site read at ground level.
- Export: Y-up, single root object, materials prefixed `HRP_`; exports are meshopt-compressed (`--compress meshopt --join false --palette false --simplify false --instance false`), so material names survive.
- Site outline and plot centroid come from the game tiles; building footprints, colour, storeys and signs are read from the aerial view or typical forms for the building type. Where detail could not be read it is guessed and flagged in that model's `hrp_<plot id>-sources.md`.
- The exports are in `public/models/hrp_<plot id>.glb`, keyed `"#<plot id>"` in `src/game/glbModels.ts`; `manifest.json` lists plot, name, file, origin, triangles and source.
