# East-district looks — how the ordinary buildings differ

Built in December 2026. The generic buildings of Ružinov, Nivy, Nové Mesto and
the eastern hills were drawn like Petržalka's: grey panel blocks, or villas
with tiny windows on every tall building. In the east the map data marks few
stylised buildings, so the letter `y` alone gave the wrong look. The looks are
now chosen per neighbourhood, from where the building stands, its height and
the kind of place it is.

Code: `src/components/game/houses/slovakAreas.ts` (`lookAt`, `quarterAt`,
floors) and the drawing in `slovak.ts`, `mesh.ts` and `houseLayer.ts`. The
tiles are unchanged: the letter is worked out when drawing, so no plot id or
tile file changes.

## Looks

| Look | Where | What it looks like |
|------|-------|--------------------|
| `w` walk-up | Nivy, Starý Ružinov, Ružová dolina, and the low flats of the estates | 4–5 floors, grey or beige render, tiled hipped roof with chimneys, small balconies beside the stairways, plain wide windows, red or dark tiles |
| `b` estate block | Štrkovec, Trávniky, Ostredky, Pošeň, Ružinov | long flat-roofed blocks, white or pale walls, rows of red, orange or grey balconies on part of the front, lift housings and canopies kept from the panel look |
| `m` repainted block | the estate blocks where they stand in Trnávka and Prievoz | the same long blocks, repainted in pink, brown, yellow or green-white |
| `k` hill villa | Koliba, Vinohrady, Vtáčnik, Ahoj | houses on the slope: about three fifths tiled and hipped, the rest modern flat-roofed with a smaller top floor behind a terrace |
| `g` glass office | Mlynské nivy | glass and new flats keep the glass look; older halls stay plain |

The village centres of Trnávka and Prievoz keep their family houses with red
tiled roofs (85 % red tiles), and four floors or more are never drawn as a
villa anywhere in the east: that fault (789 buildings) was the `outer` branch of
`style()` in `tools/osm/slovak.py` giving `v` to 4-floor stairwell sections.

## Sources

- Contact sheets of Commons street photos of Nivy, Starý Ružinov, Ostredky,
  Trnávka and Koliba (2016–17, mostly Szalay3, CC BY-SA 4.0; list and licences
  in the build notes) were used for the three original looks.
- Google Street View (looked at March 2025 imagery in the in-app browser,
  March 2026) for a typical street of Štrkovec (Stropkovská), Trávniky
  (Nezábudková), Pošeň (Exnárova), Prievoz (Kláštorská), Ružová dolina
  (Trenčianska) and Mlynské nivy (Prievozská). Street View was used as a
  reference only; no picture from it is saved, copied or shipped.
- No free photo was found for Štrkovec, Trávniky, Pošeň or Prievoz; their rows
  of balconies and the repainted blocks are taken from the Street View look.

## Guesses

- Neighbourhood boundaries are simple nearest-centre circles (the `QUARTERS`
  list), not cadastral lines. Buildings near a border may get a neighbouring
  look.
- Which part of a block gets balconies, the balcony colours and the share of
  red versus dark tiles are chosen by a hash of the plot and are not surveyed
  building by building.
- The four-repaint palette and the "village centres keep red roofs" rule are
  an impression of the areas, not a count of houses.
- The modern hill houses (flat roof, terrace, smaller top floor) and walk-up
  balconies are simplified to keep each building under a few hundred triangles.
