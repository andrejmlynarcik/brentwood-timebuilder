# Remaining football stadiums and grounds in Bratislava and Brentwood

Built in December 2026. The two big Bratislava stadiums (National Football Stadium on Tehelné
pole and Štadión Pasienky) were already modelled in `sport.py`; the ice arenas are landmarks;
Billericay Town (building/stand/training pitch, plot 44465) and Herongate Athletic playing fields
(plots 40382/41510) already had models. This adds the remaining football grounds for both cities.

Script: `tools/blender/stadiums/build_grounds.py` (low-poly `Model` from `tools/blender/lowpoly.py`).
Each model is built in its park-plot frame, with the long axis of the park outline as the pitch
axis, and exported at the named park plot centre. Output files are meshopt-compressed with
`gltf-transform optimize --compress meshopt`.

## Bratislava (5 new keyed park models, `ba_<plot id>.glb`)

| Anchor plot | Ground | What the model shows | Tris |
| --- | --- | --- | --- |
| 1051589 | Stadium ŠKP Inter Dúbravka / FK Dúbravka, Harmincova (Dúbravka) | full-size 100 × 64 m pitch, striped grass, markings, goals and nets, corner flags, main covered stand on one side and a small open terrace opposite, four floodlights, clubhouse, scoreboard, rail and boards, car park and trees | 3,248 |
| 1015210 | Štadión FC Petržalka (M. Curie Sklodowskej, next to the HC Petržalka arena) | 96 × 62 m pitch, main covered stand, small opposite terrace, four floodlights, clubhouse, scoreboard, rail, car park, trees | 3,284 |
| 1026872 | Štadión FC Ružinov Bratislava (Sklenárova) | 90 × 58 m pitch, one covered stand, two floodlights, clubhouse, rail, car park, trees | 2,312 |
| 1040540 | Štadión FK Rapid Ružinov (Hrachova) | 88 × 56 m pitch, open terrace, two floodlights, clubhouse, rail, car park, trees | 2,144 |
| 1005188 | MŠK Iskra Petržalka ground | 82 × 54 m pitch, small open terrace, two floodlights, clubhouse, rail, trees | 2,108 |

Other smaller pitches and training grounds in Bratislava (TJ Rapid clubhouse plot, SDM Domino,
school pitches) are not full stadiums and remain ordinary park/pitch land. OSM `leisure=stadium`
ways gave the locations and names of the Ružinov, Rapid and FC Petržalka grounds; Overture places
gave *Stadium ŠKP Inter Dúbravka* and *MŠK Iskra Petržalka*. Mapy.com/OMA and the Ružinov Wikipedia
entry confirmed Sklenárova (FC Ružinov), Hrachova (Slovak B / former Rapid) and Nerudova pitches.

## Brentwood (9 new grounds, `bwfc_<plot id>.glb`, keyed `#<plot id>` in `glbModels.ts`)

| Plot | Club / ground | Model | Tris |
| --- | --- | --- | --- |
| 29439 | Brentwood Town FC — The Arena, Brentwood Centre (Pilgrims Hatch) | full 100 × 64 m pitch, 64 m covered main stand, east-end terrace, four floodlights, clubhouse, scoreboard, rail/boards, car park, trees | 3,272 |
| 99044 | Hornchurch FC — Hornchurch Stadium, Bridge Avenue | 100 × 66 m pitch, 74 m eight-row covered main stand, 68 m opposite terrace, four tall floodlights, clubhouse, scoreboard, rail/boards, car park, trees | 3,404 |
| 104943 | Emerson & Upminster FC — Upminster Hall Playing Fields | recreation ground: two full-size 96 × 60 m pitches with railings and goals, small open shelter, pavilion, four lower floodlights, car park, perimeter trees | 3,716 |
| 38935 | Shenfield Association FC — pitch at St Martin's School | 94 × 60 m pitch with rail and boards, small open shelter, two floodlights, pavilion, scoreboard, car park, trees | 2,108 |
| 103193 | Ongar Town FC — Love Lane old ground | 96 × 60 m pitch, 50 m covered stand, four floodlights, clubhouse, scoreboard, rail, car park, trees | 3,104 |
| 56979 | Romford FC — King George's Playing Fields (the real club shares a ground in Dagenham) | 92 × 60 m pitch, small open shelter, two floodlights, clubhouse, rail, car park, trees | 2,108 |
| 20436 | Harold Hill FC — Kenilworth Avenue pitch | small 70 × 46 m pitch, low open shelter, small pavilion, no floodlights, rail and trees | 788 |
| 19857 | Harold Wood Athletic FC — Harold Wood Park | 94 × 60 m pitch, small open shelter, two floodlights, pavilion, rail, car park, trees | 2,108 |
| 138056 | Forest Glade FC ground | 90 × 58 m pitch, small open shelter, two floodlights, pavilion, rail, car park, trees | 2,108 |

Billericay Town (plot 44465, `btp_44465.glb`), Herongate Athletic playing fields (40382/41510),
and Hutton FC, whose first team plays at Billericay Town's ground, are already covered by the
existing models. Club grounds came from `plotNames.ts` (park plot ids) and the clubs'/league's own
pages as referenced there. Coordinates of the model origins are the park plot centres.

## Sources and guesses

- Park outlines and plot centres: `public/data/tiles/*.json` (Overture/OSM).
- Club grounds and addresses: `src/game/plotNames.ts` comments, football.ts `CLUBS`, club and
  league websites (Brentwood Town: brentwoodtownfc.co.uk, The Arena, Brentwood Centre,
  Doddinghurst Road; Hornchurch FC; Romford; Ongar; Harold Wood etc), OSM `leisure=stadium` and
  `pitch` features for Bratislava, Overture places and mapy.com/OMA.
- **Guesses:** all stands, floodlight heights, pitch orientation, pavilion positions, colours,
  scoreboards and car park sizes are generic impressions, not surveyed. Park plots cut at tile
  edges (Hornchurch, Harold Wood, Romford and the Druhá/FC Petržalka grounds) only gave the
  anchor point and axis; models may extend beyond the tiny park sub-plot into the rest of the
  real ground. Some models overlap adjacent park land, as the Herongate and Billericay models
  already do. No names are lettered on these ground models; they are scene models, not landmarks.
- `#<plot>` entries for Brentwood were added by hand to `glbModels.ts`; Bratislava files are
  registered by `register.py`.
