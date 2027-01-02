# London (third city)

Built in December 2026. London is the third playable city, reached by **train from Brentwood**
and by **flight from Bratislava** (and the other way round). The map covers Central London and
its inner ring: the City of London and Westminster, plus Camden, Islington, Hackney,
Tower Hamlets, Southwark, Lambeth, Kensington & Chelsea and Hammersmith & Fulham, and since
December 2026 east to Poplar, Blackwall, Canary Wharf and the Isle of Dogs.

## Map data (`public/data/london/`)

- **Extract and box:** Overture Maps extract for `bbox = (-0.236, 51.462, -0.004, 51.559)`
  (226,667 buildings, 119,981 road segments, 297,283 places), configured in
  `tools/osm/cities.py` (`london`). The eastern edge moved from -0.024 to -0.004 in December
  2026 to take in Canary Wharf and the Isle of Dogs (columns 27 and 28, the old grid ended at
  lon -0.020).
- **Grid:** `west=-236000, south=51462000, stepLon=8000, stepLat=5000, first=[0,0],
  last=[28,19], kx=69300` — 29 x 20 = **580 tiles**, written to `public/data/london/tiles`
  (67.8 MB, **233,034 plots**; the 218,032 old plots kept their ids, 15,002 are new, next id
  2,233,034). Plot ids start at **2,000,000** so no id means two plots.
- **Pipeline:** `python tools/osm/tiles.py <folder>` (with `CITY=london`; `tiles.py` falls back
  to storey heights and floors where Overture lacks them), `bun tools/osm/index.ts`,
  `python tools/osm/network.py <folder>`, then `bun tools/osm/{lamps,hidden,forecourts,carparks,search}.ts`.
  `network.py` skips Bratislava's tram lines and builds London's bus lines from
  `tools/osm/london/bus_lines.txt` (then `bun tools/osm/drives.ts` plans them over the roads);
  `index.ts` adds the British building style (`style: "british"`, see `src/components/game/houses`)
  and left-hand traffic (`hand: 1`).
- **Files:** `index.json`, `network.json` (45,081 roads, 6,138 signals), `lamps.json` (75,600),
  `carparks.json` (39,978 bays in 2,833 of 3,030 parks), `search.json` (39,180 names, 128 landmarks, 178 stations),
  `tiles/*.json`.
- **East extension (December 2026):** after regenerating the tiles and network for the wider
  box, 16 bus stops that were missing now exist (Poplar, Blackwall, Bow, Deptford Bridge), so
  the bus lines carry 620 stops on 11 routes and routes 8, 15 and 453 run further. Route 15's
  round trip at Blackwall needed `busPlanner.ts` to keep up to eight candidate road arcs per stop
  (it was five), so the last stop of the loop can be reached round the bus-station road.
- **City entry:** `LONDON` in `src/game/city.ts` (`saveKey: "build-london-v1"`,
  `station: "London Liverpool Street"`, `airport: "London Heathrow" (LHR)`, `startMoney: 600`,
  `currency: "£"`), `TRAIN_LINE` = "London Underground", `RANK_STATION` = "Charing Cross
  station". Street layer text and colours were adapted: red Underground rail lines, black cabs.

### Bus network (red double-deckers)

- **Routes:** 11 real central London bus routes, 604 stops, in `tools/osm/london/bus_lines.txt`
  → `src/game/london/busLines.json` and `network.json` `drives`:
  **8** (Bow Church – St Giles High Street), **9** (Aldwych / Bush House – Hammersmith),
  **11** (Fulham Town Hall – Waterloo), **14** (Putney Heath – Russell Square),
  **15** (Blackwall – Charing Cross), **19** (Finsbury Park – Victoria),
  **23** (Great Western Road – Aldwych), **24** (Grosvenor Road – Royal Free Hospital),
  **38** (Clapton Pond – High Holborn), **148** (Denmark Hill – White City) and
  **453** (Deptford Bridge – Great Central Street). Each line runs both ways, with 3 or 4
  buses in the game, all double-deckers (the New Routemaster model in `busModels.ts`, red
  `#c8102e`, operator `"London Buses"` in `buses.ts` / `streetLayer.ts`).
- **Source:** Transport for London's Unified API (`Line/{id}/Route` and
  `Line/{id}/Route/Sequence/outbound|inbound`), read on 31 December 2026: stop order and NaPTAN
  ATCO stop codes. Stop positions and names come from the Overture infrastructure layer
  (`naptan:AtcoCode` / `naptan:CommonName`); `tools/osm/network.py` now reads
  `tools/osm/london/bus_lines.txt` when `CITY=london` (it already collected NaPTAN stops for
  non-Brentwood, non-Slovak cities) and clips the trips at the map edge (leading/trailing `>`).
- **Drives:** `CITY=london bun tools/osm/drives.ts` planned every trip over the road graph
  (`network.json` now carries 11 lines of drives). Route 88 was left out because its Clapham
  end reaches past the drivable roads at the south edge (a stop at St Luke's Avenue has no
  road to snap to). Routes were chosen to stay inside the map; the city's own buses (8 per line
  cap in `economy.ts`) run alongside any the player buys.
- **Checks:** `london.test.ts` verifies the 11 routes, that every stop lies inside the map
  bbox, that every trip has enough stops, drives exist per trip, and `busPlans()` plans every
  line over the shipped graph.

### Not yet in the London data

- Most London **universities and schools** are still drawn by the ordinary British house shader,
  now with the architectural-area looks of `londonAreas.ts`; Greenwich's university buildings and
  high street now have hand-made models (see below).
  The City, West End, Kensington, South Bank, inner boroughs, western riverside, Canary Wharf and
  outer suburbs also give the ordinary London houses and blocks the look of their area; see
  `docs/build/london-looks.md`.
- London football clubs/leagues (`src/game/london/leagues.ts` is empty), plus the optional
  dealer, garage, fuel, food-drive, pub, boat, plot-name and parked lists (`ofCity` entries are
  empty for London). Roads, rail lines and 11 TfL bus routes, stations, traffic signals, lamps,
  car parks, hidden spots, 128 landmark models, 143 public-building models, 140 theatre models,
  8-10 Moorgate and the ten pubs round it, five named park models, Canada Place, all 27 London
  water boat stops, Greenwich's university and high-street models, and 362 hand-built buildings
  along the main roads of the City of London (789 `lo_*.glb`, 27.6 MB compressed) are all in place.

## Travel scene

`src/components/game/TravelScene.tsx` draws the trip as an animated **transit-map sheet**
following the Transit Map style in `99animationskills`
(https://github.com/andrejmlynarcik/99animationskills, style text CC BY 4.0, credited on the
sheet): warm paper, one flat river band, octilinear route lines, white stops with ink-outlined
capsules, a pen tip drawing the route and a moving vehicle capsule. Brentwood <-> London is a
**train sheet** (Brentwood — Stratford — Liverpool Street); every other pair is a **flight
sheet** (in either direction the trip reads left to right: London -> Brentwood is the rail line
mirrored along x so the city left behind is the first stop). It fills its parent, works in both
directions, cleans up its timers, and shows a still picture when reduced motion is requested.

The sheet plays in three acts (`BOARD_MS` 1.9 s, `JOURNEY_MS` 4.8 s, `OFFBOARD_MS` 2.0 s,
`SHEET_MS` 8.7 s):

- **Board** — the passenger with a suitcase walks along the departure platform, the vehicle's
  plug door slides open and the passenger steps in behind the vehicle.
- **Journey** — the route line is drawn by the pen tip while the vehicle (with a gentle bob, and
  drifting clouds on flights) rides the line and the stops pop up as it passes them. The header
  status reads "on the way" / "in the air".
- **Offboard** — the vehicle stops, the door opens, the passenger steps out at the other end and
  walks along the arrival platform; the destination capsule rings and the status reads
  "welcome to {city}".

**Warming the next map:** while the sheet plays, `src/game/warmCity.ts` fetches the destination
city's `tiles/index.json`, `lamps.json`, the player's owned tiles nearest the middle of that city
(from its save, or its `startTiles`) plus the tiles round the middle (up to 12), then
`network.json` and `carparks.json` (Brentwood also `brentwood.json` and `brentwood-street.json`),
and stores each in Cache Storage (`build-city-warm-v1`). The sheet shows the progress
("Getting London ready · 4/8 tiles") and switches to "✓ London map ready" when done; if files
are still coming in when the offboarding ends, it waits at most `HOLD_MS` (1.5 s) before opening
the map anyway. `playCity()` then reloads the page for the other city, and its loaders
(`data.ts` index/lamps/brentwood files/network, `tileLoader.ts` tiles, `carParks.ts`) read
through `fetchWarm()`: a warmed file is served from the cache **once** and removed as it is
used, so the arrival is fast and an old deploy can never hide a newer file. `Travel.test.tsx`
covers all six ordered pairs with fake timers, the three acts, the warm-up badge and the grace;
`src/game/warmCity.test.ts` covers tile selection, fetch order, cache storage, failures and
skipping.

## Models (`public/models/lo_*.glb`)

**128 landmark models (including Canada Place, the 27 London water boat stops and Greenwich's
Stockwell Street, St Alfege and Old Royal Naval College), 143 public-building models, 140 theatre
models, 8-10 Moorgate with its lobby, 10 City pubs, five named park models and 362 buildings
along the City of London's main roads** (789 `lo_*.glb`, 27.6 MB compressed), all drawn from the
London tile plots and heights with `tools/blender/london/`:

- `landmark_specs.py` — which plot/kind/name each of the 128 landmarks uses, bridge centres and
  rotations.
- `theatres_list.py` and `theatres.py` — the 140 London theatre buildings on their own plots
  (seven styles: westend, brick, modern, deco, hall, small, openair; see `docs/build/theatres.md`), keyed
  `"#<plot>"` by `register.py` as `lo_th_<plot>.glb`.
- `great_theatres.py` — the Royal Opera House, National Theatre, Shakespeare's Globe and Theatre
  Royal Drury Lane, each with an enterable `*Interior` cutaway node and glowing Enter/Exit
  materials, compressed with `gltf-transform meshopt` only. Drury Lane is a new landmark
  (`theatreroyaldrurylane`, plot 2126479).
- `landmarks.py` — custom builders for 61 landmarks (Big Ben, Parliament, Westminster Abbey,
  Buckingham Palace, Westminster Cathedral, White Tower, St Paul's, Shard, Gherkin, Leadenhall,
  22 Bishopsgate, Tower 42, Monument, Mansion House, Bank of England, Royal Exchange, Lloyd's,
  City Hall, Guildhall, St Bride's, Temple Church, Lincoln's Inn, Nelson's Column, National
  Gallery, British Museum, Royal Courts, Somerset House, Royal Opera House, British Library,
  Harrods, Selfridges, Harvey Nichols, Fortnum & Mason, John Lewis, Marks & Spencer, Westfield,
  St Pancras, King's Cross, Euston, Waterloo, London Bridge station, Paddington, Victoria,
  Charing Cross, Blackfriars, Fenchurch Street, Natural History Museum, V&A, Science Museum,
  Royal Albert Hall, Tate Britain, Battersea Power Station, Fulham Palace, Kensington Palace,
  London Eye, County Hall, Royal Festival Hall, National Theatre, Tate Modern, Globe, HMS
  Belfast, and several others).
- `bridges.py` — **all 21 Thames crossings inside the London tiles**, modelled at their bridge
  centres and turned along the real crossings: the original eleven central road and foot
  bridges (Tower, London, Westminster, Millennium, Waterloo, Blackfriars, Southwark, Lambeth,
  Vauxhall, Chelsea, Albert) plus the ten western and railway crossings added in December 2026:
  - **Hammersmith Bridge** (green suspension bridge, stone towers, opened 1887),
  - **Putney Bridge** (five stone arches, 1886) and **Battersea Bridge** (five brick arches, 1890),
  - **Wandsworth Bridge** (three-span steel and concrete bridge of 1940),
  - **Grosvenor Railway Bridge** (251 m of brick arches carrying nine tracks, 1860/1960s),
  - **Cannon Street Railway Bridge** (221 m, brick piers and plate girders, ten tracks, 1866),
  - **Blackfriars Railway Bridge** (270 m, green bridge with Blackfriars station's glazed
    platforms and white-ribbed roof across it, 1886),
  - **Fulham Railway Bridge** (305 m green lattice girder bridge with a rail deck and footpath
    on the downstream side, 1889) and **Battersea Railway Bridge (Cremorne Bridge)** (243 m
    brick arches, rail deck and footpath, 1863),
  - **Hungerford Bridge and the Golden Jubilee Bridges** (a 14 m steel truss rail bridge on
    stone piers flanked by two cable-stayed footbridges with white leaning masts and stays,
    1864 / 2002).
  Bridge centres are the **midpoints of the OSM bridge ways** (the full crossing from bank to
  bank) and rotations are their bearings clockwise from north, since the road network carries no
  deck across the water at some crossings:
  [Hammersmith 33.3?, Putney 35.6?, Fulham Railway 17.2?, Wandsworth 148.9?, Battersea Railway
  (Cremorne) 120.1?, Battersea 150.4?, Albert -17.3?, Chelsea 173.0?, Grosvenor 0.5?, Vauxhall
  125.5?, Lambeth 99.5?, Westminster 92.6?, Hungerford 116.0?, Waterloo 150.8?, Blackfriars 1.1?,
  Blackfriars Railway 0.5?, Millennium 2.2?, Southwark 20.4?, Cannon Street Railway 4.8?, London
  12.5?, Tower 22.8?].
  Road decks sit just above water level with parapets, piers, cables and lamps; railway decks
  carry ballast, rails and sleepers between plate girders (Hungerford has a steel truss). Tower
  Bridge keeps its Gothic towers, high walkways and blue chains.

  **Street View / OSM review (December 2026).** The first pass placed several models by a
  hand-picked point near the crossing instead of the way midpoint, so they sat up to ~120 m off
  and looked askew or stuck out over the bank: Southwark and Chelsea were about 118-120 m off,
  Millennium and Waterloo about 90-110 m, Cannon Street Railway 86 m, and most of the others
  10-40 m. The arch bridges also had shallow arch ribs that rose **above** the parapets, making a
  row of humps along every deck. All 21 centres, bearings and lengths were re-derived from the
  OSM bridge ways (for example Millennium 323 m, Waterloo 290 m, Blackfriars 268 m, Southwark
  232 m, Lambeth 238 m, Vauxhall 263 m, Chelsea 213 m, Albert 216 m, Hammersmith 213 m, Fulham
  Railway 312 m, Wandsworth 217 m, Cremorne 243 m, Battersea 239 m, Grosvenor 251 m, Hungerford
  300 m, Blackfriars Railway 303 m, Cannon Street Railway 225 m, Westminster 249 m), and the
  above-parapet ribs were removed. Site plans and card plots are unchanged.
- `skygarden.py` — 20 Fenchurch Street (plot 2165028): see below.
- `canarywharf.py` — the 13 Canary Wharf and Isle of Dogs models (see below).
- `city_roads.py` and `city_roads.json` ? the 362 buildings along the City of London main roads as `lo_city_<plot>.glb` (see below).
- `register.py` ? writes `src/game/london/models.ts` from the specs and plot centres:
  `LONDON_MODELS[id] = { url, at, rotation }`. Bridge landmarks use a riverside plot for their
  card/`at`, while the model itself stands at the bridge centre in `models.ts`.

Compression: every file except the Sky Garden was compressed with
`gltf-transform optimize RAW/lo_<id>.glb public/models/lo_<id>.glb --compress meshopt`; the Sky
Garden was compressed with **`gltf-transform meshopt` only** (no `optimize`), so the
`SkyGardenInterior` node and the `Enter...`/`Exit...` materials survive.

### Sky Garden (20 Fenchurch Street) — exterior and interior

- **Exterior (3,360 raw triangles):** on plot 2165028 (160 m): a glass tower flaring outward in
  seven bands from 0.79 to 1.0 of the plot width up to 150 m, with pale floor bands, mullions,
  dark vertical glass strips, ground-floor shopfronts under a canopy, a gold-framed
  `EnterGlow`/`EnterGlass` entrance and "SKY GARDEN" signs at the entrance and near the crown.
  The crown is a glazed lantern rising from 150 m to about 159 m with gold/white ribs, and a
  small open-air roof terrace with a gold-topped balustrade, plant, mast and roof terrace.
- **Interior (`SkyGardenInterior`, 15,978 raw triangles):** a three-storey cutaway of the Sky
  Garden's top-floor conservatory, built by `skygarden.py` from Blender primitives: stone and
  timber floors, a two-storey curved glass back wall with iron mullions, a mezzanine with
  book/bottle shelves, a glass balustrade, a timber staircase, a long cocktail bar with bottles,
  espresso machine and pastries, café tables and chairs with diners, planting beds with palms
  and mature trees, ferns, a garden rill, benches, visitor figures, two coin telescopes at the
  lookout edge, a glazed roof with iron trusses, pendant lamps, and an `ExitGlow`/`ExitGlass`
  doorway back to the lifts.
- **Entering it:** `INTERIOR_VIEWS[2165028]` in `src/components/game/glbLayer.ts`
  (`eye: [0, 24.5, 8.6], target: [0, -1.5, 3.6], yaw: 80.342, whole: true`). Clicking the
  glowing ground-floor entrance opens the cutaway; clicking the interior exit door returns to
  the map. `london.test.ts` checks the node and door materials in the shipped GLB and the
  camera entry in `glbLayer.ts`.

### Public buildings beyond the landmarks (120 models)

`tools/blender/london/public_buildings.py` models every named hospital, hospice, health centre
and clinic of the map (**58** plots) and the government buildings (**62** plots: central
departments, courts, police stations, fire and ambulance stations, town halls, councils and
jobcentres) from the lists `HEALTH` and `GOVERNMENT` in that file. Each is drawn on its real
tile outline and height as `lo_pub_<plot>.glb`, keyed `"#<plot>"` in `models.ts` by
`register.py` (so no landmark card is needed):

- **Health (58):** e.g. Charing Cross Hospital (plot 2019005, 21,667 m²), Homerton Hospital
  (2199600), Chelsea and Westminster Hospital (2061251), The Royal London Hospital (2189086),
  University College Hospital (2111841), Evelina London Children's Hospital (2125928), Royal
  London Dental Hospital (2182212), Royal Free Hospital Pears Building (2082267), plus the
  Wellington, Portland, Princess Grace, Harley Street, Lister, London Chest, Mildmay, Western
  Eye, Moorfields, Eastman Dental, National Hospital and Cleveland Clinic buildings, three
  hospices and 19 health centres/clinics (Waldron, Akerman, Finsbury, Lisson Grove, White City,
  Lower Clapton, Bermondsey, Walworth, Violet Melchett, etc.).
- **Government and civic (62):** the Foreign, Commonwealth and Development Office (2118450),
  Ministry of Defence (2118510), Ministry of Justice (2109559), Home Office (2118021),
  Department for Education, Transport, Work and Pensions, Energy Security and Net Zero, Health
  and Social Care, Environment Food and Rural Affairs, International Development, Cabinet
  Office, Local Government Association, Privy Council Office, Civil Aviation Authority House
  and Commonwealth Building; the Supreme Court, Central Criminal Court, Inner London Crown
  Court, Southwark Crown Court, Thames/Westminster/Highbury Corner/Camberwell Green
  Magistrates' Courts and St Andrew's Courthouse; 12 police buildings (Islington, Charing
  Cross, Holborn, Wood Street, Kilburn, Bethnal Green, Walworth, Bow Metcall Centre, forensic
  laboratory, garages, British Transport Police); Lambeth Fire Station and London Fire
  Brigade; Waterloo, Camden and Homerton Ambulance Stations; Kensington, Tower Hamlets,
  Hammersmith, Hackney, Camden, Islington and Shoreditch Town Halls and the Old Vestry Hall
  Chelsea; Southwark, Westminster (Lisson Grove and offices), Camden, Islington, Tower Hamlets
  and Hammersmith & Fulham councils and council offices; three Jobcentre Plus offices.
- **Look:** banded storey windows (alternating blue-grey glass), stone/render plinths, cornice,
  slim facade piers, recessed glazed entrance with canopy, roof plant and a white name board.
  Style details: blue accent bands, a blue "H" hospital sign and a red "A&E" board for
  hospitals; six-column portico with entablature and pediment for courts and classical council
  fronts; a clock tower with four dials, pyramid roof and flagpole for town halls; red folding
  engine doors and yellow band for fire stations; blue lamp and fascia for police stations;
  green band and canopy for ambulance stations; brick palettes for older hospitals, hospices
  and fire stations. 120 GLBs, 3.6 MB compressed (the largest, Charing Cross Hospital, 156 kB);
  names are the tile names, shortened where the map records a department or trust wing.
- **Sources and guesses:** outlines and most heights from the London tiles (height is the tile
  height; departments and hospitals with generic 6–8 m tile heights use the height shown in
  the lists, mostly the tile height); the architecture is a representative civic/NHS look,
  not measured elevations. University and school buildings are not in this batch.

### 8-10 Moorgate and the pubs round it (11 models, `moorgate.py`, `moorgate_pubs.py`)

- **8-10 Moorgate** (EC2R 6DA, plots 2158518 + 2158520, key `#2158518`): one model over the union of
  both plots, built from the latest Street View pictures and the published descriptions of the
  2014 Stanhope / Mitsui Fudosan scheme by Allies & Morrison (eight upper storeys behind a
  retained Portland-stone front, 136,700 sq ft, let to ING Bank; City Heritage Award 2015).
  Built as the real scheme stacks: the **retained classical Portland-stone façade** to 22 m
  (rusticated banded ground floor with tall bronze-framed openings, stone piers and quoins,
  four floors of sash windows in stone surrounds, a cornice at 21-22 m), the Moorgate front with
  its tall stone **entrance portal** (glowing double-height glazed doors, bronze mullions and
  transom, lanterns, stone canopy, "8-10 MOORGATE" lettering and a tall arched stone window over
  the portal), a **slate mansard with stone dormers** (lead-capped, on every side) from 22 to
  27.6 m, the **open-air roof terrace** on the mansard (timber deck, glass balustrade with
  steel rail, planters with greenery), and a **contemporary set-back glass rooftop extension**
  (three floors of glass curtain wall behind slim white fins, to 36.6 m, with roof plant and
  solar panels). The glowing entrance opens the **reception lobby** (`MoorgateLobbyInterior`
  node, `LOI_*` materials): a cutaway double-height room (17.6 m by 18.2 m by 7.4 m) with a
  stone floor with granite border, brass inlay and rug, an oak-beamed back wall with a bank of
  four brushed-steel lifts with indicators and call buttons, a stone-and-marble reception desk
  with monitors, six brass speed gates with glass wings, a mezzanine along the north wall with
  a glass balustrade, stair and three art panels, a lounge (sofas, armchairs, coffee table,
  floor lamp), indoor trees, two visitors and the Exit doorway. Exterior 3,316 triangles,
  interior 2,769 (119 KB); compressed with **`gltf-transform meshopt` only** (no `optimize`)
  so the node and the Enter/Exit materials survive; `INTERIOR_VIEWS[2158518]` camera
  `{ eye: [19, -15, 12], target: [-1.2, 0.6, 2.6], yaw: 0, whole: true }`.
- **Ten pubs round it** (within about 500 m, each on its own tile plot as `lo_tavern_<plot>.glb`,
  keyed `#<plot>` and named in `plotNames.ts`): The Tokenhouse (2158516), Goldwood (2158477),
  Phoenix (2158614), Forge (2158566), Old Doctor Butler's Head (2158491), The Cock and Woolpack
  (2158602), The Counting House (2158632), The Globe (2158731), The Golden Fleece (2152015) and
  Williamson's Tavern (2151937). Styles: brick Victorian pubs (brown brick, stone bands and
  sills, sash windows, flower boxes, chimney stacks), modern City bars (pale stone, dark bronze
  pub front, large glazing) and the Portland-stone banking hall of The Counting House
  (pilasters, tall windows, timber front). All have a dark painted or timber pub front with
  big windows and warm transoms, a brass-trimmed fascia with the name, a recessed timber door,
  a lantern, a hanging sign on a brass bracket, cornice and parapet, and roof plant. 847-2,314
  triangles, 14-29 KB compressed. Names and styles from OpenStreetMap and the latest Street
  View pictures (reference only).

### Buildings along the City of London's main roads (362 models, `city_roads.py`)

Every unmodelled plot fronting a class-0 main road inside the City of London boundary has its own
detailed model, `lo_city_<plot>.glb`, keyed `"#<plot>"` in `src/game/london/models.ts` and listed
with its style, wall/trim/roof/board colours and fascia name in `tools/blender/london/city_roads.json`.
The set covers 55 named main roads (Fleet Street, Moorgate, Bishopsgate, Cannon Street, Queen
Victoria Street, London Wall, Cornhill, Eastcheap, Gresham Street, Ludgate Hill, Cheapside, King
William Street, Leadenhall Street, Upper and Lower Thames Streets, Newgate Street, West Smithfield,
Middlesex Street, Sun Street, Eldon Street, etc.): **362 plots** after excluding the Monument and
plots already carrying a landmark, public-building, theatre, pub, park or Moorgate model. Each
model stands on its real tile outline at the plot centre with rotation 0; the tile heights were
used except where the Street View showed a taller or lower building (for example The Law Society
18.5 m and C. Hoare & Co 15 m). The 362 GLBs total **6.4 MB compressed** (6-158 KB each).

The look of every building was checked against the latest Google Street View imagery (viewed
January 2027, reference only; no Street View or Mapillary picture is saved or shipped) by facing
each plot from its nearest main-road panorama, then the colours, storeys, roof shape, shopfront
and visible fascia name were recorded in `city_roads.json`. The main styles are:

- **City stone offices** (112 `office_stone` + 23 `office_glass` + 8 `office_clad` + 18
  `office_brick`): Portland-stone and grey-stone grid blocks with recessed glazed bays, stone
  piers and cornices; glass curtain-wall offices with per-bay panes in two blues/teals, mullions,
  spandrels and roof plant; metal-clad and brick blocks; flat roofs with air-handling units,
  skylights and roof-top plant rooms.
- **Stone and brick shop rows** (122 `shop_stone`, 21 `shop_brick`): Portland-stone, stucco or
  red/stock-brick upper storeys with sash or arched windows, string courses and cornices, over
  traditional or modern shopfronts with stall risers, big windows, recessed doors, fascia boards
  and the real names read from the Street View (e.g. Pret A Manger, Leon, Wasabi, Specsavers,
  HSBC, NatWest, Sainsbury's Local, Greggs, Nando's, Honi Poke, Blank Street Coffee). Unnamed
  plots have blank fascias rather than invented names.
- **Pubs and bars** (18 `pub`): red-brick, stone or rendered Victorian and modern pub fronts with
  dark timber or painted ground storeys, big windows, fascia boards, hanging signs, lanterns and
  chimneys; includes Ye Olde Cock Tavern, Ye Olde Cheshire Cheese, The Tipperary, The Viaduct
  Tavern, The Old Bell, The Sugar Loaf, Sweetings, The Bishops Finger, The Counting House, The
  Astronomer, Woodin's Shades, Red Lion and East India Arms.
- **Kiosks and small units** (18 `kiosk`): low single-storey kiosks and street units (Krispy
  Kreme, Black Sheep Coffee, Buns from Home, Piccolo Bar, Snappy Snaps, etc.) on their real
  small outlines.
- **Hand-built specials** (12 `special` + 10 churches): The Old Bank of England and C. Hoare & Co
  (grand stone banks with rusticated arches, giant pilasters and balustrades), The Counting
  House (stone banking hall with pub front), The Blackfriar (dark brick Arts & Crafts pub),
  Middle Temple Gatehouse (brick and stone Tudor gateway with battlemented parapet and pointed
  arch), Prince Henry's Room (jettied timber-framed Tudor front), The Law Society, GPO King
  Edward's Building, City of London School, Wax Chandlers' Hall, Innholders' Hall, The Mermaid,
  City of London School's Gothic brick boundary wall, and the City churches of St Magnus the
  Martyr, St Mary Woolnoth, St Michael Cornhill, St Peter-upon-Cornhill, St Lawrence Jewry, All
  Hallows on the Wall, St James Garlickhythe, St Thomas the Apostle and St Michael Paternoster
  Royal (Gothic or classical stone/brick bodies with tracery windows, buttresses or pilasters,
  battlemented parapets and towers/spires).

Guesses and simplifications: the building outlines are the game's OSM/Overture plots; rear
elevations, courtyards and interiors are simplified; tiles whose Street View was blocked (for
example by a bus, van, scaffolding or hoarding) keep the general style and colour of the visible
storeys rather than an invented sign; the tower positions, exact window counts and some roof
details of the churches and big offices are approximate summaries of the Street View. The two
construction hoardings (Red House and 76-80 Bishopsgate / Snow Hill) are modelled as the plain
shells seen behind them.

### Canary Wharf and the Isle of Dogs (13 models, `canarywharf.py`)

Drawn from the new eastern tiles (columns 27-28), each a landmark with a checked Wikipedia
story and a Commons photo:

- **One Canada Square** (plot 2224766, 235 m): colonnaded stone podium, stainless-steel and dark
  glass tower with white mullions and fins, louvred collar, stepped tiers, a lattice pyramid in
  a flat roof border, lit lantern, mast and red flag.
- **8 Canada Square (HSBC)** (2224788, 200 m): glass tower with white sunshade shelves on every
  floor, chrome fins, thick white roof parapet, solar arrays and louvred plant rows, and "HSBC"
  near the top.
- **25 Canada Square (Citigroup Centre)** (2224779, 200 m): glass tower with dark corner strips,
  an open white rooftop crown frame round a roof terrace with white border lines, and the red
  "citi" sign.
- **One Churchill Place (Barclays)** (2224809, 156 m): glass tower with dense white floor bands,
  a flat roof with a wildflower bed, a glazed atrium skylight and condenser units, and the
  BARCLAYS name near the top.
- **10 Upper Bank Street** (2224793, 151 m): tower on the north part of the plot with a flat
  roof of chillers and a bronze plant penthouse, above a stepped riverside podium with glazed
  atrium roof, skylit terrace, white tensile canopy and river wing.
- **25 Bank Street (JPMorgan)** (2220174, 153 m): glass tower on the north part of the plot with
  a flat roof of plant boxes and chillers, over a beige-roofed podium with skylights, a glazed
  roof strip and a low louvred river wing.
- **40 Bank Street** (2224768, 153 m): cream stone tower with a grid of windows between stone
  piers, rounded corner piers with white bands, and a flat roof of chiller rows round a framed
  plant enclosure.
- **1 West India Quay** (2220245, 111 m): the single crescent-shaped tower, curved glass with
  white balcony ribbons, a glazed top storey under a projecting curved roof slab and a flat roof
  with two white triangular skylights.
- **Crossrail Place** (2224785, 299 m long): boat-shaped stone-and-timber hull base with
  ELIZABETH LINE and CROSSRAIL PLACE boards, a pale ETFE cushion roof in a triangular diagrid
  tapering to pointed ends, planted green diamond beds along the spine, dark diamond glass
  clusters near the ends and an open timber fan at the west end.
- **Canary Wharf DLR station** (2220173): capsule-shaped glazed barrel vault with wide pale arch
  bands alternating with glazed bays, white glazing bars, red-brown arch rims, CANARY WHARF
  boards and blue DLR roundels at both ends, over a raised deck on columns with an island
  platform, side platforms and two tracks.
- **Canary Wharf Underground station** (2224767): D-shaped quarter-ellipsoid glass canopy with a
  white steel arch rim opening onto the plaza, the curved roof sloping down to the park, stone
  plinth and cheek walls, and the entrance with its blue CANARY WHARF STATION band and
  UNDERGROUND roundel.
- **Museum of London Docklands** (2216869): three stock-brick warehouse ranges with sash windows,
  lintels, stone bands and quoins, loading doors with hoist beams, each roofed with three hipped
  slate bays with lead tops and hatches, and a pedimented MUSEUM OF LONDON DOCKLANDS entrance.
- **Billingsgate Market** (2224813, 252 m long): brick hall with clerestory windows, roller
  doors and brick piers, a dark hipped slate roof with gold seams over the north half, a pale
  flat roof with vents and skylights over the south half, and BILLINGSGATE MARKET / FISH MARKET
  boards.

The outlines and heights are the Overture tiles; the architecture is a representative summary
of each building from its Street View, aerial and Commons references (January 2027), not a
measured elevation. The January 2027 aerial revamp below lists the massing and roof changes.

#### Canary Wharf revamp: Street View and aerial review (January 2027)

The 13 Canary Wharf models were rebuilt in more detail after two reference passes: eleven Street
View photo spheres over the estate (reference only, no images saved) and aerial imagery of every
plot (Google satellite crops and Commons aerial photographs, January 2027 - reference only, no
images saved or shipped). The aerial views showed the real massing and roofs that the street
pass could not see: that 10 Upper Bank Street and 25 Bank Street have towers on only the northern
part of their plots above stepped riverside podiums; that 1 West India Quay's plot is the curved
crescent tower alone (no brick hotel wing); that One Churchill Place has a flat roof with a
wildflower bed and a glazed atrium skylight instead of a wedge; that 25 Canada Square's crown is
an open white frame round a roof terrace; that HSBC's roof carries solar arrays and louvred plant
rows; that 40 Bank Street is a cream stone grid tower; and the roof layouts of One Canada Square,
Crossrail Place (green planted diamond beds), the DLR station (capsule vault with pale arch
bands), the Underground station (a D-shaped quarter-ellipsoid shell) and Billingsgate (dark hipped
north roof plus pale flat south roof). Street View and Commons photos supplied the facades,
shopfronts and signage.

- **One Canada Square** - colonnaded stone podium, 50-storey curtain wall with stainless
  spandrels, white mullions, fins every three bays, belt courses every eight floors, corner piers,
  louvred collar, stepped tiers, and a floodlit lattice pyramid (20 horizontal courses, seam
  lines, four hip ribs) inside a flat metal roof border with parapet, lantern, mast and red flag
  (6,003 triangles).
- **HSBC (8 Canada Square)** - white sunshade shelf on every floor over blue glass, chrome fins,
  thick white roof parapet, five solar arrays, rows of white louvred plant boxes along both roof
  edges, corner plant, and HSBC lettering near the top (the earlier twin roof towers and masts
  are gone; 7,749 triangles).
- **Citi (25 Canada Square)** - dark corner strips, floor bands and white shadow lines, fins, and
  an open rooftop crown frame (white posts, two beams, corner stanchions, louvred screens) round
  a flat brown roof terrace with white border lines, glass balustrade, plant boxes and the red
  "citi" sign.
- **One Churchill Place** - dense white floor bands and fins, flat roof with white parapet,
  wildflower/sedum bed on the north half, big glazed atrium skylight with a white grid on the
  south half, rows of white condenser units with circular fans, perimeter plant, the BARCLAYS
  name near the top (5,847 triangles).
- **10 Upper Bank Street** - tower on the northern part of the plot (fine curtain wall, white
  fins, bands every third floor) with a flat roof of bronze plant penthouse, two rows of white
  chillers, corner units and louvred skylights; to the south a stepped podium: glazed atrium
  roof with white grid, gravel terrace with five skylights, lower wing with timber deck, white
  hipped tensile canopy, shrubs and trees, and a low river wing with a long glass roof strip.
- **25 Bank Street** - glass tower on the north part of the plot with dense white bands, flat
  roof carrying eight white plant/skylight boxes, chiller rows and a J.P. Morgan roof sign; the
  remainder is a beige-roofed podium with skylights and hatches, a glazed roof strip beside the
  tower, and a low louvred wing on the river.
- **40 Bank Street** - cream stone tower with a regular grid of windows between stone piers,
  rounded cylindrical corner piers with white bands, and a flat roof with rows of white chiller
  units and a central framed bronze/duct plant enclosure (18,458 triangles).
- **1 West India Quay** - the single crescent-shaped tower: curved glass facade with white
  balcony ribbons every floor, glazed top storey with white columns under a projecting curved
  white roof slab, flat roof with two white triangular skylights and vents.
- **Crossrail Place** - boat-shaped stone-and-timber hull base with glazed shops and timber
  soffit band, pale ETFE cushion roof with a triangular diagrid tapering to pointed ends, the
  roof garden as staggered planted green diamonds with trees and shrubs along the spine, dark
  diamond glass clusters near both ends, and an open arched timber fan over the west end
  (10,354 triangles).
- **Canary Wharf DLR station** - capsule-shaped glazed barrel vault with wide pale arch bands
  alternating with glazed bays, white longitudinal bars and bay ribs, central ridge light,
  red-brown arch rims, rounded glazed end screens with CANARY WHARF boards and DLR roundels,
  island and side platforms, two tracks, benches and totems (6,024 triangles).
- **Canary Wharf Underground station** - the D-shaped quarter-ellipsoid glass canopy: tall
  glazed arch opening onto the plaza, curved roof sloping down to the park, white steel arch rim,
  radial and concentric glazing bars, stone plinth ring, white stone cheek walls, and the
  entrance beneath the arch with dark glazing, double doors, blue CANARY WHARF STATION band and
  Underground roundel (2,360 triangles; 11.2 m high).
- **Museum of London Docklands** - stock-brick ranges with stone bands and quoins, sash windows,
  loading doors with black hoist beams, and three ranges of three hipped slate roof bays with
  flat lead tops and hatches, plus the pedimented entrance, canopy and name (3,617 triangles).
- **Billingsgate Market** - brick piers with stone caps, clerestory windows, roller-shutter
  loading bays, a dark low hipped slate roof over the northern half with gold ridge rolls, hips
  and cross seams and white roof lights, and a pale flat roof over the southern half with vents,
  skylights and a tall white pipe; BILLINGSGATE MARKET and FISH MARKET signs on the north front
  (2,558 triangles).

GLB sizes after the revamp (meshopt): 27 KB (Billingsgate) to 171 KB (40 Bank Street), with
Crossrail Place at 110 KB and HSBC at 76 KB.

#### Canary Wharf detail pass (January 2027)

The eight skyscraper models were rebuilt again with much denser, real geometry after a review of close-up renders:

- **Root cause found:** shapely's negative `.buffer()` (and `intersection()`/`difference()` pieces) returned clockwise rings, so `h.shell` and `outer()` faced inward and every curtain-wall pane, fin, spandrel and band offset outward by `d` ended up *inside* the shell, invisible. A `ccw()` helper now orients every polygon anticlockwise before use.
- **New `tower_skin` helper:** per-bay glass panes in two/three tones, projecting spandrels with shadow gaps, transoms, continuous mullions, optional wider piers, projecting fins, belt courses, louvred mechanical floors and dark corner strips.
- **Upgraded `fine_podium`:** dentilled cornice, deeper pilasters with plinths and caps, shopfronts with frames, transoms, doors, striped fabric awnings, projecting glass entrance canopy (`portico`) on slim posts, entrance step, and roof plant.
- **Upgraded `glass_block`:** podium blocks now have per-bay glazing, transoms, mullions and belt bands instead of single bands.

Building changes:
- **One Canada Square** (6,003 -> 17,523 triangles, 168 KB): per-bay curtain wall (bay 2.05 m, 51 floors), projecting white fins every third bay, belt courses every eight floors, stepped/louvred collar and three tiers, roof-border railing posts, 20-course pyramid with seams and hip ribs, lantern, mast, cross-arm and red flag.
- **HSBC** (7,749 -> 17,665 triangles, 171 KB): projecting white sunshade shelf every floor, chrome fins every second bay, transoms, roof parapet edge trim, roof walkway rail and antennas, solar arrays and louvred plant rows, updated HSBC signs.
- **Citi** (2,689 -> 14,313 triangles, 145 KB): per-bay glazing, dark corner strips with silver edges, fins, belts, louvred plant floor under the crown, two crown beams, glass balustrade with posts, louvred screens with cross rails, taller corner stanchions, more roof plant and citi sign.
- **One Churchill Place** (5,847 -> 13,619 triangles, 133 KB): per-bay glazing, white bands, fins, dark corners with frame strips, belts, enhanced atrium skylight grid and cross beams, condenser rows, railing, hatches and BARCLAYS board with frame.
- **10 Upper Bank Street** (5,415 -> 16,965 triangles, 169 KB): tower per-bay curtain wall, white fins, belts every third floor, portico and awnings at the base, roof railing, extra corner chillers and mast; podium blocks with per-bay glazing, terrace railings, planters, pergola/skylight boxes, trees and deck.
- **25 Bank Street** (3,614 -> 12,418 triangles, 126 KB): tower per-bay glazing with fins, belts, louvred plant floor, roof railing, plant boxes, mast and J.P. Morgan board; podium planters, railings and hatches; low river wing with louvres.
- **40 Bank Street** (18,458 -> 29,830 triangles, 267 KB): deeper stone piers, paired recessed windows with stone surrounds, mullions and sills, dentilled cornice, stone portico, cylindrical corner piers with glazing slots, detailed roof plant frame and masts.
- **1 West India Quay** (3,392 -> 11,198 triangles, 112 KB): per-bay curved glazing, projecting white balcony ribbons with glass balustrades every floor, slim columns, portico, glazed top storey with rails, roof skylights with frames, vents and mast/flag.

#### Canada Place (January 2027)

Plot 2224797 (OSM `building=retail`, 25 m, 99 x 72 m, the unnamed Waitrose/Third Space building east of Canada Square Park) is now the **Canada Place** landmark, model `lo_canadaplace.glb` (15,441 raw triangles, 147 KB meshopt), drawn by `tools/blender/london/canadaplace.py`. Aerial and Street View references (January 2027) show its oval-ended plan: a teal fritted-glass block with a dark plinth, horizontal metal grille band, steel bracket fins, roof-edge lattice truss, glazed west Waitrose canopy on slanted struts, high arched slatted glass wall on the curved east frontage, sawtooth skylight bands north and south, meadow beds and the central circular drum with a glazed west half, white ribbed east half and white lantern. Landmark photo: Fred Romero, CC BY 2.0 (Commons, "London - Canada Place at Canary Wharf (1).jpg").

#### Water boat stops (January 2027)

All 27 passenger water stops inside the London map are now landmarks with models drawn by `tools/blender/london/piers.py` from OpenStreetMap pier outlines (`pier_shapes.json`) and Google satellite/Street View references (January 2027):

- **Thames Clippers / River Bus (20):** Putney, Wandsworth Riverside Quarter, St Mary's Wandsworth (Plantation Wharf), Chelsea Harbour, Cadogan, Battersea Power Station, Vauxhall (St George Wharf), Millbank Millennium, London Eye Waterloo, Westminster, Embankment, Blackfriars, Bankside, London Bridge City, Tower Millennium, Canary Wharf, Rotherhithe, Greenland, Masthouse Terrace and Greenwich piers.
- **Cruise / historic piers (3):** Festival Pier, St Katharine's Pier and Wapping Pier.
- **Regent's Canal (4):** Jason's Trip, London Waterbus at Little Venice and Camden Lock, and Jenny Wren Canal Cruises at Camden.

Each model has a floating pontoon deck on its real footprint, railings, lamps, life rings, a name board, a style-appropriate passenger canopy (barrel arch, pitched tent, enclosed cruise pavilion, flat roof, green-roofed shelters, Tower's domes, or a small canal landing) and a moored River Bus catamaran, river cruiser or narrowboat. Landmark cards sit on the nearest unnamed small riverside plot (like the bridges), with the model standing at the pier itself. All 27 have Wikimedia Commons photos (26 CC BY-SA 2.0 Geograph photos and one public-domain Canary Wharf Pier photo), credited in `src/game/london/photos.ts`; stories were checked against thamesclippers.com, visitbratislava/lod.sk, canal operator pages and local history.

#### Greenwich town centre, high street and universities (January 2027)

`tools/blender/london/greenwich.py` adds hand-made models for Greenwich town centre, all inside tiles 28_3/28_4 and 27_3:

- **Stockwell Street Library and architecture school** (plot 2228825, landmark `stockwellstreet`, `lo_stockwellstreet.glb`): the University of Greenwich's 2014 Heneghan Peng building, with limestone wide/narrow bands, recessed glass bays, projecting angled fins, a porous glazed ground floor, stepped green roof terraces, planters and glass balustrades. Story and design checked against Heneghan Peng, Open House, RIBA Journal, Dezeen and Guardian articles.
- **St Alfege Church** (plot 2228688, landmark `stalfege`, `lo_stalfege.glb`): Hawksmoor's 1712-1718 Portland-stone church with giant pilasters, round-headed windows, balustrade, pedimented portico, slate roof and a 34 m west tower with clock, belfry, pinnacles and spire.
- **Old Royal Naval College** (plot 2229057, landmark `oldroyalnavalcollege`, `lo_oldroyalnavalcollege.glb`) and four further university courts as custom public models: Queen Mary Court (`#2229059`), Queen Anne Court (`#2229058`), Dreadnought Building (`#2229055`) and Faculty of Music / King Charles Court (`#2229056`). The Baroque stone blocks have giant pilasters, arched and sash windows, deep cornices, balustraded parapets, a pediment and a stone cupola with lead dome.
- **Greenwich high street** (23 custom `lo_pub_<plot>.glb` buildings): Greenwich Picturehouse, The Mitre Hotel, Trafalgar Tavern, The Old Brewery, The Ship, Marks & Spencer, Superdrug, Sainsbury's Local, Aldi, Boots, Pret a Manger, Oxfam Bookshop, The Admiral Hardy, Coach and Horses, Bill's, Bar du Musee, Screwfix, ibis London Greenwich and El Alquimista. Each has a real shopfront, fascia sign, upper sash or glazed bays, cornice, slate roof and chimneys (or the style's cinema/picturehouse, tavern, brewery, hotel or modern frontage). Greenwich Theatre was already a custom theatre model (`lo_th_2228884.glb`).
- **Photos and credits:** Stockwell Street by Stephen Craven (CC BY-SA 2.0), St Alfege by Diliff (CC BY-SA 3.0), Old Royal Naval College by Oliver Dixon (CC BY-SA 2.0), all from Wikimedia Commons.

### Guesses and simplifications

- Building outlines and most heights come from the Overture tiles; plots often have a generic
  height, so the landmark heights in `landmarks.ts` (e.g. Big Ben 96 m, Parliament 100 m, Shard
  310 m, Sky Garden 160 m) are the published heights and set the plot height via `withLandmark`.
- Facade details (Gothic tracery, window bays, colonnades, clock dials, shopfront designs) are
  modelled from the landmark's Wikimedia Commons photo and published descriptions; they are
  recognisable summaries, not measured elevations.
- Bridge decks sit near water level (0.0–0.16 m) as low-poly slabs; approach roads are not
  re-graded. Tower Bridge's spans and the 21 bearings are as above; the Millennium Bridge is
  a 4.6 m footbridge with slim steel rails.
- The Sky Garden model compresses the real three storeys (35–37) into one 10.4 m cutaway with a
  mezzanine; the planting, bar and furniture are designed in the spirit of the real garden, not
  surveyed. The lantern roof and open terrace are approximations of the real crown.
- Other buildings in London are drawn by the procedural British house shader from their tile
  outlines, with the architectural-area looks of `londonAreas.ts` (`docs/build/london-looks.md`);
  the 128 landmarks, 143 public buildings (hospitals, health centres, government and civic
  buildings, plus Greenwich's university courts and high street), 140 theatres and the 362
  buildings along the City of London's main roads have GLBs, while outer-borough universities,
  schools and the remaining ordinary buildings do not.

## Landmarks, stories and photos

`src/game/london/landmarks.ts` lists **128 landmarks**, each on its existing tile plot with a
unique id, name, place, year/era, cost, height and a checked story (sources are in the comment
above each entry, mostly English Wikipedia articles checked in December 2026). Costs range from
1,700 (the smaller Thames bridges) to 8,000 (The Shard). They cover Westminster and the river
(Big Ben, Parliament, Westminster Abbey, Buckingham Palace, Westminster Cathedral, Tower of
London, Tower Bridge and twenty more bridges, London Eye, County Hall, Royal Festival Hall,
National Theatre, Tate Modern, Globe, HMS Belfast), the City (St Paul's, Sky Garden, Shard,
Gherkin, Leadenhall, 22 Bishopsgate, Tower 42, Monument, Mansion House, Bank of England, Royal
Exchange, Lloyd's, City Hall, Guildhall, St Bride's, Temple Church, Lincoln's Inn), the West End
and Bloomsbury (Nelson's Column, National Gallery, British Museum, Royal Courts, Somerset House,
Royal Opera House, Theatre Royal Drury Lane, British Library, Harrods, Selfridges, Harvey Nichols, Fortnum & Mason, John
Lewis, Marks & Spencer, Westfield, ten main-line stations), South Kensington and the west
(Natural History Museum, V&A, Science Museum, Royal Albert Hall, Tate Britain, Battersea Power
Station, Fulham Palace, Kensington Palace), and Canary Wharf and the Isle of Dogs (One Canada
Square, 8 Canada Square, 25 Canada Square, One Churchill Place, 10 Upper Bank Street, 25 and 40
Bank Street, 1 West India Quay, Crossrail Place, Canary Wharf DLR and Underground stations, the
Museum of London Docklands and Billingsgate Market).

Photos are 128 JPEGs in `src/assets/places/london/<id>.jpg` (13.8 MB total; the ten bridge
photos at 1280 px and the 13 Canary Wharf photos at 900 px), all from
Wikimedia Commons and credited in `src/game/london/photos.ts` with author, licence and the
Commons file page. Licences are CC BY 4.0/2.0, CC BY-SA 4.0/3.0/2.0, CC0 or public domain; 23
photos are tall or have their subject at the top and carry `focus: "top"`. Credits include
Christian David (Big Ben), ThatsTheBoss (Parliament, CC0), Antiquary (Westminster Abbey),
Julian Herzog (Buckingham Palace), Diego Delso (Westminster Cathedral, Sky Garden, Guildhall,
Royal Exchange, National Gallery), Fuzzypiggy (Tower Bridge),
Jordiferrer (London Bridge), Tom Arthur (Waterloo Bridge), Paul the Archivist (Blackfriars
Bridge), Khamtran (London Eye), Acabashi (Tate Modern, Globe), Alvesgaspar (HMS Belfast), Mark
Fosh (St Paul's), Colin (Shard, Leadenhall, St Pancras), Paste (Gherkin), The wub (Tower 42,
Lincoln's Inn, King's Cross), Diliff (V&A, Royal Albert Hall), Elisa.rolle (St Bride's), Paul
Farmer (Vauxhall Bridge), Diliff (Hammersmith and Putney Bridges, Canary Wharf Underground
station), Graeme Kerr (Fulham Railway Bridge), Iridescent (Wandsworth Bridge), GraemeE17
(Battersea Railway Bridge, public domain), MrsEllacott (Battersea Bridge), Philip Jeffrey
(Grosvenor Railway Bridge), Acabashi (Hungerford Bridge, Blackfriars Railway Bridge),
Jordiferrer (Cannon Street Railway Bridge), Christine Matthews (Marks & Spencer, Natural
History Museum), Smithr32 (John Lewis), mattbuck (One Canada Square), Retignano (HSBC),
Editor5807 (Citi), Matt Brown (One Churchill Place), Andy Roberts (Theatre Royal Drury Lane),
and others listed in `photos.ts`.

Model reference photos were the same Commons images; photos are reference only unless saved
with credit as above.

## Town facts

`src/game/london/facts.ts` holds 13 `TownFact` entries (thresholds 5 to 10,000 buildings):
Londinium (AD 47), the first St Paul's (604), the Tower and the Norman city (1075–1100), the
Great Fire (1666), the new Palace of Westminster (1834–1859), the first underground railway
(1863), the Blitz (1940–41), the Festival of Britain (1951), the Routemaster (1956–2005), the
City's first skyscraper (Tower 42, 1981), the London Eye and Millennium Bridge (2000), the 2012
Olympics and the Shard, and the Elizabeth line (2022). Sources are listed at the top of the
file.

## Tests and checks

- `src/game/london/london.test.ts` (18 tests): city id/save/left-hand traffic, 580-tile grid
  and reachability, real plot ids from 2,000,000, roads/rail/stations, 128 landmarks on real
  plots with models/cards/photos/stories and no duplicates, unique model files, tile landmark
  counts, 143 public-building models (58 health, 62 government plus 23 Greenwich high-street/university models) on their own plots, 140 theatre
  models on their plots, the 362 City main-road building models on their own plots, the four
  great playhouses' interior nodes, door materials and `INTERIOR_VIEWS` cameras, the ten
  Moorgate pubs and 8-10 Moorgate's lobby, 11 TfL bus routes with stops/drives that plan over
  the roads, meshopt compression on every GLB (735), the Sky Garden interior node/door
  materials and camera entry, and the 21 bridges (ordered west to east along the river, each at
  its bridge centre with a riverside card plot and a bearing rotation).
- `Travel.test.tsx`: six city pairs, train vs flight sheet, both directions, single `onEnd`,
  the boarding / journey / offboarding acts and their status lines, the warm-up badge, the
  grace for unfinished map files, and landing on time without Cache Storage.
- `src/game/warmCity.test.ts`: tile selection for any city's grid, fetch order and cache
  storage, failed files, skipping a trip, and reading the destination town's save.
- Run `bun x tsc --noEmit`, `bun x vitest run` and `bun run build`.


**8-10 Moorgate entrance (January 2027).** The model covers plots 2158518 and 2158520, but only
plot 2158518 carried the GLB; plot 2158520 still got an ordinary procedural building, which hid
the GLB's Moorgate entrance and made the lobby impossible to enter. `GLB_PLOT_ALIASES` in
`glbModels.ts` now marks 2158520 as covered by 2158518, so it gets only the low plinth and the
GLB's `EnterGlass`/`EnterGlow` door stays visible and clickable. `GAME_RULES.md` now requires
every accessible interior to have a working way in and out, and `interiors.test.ts` checks all
`*Interior` GLBs for both entrance and exit materials.
