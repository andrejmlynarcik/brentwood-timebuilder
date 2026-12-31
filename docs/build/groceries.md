# Supermarkets and market halls of Bratislava

Built in December 2026. The Lidl and Billa stores, the two remaining Kauflands
(Kramáre, Dvory) and three market halls that the map data names but that had
no hand-made model. Drawn by `tools/blender/bratislava/groceries.py`, which
reuses the big-box builder `shed()` from `shops.py` on the real plot outlines
and heights in `public/data/bratislava/tiles`. Models are
`public/models/ba_<plot id>.glb`, keyed `#<plot id>` in `models.ts`; they are
not landmarks of their own.

## Models (19)

| Chain | Plots | Name in the map data | Top (m) | Look |
|-------|-------|----------------------|---------|------|
| Lidl (8) | 1014072, 1026961, 1037654, 1038406, 1041987, 1023858, 1005393, 1010131 | Lidl (Ovsište, Ružová dolina, Pošeň, Ostredky, Trnávka, Slovany, Kopčany, Lúky) | 4.4–7.4 | white panelled sheds, blue fascia, yellow "LIDL", glazed bays, flat roof with air units |
| Billa (6) | 1012456, 1011877, 1024986, 1027448, 1007737, 1012221 | Billa (Lido, Slnečnice, Starý Ružinov, Štrkovec, Lúky, Háje) | 5.1–11.9 | grey panelled sheds, white fascia board, red "BILLA" |
| Kaufland (2) | 1000894, 1008058 | Kaufland (Kramáre, Dvory) | 9.0, 7.3 | grey big-box, red fascia, white "Kaufland" |
| Market halls (3) | 1020386, 1005377, 1014067 | Tržnica (Blumentál), Petržalská tržnica, Trhovisko Mlynarovičova | 6.4–7.4 | grey halls, green fascia, orange name |

All 395–1,046 triangles.

## What is not here

The other Lidl, Billa, Tesco Expres/Supermarket, Terno and Kaufland stores of the map were added
by `more_shops.py` on 31 December 2026; see `more-shops.md`. Small kiosks and convenience units
stay on the generic code.
