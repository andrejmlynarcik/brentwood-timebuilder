# Chipping Ongar outlying places: check against reference imagery, December 2026

Main source: Google satellite view of the Chipping Ongar outlying sites (viewed Dec 2026) and the game tile outline data. Reference only; no Google image or tile data is kept or redistributed.

All 8 sites built by `build_ongar.py` (tiles 5_28 to 6_30) as `ogp_<plot id>.glb` in `public/models/`: 2 shops, 3 parks and playgrounds, woodland, allotments and meadow. Every model is `ok` or `minor`; none is known to be wrong.

Status key: **ok** = shape, height and materials match the aerial view at map scale; **minor** = right shape and colour, small differences (sign wording, ornament simplified, guessed layout or procedural planting).

## Shops

- **Londis Four Wantz** (plot 143116): **ok**. Londis Four Wantz: compact single-storey cream-rendered convenience store with flat roof and two roof units, green fascia lettered LONDIS with a yellow FOUR WANTZ panel, glazed shopfront with posters, side and rear windows; tarmac forecourt and rear service apron, two parking bays with a car, trolley bay, bollards and bin. Note: Shopfront details and roof units are simplified.
- **Perfect Choice** (plot 142835): **ok**. Perfect Choice: single-storey cream-rendered convenience store with flat roof and three roof units, green fascia, yellow PERFECT CHOICE fascia sign, glazed shopfront with posters, side and rear windows; tarmac forecourt strip and bollards. Note: Shopfront details and roof units are simplified.

## Parks and playgrounds

- **Love Lane Park** (plot 103098): **minor**. Love Lane Park: large park with two senior grass football pitches and a 3G training pitch on mown surrounds, main path along the south side of the pitches with branches, playground south of the west pitch, four wildflower patches, perimeter tree belt, scattered trees and shrubs, benches, bins and lamps. Note: Pitch positions, path lines, play equipment and planting are approximate; pitch markings are simplified.
- **Great Stony Park** (plot 103192): **minor**. Great Stony Park: open grass park with four meeting paths, a small playground with tower, swings and sandpit, three wildflower patches, a perimeter tree ring, scattered park trees and shrubs, benches, bins and lamps. Note: Path lines, play equipment and planting are approximate.
- **Playground** (plot 103107): **minor**. Playground: fenced rubber-surfaced play area with two play towers, swings, roundabout, seesaw, springers and sandpit, four short approach paths, corner and scattered trees, shrubs, four benches, two bins and four lamps. Note: Play equipment, fence line and path layout are simplified; planting is procedural.

## Woodland, allotments and meadow

- **Ongar Wood** (plot 100786): **minor**. Ongar Wood: woodland with four rides and three flower glades, a dense canopy of oaks, birches, conifers and tall trees, understorey shrubs and benches, lamps and bins along the rides. Note: Tree, shrub and glade positions are procedural; ride lines, benches, lamps and bins are approximate.
- **Allotments** (plot 102964): **minor**. Allotments: allotment site with rows of soil beds and crop strips, timber sheds, greenhouses, water butts and compost bins, hedge border, internal path grid, notice board, bench and a few trees. Note: Plot grid, shed and crop mix and planting are simplified; individual plot uses are guessed.
- **Meadow** (plot 100707): **minor**. Meadow: long north-south wildflower meadow with a winding spine path, eight lighter mown grass patches, six flower patches, scattered and edge trees, shrubs and a few extra trees along the spine. Note: Mown areas, flower patches, planting and path line are approximate.

## Method

- Geometry: hand-written Blender Python builders in `tools/blender/ongar-places/` (`build_ongar.py` and the shared low-poly helpers in `tools/blender/outlying-places/opl_core.py`), run headless by `opl_runner.py`.
- One model per plot, origin at the plot centroid on the ground, +X east, +Y north, metres; heights follow the aerial reference and typical storey heights. Extra features outside the tile outline (pitches, car parks, play areas, lakes where tile data has none, and trees) are included where they help the site read at ground level.
- Export: Y-up, single root object, materials prefixed `OGP_`; exports are meshopt-compressed (`--compress meshopt --join false --palette false --simplify false --instance false`), so material names survive.
- Site outline and plot centroid come from the game tiles; building footprints, colour, storeys and signs are read from the aerial view or typical forms for the building type. Where detail could not be read it is guessed and flagged in that model's `ogp_<plot id>-sources.md`.
- The exports are in `public/models/ogp_<plot id>.glb`, keyed `"#<plot id>"` in `src/game/glbModels.ts`; `manifest.json` lists plot, name, file, origin, triangles and source.
