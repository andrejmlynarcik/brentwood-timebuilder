# Big stores and shopping centres of Bratislava

Built in December 2026. The department stores and shopping centres that the map
data names but that had no hand-made model. They are drawn by
`tools/blender/bratislava/shops.py` from the real plot outlines and heights in
`public/data/bratislava/tiles`; models are `public/models/ba_<plot id>.glb`,
keyed `#<plot id>` in `models.ts`, and are not landmarks of their own.

## Models

| Key | Plot | Name in the map data | Top (m) | Look |
|-----|------|----------------------|---------|------|
| obi | 1028333 | OBI (Bajkalská 34) | 7.4 | white panelled big-box, orange fascia band, glazed shop bays, "OBI" in white on the orange |
| hornbach | 1041887 | Hornbach (Ivanská cesta) | 9.0 | grey big-box, orange fascia, "HORNBACH" in white |
| hornbachgarden | 1041878 | Hornbach garden centre | 9.0 | white panelled shed, orange fascia, "HORNBACH" |
| xxxlutz | 1041921 | XXXLutz (Galvaniho 11) | 10.4 | white panelled furniture store, white fascia board, "XXXLUTZ" in red |
| siko | 1042027 | Siko (Galvaniho 16B) | 10.4 | blue-grey panelled furniture showroom, navy fascia, "SIKO" in white |
| central | 1022103 | Central (Metodova 6) | 10.2 | warm-white mall block, rows of windows, glazed base, "CENTRAL" in red on white |
| retro | 1030883 | Retro (Ružinov) | 17.9 | five-storey panel department store, window grid, glazed base, "RETRO" in white on red |
| kauflandtrnavska | 1027649 | Kaufland, Trnavská cesta 41 | 8.4 | grey big-box, red fascia, "Kaufland" in white |
| freshmarket | 1029384 | Fresh Market (Rožňavská 1A) | 10.4 | grey market hall, green fascia, "FRESH MARKET" in orange |

## Sources

- Outlines, heights, names, shop kinds: `public/data/bratislava/tiles` and
  OpenStreetMap tags (names, `shop=doityourself` / `mall` / `furniture` /
  `supermarket`, addresses, brand names).
- Brand colours for the fascia and lettering (OBI orange-red, Hornbach orange,
  XXXLutz red on white, Kaufland red, Siko navy) are the brands' own colours;
  no logo is drawn, only the name in Blender lettering, as the rules require.
- Kinds of building: a big-box shed with a coloured fascia, panels with seams
  and shop bays along the long walls; the malls (Central, Retro) as blocks with
  window rows, floor bands and a glazed base like the game's other Bratislava
  blocks.

## Guesses

- The exact fascia colours, panel widths, seam spacing, shop-bay rhythm and the
  roof plant are chosen to fit the building type and brand, not surveyed.
- The name is put on the longest wall of each building, which is usually the
  main road front; the real signs may sit on another side or on a pylon.
- OBI's walls, glazing and fascia follow the typical OBI big-box; Hornbach's
  garden centre follows the main Hornbach store in smaller form.
- Central and Retro have regular window grids on purpose; their real facades
  have more varied bays, atriums and entrances.

## Still without a model of their own

The remaining larger supermarkets, malls and big-box stores listed in `more-shops.md` were added
by `more_shops.py` on 31 December 2026. Small kiosks, convenience units under about 900 m²,
offices and warehouses stay on the generic code.
