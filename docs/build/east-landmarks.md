# East-district landmarks — Nivy, Ružinov, Koliba

Built in December 2026. Every landmark here has a detailed model, a photo on
its card with author and licence, a checked story, and its own label. No two
landmarks share a name or a spot. See `GAME_RULES.md` section 5.

The models for these landmarks, the malls and the Dzurilla stadium are drawn by
one self-contained script, `tools/blender/bratislava/east.py` (bpy, bmesh and
mathutils only). It reads the simplified 0.6 m plot rings from the Bratislava
tiles, puts the plot centre `c` at the origin (x east, y north, z up, metres),
and exports raw GLBs. Each raw file is then compressed with

```sh
bun x @gltf-transform/cli optimize RAW/ba_<name>.glb public/models/ba_<name>.glb --compress meshopt
```

and registered with `python tools/blender/bratislava/register.py`, which writes
`src/game/bratislava/models.ts`. After replacing the files, rerun
`bun tools/osm/{index,search,lamps,hidden,forecourts,carparks}.ts` with
`CITY=bratislava`.

## Landmarks

| Id | Plot | Name | Place | Model | Tris | Photo |
|----|------|------|-------|-------|------|-------|
| nivy | 1021598 | Nivy centrum | Ružinov | `ba_nivy.glb` | 3,406 | `nivy.jpg` |
| nivytower | 1021653 | Nivy Tower | Ružinov | `ba_nivytower.glb` | 1,072 | `nivytower.jpg` |
| polus | 1025820 | Polus | Nové Mesto | `ba_polus.glb` | 1,454 | `polus.jpg` |
| r1 | 1031729 | R1 centrum | Nové Mesto | `ba_r1.glb` | 1,244 | `r1.jpg` |
| avion | 1041968 | Avion Shopping Park | Ružinov | `ba_avion.glb` | 2,525 | `avion.jpg` |
| dzurilla | 1028775 | Zimný štadión Vladimíra Dzurillu | Ružinov | `ba_dzurilla.glb` | 1,100 | `dzurilla.jpg` |
| nepela | 1025046 | Zimný štadión Ondreja Nepelu | Nové Mesto | `ba_nepela.glb` | 1,765 | `nepela.jpg` |

McDonald's Avion (plot 1041961, `ba_1041961.glb`, 2,115 tris) is a drive-thru
rather than a landmark; see `east-drive-thrus.md`.

Trhovisko Miletičova (plot 1024717, `ba_mileticova.glb`, 2,861 tris) is an open-air
market landmark in Ružinov, also drawn by `east.py`; see `mileticova.md`.

## Stories (checked against sources, December 2026)

- **Nivy centrum** — Nivy centrum, or Stanica Nivy, opened on 30 September 2021
  on Mlynské nivy in Ružinov, on the site of the old central bus station. The
  bus terminal sits beneath a shopping centre and market, and a public park
  with a running track covers the roof. Nivy Tower rises at the edge of the
  complex. Sources: Wikipedia (Nivy Station), idsbk.sk opening notice, nivy.com.
- **Nivy Tower** — Opened in 2021 at the edge of the Nivy bus station and mall.
  Its 29 floors stand 125 metres tall, making it the second tallest building in
  Slovakia; the 29th floor holds a restaurant and a terrace overlooking the
  city. Sources: OKF and Saint-Gobain project pages, Wikipedia.
- **Polus** — Opened on 22 November 2000 on Vajnorská in Nové Mesto as
  Slovakia's first modern shopping mall, with a Carrefour hypermarket and the
  country's first multiplex cinema. It was renamed VIVO! in 2019 and took back
  the Polus name in April 2026. The 80- and 100-metre Millennium Towers stand
  beside it. Sources: Wikipedia (Polus), Cinema Treasures, Forbes.
- **R1 centrum** — R1 centrum on Rožňavská in Nové Mesto is Bratislava's
  largest home and design centre, not a fashion mall. More than 50 specialist
  shops and showrooms for building, renovating and furnishing share one-storey
  blocks around more than 400 parking spaces, so most shoppers park at the door
  of the store they came for. Source: r1centrum.sk (O nás).
- **Avion Shopping Park** — Opened its first phase in April 2002 on Ivanská
  cesta in Ružinov, beside IKEA, with further phases in 2007 and 2008. It is
  the largest shopping centre in Slovakia, with Kaufland, H&M, Zara and Next
  among its stores and a McDonald's drive-thru. Sources: avion.sk (Fakty a
  čísla), Wikipedia.
- **Zimný štadión Vladimíra Dzurillu** — see `east-stadiums.md`.

## Photos

Photos live in `src/assets/places/bratislava/` and are imported in
`src/game/bratislava/photos.ts`. Each credit line below is shown on the
landmark card, as CC BY-SA requires. The files were matched to their originals
by image comparison before crediting.

- `nivy.jpg` — Jakub CA, CC BY-SA 4.0. Wikimedia Commons,
  `File:Nivy_Centrum_in_Bratislava.jpg` (18 November 2022, 4032×3024, scaled to
  1200×900).
- `nivytower.jpg` — Ondrej.Bero, CC BY-SA 4.0. Wikimedia Commons,
  `File:Nivy_Tower_in_Bratislava.jpg` (1 October 2021, 1667×2500, scaled to
  800×1200).
- `polus.jpg` — pavolg via Mapillary, CC BY-SA 4.0. Mapillary image
  `235882158014842` (26 May 2021, 1024×768).
- `r1.jpg` — istefanos via Mapillary, CC BY-SA 4.0. Mapillary image
  `374246864005546` (6 April 2021, 1024×768).
- `avion.jpg` — jose1711 via Mapillary, CC BY-SA 4.0. Mapillary image
  `1760335030821180` (30 July 2018, 1024×768).
- `dzurilla.jpg` — Peter Zelizňák (photo), CC BY-SA 3.0. Wikimedia Commons,
  `File:Bratislava_Ruzinov_Zimny_stadion.jpg` (9 May 2009); the sculpture is by
  Jozef Barinka.
- `nepela.jpg` — Milan Csaplár, CC BY-SA 4.0. Wikimedia Commons,
  `File:Ondrej_nepela_arena_2019_1.jpg` (7 May 2019, 3861×2354, scaled to
  1200×731).

## Models

All eight models are plain PBR colours with no picture textures and no drawn
logos; brands are lettering built from Blender's FONT curve together with the
brand's colours. Heights are in metres above ground (z = 0).

- **Nivy** (`ba_nivy.glb`, top 19.75 m with the trees) — limestone body on the real plot
  outline (about 345 × 177 m, the largest of the eight), with plinth, stone seam band at 7.8 m, steel parapet band and
  vertical panel joints. The south side has shopfront glazing with steel
  mullions under steel-and-glass canopy bays at the west end;
  the other long walls have dark ribbon glazing with loading doors. A 30 m wide,
  8.4 m high dark portal on the 51 m south wall carries white "nivy" lettering,
  six small tenant colour plaques and a blue "P" parking sign. Three white
  rounded pods with ribbon windows bulge out over Mlynské nivy, as in the card
  photo. The roof carries the public park: a ring of lawn with trees and the
  550 m running loop (hbreavis.com, yimba.sk; the real park has 134 trees, the
  model 48).
- **Nivy Tower** (`ba_nivytower.glb`, top 126.40 m) — a 13.2 m glazed podium
  with warm shopfronts, cool upper glazing, mullions and four white floor
  bands. The tower shaft is inset 6 m from the plot edge: blue curtain wall with
  floor bands every 3.85 m, vertical mullions and pale corner piers, rising to
  117.6 m and a stepped crown to 126.4 m. On the south front a 32 m paved plaza
  holds a glass vestibule (mullions, door pulls, side lights), a folded white
  two-plate canopy on four dark V-columns, and a black vertical "NIVY" plaque
  on the wall to its left.
- **Polus** (`ba_polus.glb`, top 14.50 m) — cream mall body on the real plot
  outline with plinth, two seam bands, steel coping, vertical joints, dark
  upper windows on the long walls, parapet and roof plant. On the south-west
  front a 30 m wide, 11.2 m deep glazed blue atrium leans out from the wall,
  with steel mullions, two horizontal rails, an angled dark-blue roof plate, a
  blue fascia cube carrying orange "Polus" lettering, a brown portal (glazed
  doors, dark transom, brown frame) and a double-sided pink "P" pylon on the
  forecourt to the left.
- **R1 centrum** (`ba_r1.glb`, top 8.35 m) — warm-white one-storey body with
  plinth, seam band, steel coping and panel joints. The long north-east facade
  on Rožňavská has four big glazed bays with dark mullions and a flat 2.0 m deep
  canopy with charcoal edge band and a thin red line. At the centre is a dark
  charcoal portal with glass doors and white "R1" and "CENTRUM" lettering; six
  coloured flags on poles stand 2.4 m in front of the canopy, and a charcoal
  "R1 CENTRUM" sign sits on the front roof edge. The back and ends have high
  showroom windows and loading doors, with roof plant on top.
- **Avion / Kaufland** (`ba_avion.glb`, top 11.30 m) — light-grey body on the
  long Avion plot with bands, vertical seams, dark ribbon glazing, delivery
  doors and roof plant. The south-west facade carries the curved glass atrium
  (radius 13 m, ten segments, glass from 0.25 to 11.3 m) with steel mullions,
  horizontal bars and dark entrance doors, wrapped by a curved steel ring
  canopy with white top at 8.95–9.45 m. Signs on the front are the red
  "Kaufland" board over the rotunda, a white "AVION" board, and a white
  "SPORTS DIRECT" board with navy and red blocks on the next bay. See
  `east-malls.md` for the layout.
- **Zimný štadión Vladimíra Dzurillu** (`ba_dzurilla.glb`, top 14.35 m) — see
  `east-stadiums.md`.
- **Zimný štadión Ondreja Nepelu** (`ba_nepela.glb`, top 22.6 m) — see
  `east-stadiums.md`.

## Guesses

- Detail dimensions that no source states are visual estimates from the photos
  and the plot geometry: the widths, heights and depths of the canopies,
  portals, atrium, rotunda, flags, signs and fascia cubes listed above; the
  position of roof plant; the number and spacing of mullions and seams; and the
  colour shades in `PALETTE` (typical close matches, not sampled).
- Nivy's three pods, the exact line of the running loop, the tenant plaques and the "P" sign are read from
  the kiosk-like roof forms and the frontage in the photo; their exact
  dimensions are guessed. The cinema in the old placeholder story was removed
  because no source lists one at Nivy.
- Nivy Tower's floor count is shown by bands at 3.85 m, not measured floor
  heights; the crown is a simple stepped glass block rather than a measured
  copy of the real roof screen and plant.
- Polus's atrium and P pylon are read from the street photo (pavolg, 2021); the
  newer VIVO!/Polus refurbishment façade changes are not modelled.
- R1 centrum has no clear facade photo in the free sources used (only street
  views and the centre's own site), so its one-storey home/design-centre look,
  four glazed bays, charcoal portal, flag line and roof sign follow the site's
  description of one-storey shops and the street photo; they are the least
  photo-verified of the eight models.
- Avion's rotunda is built from the dusk plaza photo (jose1711, 2018); the
  rest of the long plot, its rear and service sides, and the "AVION" and
  "SPORTS DIRECT" boards follow the Avion site plan and shop list rather than a
  measured elevation.
