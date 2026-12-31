# Remaining big stores and retail warehouses in the UK towns

Built on 31 December 2026. `tools/blender/uk_stores.py` draws **43 big stores** in the UK towns
of the Brentwood map (Romford, Hornchurch, Upminster, Brentwood, Basildon, Harold Hill, Harold
Wood, Laindon and the rest) that still had no model: `public/models/ukshop_<plot>.glb`, keyed
`#<plot id>` in `glbModels.ts`.

## Stores

- **Supermarkets**: Tesco Extra (`71666`), three more Tescos (`125512`, `80080`, `58055`),
  three Asdas (`67946`, `137810`, `137836`), three Lidls (`67666`, `137740`, `131110`), three
  Aldis (`67531`, `56516`, `55622`), Iceland (`56460`) and a Sainsbury's Local (`89922`).
- **Department, home and clothing stores**: SCS (`127359`), TK Maxx (`137732`), Dunelm
  (`60476`), Matalan (`64160`), DFS (`137811`), Furniture Bay (`20026`), Home Bargains
  (`60394`), Evans (`63421`), Tapi (`137733`), Carpetright (`67509`) and Card Factory
  (`57981`).
- **DIY, trade and motoring**: B&Q (`137737`), Homebase (`67462`), two Selco Builders
  Warehouses (`60395`, `144388`), Screwfix (`13937`), five Howdens (`60424`, `138863`, `13605`,
  `41429`, `114019`), Currys (`60429`), Wren Kitchens (`60396`), Magnet (`144375`), Halfords
  (`137812`), Pets at Home (`67469`), Bestway (`16494`) and Upminster Garden Centre (`21865`).

Each uses the panelled big-box builder (`shed()` from Bratislava's `shops.py`) or the
supermarket helpers from `groceries.py`, on the real Brentwood tile outline and height, with
coloured fascia, big-box name lettering, glazed shop bays and flat roofs with air units. 43
models, 500–1,752 triangles. Mall interiors and high-street branches already covered by the
Brentwood batches are not repeated; the big malls themselves (The Liberty, The Mercury Mall,
The Brewery and Romford Shopping Hall) already have models in `glbModels.ts`.

## Sources and guesses

- Outlines, heights and names: `public/data/tiles` and `src/game/plotNames.ts` (Overture/OSM
  names, checked December 2026). List prices/store identities are the tile names.
- **Guesses:** every store façade is a typical big-box of its chain's colours, not a survey of
  that branch: fascia colour, sign side, door/bay rhythm, roof plant and wall cladding. The
  bigger Tesco/Asda/B&Q boxes are still one-storey sheds because the map height is about 8 m;
  real mezzanines or upper floors are not modelled. Trade counters (Howdens, Screwfix, Selco)
  follow the same big-box look. Stores under about 900 m², convenience chains (Londis,
  Costcutter, One Stop), restaurants and distribution centres are left to their existing
  models or the generic code.
- Basildon Hospital and other places in missing tile rows are outside the Brentwood map and
  not included.
