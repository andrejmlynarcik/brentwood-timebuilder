<!-- LOVABLE:BEGIN -->

> [!IMPORTANT]
> This project is connected to [Lovable](https://lovable.dev). Avoid rewriting
> published git history — force pushing, or rebasing/amending/squashing commits
> that are already pushed — as it rewrites history on Lovable's side and the
> user will likely lose their project history.
>
> Commits you push to the connected branch sync back to Lovable and show up in
> the editor, so keep the branch in a working state.

## What Lovable manages

Rules outside this block are the project's own. Change the pieces below in
Lovable, not by hand. With the [Lovable MCP](https://mcp.lovable.dev)
connected, `send_message` asks Lovable to do it; otherwise ask the user to
use the editor.

- **Database.** Do not add or edit `supabase/migrations/` or `drizzle/`.
  Ask Lovable to change the schema.
- **Generated files.** Do not edit a file whose header says it is automatically
  generated.
- **AI gateway.** Keep model calls on Lovable's gateway, and keep
  `LOVABLE_API_KEY` out of browser code.
- **Connectors.** Lovable provides native connectors. `list_connectors` shows
  which are enabled; `get_connector_setup_url` only returns the dashboard link. When a
  connector is enabled, calls go through the connector gateway and need
  `LOVABLE_API_KEY`. When Lovable does not provide one, users can bring their
  own key and store it in Secrets.
- **Secrets.** Lovable manages them. Do not put secret values in the repo.

<!-- LOVABLE:END -->

## Game architecture

- Game rules, costs and history text live in `src/game/*` as plain TypeScript with no React or map imports; the map and UI only draw that state. Why: rules stay testable and tunable without touching rendering.
- City geometry is a pre-processed OpenStreetMap extract in `public/data/`, fetched at runtime; plot ids are array indexes, so regenerating the file invalidates saved games (bump the storage key). Why: no live map API calls and stable saves.
- MapLibre is imported dynamically inside an effect on an `ssr: false` route, and built status is pushed through feature-state. Why: the library is browser-only and feature-state avoids re-uploading all plots per tap.
- Buildings are procedural models: `src/components/game/models.ts` turns each plot into stacked extrusion parts that share the plot id, drawn by a single fill-extrusion layer; named places pick their model family by matching the plot name in `archetypeFor`. Why: one feature-state write raises a whole model and no 3D engine is needed.
- Some landmarks have a hand-made GLB in `public/models/`, listed in `src/game/glbModels.ts`; `glbLayer.ts` draws them with three.js in a MapLibre custom layer, lazy-loaded, while the extrusion layer keeps only a low plinth so the plot stays tappable. GLBs are meshopt-compressed (`gltf-transform optimize --compress meshopt`) because three's meshopt decoder ships in the bundle and Draco would need an external decoder download. Blender scripts and Mapillary reference credits live in `tools/blender/`. Why: real buildings look recognisable, and the credit string is listed on the Credits screen (`src/game/credits.ts`) as CC BY-SA requires.
- Elizabeth line trains are separate from road traffic: `src/game/trains.ts` holds the timetable, braking and car positions on the real tracks between Romford, Gidea Park, Harold Wood, Brentwood and Shenfield, where trains turn round in platform 5 (which platform is which is in `network.py`), and `trainLayer.ts` draws `public/models/class345.glb` as instanced meshes in its own three.js layer. Trains skip the stretches on land the player hasn't opened. The mapped tracks are eased apart at load because they run too close to the platforms for a full-width train. Why: a nine-car train is too detailed for extrusions, and instancing keeps it to a few draw calls.
- Photos and brand-logo domains for plots live in `src/game/media.ts`; photos are CDN assets with their credit stored beside them, logos are fetched from Logo.dev in the browser with the publishable key. Why: photo licences need attribution wherever shown, and logos must fall back to an icon when missing.
- Street furniture (bus stops, platforms) of the old town lives in `public/data/brentwood-street.json`, built by `tools/osm/street.py`. Everything that moves runs on `public/data/network.json`, which covers the whole map: roads, signals, bus drives and railway. Build it with `tools/osm/network.py` and then `bun tools/osm/drives.ts`, always both, because the second adds the drives to the first one's file. Some roads are for buses only, and cars keep off them. Movement rules are in `src/game/traffic.ts` and `streetLayer.ts` only draws them; cars are kept on open land near the view, however much the player owns. Why: a phone cannot run cars in every town, and plot ids in the main file stay untouched.
- Street lamps of the whole map are in `public/data/lamps.json`, placed ahead of time by `src/game/lampPlanner.ts`: spacing by road class and by how built up a street is (`LAMP_GAP_M`), on alternate sides, clear of buildings, GLB models, parks, water, rails and other roads (`CLEAR_M`). Rerun `bun tools/osm/lamps.ts` after `tiles.py` or `network.py`, and after adding a GLB model. Why: a lamp has to be checked against everything round it, across tile edges, which is too slow on a phone.
- Real bus lines are listed in `tools/osm/bus_lines.txt` as real stop codes per direction, with the sources and what is left out; `network.py` turns them into `src/game/busLines.json`, and `src/game/busPlanner.ts` works out the drives offline, because that takes seconds. `src/game/buses.ts` runs them, and a bus skips the parts of its line on land that isn't open. A line can be bought once a stop of it is on the player's land (`linesOn` in `economy.ts`). `busModels.ts` holds the 3D models: every London double-decker is a New Routemaster. Why: a timetable change is an edit to a stop list, not to geometry.
- The taxi rank at Brentwood station is in `src/game/taxis.ts`: its figures (`TAXI`), what the player owns, and the cabs that leave with a customer and come back. Cabs find their way themselves over open land, stand in a bay beside the road, and count as traffic only while out. Until the player buys the rank, other people's cabs (`OTHERS`) work it. Why: waiting cabs must not hold up cars, and the station has cabs from the moment its tile opens.
- Landmarks and their stories: those of the old town are in `src/game/landmarks.ts`, those beyond it in `src/game/widerLandmarks.ts`, each tied to a tile plot by id. `withLandmark()` turns that plot into a landmark as its tile loads, so the tile files stay as `tiles.py` wrote them. Note where a story was checked above its entry, and rerun `bun tools/osm/index.ts` after adding one or changing its cost. Why: rebuilding the map cannot lose a landmark, and players see which land holds one before they buy it.
- Time of day is one clock counted in game days, kept in the save; its curves (darkness, traffic share, lit share) live in `src/game/daylight.ts`, rent is defined per game day, and `dayLayer.ts` only repaints the map from that clock in coarse steps. Why: changing the day length rescales earnings and visuals together, and repainting every frame would be too slow on phones.
- Traffic lights are worked out in `src/game/signals.ts` from the signal points in `network.json`: a signal only holds traffic heading into its junction, and points that sit alone mark the middle of a junction or crossing. Every vehicle obeys them, and queues, through `limits()` in `traffic.ts`. Cars and signals are instanced three.js models built in code (`vehicleModels.ts`, drawn by `vehicleLayer.ts`). Why: a new kind of vehicle needs no light handling of its own, and many copies cost only a few draw calls.
- The map beyond the old town lives in `public/data/tiles/`, one file per square of the grid in `src/game/grid.ts` (it reaches 11.3 km from Brentwood on every side, as far as Romford; squares west and south of the first map have negative numbers, so saved towns keep theirs), plus `index.json` with totals for pricing tiles before they load. `tools/osm/overture_download.py`, `tiles.py` and `index.ts` build them, in that order, from Overture Maps. New plots carry an explicit `id` from 10000 up, which `tiles.py` keeps when it runs again; `brentwood.json` still holds plots 0 to 1772 and is never regenerated, so find plots by id and never by array position. Rerun `bun tools/osm/index.ts` after changing costs or rents. Why: a phone only downloads the tiles the player opens, and saved games survive map updates.
- Tiles load in `src/game/useCity.ts`: the player's saved tiles first, because reading a save drops buildings whose plots are missing, then each tile as it is bought. `CityMap` makes the map once and redraws through `redrawLand`; roads, water and green space are drawn on the open land in view and a margin round it (`pickGround`), buildings and lamps only on the tiles nearest the view (`pickTiles`). Loaded tiles are kept packed (`packTile.ts`), so `data.plots` have no outlines: only the map unpacks them, for the tiles it draws. Why: a phone cannot draw every town the player owns, and remaking the map on each purchase would flash.
- The map is sold in tiles on the fixed grid in `src/game/grid.ts`; the player owns a set of tile ids, and only things on those tiles are drawn. `landLayer.ts` covers the ground of the rest with fog, but fog cannot cover 3D layers, so every layer must also leave out what fails `isOpen(c)`. Look plots up with `data.plotById`, never by array position. Why: the map can grow far beyond Brentwood without drawing or indexing all of it.
- Land, shops, buses, trains and the portfolio are worked out in `src/game/economy.ts`, and their prices and thresholds sit in its `TUNING` object. `report()` turns what the player owns into a day's income and never looks at the clock. Why: rebalancing is an edit to one object, and the interface and tests read the same figures.
- The council, public services, town score and elections are in `src/game/council.ts` (figures in `COUNCIL` and `SERVICES`), football clubs in `src/game/football.ts` (`FOOTBALL`). `advance()` in `src/game/turn.ts` is the only place where time changes the save: money, residents moving, and matches and elections at midnight. Garbage that no paid crew collects piles up there too, as `litter` in the council's save (figures in `COUNCIL.garbage`), and `streetLayer.ts` shows it as heaps beside the lamps. Results and programmes come from the seed in the save, and all parties are invented. Why: `report()` stays free of the clock, and reloading the page cannot change a result.
- Saves are read by `readSave()` in `src/game/save.ts`, which accepts any older shape and drops what no longer fits; land under a finished building always counts as owned. The old `build-brentwood-v1` save is read once and left in place. Why: a player must never lose a town to an update.
