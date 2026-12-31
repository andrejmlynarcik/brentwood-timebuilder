# Račianske mýto, Trnavské mýto and OC Central neighbourhoods

Built on 31 December 2026. `tools/blender/bratislava/trnavska.py` draws the **99 remaining
non-park buildings within 150 m of Račianske mýto, Trnavské mýto or OC Central**. The fixed
list is `TRNAVSKA` in `trnavska_list.py`. The area follows the urban corridor from Račianske
mýto east past Trnavské mýto to OC Central on Metodova.

## What was built

- **OC Central (`1022103`, Deichmann, 13,600 m², 10.2 m)**: already has its detailed model
  `ba_1022103.glb` from `tools/blender/bratislava/shops.py` (warm-white mall block with window
  rows, glazed base and red **"CENTRAL"** on white), keyed `#1022103`. It is the anchor of the
  area and is not duplicated; the five other existing models in the radius (the Tržnica market
  hall `1020386`, ZUŠ Júliusa Kowalského `1020286`, the school/civic plots `1019447` and the
  two small shops `1013420`/`1013405`) are also left as they were.
- **Old town / Nové Mesto houses and small shops** (most of the 99) use `core.py`'s
  house-by-house builder: real outlines/courtyards, Old Town plaster palettes, framed windows,
  shop fronts with Overture names, tile roofs, dormers and chimneys. Their Overture outlines,
  parts, floors, façade/roof colours and shops were added to `shapes.json` by
  `add_shapes.py <overture folder> <ids...>`; existing entries were not rebuilt.
- **Modern apartments and offices** use the west-school campus/tower builder:
  - the seven 22.4 m apartment towers around OC Central (`1022152`, `1022159`, `1022165`,
    `1022173`, `1022177`, `1022188`), the two 28.4 m towers (`1022131`, `1022147`), the 25.4 m
    `1020344`, the 19.4 m `1020292`, `1020311`, `1020323`, `1020442`, `1022081`, `1022102`,
    the 16–20 m blocks `1020295`, `1020310`, `1020297`, `1020314`, `1020317`, `1020337`,
    `1020343`, `1020365`, `1020366`, `1020440`, `1020443`, `1022085`, `1020560`, `1019619`;
  - **Lindner Hotel Bratislava** (`1022096`, 46.4 m) and the tall **Central tower / CCC**
    (`1022106`, 83.6 m) as blue glass/white towers, with **"LINDNER HOTEL"** and
    **"CENTRAL TOWER"** over the entrances; the 38.5 m tower `1022175` as **"APOLLO"**;
  - **Železničná nemocnica a poliklinika** (`1020372`, 16.7 m) as a white campus block with
    **"ZELEZNICNA NEMOCNICA"** and **ProCare Central** (`1022160`) are drawn by `hospitals.py`
    from the hospital batch merged from `main`; `trnavska.py` skips those two plots so it never
    overwrites their hospital models. **Železničné telekomunikácie** (`1020360`) carry their name,
    as do **Dopravoprojekt** (`1020548`) and **Dr. Max** (`1022088`), plus the large block
    `1013416` and civic `1019428`.
- **Tiny kiosks and shop units under 25 m²** (`1013410`, `1020370`, `1020381`, `1020551`,
  narrow shops `1013443`/`1013451`, etc.) get a small flat-roofed kiosk/shop model with glazing,
  plinth and fascia.
- Files: `public/models/ba_<plot id>.glb`, registered by `register.py` under `#<plot id>`.
  `bratislava.test.ts` checks all 99 ids and the existing OC Central model.

## Sources and guesses

- Outlines, heights, floors, colours and shops: Overture Maps extract (December 2026), read by
  `add_shapes.py` into `shapes.json` and by `tiles.py`; tile/Overture names (OC Central, Lindner
  Hotel, CCC, ProCare Central, Dr. Max, Dopravoprojekt, Železničné telekomunikácie, Železničná
  nemocnica, Tržnica, etc.) and Overture place categories.
- **Guesses:** the apartment/tower palette and window rhythm, hotel/office glass tower look,
  the "CENTRAL TOWER" name on the CCC plot (the tile only names the ground-floor CCC shop), the
  "APOLLO" name on the 38.5 m block, roof plant, entrance sides, and which walls carry signs.
  The historic houses use `core.py`'s Old Town palettes and party-wall/dormer rules, which
  approximate their real fronts. All 99 models are under 4,000 triangles (the largest are
  3,477 for the Central tower, 3,249 for the Lindner Hotel and 3,195 for the Apollo block;
  most houses are 800–3,200). After merging with the hospital/store batch the replanned car parks moved the reserved bay in
front of Strečnianska 18 to 17.102669, 48.104488 (the Yaris in `parked.ts` and the reserved-bay
test follow it). The 150 m radius is a chosen area, not an
  administrative boundary; buildings just outside it stay on the generic code until a later
  batch.
