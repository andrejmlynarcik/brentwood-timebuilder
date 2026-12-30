# Historic palaces, churches and civic buildings of Bratislava

Built in December 2026. The historical and civic buildings outside the Old Town
houses that the map data names but that had no hand-made model. Drawn by
`tools/blender/bratislava/history.py` from the real plot outlines and heights in
`public/data/bratislava/tiles`; models are `public/models/ba_<plot id>.glb`,
keyed `#<plot id>` in `models.ts`, and are not landmarks of their own.

## Models (21)

| Key | Plot | Name in the map data | Top (m) | Look |
|-----|------|----------------------|---------|------|
| justicny | 1014673 | Justičný palác | 13.6 | large pale-yellow court palace round its courtyards: framed windows, window bands, ground-floor glazing, deep cornices, hipped slate roofs, chimneys and a copper cupola |
| nrsr | 1008914 | Historická budova Národnej rady SR | 13.4 | pale palace, window rows, cornices, hipped slate roof |
| postovy | 1010849 | Poštový palác | 16.4 | ochre palace, four floors, pilaster bands, hipped slate roof |
| aspremont | 1013193 | Aspremontov letný palác | 7.4 | cream summer palace, tiled hipped roof |
| kastiel | 1033156 | Kaštieľ v Prievoze | 7.4 | manor house, cream walls, tiled hipped roof, chimneys |
| letohradok | 1032446 | Letohrádok Vlčie hrdlo | 9.0 | pale villa, slate hipped roof |
| pisztory | 1009342 | Pisztoryho palác | 7.4 | ochre town palace, slate roof |
| coburg | 1012734 | Coburgov palác | 25.4 | tall ochre palace, rows of windows, cornices, copper cupola |
| habermayer | 1008836 | Habermayerov palác | 8.2 | cream palace, slate roof |
| georgievits | 1008778 | Georgievitsov palác | 9.0 | pale palace, slate roof |
| stanica_petrzalka | 1005562 | Železničná stanica Bratislava-Petržalka | 6.4 | flat-roofed modern station: pale walls, steel-framed dark glazing, roof plant |
| vincent | 1033803 | Kostol sv. Vincenta de Paul | 9.0 | painted church: arched windows, terracotta hipped roof, tower with slate spire and gold cross |
| rodina | 1007935 | Kostol Svätej rodiny | 11.8 | modern church with slate roof and cross |
| trojica | 1007714 | Kostol svätej Trojice | 4.4 | small church with tower, copper spire and cross |
| rastislav | 1029382 | Chrám svätého Rastislava | 6.9 | small church, tiled roof, cross |
| evanjelicky | 1037278 | Evanjelický a. v. kostol | 8.6 | church with tower, slate spire and cross |
| nanebovzatie | 1013202 | Kostol Nanebovzatia Panny Márie | 20.2 | tall church, tiled hipped roof, tower with spire and cross |
| srdce | 1016488 | Kostol Najsvätejšieho srdca Ježišovho | 7.4 | church with tower and cross |
| svkriz | 1005845 | Kostol Povýšenia Svätého kríža | 7.3 | church with tiled roof and cross |
| dopravy_a | 1009668 | Múzeum dopravy – Hala A | 4.4 | brick hall with stone pilasters, arched windows, slate roof and "MÚZEUM DOPRAVY" on the long wall |
| dopravy_b | 1009660 | Múzeum dopravy – Hala B | 4.4 | the same, the second hall |

All under 2,300 triangles (largest: coburg 2,260, justicny 2,078).

## Sources

- Outlines, heights and names: `public/data/bratislava/tiles` (Overture Maps);
  OpenStreetMap tags confirm the kinds (civic, church, station).

## Guesses

- Each palace gets the same classical pattern scaled to its height: rows of
  framed windows, a window band at each floor, ground-floor glazing, a cornice,
  a hipped roof rising up to the map height, two chimneys; only the Justičný
  palác and Coburgov palác get a copper cupola. Real facades differ in bays,
  risalits, ornament and roof shape, so these are "in the manner of" models.
- Wall colours (pale yellow, cream, ochre) follow the usual colours of
  Bratislava's historic palaces, not a paint survey.
- Churches: the tower is placed at one end of the long axis of the outline and
  rises with a spire and gold cross above the map height; church roofs are
  terracotta where the town's older churches are tiled and slate for the
  modern ones. Their real towers may stand on another corner or be taller.
- The Transport Museum halls and Petržalka station are simplified to their type
  (brick halls with arched windows; a flat pale station block).
- These buildings are not landmarks of their own: no card, photo or story is
  attached.
