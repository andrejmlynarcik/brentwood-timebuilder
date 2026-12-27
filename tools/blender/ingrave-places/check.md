# Ingrave outlying places: check against reference imagery, December 2026

Main source: Google satellite view of the Ingrave outlying sites (viewed Dec 2026) and the game tile outline data. Reference only; no Google image or tile data is kept or redistributed.

All 6 sites built by `build_ingrave.py` (tiles 16_8 to 20_4) as `inp_<plot id>.glb` in `public/models/`: 1 shop, 3 church, school and hall buildings, and 2 open spaces. Every model is `ok` or `minor`; none is known to be wrong.

Status key: **ok** = shape, height and materials match the aerial view at map scale; **minor** = right shape and colour, small differences (sign wording, ornament simplified, guessed layout or procedural planting).

## Shop, church, school and hall

- **A&S Supermarket** (plot 33111): **ok**. A&S Supermarket: single-storey cream-rendered supermarket with red clay gable roof, red fascia lettered A&S SUPERMARKET, full-height glazed front with posters, side windows, tarmac forecourt strip, bollards, bin and a small rear tree. Note: Rear walls and exact window sizes are simplified.
- **St Stephen's Church** (plot 32998): **minor**. St Stephen's Church: pale-rendered parish church with red clay roofs, west tower with clock and shingled spire, chancel, porch, tall windows and cross; churchyard with about 26 gravestones, path, bench, bin and trees. Note: Tower, spire and window tracery are simplified; gravestone positions are procedural.
- **Ingrave Johnstone C of E School** (plot 36864): **minor**. Ingrave Johnstone C of E School: long single-storey brown-brick school range with slate gable roof, navy fascia lettered INGRAVE JOHNSTONE C of E SCHOOL, tall windows and entrance; tarmac hard playground with netball court and goals, staff parking bays with cars, bench, bin and trees. Note: Court markings, bay layout and rear walls are simplified.
- **Three Arch Bridge Community Hall** (plot 31808): **ok**. Three Arch Bridge Community Hall: single-storey pale-rendered hall with zinc gable roof, green fascia lettered THREE ARCH BRIDGE HALL, glazed entrance and tall windows; tarmac front apron, two flower planters, bench and bin. Note: Rear walls and window details are simplified.

## Woodland and common

- **Birches Wood** (plot 34793): **minor**. Birches Wood: woodland with four rides, three flower glades, a dense canopy of oaks, birches, conifers and tall trees, understorey shrubs and benches, lamps and bins along the rides. Note: Tree, shrub and glade positions are procedural; ride lines, benches, lamps and bins are approximate.
- **Ingrave Common** (plot 38687): **minor**. Ingrave Common: meadow common with three winding paths, three lighter mown grass areas, four wildflower patches, scattered meadow trees, an edge tree belt and shrubs. Note: Path lines, mown areas, wildflower patches and planting are approximate.

## Method

- Geometry: hand-written Blender Python builders in `tools/blender/ingrave-places/` (`build_ingrave.py` and the shared low-poly helpers in `tools/blender/outlying-places/opl_core.py`), run headless by `opl_runner.py`.
- One model per plot, origin at the plot centroid on the ground, +X east, +Y north, metres; heights follow the aerial reference and typical storey heights. Extra features outside the tile outline (pitches, car parks, play areas, lakes where tile data has none, and trees) are included where they help the site read at ground level.
- Export: Y-up, single root object, materials prefixed `INP_`; exports are meshopt-compressed (`--compress meshopt --join false --palette false --simplify false --instance false`), so material names survive.
- Site outline and plot centroid come from the game tiles; building footprints, colour, storeys and signs are read from the aerial view or typical forms for the building type. Where detail could not be read it is guessed and flagged in that model's `inp_<plot id>-sources.md`.
- The exports are in `public/models/inp_<plot id>.glb`, keyed `"#<plot id>"` in `src/game/glbModels.ts`; `manifest.json` lists plot, name, file, origin, triangles and source.
