# West districts: pubs, shops, garages, dealers and petrol stations

Built in December 2026 for Karlova Ves, Dúbravka and Devín, on top of the west districts map
(`docs/build/west.md`). Outlines and heights are the real plots from `public/data/bratislava/tiles`;
the candidates are Overture `place` records read with `tools/osm/bratislava/trades.py` on the wider
Overture extract (`RELEASE = "2026-12-16.0"`). The kept lists are in `src/game/bratislava/places.ts`.

## Supermarkets and department stores (14 models, `groceries.py`)

Added to `AREA` in `tools/blender/bratislava/groceries.py` and built with its `shed()` and `mall()`
builders (Lidl blue/yellow, Billa white/red/yellow, Kaufland red, Terno red, and the warm-wall
department-store builder with a red or navy lettering board):

| Plot | Name on the model | Look |
| --- | --- | --- |
| 1048434 | LIDL (Dúbravka) | Lidl shed, 7.4 m |
| 1048567 | BILLA (Dúbravka) | Billa shed, 7.4 m |
| 1051742 | Kaufland (Dúbravka) | Kaufland shed, 7.4 m |
| 1052988 | LIDL (Karlova Ves) | Lidl shed, 7.0 m |
| 1050767 | BILLA (Kresánkova, Karlova Ves) | Billa shed on a 13.6 m plot |
| 1052239 | BILLA (Karlova Ves) | Billa shed, 4.4 m |
| 1053535 | VIVA BILLA | small Billa shed, 4.4 m |
| 1050760 | TERNO (Karlova Ves) | Terno shed, 5.2 m |
| 1050934 | TERNO (Majerníkova) | Terno shed, 4.4 m |
| 1048666 | OD SARATOV | department store (mall builder), 7.4 m |
| 1048669 | OD SARATOV II | department store, 7.4 m |
| 1048836 | OC DUBRAWA | department store, 7.4 m |
| 1051197 | OD CENTRUM (Karlova Ves) | department store, 10.3 m |
| 1053594 | GALÉRIA (Karlova Ves) | large department store, 7.4 m, 1,601 tris |

Guessed: all façade details, colours and signs are the chain kinds or the building's kind, not
measured shopfronts; signs use the names above. The existing Kaufland at Kramáre (plot 1000894)
already had its model from before and is not repeated.

## Pubs, garages, dealers and petrol stations (52 models, `west_trades.py`)

`tools/blender/bratislava/west_trades.py` draws a generic model for each kind and puts the
business's name on the street front (Blender lettering):

- **Pubs (26):** low pub buildings get a dark timber frontage, warm-glass windows, a door, a
  striped awning, a fascia board with the name, a hanging bracket sign, upper windows if the plot
  is tall enough, flat roof and roof units. Pubs under blocks of flats (`BLOCK_PUBS`) use the same
  builder as the flats (`homes()`), with the pub fascia, windows/awning and hanging sign added on
  the ground floor.
  - `BRATISLAVA_PUBS` (17): 1050808 Bar Maják, 1049253 Budvar bar, 1053780 Coliba Pub, 1050216
    Duna Pub, 1051789 Explorer Beer Pub, 1049336 Hospoda Konečná, 1048108 Jakšo Pub, 1053082
    Karloveská Klubovňa, 1047410 Len tak, 1054427 Mlyn Klepáč, 1053304 Palmyra, 1051196 U Aďa,
    1048588 U paviána, 1047481 Dúbravská piváreň 1, 1053101 Paleta Karloveská Vináreň, 1042834
    Devínsky ríbezlák, 1048605 Caffe Bar Pohoda.
  - `BLOCK_PUBS` (9): 1050123 Eagle's Pub & Restaurant, 1050731 Long Pub, 1050721 Na Jedno,
    1045643 Nakopci, 1050621 Piváreň Lajko, 1053107 Pilula Pub, 1047493 Slonik PUB, 1047510
    Sódička.sk, 1051219 Hostinec CORAL.
- **Garages (12):** low workshops with roller doors, an office window/door and a red-and-white
  fascia carrying the name (or a flat block with the workshop front where the plot is a taller
  building): 1052780 365servis.sk, 1052867 AZ pneu, 1048762 Autoklinik, 1050479 Autoservis VR,
  1051731 Autoslužby JZ, 1043793 Car repair Weigl, 1050393 Infinitydrive servis, 1045823 Opravy a
  renovacie motorov, 1050387 PAMM servis, 1050715 Skimex Europe, 1052831 Group M, 1052864 DEKRA
  Slovensko.
- **Dealers (7):** glass showrooms with white frames, a dark plinth, a name board and a brand
  pylon: 1052834 Audi Centrum Bratislava ("AUDI CENTRUM"), 1048841 Volkswagen Hílek, 1048480
  Todos Bratislava, 1053517 LADA Slovakia, 1051833 Optim Auto, 1048793 VašeAuto, 1052838
  Fusicars, s.r.o. ("FUSICARS"). `forecourts.ts` was rerun, so cars for sale stand outside them
  (24 dealerships, 428 cars).
- **Petrol stations (6):** canopy on the real plot outline with a brand fascia, four steel
  columns, shop with glazed front and brand name, two pump islands and a price totem: 1053029,
  1048488 and 1050097 Slovnaft, 1052822 OMV, 1052826 Orlen, 1053150 Shell. `BRATISLAVA_FUEL` holds
  them; `forecourts`, lamps, hidden houses, car parks and search were rebuilt.

Rerunning car parks after the new businesses and forecourts moved the reserved bay in front of
Strečnianska 18 to 17.102669, 48.104488 (row 3 bay 0 of tile `8_5`, two ordinary bays left in the
row); after the west school models were added the next `carparks.ts` run moved it on to 17.102755,
48.104484, and `parked.ts` and `reservedBays.test.ts` follow that final place (see `west.md`).

Guessed: façades, colours, sign wording (shortened where needed), pump and forecourt layout,
number of windows and awnings. The lists were picked from Overture's `pub`, `automotive_repair`,
`auto_dealer` and `gas_station` candidates; each was kept only if it was a stand-alone place on a
real plot, not a bar inside a hotel, mall, office or another named business, and not a duplicate of
the same venue (for example Bar Maják / MAJAK PUB and Hurikán / Jakšo Pub). The lists have not been
individually re-checked against every current opening status or a pub register (none covers
Bratislava); Overture records marked permanently or temporarily closed were skipped. DEKRA is an
inspection chain and Group M an importer, kept under garages because that is where the map lists
them.

## What is still left out

- **Football grounds:** FK Dúbravka (and the western clubs in `leagues.ts`) still have no named
  ground or entry in `CLUBS` (`football.ts`); the east districts have the same gap.
- **Bus line 36** and exact vehicle types on the new western lines (see `docs/build/west.md`).
- **Council services:** school and church names in the west are Slovak, so the council's
  English-name list does not count them.
- Bars and restaurants that are inside hotels, malls, offices or other businesses are not modelled
  as pubs; small unnamed workshops and car washes/detailing firms were left out.
