# Every building around Bratislava Castle and Parliament

Built on 31 December 2026. `tools/blender/bratislava/castle_parliament.py` draws the **119 remaining
non-park buildings within 250 m of Bratislava Castle (plot 1006174) or Parliament (plot 1006073)**.
The list is fixed in `nearby_lists.py` (`CASTLE`); the two landmarks, the boats and models that
already existed (Vydrica houses, etc.) are left out.

## What was built

- **Ordinary Old Town houses** (most of the 119) use `core.py`'s house-by-house builder: real
  outlines with courtyards and party walls, plaster palettes, windows with mouldings, doors,
  shop fronts with the Overture shop names, dormers, chimneys and tile roofs. Their Overture
  outlines, parts, floors, façade/roof colours and shops were added to `shapes.json` by
  `add_shapes.py <overture folder> --castle` without rebuilding existing entries.
- **The Castle complex** gets stone-and-tile models of its separate mapped parts:
  - `1006167` the long northern wing (Zimná jazdiareň / Rytierska sieň) with tall framed windows,
    cream walls, a hipped red tile roof and **"ZIMNA JAZDIAREN"** over the front;
  - `1006155` the western castle wing, a two-storey cream wing with a hipped tile roof;
  - `1006164` **Leopoldova brána**, a stone gate with battlements and a dark arched gateway;
  - `1008396` **Severné hradby**, a battlemented stone curtain on its real long outline;
  - `1008410` **Mikulášska brána** and `1008411` **Žigmundova brána**, stone gate towers with
    dark arches and hipped tile roofs;
  - `1008408` the Hradná reštaurácia, a low cream historic building with a pitched tile roof;
  - the four small gatehouse/ticket plots (`1006160`, `1006163`, `1006166`, `1006176`).
- **Parliament and Zuckermandel modern blocks**: `1006133` the five-storey grey-blue Parliament
  office with **"NARODNA RADA SR"**, `1005894` the six-storey Zuckermandel commercial block with
  **"ZUCKERMANDEL"**, and the apartment/commercial blocks `1005895`, `1005896`, `1006022`,
  `1003847`, `1004039`, `1005913` (**"BISTRONOMY"**), `1005915`, `1005916` use the campus builder's
  modern ribbon/glass palettes. `1005893` is a low parking house with a **"PARKING"** fascia,
  `1008401` the two-storey Kancelária Národnej rady (cream, pitched roof,
  **"KANCELARIA NARODNEJ RADY"**).
- Files: `public/models/ba_<plot id>.glb`, registered by `register.py` under `#<plot id>`.
- Test: `bratislava.test.ts` checks every id in the fixed `CASTLE` list has a `#<plot>` model
  reachable on its plot.

## Sources and guesses

- Outlines, heights, courtyards, floors, façade/roof colours and shop/business points: Overture
  Maps extract of December 2026, read by `add_shapes.py` and `tiles.py`; names from the tiles and
  Overture places (Parliament, Zuckermandel, Hradná reštaurácia, Zimná jazdiareň, Kamperova,
  Brämmerova and Suňalova kúrie, Bistronomy, etc.).
- Castle uses: sk.wikipedia and Wikimedia Commons photos of Bratislava Castle (the castle wings,
  Leopold Gate, northern walls and the riding hall) as reference for the stone, battlements,
  gate arches and red tile roofs. No photos are copied into the repo by this batch.
- **Guesses:** window rhythm, colours, roof pitches, battlements, exact gate-arch sizes, names
  over the castle wings and Kancelária NR, and the modern/apartment look of the Zuckermandel
  blocks follow the typical look of their kind, not a survey. `core.py`'s historic palettes and
  party-wall rules were made for the Old Town; some houses west of the old core are therefore
  given Old Town detail although their real fronts are simpler. A handful of larger historic
  houses exceed the 4,000-triangle guide (up to about 8,100 triangles for `1006141`) because
  `core.py` draws every dormer and window; ten of the 119 are over 4,000.
- The four small plots south of the palace are modelled as stone gate/ticket houses; their real
  uses are not all certain.
