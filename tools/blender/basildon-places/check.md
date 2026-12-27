# Basildon outlying places: check against reference imagery, December 2026

Main source: Google satellite view of the Basildon outlying sites (viewed Dec 2026) and the game tile outline data. Reference only; no Google image or tile data is kept or redistributed.

All 7 sites built by `build_basildon.py` (tiles 33_-1) as `bsp_<plot id>.glb` in `public/models/`: 2 shops, 1 church and 4 parks and playgrounds. Every model is `ok` or `minor`; none is known to be wrong.

Status key: **ok** = shape, height and materials match the aerial view at map scale; **minor** = right shape and colour, small differences (sign wording, ornament simplified, guessed layout or procedural planting).

## Shops and church

- **Dhesi Supermarkets** (plot 137467): **ok**. Dhesi Supermarkets: single-storey cream-rendered convenience store with flat roof and three roof units, green fascia, yellow signal-yellow DHESI SUPERMARKETS fascia sign, glazed shopfront with posters, side and rear windows; tarmac forecourt with five marked bays and two parked cars, bollards, trolley bay and bin. Note: Shopfront details, roof units and bay layout are simplified.
- **Boots Pharmacy** (plot 137469): **minor**. Boots Pharmacy: long single-storey cream-rendered parade building with flat roof and five roof units, cycle-blue fascia lettered BOOTS PHARMACY, projecting hanging PHARMACY sign, glazed shopfront with posters and side and rear windows; forecourt parking bays with cars, bollards, benches, bin and lamps. Note: Roof units, shopfront detail and bay layout are simplified.
- **St Paul's Methodist Church** (plot 137472): **minor**. St Paul's Methodist Church: flat-roofed red-brick west worship block with stone cornice, blue name band lettered ST PAUL'S METHODIST CHURCH, blue double doors with stone canopy; cream-rendered link block to a larger cream hall with grey pyramidal roof and cross, and a south narthex; tall stained-glass and clear hall windows, tarmac forecourt, flowerbed, bench, lamp and trees. Note: Block layout and roof forms are simplified; window and door detail is approximate.

## Parks and playgrounds

- **Gloucester Park** (plot 137350): **minor**. Gloucester Park: large park with an irregular reed-fringed lake, lakeside loop path and spine path north to three pitches - two senior grass pitches and a junior 3G pitch on mown surrounds; playground with towers, swings, roundabout, springers and sandpit east of the spine; four wildflower patches, many scattered trees, waterside willows, shrubs, benches, bins and lamps. Note: The lake is hand-drawn (the tile has no water data for this plot); tree, reed and wildflower positions are procedural, and path lines, pitches and play equipment are approximate.
- **Jermayns Park** (plot 137352): **minor**. Jermayns Park: neighbourhood park with a small reed-fringed pond, crossing paths with a northern loop and south-east spur, playground with play tower, swings and sandpit, three wildflower patches, scattered trees and shrubs, benches, bins and lamps. Note: The pond is hand-drawn (no tile water data on this plot); path lines, play equipment and planting are approximate.
- **Playground** (plot 137353): **minor**. Playground: fenced rubber-surfaced play area with two play towers, swings, roundabout, seesaw, springers and sandpit, four approach paths, trees and shrubs inside and around the fence, four benches, two bins and four lamps. Note: Play equipment, fence line and path layout are simplified; planting is procedural.
- **Small Green** (plot 137354): **minor**. Small neighbourhood green: grass with a lighter mown strip, winding path, boundary hedge along the north side, flowerbed, benches, bins, lamps, scattered trees and shrubs. Note: Path line, hedge, mown strip and planting are approximate.

## Method

- Geometry: hand-written Blender Python builders in `tools/blender/basildon-places/` (`build_basildon.py` and the shared low-poly helpers in `tools/blender/outlying-places/opl_core.py`), run headless by `opl_runner.py`.
- One model per plot, origin at the plot centroid on the ground, +X east, +Y north, metres; heights follow the aerial reference and typical storey heights. Extra features outside the tile outline (pitches, car parks, play areas, lakes where tile data has none, and trees) are included where they help the site read at ground level.
- Export: Y-up, single root object, materials prefixed `BSP_`; exports are meshopt-compressed (`--compress meshopt --join false --palette false --simplify false --instance false`), so material names survive.
- Site outline and plot centroid come from the game tiles; building footprints, colour, storeys and signs are read from the aerial view or typical forms for the building type. Where detail could not be read it is guessed and flagged in that model's `bsp_<plot id>-sources.md`.
- The exports are in `public/models/bsp_<plot id>.glb`, keyed `"#<plot id>"` in `src/game/glbModels.ts`; `manifest.json` lists plot, name, file, origin, triangles and source.
