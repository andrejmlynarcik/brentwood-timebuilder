# How to model a detailed building

A guide for someone who has never made a 3D model. By the end you will have put a building into the game. It also tells how the models already there were made, and what went wrong on the way.

[GAME_RULES.md](GAME_RULES.md) has the short rules (sections 4 and 5) and wins if the two ever disagree. Written on 29 December 2026. Every command in part 2 was run that day on Linux.

1. [How it works, in one minute](#1-how-it-works-in-one-minute)
2. [Your first building](#2-your-first-building)
3. [Where to find out what a building looks like](#3-where-to-find-out-what-a-building-looks-like)
4. [Making a real one, step by step](#4-making-a-real-one-step-by-step)
5. [Harder things](#5-harder-things)
6. [How we did it here](#6-how-we-did-it-here)
7. [When something looks wrong](#7-when-something-looks-wrong)
8. [Checklist](#8-checklist)

## 1. How it works, in one minute

Nobody drags shapes with a mouse here. A model is a short Python script that says "a brick block on this outline, 5.6 m high, a door here, windows there". Blender, a free 3D program, runs the script and saves the building as a `.glb` file. The game puts that file on the map.

```text
photos + outline from the map -> Python script -> Blender -> .glb -> compress -> glbModels.ts -> the game
```

Scripts suit this game because every building stands on a real outline measured in metres, and because a wrong window is fixed by changing one number and running the script again.

Words used below:

| Word         | Meaning                                                                                         |
| ------------ | ----------------------------------------------------------------------------------------------- |
| **Plot**     | One building on the game's map. It has an id that never changes, an outline and a rough height. |
| **Outline**  | The shape of the building from above, as a list of longitude and latitude points.               |
| **GLB**      | The file format of the finished models, in `public/models/`.                                    |
| **Triangle** | What every 3D shape is made of. Fewer triangles run faster on a phone.                          |
| **Material** | A colour with a name, such as `Brick`. We use plain colours and no pictures on the walls.       |
| **Fascia**   | The board above a shop window that carries the shop's name.                                     |
| **Eaves**    | Where the wall ends and the roof begins. The **ridge** is the top edge of the roof.             |

A plot without a model still gets a building, drawn by the game from its outline. So model the places people will recognise, and leave the rest.

## 2. Your first building

Do this before touching a real one. You will build a practice shop on a real plot in Ongar Road, see it in the game, and take it out again. Its look is made up.

![The practice shop, as Blender's test picture and in the game, where its name was added as in step 5 of part 4](tools/blender/example_building.jpg)

### Install once

- The game itself: [bun](https://bun.sh), then `bun install --frozen-lockfile` in the repo.
- [Node.js](https://nodejs.org), for the compressor. `npx` fetches the compressor itself.
- Blender as a Python package, called [bpy](https://pypi.org/project/bpy/). It needs one exact Python version: bpy 5.3.1 needs Python 3.13.

```sh
python3 -m venv ~/blender-env
~/blender-env/bin/pip install bpy shapely compas_cgal
```

On Windows, use `py -3.13 -m venv blender-env` and `blender-env\Scripts\python` in place of `~/blender-env/bin/python`, and a folder of your own in place of `/tmp`. `shapely` and `compas_cgal` are only needed for Bratislava's scripts.

You don't need the Blender program, but [it](https://www.blender.org/download/) is good for looking at a model from all sides: File, Import, glTF 2.0.

### Build it

Run everything from the root of the repo.

**1. Find the plot.** In [OpenStreetMap](https://www.openstreetmap.org), right-click the building and choose "Show address" to see its coordinates. Longitude goes first here:

```sh
~/blender-env/bin/python tools/blender/example_building.py 0.3012,51.6252
```

This lists the five nearest plots. The first is 1693, the one we want.

**2. Build it.**

```sh
~/blender-env/bin/python tools/blender/example_building.py 1693 /tmp/models
```

It prints every wall with its length and the direction it faces, then writes `example_1693.glb` and a picture, `example_1693.png`. Look at the picture. Two red lines about Draco and MeshOptimizer are harmless, because we compress in the next step.

**3. Compress it.** This makes the file about four times smaller:

```sh
npx --yes @gltf-transform/cli optimize /tmp/models/example_1693.glb public/models/example_1693.glb --compress meshopt
```

**4. Tell the game about it.** In `src/game/glbModels.ts`, add this line right after `const BRENTWOOD: Record<string, GlbModel> = {`:

```ts
  "#1693": { url: "/models/example_1693.glb", at: [0.3012, 51.625223], rotation: 0 },
```

`at` is the middle of the plot: its `c` in the map data, longitude first. The script builds round that same point, which is why the two must match.

**5. Look at it.** Run `bun run dev --host 127.0.0.1` and open the address it prints. Tap **Show all land**, which shows every building finished, and go to Ongar Road, by Western Avenue.

**6. Play with it.** Open `tools/blender/example_building.py` and change something, then repeat steps 2 and 3 and reload the page:

- `EAVES` and `RIDGE`: make it taller.
- `"Brick": colour("a5573f")`: paint it another colour.
- `FRONT`: put the shop front on another wall. Ongar Road runs past wall 3, which faces 236 degrees (south-west). Try 0 and the front faces a neighbour. That is the most common mistake in this whole job.

**7. Take it out.** Delete your line and `public/models/example_1693.glb`. `git status` should show nothing.

## 3. Where to find out what a building looks like

You need three facts: **what it looks like**, **how high it is**, and **where its walls stand**.

### Photos, in this order

Use photos from **2015 or later**. Shops change hands and fronts get repainted, so look at the date the picture was taken, not the date it was uploaded.

**Prefer the latest Street View picture when modelling an object.** Before drawing a real building, shop, pub or vehicle, look at the newest Street View coverage of it: it shows what stands there now — colour, cladding, signs, floors, what has changed since the photos — and it is the first thing to check. It is a reference only: never save, copy, trace, measure from or ship a Google picture, and write "Google Street View, viewed <month>, reference only" in the notes beside the build script. The open photos below remain the source for the landmark card and its credit, and for anything Street View hides (backs of buildings, insides, what a wall looks like close up).

| Source                                             | Good for                                                                                                                                  | Licence, and what you owe                                                                                                         |
| -------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| **Your own photos**                                | Everything. Ten minutes on the street beats an evening of searching: front, both sides, the roof from across the road, the sign close up. | Yours. No credit needed.                                                                                                          |
| [Mapillary](https://www.mapillary.com/app/)        | Street-level photos along main roads. Coverage is patchy.                                                                                 | [CC BY-SA 4.0](https://help.mapillary.com/hc/en-us/articles/115001770409-Licenses): credit the photographer and link the picture. |
| [Geograph](https://www.geograph.org.uk)            | British pubs, churches, high streets.                                                                                                     | [CC BY-SA 2.0](https://www.geograph.org.uk/faq3.php?q=licence): credit the photographer and name the licence.                     |
| [Wikimedia Commons](https://commons.wikimedia.org) | Landmarks, and Bratislava.                                                                                                                | On each picture's page. Most ask for the author and the licence.                                                                  |
| The place's own website                            | Insides, opening year, current name.                                                                                                      | Look only. Don't copy the pictures.                                                                                               |

**Google Street View and Google Maps.** Looking at the latest Street View is the first step for every object (Andrej's rule, above), and many models here were made that way. Know what that involves: [Google's guidelines](https://about.google/brand-resource-center/products-and-services/geo-guidelines/) forbid screenshots of Street View and "creating data from Street View images, such as digitizing or tracing information from the imagery". Look at it as you would look at a building from the pavement, then draw from what you saw and from open photos. Never save, trace, measure from or ship a Google picture, and write "Google Street View, viewed <month>, reference only" in the notes.

To search Mapillary by place, make a free access token at `mapillary.com/dashboard/developers` and keep it on your computer as `MAPILLARY_ACCESS_TOKEN`. Never put it in the repo. The four numbers are west, south, east, north:

```sh
curl -s -H "Authorization: OAuth $MAPILLARY_ACCESS_TOKEN" \
  "https://graph.mapillary.com/images?bbox=0.3005,51.6248,0.3019,51.6256&start_captured_at=2015-01-01T00:00:00Z&fields=id,captured_at,compass_angle,creator,thumb_2048_url"
```

`compass_angle` says which way the camera looked, so you can pick the pictures that face your building. (This call follows Mapillary's documentation. It could not be tried from the cloud, where the site is blocked.)

### Heights

- **England:** the Environment Agency measured the country from the air ("LIDAR"). Download the 1 m **DSM** (tops of roofs and trees) and **DTM** (bare ground) for your square from the [survey download page](https://environment.data.gov.uk/DefraDataDownload/?Mode=survey), open both in the free program [QGIS](https://qgis.org) and click on the roof. DSM minus DTM is the height. The [data](https://www.data.gov.uk/dataset/cf3f1137-c12b-44a1-a835-e80fe4a60b92/lidar-composite-digital-surface-model-dsm-1m) may be reused with a credit, which the game's Credits screen already shows. Newer buildings are not in it.
- **Counting:** a floor of a house is about 2.7 m, a shop's ground floor 3.5 to 4 m, a door 2 m, a row of bricks 7.5 cm.
- **The height in the game's map (`h`) is often a guess.** 7 m for a home and 9 m for a shop are common fill-ins. We found a 37 m tower listed as 7 m.

### Where the walls stand

Use the outline the game already has. It comes from OpenStreetMap and Overture Maps, and the example script reads it for you. Build on it even if it is a metre off, or the model will not fit its neighbours and the road. Write the difference in your notes.

If the game has no plot for the building, add one to `tools/osm/extra_plots.json` (Bratislava: `tools/osm/bratislava/extra_plots.json`) with the reason in `why`, and rebuild the map as section 13 of `GAME_RULES.md` says.

## 4. Making a real one, step by step

### Step 1: check that it needs a model

Search for `"#<plot id>"` in `src/game/glbModels.ts` or `src/game/bratislava/models.ts`. Some older Brentwood models are listed by name, such as `"Marks & Spencer"`, and landmarks by their id, such as `cathedral`.

### Step 2: study the photos and write down

- What kind of building is it? Count the storeys. A bungalow drawn as a two-storey house is wrong even if it fits the outline perfectly.
- Which wall faces the street, and is there a second front round a corner?
- What does the roof do: flat, gable (triangles at the ends), hipped (slopes on all four sides)? Where are the chimneys?
- How many windows in each row, how many shops, where are the doors?
- The four or five main colours. Take them from a photo in daylight with a colour picker.
- What makes people recognise it: a clock, a tower, a striped awning, a hanging sign.

### Step 3: write the script

Copy `tools/blender/example_building.py` to a new name and work from big to small, building again after each stage:

1. Walls and roof only. Is it the right size and height, on the right side of the street?
2. The front: shop windows, door, fascia.
3. Upper windows, then the sides and the back. Keep a back wall simple if you could not see it.
4. The one or two things that make it recognisable.

The tools are in `tools/blender/lowpoly.py`. Metres everywhere, x is east, y is north, z is up.

| You want                         | Write                                                                  |
| -------------------------------- | ---------------------------------------------------------------------- |
| A block on any outline           | `m.prism("Brick", outline, 0, 5.6)`                                    |
| A box                            | `m.box("Brick", x0, x1, y0, y1, z0, z1)`                               |
| A smaller outline inside another | `m.inset(outline, 0.3)`                                                |
| A low wall round a flat roof     | `m.ring("Brick", outline, 0, 0.3, 5.6, 6.2)`                           |
| A spire                          | `m.cone("Slate", [(x, y, z), ...], (x, y, top))`                       |
| A round or many-sided shape      | `m.prism("Stone", m.ngon(12, radius, x, y), 0, 9)`                     |
| Any shape from corners and faces | `m.solid("Roof", corners, faces)`                                      |
| A wall to put things on          | `w = m.wall(left, right)`, left and right as seen from the street      |
| A panel, door or fascia on it    | `w.rect("Board", from, to, bottom, top, 0, 0.15)`                      |
| A gable or other shape on it     | `w.poly("Brick", [(s, z), ...], 0, 0.1)`                               |
| A window with frame and sill     | `w.window(middle, width, bottom, top, glass=..., frame=..., trim=...)` |
| An archway                       | `w.arch(middle, half_width, spring, rise, mat=..., trim_mat=...)`      |

Every colour you name must be in the list of materials at the top of the script.

Good scripts to read next, from easy to hard:

- `tools/blender/build_caffenro.py`: one corner café, with the notes that go with it in `caffenro-sources.md`.
- `tools/blender/petrol/build_petrol.py`: one script that draws 37 petrol stations from a list.
- `tools/blender/bratislava/kit.py`: arched windows, cornices, domes, letters, and roofs that fit any outline. Use its `roof()` when the plot is not a simple rectangle.

The rules for the file:

- Real size, ground at 0, middle of the plot at the origin, not turned. Then `rotation` stays 0.
- Under about 4,000 triangles. The script prints the number. An ordinary house here has 300 to 2,000.
- No picture textures and no drawn logos. Show a brand by its colours and its name.

### Step 4: check the picture

Put the test picture beside the photo. Ask of both: same number of storeys, same roof, same number of windows, front on the right side? Then move the camera in the script and look at the back and the top. The game is seen from above, so roofs matter more than you expect.

### Step 5: give the shop its name

Names are letters on the building, because one building often holds several shops. Do it in one of two ways, never both:

- **In the script**, with `text()` of the `House` class in `tools/blender/bratislava/kit.py`. `House` has everything `Model` has, and more.
- **On the finished file**, with `tools/signs/`. It needs `numpy` and `pillow`. Find where the fascias are (236 is the direction the front faces, 3.1 the height to look at):

  ```sh
  npx --yes @gltf-transform/cli dequantize public/models/<file>.glb /tmp/plain.glb
  ~/blender-env/bin/pip install numpy pillow
  ~/blender-env/bin/python tools/signs/fronts.py /tmp/plain.glb 236 3.1 /tmp/front.png
  ```

  Copy the `from`, `to` and `y` it prints into the street's JSON file in `tools/signs/`, add `text` and `color`, and run `python3 tools/signs/signs.py tools/signs/<street>.json`.

Compress first and add signs last: compressing again removes them. If you can't confirm a name, leave the fascia blank and note it. Never invent a shop.

### Step 6: write down your sources

Put a `<file>-sources.md` beside the script: which pictures (link, author, date, licence), where the height came from, what you saw, and **what you guessed**. Backs are nearly always guessed, and that is fine as long as it says so. Copy the layout of `tools/blender/brentwood-core/bc_220-sources.md`.

### Step 7: put it in the game

1. Compress it into `public/models/`, as in part 2. File names start with their batch: `pb_` for pubs, `gr_` for garages, `ba_` for Bratislava.
2. **Brentwood and round it:** add it to `src/game/glbModels.ts` under `"#<plot id>"`, or under the landmark's id. If a photo's licence asks for a credit, put it in `credit` and it appears on the Credits screen by itself.
3. **Bratislava:** name it `ba_<plot id>.glb` and run `~/blender-env/bin/python tools/blender/bratislava/register.py`. Don't edit its list by hand.
4. Rebuild what has to stand clear of buildings. For Bratislava, run `export CITY=bratislava` first. The last one takes a minute or two:

   ```sh
   bun tools/osm/lamps.ts
   bun tools/osm/hidden.ts
   bun tools/osm/forecourts.ts
   bun tools/osm/carparks.ts
   ```

5. Run `bun run test`, `bunx tsc --noEmit` and `bun run build`.
6. Look at it in the game by day, at night and in a phone-sized window.
7. Commit on a branch, push **once** when all is ready, and open a pull request with a picture and the list of guesses. Each push can use up one of the day's 100 Vercel deployments.

## 5. Harder things

**A landmark** needs more than a model: a photo on its card, a checked story and its own label. See section 5 of `GAME_RULES.md`.

**A building you can enter**, like Brentwood Cathedral or Reduta. The file holds two objects, the outside and an inside whose name ends in `Interior`. The door outside uses a material whose name ends in `_EnterGlow` or `_EnterGlass`, and the way out one ending in `_ExitGlow` or `_ExitGlass`. Add a camera to `INTERIOR_VIEWS` in `src/components/game/glbLayer.ts`. Compress it with `npx --yes @gltf-transform/cli meshopt IN OUT`, because `optimize` removes those names and the door stops working. Examples: `tools/blender/interiors/` and `tools/blender/bratislava/interiors.py`.

**A whole street or district.** Make the look a function and the buildings a list, as `schools.py` and `build_petrol.py` do. For the Old Town, `core.py` does this for whole streets:

```sh
~/blender-env/bin/python tools/blender/bratislava/core.py /tmp/models 1010864 --render
```

Never rebuild `tools/blender/bratislava/shapes.json` from scratch: other scripts pick building parts from it by number.

**Letting an AI do the drawing.** Most models here were written by Claude, in one of two ways:

- **Without Blender open:** Claude Code writes the script and runs it with `bpy`, as in part 2. This works in the cloud and is the simplest.
- **With Blender open:** [MCP for Blender](https://github.com/ahujasid/blender-mcp) lets Claude control Blender on your computer while you watch. Install [uv](https://docs.astral.sh/uv/), run `uvx mcp-for-blender install-addon`, switch the add-on on in Blender's preferences, press N in the 3D view and click Start MCP Server, then run `claude mcp add blender uvx mcp-for-blender`. It can run any code on your computer, so save your work first and keep it to your own machine.

What to put in the request, learned from the batches that went well: the plot ids with their outlines and heights, the photo rules from part 3, "check the type and height from photos, not only the outline", the triangle limit, the origin and direction, one sources file per model, a picture of each one, and a list of everything guessed or not found. Then look at the pictures yourself.

## 6. How we did it here

On 29 December 2026 the game has about 2,470 model files: some 1,610 round Brentwood and 859 in Bratislava.

| When   | What                                                                                                                                             | Pull requests      |
| ------ | ------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------ |
| 15 Dec | The first two: Brentwood Cathedral from Mapillary photos, then McDonald's, with Blender on Andrej's Windows PC and Claude driving it through MCP | 1, 2               |
| 24 Dec | The rest of Brentwood High Street                                                                                                                | 16, 17             |
| 25 Dec | Regent Way and Ongar Road, then the first High Street models checked against photos and mostly redrawn                                           | 18, 19             |
| 25 Dec | The high streets of Romford, Hornchurch, Upminster, Shenfield, Ingatestone and Ongar                                                             | 20, 21, 22         |
| 25 Dec | Big buildings, then the streets round each town centre                                                                                           | 24, 26, 29, 32     |
| 26 Dec | Church insides, Harold Hill, Harold Wood and Gidea Park; shop names; petrol stations, schools, dealerships, pubs                                 | 37, 41, 46 to 50   |
| 27 Dec | Garages; Bratislava's Old Town and Petržalka, made wholly in the cloud without a PC                                                              | 51, 52, 54, 61, 65 |
| 28 Dec | Petržalka's schools in the look of the one at Budatínska 61                                                                                      | 66 to 68           |
| 28 Dec | Eurovea and the riverfront round it, Reduta's inside and Petržalka's nurseries, by Andrej's other tools                                          | straight to `main` |

**The routine for a batch.** We listed the plots, sent the list with the rules to Claude on the PC, and got back one GLB and one sources file per plot, a `manifest.json` (plot, file, position, triangles, credit), pictures, and a `STATUS.md` with doubts. Then in the cloud we compressed the files, registered them, rebuilt the lamps, ran the tests, looked at the game and opened one pull request for the whole batch.

**Brentwood and Bratislava were made differently.** Round Brentwood each building was checked against pictures where there were any, and heights came mostly from LIDAR. In Bratislava's Old Town the outlines, heights and shops are real, but the facades follow the usual style of such houses. Only its landmarks, its schools and the buildings round Veľký Draždiak were drawn from photos.

**Not every script is in the repo.** `tools/blender/` holds the full scripts of many batches, but for others, such as pubs, garages and Brentwood's schools, only the manifest and notes. Those scripts stayed on Andrej's PC, under `C:\3dobjects\`. To change one of these buildings, get the script from there or draw it anew.

**What we learned the hard way:**

- **Fitting the outline proves nothing.** Of the 43 first High Street models, 29 were wrong when compared with photos: Lloyds had a clock tower that never existed, and several shop fronts were on the back wall. All 29 were redrawn. The list is in `tools/blender/highstreet2/check.md`.
- **Map names go out of date.** Each batch found shops that had closed or moved. Correct them in `src/game/plotNames.ts`.
- **Two places can share a name.** Brentwood has two Greggs, so use the plot id and not the name.
- **One map shape may be a whole parade.** Count the shops on the photo, not on the map.
- **A deep canopy hides the shop's name** from the game's high camera. Bring the sign forward with `out` in the signs file.
- **A clear example beats a description.** The schools were done twice because the first try copied the wrong building. Agree on one finished building before copying its look to eighty others.

## 7. When something looks wrong

| You see                                      | Likely reason                                                                                                |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| The old plain building is still there        | Not listed under `"#<plot id>"`, the plot isn't built (tap Show all land), or the file address is misspelt   |
| The model stands beside its plot             | `at` isn't the plot's `c`, or longitude and latitude are swapped                                             |
| The shop front faces a garden                | Wrong wall. Read the directions the script prints and compare them with the road                             |
| Surfaces flicker                             | Two faces in the same place. Move one 2 to 5 cm outwards                                                     |
| A wall or roof is missing from one side      | Its face points inwards. Go round the outline anticlockwise, and build closed shapes with `prism` or `solid` |
| The inset or low wall is twisted             | The outline is clockwise, or the inset is wider than a narrow part of the building                           |
| Colours look washed out                      | The colour didn't go through `colour()`, which turns a screen colour into Blender's                          |
| `KeyError` or "is not in list" when building | A material is used that isn't in the list at the top                                                         |
| Shop names vanished                          | The file was compressed again. Run `signs.py` once more                                                      |
| You can no longer enter a building           | It was compressed with `optimize`. Use `meshopt`                                                             |
| `pip` finds no `bpy`                         | Wrong Python version. See the bpy page for the one it needs                                                  |

## 8. Checklist

- [ ] I looked at a photo from 2015 or later, or wrote down that there was none
- [ ] Storeys, height, roof and street side match the real building
- [ ] It stands on the game's outline, ground at 0, `rotation` 0
- [ ] Under about 4,000 triangles, no textures, no logos
- [ ] Shop names are confirmed or left blank
- [ ] The script and a sources file are in `tools/blender/`, with the guesses listed
- [ ] The photo credit is in `glbModels.ts` if the licence asks for it
- [ ] No Google picture and no access token is anywhere in the repo
- [ ] Lamps, hidden houses, forecourts and car parks were rebuilt
- [ ] Tests, `tsc` and build pass, and I looked at it in the game by day, at night and at phone size
