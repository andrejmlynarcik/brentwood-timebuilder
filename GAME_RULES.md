# Game rules: how to keep building this game

This is the rulebook for Brentwood Timebuilder. It is written for any person or AI tool that adds to the game, and it needs no other notes. Read sections 1 to 3 before any change, then the section for the part you are changing. `AGENTS.md` explains how each piece of code works in more depth. If the two disagree about what Andrej wants, this file wins; if they disagree with the code, check the code and correct the file.

Written on 28 December 2026. Figures are copies of the code on that day.

**Who decided what.** The rules carry these marks:

| Mark              | Meaning                                                                |
| ----------------- | ---------------------------------------------------------------------- |
| **[Andrej]**      | Asked for or decided by Andrej, the owner. Only Andrej changes it.     |
| **[Tech]**        | The game, a saved town or a licence breaks without it.                 |
| **[Choice]**      | Picked while building. Keep it for consistency, but it may be changed. |
| **[Placeholder]** | A figure nobody has settled yet. Andrej will decide it.                |

## Contents

1. [The game in short](#1-the-game-in-short)
2. [Rules that are never broken](#2-rules-that-are-never-broken)
3. [Working on the code](#3-working-on-the-code)
4. [Buildings and 3D models](#4-buildings-and-3d-models)
5. [Landmarks and history](#5-landmarks-and-history)
6. [Roads, traffic and public transport](#6-roads-traffic-and-public-transport)
7. [Street lamps, car parks and other scenery](#7-street-lamps-car-parks-and-other-scenery)
8. [Expanding: a new town, district or city](#8-expanding-a-new-town-district-or-city)
9. [The simulator](#9-the-simulator)
10. [Adding a new kind of business](#10-adding-a-new-kind-of-business)
11. [Screens, phones and speed](#11-screens-phones-and-speed)
12. [Saved towns and accounts](#12-saved-towns-and-accounts)
13. [What to rebuild after a change](#13-what-to-rebuild-after-a-change)
14. [Checklist before you call it done](#14-checklist-before-you-call-it-done)
15. [Known problems and open decisions](#15-known-problems-and-open-decisions)

## 1. The game in short

The player rebuilds a real place on its real map. They start on one main street, build on real plots, earn rent, run businesses, buy more land tile by tile, and unlock true stories about the landmarks. Later come buses, trains, a council, elections and football clubs.

- There are two cities: **Brentwood** (Essex, with everything from Romford to Billericay) and **Bratislava** (Old Town, Petržalka, Nové Mesto with Koliba, Ružinov with Nivy as far east as the edge of its grid, and the west boroughs of Karlova Ves, Dúbravka and Devín). They share all the code and rules, but each has its own map, money and saved town.
- The map is made ahead of time from open data. The game never asks a map service for data while it runs.
- It is a web app: TypeScript, React, TanStack Start, Vite, MapLibre for the map and three.js for 3D. Vercel hosts the live site. The project is also connected to Lovable.

## 2. Rules that are never broken

1. **Real places, real data.** Streets, outlines, shops, pubs, bus lines and leagues come from a real source. Never fill a gap with invented buildings or roads. If something is a guess, say so in a note beside it. **[Andrej]**
2. **A player never loses a town.** Any change must still read every older save. **[Tech]**
3. **Plot ids never change.** Saved towns, models, names and businesses all point at them. Never renumber plots, never reuse an id, and never regenerate `public/data/brentwood.json`. **[Tech]**
4. **Cities stay apart.** Anything that differs between cities goes through `ofCity({ brentwood, bratislava })` from `src/game/city.ts`. Both cities have a landmark called `townhall`, `station` and `theatre`, so never look a landmark up across cities. **[Tech]**
5. **Don't edit map files by hand.** Fix a name in `src/game/plotNames.ts`, add a missing building in `extra_plots.json`, and rebuild with the scripts. **[Tech]**
6. **Every landmark is complete**: a detailed model, a picture on its card, a checked story and its own label, never listed twice. **[Andrej]**
7. **Every town gets the same treatment** as Brentwood: all pubs, local football clubs, shop names on the high street, car repair garages. See section 8. **[Andrej]**
8. **Credit every source.** Photos and reference pictures carry author and licence wherever they are shown. **[Tech]**
9. **No secrets and no private details in the repo.** That covers keys and tokens, and also whose home or car something is. Number plates stay blank. **[Tech]**
10. **Prices are Andrej's decision.** New figures go in the tuning tables as placeholders, and existing ones don't change without being asked for. **[Andrej]**

## 3. Working on the code

### Set up and check

```sh
bun install --frozen-lockfile
bun run dev --host 127.0.0.1     # add ?city=bratislava to the address for the other city
bun run test                     # all tests, about half a minute
bunx tsc --noEmit                # must be clean
bun run build
bun run lint                     # already fails on old code: add no new errors
```

Use `bun`, because the lock file is `bun.lock`. The Python map scripts need `pyarrow` and `shapely`, and `flyovers.py` also needs `scipy`. The Blender scripts that run without Blender need `bpy`.

### Where things are

| Folder                                    | What it holds                                                            |
| ----------------------------------------- | ------------------------------------------------------------------------ |
| `src/game/`                               | All rules, figures and text. Plain TypeScript, no React and no map code. |
| `src/game/bratislava/`                    | Bratislava's own lists                                                   |
| `src/components/game/`                    | Screens and the layers that draw the map                                 |
| `public/data/`, `public/data/bratislava/` | Map data of each city, written by scripts                                |
| `public/models/`                          | 3D models (`.glb`)                                                       |
| `tools/osm/`                              | Scripts that build the map data                                          |
| `tools/blender/`                          | Scripts that build the models, with their sources                        |
| `tools/signs/`                            | Shop names on finished models                                            |
| `tools/account/schema.sql`                | Database of the online accounts                                          |

### Code rules

- Rules and figures belong in `src/game/`, and drawing in `src/components/game/`. A rule that needs React or the map is in the wrong place. **[Tech]**
- Look plots up with `data.plotById`, never by their position in a list. **[Tech]**
- Work out heavy things ahead of time in a script and ship the answer as a file. Phones only read it. **[Tech]**
- Write the smallest complete change. Reuse what is there, and add no new package for a few lines of code. **[Andrej]**, through the `ponytail` rules
- Every new rule gets a small test. Never delete or weaken a test to make it pass. **[Tech]**
- Don't edit files whose header says a script writes them, such as `src/game/bratislava/models.ts` and `src/routeTree.gen.ts`. **[Tech]**
- After a change to how something works, update its paragraph in `AGENTS.md`, and this file if a rule changed.

Two helper repositories are used while developing. Nothing from either goes into the game. **[Andrej]**

- `andrejmlynarcik/ponytail`: rules for writing less code. Follow `skills/ponytail/SKILL.md` while writing, and `skills/ponytail-review/SKILL.md` before a pull request. The rules in this file win over them.
- `andrejmlynarcik/graphify`: shows which code uses what. Run it before changing a shared function, with its output outside this repo.

### Git and going live

- `main` is the live site. Work on a branch and open a pull request. Merge only when Andrej says so. **[Choice]**
- **Start a new branch and a new pull request for each update**, from the latest `main`. Before every push, check that the branch's pull request has not been merged, and never push to a branch that has: those commits don't reach the game. It happened on 30 December 2026, when seven detailed Bratislava buildings were pushed to the branch of PR 72 after it had merged, and the game kept showing plain blocks. **[Andrej]**
- **Push seldom.** Vercel's free plan allows 100 deployments a day over all of Andrej's projects, and each push can use one. Commit locally, test locally, and push when the work is ready to look at. **[Andrej]**
- **Never force-push, rebase, amend or squash commits that are already pushed.** Lovable would lose the project's history. **[Tech]**
- Several tools work on this repo at once. Fetch `main` before starting and again before pushing. After merging, rebuild the generated files (section 13) rather than picking lines from a conflict.
- Don't add database migrations by hand in `supabase/migrations/` or `drizzle/`: Lovable manages those.

## 4. Buildings and 3D models

New to this? [MODELLING_GUIDE.md](MODELLING_GUIDE.md) goes through it step by step, with a building to practise on.

### Which look a building gets

1. A hand-made model, if one is registered for its plot.
2. Otherwise a building made by code in `src/components/game/houses/`: typically British in Brentwood **[Andrej]**, and in the style of Slovak town houses and tower blocks in Bratislava (`slovak.ts`).

A plot that gets a model drops its generic building by itself.

### Finding out what the real building looks like

- Look at photos before drawing. Check the **type and height** of the building too, not only the outline: a bungalow drawn as a two-storey house is wrong even if it fits the plot. **[Tech]**
- Use photos from **2015 or later**. **[Andrej]**
- **Prefer the latest Street View picture when modelling an object.** Look at the newest Street View coverage of the place before drawing it: it shows the building as it stands now (colour, cladding, signs, height, what has changed). It is a reference only: never save, copy, trace, measure from or ship a Google picture, and note "Google Street View, viewed <month>, reference only" beside the build script. Andrej chose this knowing that Google's terms are a licence risk. **[Andrej]**
- Use open photos for the landmark card and its credit, and for details Street View hides: Mapillary, Geograph, Wikimedia Commons, 2015 or later, credited with author and licence. **[Andrej]**
- The Mapillary key stays on the computer that uses it, as `MAPILLARY_ACCESS_TOKEN`. Never commit it. **[Tech]**
- Note the sources beside the build script, in a `-sources.md`, `STATUS.md` or similar file, and list what was guessed.
- Show brands by name and colours, never by a drawn logo. **[Choice]**

### Making the file

- Low-poly: under about 4,000 triangles for an ordinary building. **[Choice]**
- Real size in metres, ground at 0, origin at the middle of the plot, x east and y north in Blender, so that `rotation` is 0. **[Tech]**
- Compress with `gltf-transform optimize IN OUT --compress meshopt`. Don't use Draco: the game can't read it. **[Tech]**
- A model with an inside is compressed with `gltf-transform meshopt IN OUT` instead. `optimize` removes the `*Interior` node and the door materials, and the way in with them. **[Tech]**
- Put the file in `public/models/`. The existing prefixes say which batch or city it belongs to, such as `ba_` for Bratislava, `pt_` for petrol stations and `ft_` for drive-thrus.

### Registering it

- Brentwood: add it to `src/game/glbModels.ts` under `"#<plot id>"`, or under the landmark's id for a landmark. Add the credit if its licence asks for one.
- Bratislava: run `python tools/blender/bratislava/register.py`, which writes `src/game/bratislava/models.ts`. Only landmarks are found by name; every other building needs its `#<plot id>`, or the game never shows the model.
- A building you can enter also needs a camera in `INTERIOR_VIEWS` in `glbLayer.ts`, and **a working way in and out**: an exterior `*_EnterGlass`/`*_EnterGlow` entrance and an interior `*_ExitGlass`/`*_ExitGlow` doorway, both visible and clickable. If a model covers more than one plot (like 8-10 Moorgate over plots 2158518 and 2158520), every covered plot must be kept from getting an ordinary building or a second GLB slot, so the entrance is never hidden. Every accessible interior is tested for both doors. **[Andrej]**
- A building missing from the map goes in `tools/osm/extra_plots.json` (Bratislava: `tools/osm/bratislava/extra_plots.json`) with its outline and the reason in `why`.
- Then rebuild the lamps and what follows them (section 13), because a new model may stand where a lamp was.

### Shop names

- Names are letters on the shop fronts, inside the model, because one building often holds several shops. They are not map labels. **[Andrej]** wants them on every high street, as in Brentwood.
- Give a new model its names in Blender, or with `tools/signs/` afterwards, not both. Run `signs.py` again after replacing or optimizing a model that is listed there. **[Tech]**
- Leave a front blank if its name can't be confirmed, and note it. Never invent a shop.

### Standard looks

- **Schools in Petržalka** follow the real school at Budatínska 61: pale green panels, white window bands, dark green end walls, brick-red foot. **[Andrej]**
- **Nurseries in Petržalka** follow the low courtyard one at Strečnianska 2, from `nursery()` in `tools/blender/bratislava/schools.py`.
- **Universities and the historic schools of the Old Town keep their own looks.** Never use the Pan-European University as the model for a school. **[Andrej]**
- **The ordinary buildings of the west boroughs (Karlova Ves, Dúbravka and Devín) follow the architectural areas of `slovakAreas.ts`:** `r` old Karlova Ves flat-roofed walk-ups, `e` Dlhé diely panel blocks, `d` Dúbravka warm hipped-roof blocks, `w` its low walk-ups, `b` its tall panel towers, `n` the new flats of Riviéra, Botanická záhrada and Záluhy, `c` campus and public slabs with ribbon windows, `h` old Devín village houses, and `k` hillside family houses. Areas with the same architecture share a look; notes and guesses are in `docs/build/west-looks.md`. **[Choice]**
- **The ordinary buildings of London follow the architectural areas of `londonAreas.ts`:** the City and Canary Wharf stone/glass offices, West End and Kensington stucco/stone and brick terraces and mansion blocks, South Bank brick/concrete/glass, inner-borough London stock brick, the western riverside's red brick and stucco, and the outer suburbs' 1930s brick semis with tiled roofs; see `docs/build/london-looks.md`. Hand-made GLBs, landmarks and showrooms keep their own looks. **[Andrej]**
- **Every school, nursery and university building in the western boroughs gets its own detailed model**, drawn by `tools/blender/bratislava/west_schools.py` on its real outline with windows, entrance, canopy, name and flat roof, not left to the generic look. Keep the list complete and add a test for any new school or university; notes are in `docs/build/west-schools.md`. **[Andrej]**
- **All schools, nurseries and university teaching buildings of Centrum (Staré Mesto), Nivy, Ružinov and the east (Nové Mesto) also get their own detailed models**, drawn by `tools/blender/bratislava/east_schools.py` from `east_schools_list.py`; old-town schools use pitched tiled roofs and historic palettes, the rest the school/campus/nursery palettes. Notes and left-outs are in `docs/build/east-schools.md`. **[Andrej]**
- **Slovak flags in Bratislava models carry the Slovak coat of arms** (red shield, white double cross, blue three hills), never a plain white-blue-red tricolour that reads as the Russian flag. **[Andrej]**
- **Bratislava's map fills every square of its tile grid** from the Overture extract (including hills and neighbouring villages), so no beige gaps are left inside the grid; `tools/osm/tiles.py` outputs all cells for Bratislava. **[Andrej]**
- **Every building around Račianske mýto, Trnavské mýto and OC Central (99 plots within 150 m of each) is modelled**, old houses by `core.py` and modern blocks/towers by `trnavska.py` (Železničná nemocnica and ProCare Central by `hospitals.py`); OC Central keeps its existing `shops.py` model `ba_1022103.glb`. Notes are in `docs/build/trnavska.md`. **[Andrej]**
- **Every hospital and health-centre building in every town gets its own detailed model**, never the generic house/school code: Bratislava's 63 hospital/medical plots by `tools/blender/bratislava/hospitals.py` (and Bory hospital in `bory.py`), the UK towns' 14 by `tools/blender/uk_hospitals.py`. Keep the lists complete and add a test for any new hospital; notes are in `docs/build/hospitals.md`. **[Andrej]**
- **Every government institution building in every town gets its own detailed model** (ministries, courts, prosecutors, police and fire stations, tax/customs/social-insurance offices, municipal offices and state agencies, in Slovakia and the UK), never the generic block: Bratislava's remaining 93 plots by `institutions.py`, the Šafárikovo námestie / Ministry of Interior / Justičný palác neighbourhood by `safarikovo.py`, and the UK towns' remaining 5 by `tools/blender/uk_government.py`; keep the lists complete and add a test for any new government building. Notes and guesses are in `docs/build/government.md`. **[Andrej]**
- **All big stores and shopping centres are modelled on their real plots**: the remaining Bratislava big-boxes, supermarkets and malls by `more_shops.py` (after `shops.py`, `groceries.py` and `east.py`) and the remaining UK-town stores by `tools/blender/uk_stores.py`; brand names are plain letters on coloured fascias, never logos. Notes are in `docs/build/more-shops.md` and `docs/build/uk-stores.md`. **[Andrej]**
- **Bratislava's main railway station, its other station buildings and its tram/rail depots are modelled** by `tools/blender/bratislava/rail.py`; notes and guesses are in `docs/build/rail.md`. Chipping Ongar station is the existing `ongarstation` landmark. **[Andrej]**
- **Every building around Bratislava Castle and Parliament is modelled**: the fixed 119-plot `CASTLE` list by `castle_parliament.py`/`core.py`, including the castle wings and gates; notes are in `docs/build/castle-parliament.md`. **Bory Mall, Bory hospital and all buildings within 400 m** are modelled by `bory.py`; notes are in `docs/build/bory.md`. **[Andrej]**
- **Never rebuild `tools/blender/bratislava/shapes.json` from scratch.** `lake.py` and `schools.py` pick building parts by number, and a new download changes their order. Add new entries only. **[Tech]**
- What the map draws as a building in the Danube is a boat. List it in `src/game/boats.ts` and draw it as one. Nobody lives on boats. **[Andrej]**

### Hidden houses

Twelve surprise houses in the spirit of films and shows are hidden in every town. They are original designs: never copy a real film, programme or comic. Never list them in search, and keep them out of the economy. **[Andrej]** asked for the houses; the designs and rules are **[Choice]**.

## 5. Landmarks and history

A landmark needs all of these, in every city **[Andrej]**:

1. **A detailed model** that looks like the real place.
2. **A picture on its card**, with author, licence and source page, in `src/game/media.ts` or `src/game/bratislava/photos.ts`. The file goes in the repo, in `src/assets/places/`. Lovable's own file links don't work on the live site.
3. **A true story**, checked against a source that is noted above its entry.
4. **Its own label and card.** No two landmarks share a name, a story or a spot.

- Old town of Brentwood: `src/game/landmarks.ts`. Rest of that map: `src/game/widerLandmarks.ts`. Bratislava: `src/game/bratislava/landmarks.ts`.
- Good sources are Historic England, British History Online, Wikipedia with a second source, and the place's own site. Write the story in your own words, short and plain.
- Don't add a place that has been demolished, even if the map still names it.
- `NO_PHOTO_YET` in `src/game/landmarkRules.ts` lists 51 older landmarks still without a photo. It may only get shorter. **[Tech]**
- Prices of landmarks are **[Placeholder]**.
- After adding one, run `bun tools/osm/index.ts` and `bun tools/osm/search.ts`.

## 6. Roads, traffic and public transport

### Roads and driving

- Traffic keeps left in Brentwood and right in Bratislava (`hand` in `city.ts`). It follows one-way streets, and some roads are for buses only. **[Tech]**
- Everything that moves uses `network.json` and the rules in `src/game/traffic.ts`. The layers only draw it. **[Tech]**
- Every vehicle obeys the lights and queues through `limits()` in `traffic.ts`. A new kind of vehicle needs no light rules of its own. **[Tech]**
- Traffic follows the hour: busiest at 08:00 and 17:00, nearly empty at night (`src/game/daylight.ts`). **[Choice]**
- Cars drive only on land that is shown, near the view. **[Tech]**
- **People walk the streets in every town.** Pedestrians keep to the pavements in every city and in every new district or expansion (`src/game/people.ts` and `pavements.ts`, drawn by `streetLayer.ts`). They never walk on a road, on water or through buildings and objects, and **cross only at a zebra**, when its lights stop the cars. Some stand waiting at bus and tram stops and on station platforms. They walk at walking pace, turn at corners, and are fewer at night. The pavements are busy, most of all along main roads, around wherever the player is looking, with never more than 450 people at once for the sake of phones (`WALK_PER_KM`, `WALK_MOST`). Streets without cars, such as Panská or Oxford Street, have them too (`tools/osm/walks.ts`). They are the 14 characters of Andrej's citizen pack (`public/models/people.glb`, built by `tools/people/build_people.py`), which `walkers.ts` poses for the walk. Every new town, district or expansion must have them as soon as it has streets. **[Andrej]**
- **Public transport stops are modelled in every city and district.** One generic stop model (`buildStop` in `vehicleModels.ts`: a small glass shelter with roof, bench, route board, bin and blue stop sign) is copied to every bus, trolleybus and tram stop of every line on shown land, set along its street; no stop gets a bespoke model. **[Andrej]**
  A stop that the map puts on the road or the track has its shelter moved to the side, and has none where there is no room (`shelterAt()`). **[Tech]**
- **The player can ride along on public transport**: tap a bus, trolleybus or tram and watch the city from the driver's seat, without controlling it. **[Andrej]** It works for every line in every city (`Ride.tsx`, `rideCamera.ts`). Trains are still to come. **[Choice]**
- Cars on the road, in car parks and outside dealerships come from the car packs Andrej supplied. **[Andrej]** Which of them are used, how common each is and its colours are in `src/game/carFleet.ts`; number plates stay blank in Britain and follow the Slovak pattern in Bratislava. **[Choice]**
- Cars built in code (`parked.ts`, the cabs) resemble real makes by shape only, without badges. **[Andrej]**
- No main road runs through a building. A test checks Bratislava. If the map has such a building, find out why: the usual answers are a raised road, a passage or a mistake in the map.

### Traffic lights

Lights stand where the map has real signals. Their timings are invented for the game: 14 s of green at a junction, 22 s at a crossing with 8 s to walk, 3 s of amber and 2 s of red with amber (`src/game/signals.ts`). **[Choice]**

### Road signs

- Every road sign comes from the pack Andrej supplied (`public/models/roadsigns.glb`). Every new town, district or expansion gets its signs from `bun tools/osm/roadsigns.ts`. **[Andrej]**
- Where they stand is worked out from the roads, not surveyed: `src/game/roadSignPlanner.ts`. The pack has no give way sign, so side streets get STOP signs, more than there really are. **[Choice]**
- Speed limits are 30, 60 and 70 round Brentwood and 50 and 90 round Bratislava. London has none, because the pack has no good sign for its 20 mph. **[Choice]**

### Flyovers, tunnels and bridges

- Where roads, trams or railways cross **without a junction**, one passes over or under the other. **[Andrej]**
- `tools/osm/flyovers.py` works out the heights. Railways stay on the ground, and the land itself is flat, so tunnels go down instead of hills going up. **[Choice]**
- The tram under Bratislava's castle hill runs in a tunnel the whole way. **[Andrej]**
- If a building doesn't fit under a raised road, raise the road rather than remove the building, as with Most SNP. Put the building on the `below` list in `tools/osm/cities.py`. **[Andrej]**
- Anything that drives gets its height from `roadHeight()` at `midRoad()`. Flat lines on roads go through `onGround()`. **[Tech]**
- The Danube bridges are part of the map, drawn by code, and nobody buys them. **[Choice]**

### Buses, trams and trolleybuses

- Use **real lines with real stops**, never random routes. When the map grows, offer the real lines of the new area. **[Andrej]**
- Brentwood: add a line to `tools/osm/bus_lines.txt` as real stop codes for each direction, with its source. School services, night lines and summer-only lines are left out. **[Choice]**
- Every London double-decker is a New Routemaster **[Andrej]**, on every double-decker line in London **[Choice]**.
- Bratislava: vehicles are the operator's real types, and each line runs the types it really has. **[Andrej]** Types are in `src/game/bratislava/fleet.ts`; a new line needs a row in `LINE_STOCK`.
- Bratislava runs its lines free of charge from the first day, and only vehicles the player has bought earn. In Brentwood a line runs once the player buys a bus. **[Choice]**
- After a change run `network.py` and then `drives.ts` and `walks.ts`, always all three. **[Tech]**

### Trains and taxis

- Brentwood has the Elizabeth line **[Andrej]**: a nine-car Class 345 on the real tracks between Romford and Shenfield. Trains skip land that isn't open.
- Every London Underground line runs the S7 train, in London and to Upminster on the Brentwood map. The Elizabeth line keeps its own train. **[Andrej]** They are seen only where the line is in the open air, and run from the first day; a train bought in London adds one to a line. **[Choice]**
- Other operators' trains, and all trains in Bratislava, are not made yet.
- Black cabs and ordinary cabs wait near the station. The rank is a business that earns only with cars bought and drivers hired. **[Andrej]**

## 7. Street lamps, car parks and other scenery

- **Lamps** never stand in a building, a park, water, a road or on rails. They light every area by a rule, not by chance. **[Andrej]** Gaps are 26 to 32 m among shops, 34 to 45 m in towns and 80 to 120 m in the country, on alternate sides (`src/game/lampPlanner.ts`). **[Choice]**
- **Every road, junction and lamp post uses the road pack** ("Road Modular"), in every town and every new one. **[Andrej]** It is wrapped along the real streets and needs no files per town (`roadModel.ts`, `tools/roads/build_pack.py`). Middle lines are white, not the pack's orange. **[Andrej]** Its author must stay on the Credits screen. **[Tech]**
- **Car parks** are full of cars by day and quieter at night. **[Andrej]** About 90% full from 10:00 to 15:00 and 14% in the small hours; at most 900 cars are drawn at once. **[Choice]** Multi-storey and underground car parks are left out.
- **Cars that never move** are listed in `src/game/parked.ts`. They must not block a road, a building or a lamp.
- **Lit ornaments on houses** are listed in `src/game/decorations.ts`, not built into the model. They are dark by day and glow at night. **[Andrej]**
- **Garbage** heaps up beside the lamps when no paid crew collects it. **[Andrej]**

## 8. Expanding: a new town, district or city

### What every new town must have

Tick all of these before calling a town finished.

- [ ] Every street, building, park, water and railway from the real map
- [ ] The high street modelled, with shop names showing **[Andrej]**
- [ ] **All pubs** modelled, on the high street or not **[Andrej]**
- [ ] **All car repair garages** listed as businesses and modelled **[Andrej]**
- [ ] **The local football clubs**, in their real leagues **[Andrej]**
- [ ] Car dealerships, petrol stations, drive-thrus and waste companies to buy
- [ ] Real bus, tram and train lines through it **[Andrej]**
- [ ] Landmarks that follow section 5 **[Andrej]**
- [ ] Schools, police, fire, ambulance and hospital buildings under a name the council recognises (section 9)
- [ ] Pedestrians walking its streets (`src/game/people.ts`) **[Andrej]**
- [ ] Lamps, car parks, hidden houses, flyovers and search rebuilt (section 13)

### Checking a business is real

Map listings are full of closed firms and people's home addresses. List a business only if it is trading and the public can walk in.

| Business        | Candidates from        | Check against                           | List in                                         |
| --------------- | ---------------------- | --------------------------------------- | ----------------------------------------------- |
| Pubs            | Overture places        | CAMRA's pub register                    | `src/game/pubs.ts`                              |
| Garages         | `tools/osm/garages.py` | gov.uk list of active MOT test stations | `src/game/garages.ts`                           |
| Waste and recycling | Overture / OpenStreetMap | Environment Agency permits, council pages, company sites | `src/game/waste.ts` (Bratislava in `places.ts`) |
| Dealerships     | `tools/osm/dealers.py` | Auto Trader, AA Cars and similar        | `src/game/dealers.ts`                           |
| Petrol stations | Overture               | The government's Fuel Finder prices     | `src/game/fuel.ts`                              |
| Drive-thrus     | Overture               | The chain's own page says it has a lane | `src/game/food.ts`                              |
| Football clubs  | League tables          | The club's own site or league site      | `src/game/leagues.ts`, `CLUBS` in `football.ts` |

Bratislava's lists are all in `src/game/bratislava/places.ts` and `leagues.ts`; candidates come from `tools/osm/bratislava/trades.py`.

### A bigger area or new district

1. Widen the box in **every** place that holds it: `grid` in `src/game/city.ts`, and `cols`, `rows`, `bbox` and `districts` in `tools/osm/cities.py`. For Brentwood also the perimeter in `tools/osm/tiles.py`.
2. Only add columns and rows. Never move the grid's `west`, `south` or steps, or every saved town ends up on the wrong land. **[Tech]**
3. In `tools/osm/overture_download.py` set `RELEASE`, because only the two latest Overture releases stay online. The box comes from `bbox` in `cities.py`. Write each district as the map data calls it (`division_area`), or `tiles.py` stops.
4. Download, then run the whole rebuild in section 13, in order.
5. Check the result:
   - The new land touches the old without a gap. A player can only buy tiles next to land they own.
   - Every plot has its own `id`. Brentwood counts from 10,000, Bratislava from 1,000,000 and London from 2,000,000. Tile names such as `8_5` do repeat between cities, so a list keyed by tile goes through `ofCity(...)`.
   - Outlines and heights vary as real buildings do. Identical boxes mean the real shapes were lost.
   - Roads join up, and cars, lamps and buses appear on the new land.
   - The tile's name and the counts on its card match what is on it.
6. Model and list what the town must have.

### A new city

1. Add it to `CityId` and `CITIES` in `src/game/city.ts`: name, airport, data folder, a new save key, currency, side of the road, grid, start tiles, start street, rank and building style.
2. Add the same grid to `tools/osm/cities.py`, with a `first_id` in a range of its own that can never meet another city's. **[Tech]**
3. Start small, as Bratislava did: the centre in detail and two districts. **[Andrej]**
4. Make its folder `src/game/<city>/` with landmarks, facts, leagues, photos and places, and add it to every `ofCity(...)`. TypeScript points out each one that is missing.
5. Choose the start tiles so that the main street or square lies on land the player owns from the beginning.
6. Give it generic buildings in its own country's style.
7. Its towns must sync to the live account from the day it goes live. Add it to the `city` check in `tools/account/schema.sql` (a test fails until you do), make the same change in the live account database once Andrej approves it, and check the live rule afterwards. Merging alone does not change the live database. **[Andrej]**
8. Copy the tests in `src/game/bratislava/`. They must set `CITY` before importing anything.
9. Players travel between cities by a flight between the airports, both ways. **[Andrej]**

## 9. The simulator

`report()` in `src/game/economy.ts` turns what the player owns into a day's income and never looks at the clock. `advance()` in `src/game/turn.ts` is the only place where time changes a town. Keep it that way. **[Tech]**

Anything random comes from the seed in the save, so that reloading the page can't change a result. **[Tech]**

**All prices and thresholds below are [Placeholder].** Each table names the object to edit. No figure is written anywhere else in the code. In Bratislava the same numbers are in euros.

### Time

A game day lasts 3 real minutes, and the player can set 1 to 30. A new town starts at 08:00. Sunrise is at 06:00 and sunset at 19:00 (`src/game/daylight.ts`). Rent is paid per game day.

### Land and building

- Players start on the two tiles of the High Street, or of Bratislava's walled town, with £250 or €400. The rest is hidden until bought. **[Andrej]** asked for this start; the exact tiles and money are **[Choice]** and **[Placeholder]**.
- Only a tile that shares a side with owned land is for sale.
- "Show all land" only shows the map. It never adds to the save, the prices or the income. **[Tech]**

| Figure (`TUNING.tile`, `src/game/rules.ts`) | Now                                                                                             |
| ------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| Tile price                                  | (5,000 + 2 × cost of building everything on it) × (1 + 10% for each tile already bought)        |
| Cost per m²                                 | home 0.50, shop 0.90, public building 1.20, outbuilding 0.30, other 0.70                        |
| Paid back in, at the default day length     | shop 90 s, landmark 100 s, other 120 s, home 150 s, public 200 s, park 250 s, outbuilding 300 s |
| Residents                                   | one for each 30 m² of home                                                                      |
| Crew sizes                                  | 1, 3, 6, 12, 25; upgrades cost 400, 1,500, 6,000, 20,000                                        |

In Bratislava tall blocks count their floors, for cost and residents. Brentwood doesn't.

### Running a business

The player takes over a building's shop, picks a price level, hires staff and refits it. The rent it paid is given up.

- Taking over costs 1.5 × what the building cost. Two refits cost 2 × and 3 ×, and raise capacity to 1.4 and 1.8. Half the money comes back when it is let again.
- Income = customers served × spend − stock − wages. Customers served is the smaller of those who come and those the staff can serve.
- Each kind of business has its own crowd, so garages and shops don't compete for customers. **[Choice]**
- An unnamed shop can open as any ordinary trade. Garages, dealers, petrol stations, drive-thrus, waste and recycling companies and bakeries need their own site.
- Waste and recycling companies collect contracts from homes and businesses at a regular charge. Each one you build also gives the council one free garbage team, like a council depot.

| `TUNING` | Customer spends | Goes on stock | Served per worker a day | Wage a day |
| -------- | --------------- | ------------- | ----------------------- | ---------- |
| `shop`   | 14              | 50%           | 25                      | 25         |
| `garage` | 160             | 40%           | 3                       | 120        |
| `dealer` | 10,000          | 96%           | 1                       | 120        |
| `fuel`   | 40              | 90%           | 60                      | 40         |
| `drive`  | 9               | 40%           | 30                      | 40         |
| `waste`  | 175             | 45%           | 5                       | 110        |

### Transport

|                                | Unlocks at                                               | Price                                                    | Earns a day                                                           |
| ------------------------------ | -------------------------------------------------------- | -------------------------------------------------------- | --------------------------------------------------------------------- |
| Bus (`TUNING.bus`)             | portfolio of 100,000 and 2 stops of the line on own land | 40,000; double-decker 60,000                             | 1,500 for each open stop up to 26, × 1.4 for a double-decker, − 2,000 |
| Train (`TUNING.train`)         | portfolio of 1,000,000 and the station built             | 750,000, at most 4                                       | 75,000 + 3 for each resident − 25,000                                 |
| Taxi rank (`TAXI`, `taxis.ts`) | the station's tile                                       | 25,000; black cab 12,000; ordinary cab 5,000; room for 8 | fares of 24 or 13, − 150 for each driver and the running costs        |

### Council, services and elections

Figures are in `COUNCIL` and `SERVICES` in `src/game/council.ts`. **[Andrej]** asked for tax, services that attract residents, garbage collectors, and elections with generated programmes.

- The council opens at 500 residents and elections start at 3,000. The first vote comes 2 days later, then one every 7 days. Parties and programmes are invented: never use real parties or politicians. **[Choice]**
- Tax starts at 12 a day for each resident, in steps of 3, up to 30.
- The town scores 0 to 100. At 60 homes are exactly full; above it they fill up to 1.5 × and below it people leave.

| Service            | One team serves | Costs a day | Most points                              |
| ------------------ | --------------- | ----------- | ---------------------------------------- |
| Schools            | 500             | 2,000       | 18                                       |
| Police             | 800             | 1,600       | 14                                       |
| Ambulance          | 800             | 1,600       | 12                                       |
| Firefighters       | 1,000           | 1,500       | 8                                        |
| Garbage collectors | 1,000           | 1,200       | 0, but costs up to 20 when streets stink |

- The base score is 22. Enough shops add up to 8, green space up to 6, cycle lanes up to 8, and football 0.7 for each level of the best club. Each pound of tax above 12 costs 1.6 points.
- If garbage isn't paid for, it stays and stinks, and drives residents and shoppers away. **[Andrej]**
- A real service building gives one free team. It is recognised **by name** through `building` in `SERVICES`, which knows English names only. Give each school site one named building, so that it counts once. A waste or recycling company plot (`waste.ts`) also gives the garbage service one free team once built. **[Tech]**

### Cycle lanes

Bought by tile, paid once at 10 for each metre of street, with no daily cost. They need a council, and are never put on motorways or bypasses. The points follow the share of residents who live on tiles with lanes (`CYCLING` in `cycling.ts`). **[Andrej]** asked for lanes that raise satisfaction.

### Football clubs

**[Andrej]** asked for local clubs with real fixtures, a manager, investment in players, promotion and relegation.

- Clubs and leagues are real, and a club's first season uses its real fixtures. Players and managers are invented: never use real people's names. **[Choice]**
- 4 matches a day, two of them at home. The top 2 go up and the last 3 go down.
- A club in the lowest league costs 20,000, and 1.45 × more for each level up (`FOOTBALL` in `football.ts`).
- To add one: a ground whose name ends in FC (`plotNames.ts`), a row in `CLUBS`, and its league in `leagues.ts`.

## 10. Adding a new kind of business

1. List the real sites by plot id in a file of their own, with sources, as `src/game/garages.ts` does. Bratislava's go in its `places.ts`.
2. Add the flag to `Plot` in `src/game/rules.ts` and a `with…()` function that sets it as the map loads. Use it everywhere `withGarage` is used: the map loader, `data.ts`, `tools/osm/index.ts` and `tools/osm/search.ts`.
3. In `src/game/economy.ts` add it to `BUSINESSES`, `businessOf`, `TRADES`, `CUSTOMERS` and the crowds in `report()`, with its figures in `TUNING` as placeholders.
4. Model the buildings (section 4) and register them.
5. Add it to search, and give it a label.
6. Write tests: every site is on a real plot, one business to a plot, and it can make a profit and a loss.
7. Run `index.ts` and `search.ts`, then what section 13 says for new models.

A business that is only a new sort of shop, such as the bakery, needs a trade in `TRADES` and no new crowd.

## 11. Screens, phones and speed

- The game must work on a phone. Check every screen at 390 × 844. **[Tech]**
- Only the nearest tiles are drawn: at most 25, or 12 when zoomed in. Don't raise this without measuring. **[Tech]**
- Draw many copies of one thing as instances, and repaint for the time of day in steps, not every frame. **[Tech]**
- Everything on the map must leave out what is not on shown land (`isShown`), because fog can't cover 3D. **[Tech]**
- Players who ask for reduced motion get still pictures instead of animations. **[Tech]**
- Use plain English on screen, British spelling, and the city's currency from `CITY.currency`, never a typed `£`.
- The full credits stand on the Credits screen, opened from the menu, and the map itself shows only the short "© OpenStreetMap · Credits" link. **[Andrej]** Never remove that link: the map's licence needs it. **[Tech]**
- Every street, shop, pub and landmark can be found in search **[Andrej]**, except the hidden houses.
- The travel animation goes in `src/components/game/TravelScene.tsx` alone: boarding, the ride and stepping off, in the Transit Map style, with a still picture for reduced motion. While it plays, `src/game/warmCity.ts` warms the next city's map files (index, lamps, the first tiles, roads and car parks) in Cache Storage, and the loading code reads them back once through `fetchWarm()` so the arrival opens quickly. **[Andrej]**

## 12. Saved towns and accounts

- `readSave()` in `src/game/save.ts` reads every older save and drops what no longer fits. A new field needs a default there and a test with an old save. Never change a save key. **[Tech]**
- Before anything replaces a town, a copy is kept: go through `restoreTowns()` or `keepBeforeReset()`. **[Tech]**
- Players can save to a file, keep named copies in the browser, and sign in with Google to keep a town online. **[Andrej]**
- Every new town always syncs to the live account. A new city is not finished until the live database accepts it: see step 7 of [A new city](#a-new-city). **[Andrej]**
- The browser's save is the one the game runs on. If the town was played on two devices, the player chooses, and the other is kept as a copy. **[Choice]**
- Accounts use the game's own Supabase project, not Lovable's. Test `tools/account/schema.sql` on a local Postgres, never on the live database. **[Tech]**

## 13. What to rebuild after a change

Run from the root of the repo. For Bratislava, first `export CITY=bratislava`. Commit the files the scripts write together with the change.

**The whole map**, in this order. `<folder>` is where the Overture download goes, outside the repo.

```sh
python3 tools/osm/overture_download.py <folder>     # set RELEASE in it first
python3 tools/osm/tiles.py <folder>
bun tools/osm/index.ts
python3 tools/osm/bratislava/lines.py <folder> <folder for replies>   # Bratislava only, when the map has grown
python3 tools/osm/network.py <folder>
bun tools/osm/drives.ts
bun tools/osm/walks.ts
bun tools/osm/index.ts                              # again: it counts the stops of the new lines
python3 tools/osm/bratislava/bridges.py <folder>    # Bratislava only
python3 tools/osm/flyovers.py <folder>
bun tools/osm/lamps.ts
bun tools/osm/hidden.ts
bun tools/osm/forecourts.ts
python3 tools/osm/carparks.py <folder>
bun tools/osm/carparks.ts
bun tools/osm/roadsigns.ts
bun tools/osm/search.ts
```

**After a smaller change:**

| You changed                                                   | Run                                                                                                    |
| ------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| A name in `plotNames.ts`                                      | `index.ts`, `search.ts`                                                                                |
| A landmark, garage, dealer, petrol station, pub or drive-thru | `index.ts`, `search.ts`; for a dealer also `forecourts.ts`                                             |
| A model added or replaced                                     | `signs.py` if it is listed there, then `lamps.ts`, `hidden.ts`, `forecourts.ts`, `carparks.ts`, `roadsigns.ts` |
| A price or rent of plots (`rules.ts`) or of a landmark        | `index.ts`                                                                                             |
| A bus or tram line                                            | `network.py`, `drives.ts`, `walks.ts`, and for Bratislava `bridges.py`; then `flyovers.py` and everything after it |
| `extra_plots.json`                                            | `tiles.py`, then everything after it                                                                   |
| `parked.ts`                                                   | `carparks.ts`, `roadsigns.ts`                                                                          |
| Signs in `tools/signs/`                                       | `signs.py`, `search.ts`                                                                                |

A new `hidden.ts` run moves the hidden houses of saved towns. What was found stays found.

## 14. Checklist before you call it done

- [ ] `bun run test`, `bunx tsc --noEmit` and `bun run build` pass, and lint has no new errors
- [ ] The game was opened and the change looked at: by day, by night, and at phone size
- [ ] The other city was opened too, and still works
- [ ] An older saved town still loads
- [ ] Sources, credits and guesses are written down
- [ ] Generated files were rebuilt (section 13)
- [ ] New figures are in a tuning table and marked as placeholders
- [ ] `AGENTS.md` and this file say what is true now
- [ ] Everything is in one push, on a new branch that has not been merged before, with a pull request that says what is guessed or left out

Passing tests are not enough. They only catch what somebody thought of, so look at the map itself.

## 15. Known problems and open decisions

Checked on 28 December 2026. Remove a line when it is settled.

### Problems

- Nové Mesto and Ružinov have their real map, but not yet what section 8 asks of a new district: landmarks, modelled streets, pubs, garages, dealerships, petrol stations, football clubs (SK Slovan and Inter play there) and the bus lines that never reach the Old Town or Petržalka.
- Karlova Ves, Dúbravka and Devín have their real map, five landmarks, neighbourhood looks, 15 new bus lines, 14 supermarkets/department stores and 26 pubs, 12 garages, 7 car dealers and 6 petrol stations modelled, but not yet what section 8 asks of a new district: football grounds, bus line 36 and the exact vehicle types of the new lines (see docs/build/west.md and docs/build/west-trades.md).
- Ružinov's far east (the airport, and the rest of Trnávka and Prievoz) and the woods north of Koliba lie past the edge of the grid.
- 51 older landmarks round Brentwood have no photo.
- Slovak names of schools and hospitals don't count for the council.
- Hand-made models don't light their windows at night.
- The two railway tunnels at Bratislava's main station are drawn on the surface.
- `bun run lint` fails with 823 errors in existing files.
- The game has only been tested in an emulated phone, not on a real one.

### Decisions waiting for Andrej

- All prices and earnings.
- Whether other services should stop, as garbage collectors do, when the money runs out.
- The flight animation.
