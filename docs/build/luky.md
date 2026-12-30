# The round church in Lúky, its neighbours, and public transport stops everywhere

Built in December 2026.

## Church of Our Lady of Sorrows, Lúky (landmark `kostolluky`, plot 1010138)

The plot is the civic building at 17.111533, 48.09913, next to the Lidl at Lúky juh (plot 1010131,
17.110906, 48.099044) in Petržalka. Overture places name the church there *Farský kostol
Sedembolestnej Panny Márie* and the parish house *Fara Lúky*.

Sources (checked December 2026):

- `faraluky.sk/o-farnosti`: the parish was established on 15 September 2001; the new parish church
  was consecrated on 22 December 2001.
- `zamilujsadoslovenska.sk` and `luky.ba.oma.sk`: Roman Catholic parish church with a central
  layout, architect Klement Trizuljak, capacity 528, address Námestie Jána Pavla II 1.
- `postoj.sk` interview with Klement Trizuljak (author of several churches including Lúky).
- Wikimedia Commons `File:Kostol Sedembolestnej Panny Márie Petržalka 1.jpg` and `..._2.jpg` by
  Wizzard, Public domain (the first also shows Lidl next door). The photo is saved at 800 px as
  `src/assets/places/bratislava/kostolluky.jpg` and credited in `photos.ts`; aliases are in
  `extra_names.json`.
- Esri World Imagery satellite view of the corner (reference only).

`kostolluky()` in `tools/blender/bratislava/luky.py` (1,416 triangles, top 25 m with the cross)
draws on the real plot outline, centred on the church with the entrance turned towards Lidl:

- paved forecourt on the plot outline;
- round nave 10.2 m in radius with pale mint render, grey plinth and white eave ring, 12 slanting
  white V-buttresses round the wall and 12 tall amber-glass slits between them;
- dark brown faceted umbrella roof in four rings with 12 lighter rib strips and four groups of
  glass roof lights;
- tall cream bell tower rising from the rear of the roof, with amber slit windows, white bands, a
  stepped open crown of four rising fins and a gold cross;
- entrance porch facing Lidl with dark canopy, white posts and lintel, glass doors and three steps;
- low cream pastoral wing on one side with a dark flat roof and amber windows; three young trees
  and planters on the forecourt.

Guessed: the tower's exact position and height (25 m with cross in the model), the roof rings and
rib count, the number of buttresses, the side wing, the porch and the trees; the real church stands
on its plot as surveyed by Overture, and the satellite view shows a similar round dark roof with a
pale tower.

## Surrounding buildings (same script)

| Plot | Key | Model | Tris |
| --- | --- | --- | --- |
| 1010204 | `luky_pavilion` | low public building north-east of the church: 3.7 m grey panel walls with white seams, a high ribbon of windows, glazed entrance lobby, flat roof with rim and five roof units | 1,072 |
| 1010104 | `luky_shops` | long two-storey shop and office block west of Lidl: cream walls, glazed shops with red/green/navy/brown awnings along the main front, upper windows, flat roof with units | 1,068 |
| 1010087 | `luky_block` | three-storey pale block west of the shops: bands of windows, white floor bands and piers, glazed stair tower at one end, flat roof with solar panels | 874 |
| 1010120 | `luky_lekaren` | Dr. Max pharmacy kiosk between Lidl and the church: white pavilion, glass walls, red fascia with the red name "Dr. Max", flat roof | 211 |
| 1010125 | `citypark_a` | CityPark Petržalka A apartment building: pale render, ground floor base, rows of windows, glass-railed balconies, flat roof | 884 |
| 1010124 | `citypark_b` | CityPark Petržalka B apartment building, lower, same look | 564 |

All are keyed `#<plot id>`, built from the real Overture outlines and heights, compressed with
`gltf-transform optimize --compress meshopt` and registered (1,043 models; the old model of
1010204 was replaced by the new pavilion, and the attitude of others around them was not changed).
Lidl Lúky (1010131, Lidl shed from `groceries.py`) and Pub Pod Papučou (1010136) already had models
and stay as they were. Guessed: all façade colours, window rhythms, roof details and the Dr. Max
sign lettering; 1010204, 1010104 and 1010087 have no names in the map data, so they carry no
invented shop names.

## One generic public transport stop for every city

`buildStop()` in `src/components/game/vehicleModels.ts` builds the single sample used everywhere:
a 2.7 m long glass shelter with a dark flat roof, four steel posts, a timber bench, a navy route
board, a bin, and a tall stop pole carrying a blue sign and a white timetable case (paint is tinted
blue for every copy). It is about 3.3 m tall and 3.2 m across with the pole. `streetLayer.ts` adds
it once as the instanced model `stop` with room for every stop in `BUS_STOPS` and calls
`showStops()` when the traffic graph starts, when the view stops moving and when land changes.
Every stop of every bus, trolleybus and tram line is drawn on shown land near the view:

- Bratislava (DPB buses, trolleybuses and trams): **739 stops** on 45 lines after the west districts
  were added (including the west lines 20–35, 43, 45, 63, 129 and 192);
- Brentwood: **1,174 stops** on 54 bus lines, in Brentwood and all its towns.

Each shelter is turned along the nearest road or tram track (from `roadsNear` on the traffic graph,
within 25 m); duplicates at the same spot (two platform codes of one stop) are shown once. The old
Brentwood stick poles and sign boxes in the `street-fixed` extrusion layer were removed so every
city uses the same 3D shelter model; the stop-name labels of Brentwood stay as they were. This
follows GAME_RULES.md §6: one sample copied over, for every city and district, including Petržalka.

Guessed: shelter design, size, colours and the blue sign; no city has bespoke stop furniture.
A unit test in `src/components/game/vehicleModels.test.ts` checks the stop model's parts and size.
