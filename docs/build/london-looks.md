# London plain-building architectural areas

Built in December 2026. Until now every ordinary London building without a hand-made GLB was drawn
by the British house shader with the same generic mix of Victorian, 1930s, post-war, Tudor and
cottage styles wherever it stood (the City looked like Romford). London's plain buildings now get
the look of the architectural area they stand in, just as Bratislava's western districts get theirs
from `slovakAreas.ts`.

Code: `src/components/game/houses/londonAreas.ts` (`londonAreaAt`, `londonAreaOf`, `londonStyle`,
`londonHouseLook`, `londonBlockLook`) and the calls in `build.ts` (`house()` and `block()`). The
tiles and plot ids are unchanged; the area is worked out from the plot's place when the building is
drawn, and only London plots (ids from 2,000,000) are touched, so Brentwood and Bratislava keep
their own looks.

## Areas

Areas are coarse polygons in lng/lat, checked in this order; anything left is the outer suburbs.

| Area | Where | Houses | Plain blocks (shops, flats, civic, warehouses) |
| --- | --- | --- | --- |
| **city** | City of London (Bank, St Paul's, Guildhall, Tower, Barbican west, Fleet Street east) | mostly post-war: Portland-stone or glass-clad walls, grid windows, flat roofs, low slopes | Portland stone or glass cladding, grid windows, flat roofs, low concrete/stone parapets; big sheds become cladded halls |
| **canary** | Canary Wharf and the Isle of Dogs | post-war modern: glass/cladding walls, grid windows, flat roofs | glass/cladding or light render panels, grid windows, flat roofs; sheds cladded |
| **westend** | West End, Covent Garden, Soho, Bloomsbury, Fitzrovia, Holborn, Westminster, Victoria, Pimlico, Belgravia | mostly Victorian terraces: white/cream stucco render, Portland stone or red/stock brick, sash windows, slate roofs; a few 1930s and post-war infill | shops, mansion flats and civic halls in stucco, Portland stone or red brick; sash or shop-sash windows; slate roofs or flat parapets |
| **kensington** | Kensington, Chelsea, Notting Hill, Holland Park, Bayswater, Paddington | mostly Victorian stucco (about two-thirds) or red-brick terraces and villas; sash windows, slate roofs | red brick and stock brick mansion blocks, stucco and stone fronts; sash windows; slate roofs or flat parapets |
| **southbank** | Southwark, Bankside, Waterloo, Lambeth, Elephant & Castle, Bermondsey west, Vauxhall north | mix of Victorian red brick (slate or flat roofs), 1930s brick and post-war concrete-rendered houses with grid/casement windows | red brick shops, concrete-rendered post-war flats and civic halls, riverside brick; grid, casement or sash windows; flat concrete or slate/tile roofs; big sheds and warehouses in stock or red brick |
| **inner** | Camden, Islington, Hackney, Shoreditch, Tower Hamlets west and north, Clerkenwell, Whitechapel, Stepney, Bow | London stock brick terraces (about 85% of Victorian work), some red brick and render; sash windows, slate roofs; 1930s stock-brick and post-war houses | mostly London stock brick flats, shops and schools, some red brick and concrete-rendered post-war blocks; sash/casement/grid windows, slate roofs; inner-city warehouses in stock or red brick |
| **west** | Hammersmith & Fulham, Chiswick, Barnes, Shepherd's Bush, Putney, Battersea, Wandsworth | red brick and stock brick Victorian/Edwardian houses with some stucco (about 30%), 1930s brick semis, a few Tudor and cottages | red/stock brick and stucco-fronted shops and flats, red-brick civic buildings; sash/casement windows; slate or tile roofs |
| **outer** | the rest of the London tiles (Barnet, Brent, Ealing, Hounslow, Richmond, Merton, Croydon, Bromley, Lewisham, Greenwich, Bexley, Havering, Redbridge, Waltham Forest, Enfield, Haringey, Harrow) | 1930s brick semis and detached houses (brick-render, hanging tiles or render, casement windows, tiled hipped roofs), post-war pebbledash/buff houses, some Tudor and cottages, fewer Victorian terraces | red/stock brick and rendered shops and flats, red-brick civic halls; casement/sash/grid windows; tile or slate roofs with hips; modern cladded sheds |

## Large buildings are no longer blank shed boxes

Reviewing a screenshot of the City round 8-10 Moorgate showed most of the big buildings still as
plain flat boxes: the British shader drew every named `generic` or `shop` plot over 700 m2 as a
single-storey "shed" with cladding walls, a metal roof and roller doors only on the front. In the
City that caught 258 plots within 700 m (163 of them over 10 m tall), including 21 Moorfields,
Sixty, Deutsche Bank and Commerzbank. Now:

- the shed treatment stays only for low (8 m or lower) wide sheds of **outer** London; every other
  London block goes through the multi-storey path with rows of windows from its area look (grid
  windows in the City and Canary Wharf, sash/shop-sash in the West End and Kensington, casement
  and sash in the inner boroughs and suburbs), and City/Canary Wharf blocks always get a flat roof
  behind a parapet;
- London flat roofs carry a small **roofscape**: two or three air-handling units with dark caps and
  a row of glazed rooflights placed inside the inset roof outline (deterministic by plot id), so
  the top-down view is not a field of blank grey lids;
- named chain buildings built from `parts` in `models.ts` whose body had no window code (for
  instance the blank brick "supermarket" archetype used for Marks & Spencer) get the area's window
  code, or grid windows on tall City/Canary Wharf bodies.

Around Moorgate all 259 ordinary, non-landmark plots now produce window codes (none blank) with an
average of 143 triangles per plot.

## How a look is chosen

- `londonStyle(area, joined, units, r)` gives the shares of street styles per area (terraces in the
  West End and Kensington are almost all Victorian, outer pairs and detached houses are mostly
  1930s, the City and Canary Wharf are post-war/modern). It uses the same block-level steady random
  as `styleFor` so a whole street tends to match.
- `londonHouseLook(area, style, id)` returns the wall skin (colour plus `MAT` brick/render/stone/
  cladding/…), window code (`WIN.sash`, `WIN.casement`, `WIN.small`, `WIN.grid`), roof skin
  (`MAT.slate`, `MAT.tile`, `MAT.flat`, `MAT.metal`) and roof slope/hip.
- `londonBlockLook(area, kind, shed, r)` does the same for plain blocks (`shop`, `flats`, `civic`,
  `generic`, and big sheds) using the existing chunky `build.ts` logic: the walls, windows, roof,
  slope and hip are the only things replaced.
- Materials and colours reuse the shader's existing `MAT` codes and palettes:
  London stock brick (`#b7a074`–`#c8b083`), red/stock brick (`#9c5a45`–`#b0694f`), white/cream
  stucco (`#f4f0e6`–`#f1ebdd`), Portland stone (`#e6dfd0`–`#ece6d8`), concrete (`#c9c5bb`–`#b0aca2`),
  glass cladding (`#8fa3ad`–`#b9c4c8`), slate (`#5c636c`–`#4e555e`), clay tiles (`#8a4c3e`–`#74493e`,
  paler `#b06248`–`#bf7556`). No shader or mesh code changes were needed.

## Sources and guesses

- Areas and their rough style mixes follow well-known London building geography (City offices,
  Westminster/Covent Garden stucco and stone, Kensington and Chelsea stucco and red-brick mansions,
  Southwark and Lambeth brick and post-war estates, inner-borough London stock brick, west London red
  brick and stucco, outer 1930s suburbs). They are choices by architectural area, not surveyed
  facades; the polygons are simplified boundaries and some fringe streets fall on one side or the
  other.
- Colours, window types and roof materials are representative palettes of each area, not records
  of individual buildings. Named landmarks, theatres, public buildings with GLBs, schools (still
  plain-shader) and dealerships (`showroom`) are unchanged; `showroom` keeps its glass-and-band look.
- The existing British style logic still runs for Brentwood and for `outfit` details (porches,
  bay windows, chimneys, shop boards and awnings); only the London wall/window/roof choices and
  style shares are replaced.

## Tests

`src/components/game/houses/londonAreas.test.ts` (6 tests) checks the area of sample places, the
style shares per area, the house palettes (stock brick and sash windows in the inner boroughs,
stucco/stone in the West End, tiled casement 1930s semis in the outer suburbs, stone/glass with
grid windows and flat roofs in the City and Canary Wharf), the block palettes (city stone/glass
offices, inner stock brick flats, South Bank brick warehouses, outer casement/Tile flats), that a
large City office or store gets grid/shop windows instead of a blank shed while a low outer shed
keeps its roller front, and that a named Marks & Spencer body gets grid windows; it also builds
eight real-shaped London plots (City, Canary Wharf, West End, Kensington, Hackney, outer suburb,
Southwark civic hall, South Bank shop row) through `buildSite`, checking roofs above the walls and
fewer than 420 triangles.
