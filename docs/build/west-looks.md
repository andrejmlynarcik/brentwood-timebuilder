# West-district looks: how the ordinary buildings differ

Built in December 2026. The three western boroughs added with PR #97 (Karlova Ves, Dúbravka and
Devín) first used the east-district neighbourhood circles, whose western centres were in the wrong
places: Riviéra, Staré Grunty, Botanická záhrada, Patrónka and Kútiky pointed to empty land west of
Dlhé diely. As a result old Karlova Ves flats became estate blocks, the university campus and
Mlynská dolina became estates, and Dúbravka's yellow hipped-roof blocks became plain white panels.
The ordinary buildings of the west now get the look of the architectural area they stand in.

Code: `src/components/game/houses/slovakAreas.ts` (`WEST`, `DLHE_DIELY`, `WEST_QUARTERS`,
`lookAt`), the drawing in `slovak.ts`, `mesh.ts` (`WIN.ribbon`) and `houseLayer.ts`. The tiles are
unchanged; the look is worked out when drawing, so no plot id or tile file changes.

## The western districts, area by area

| Area (quarters) | What stands there | Look |
| --- | --- | --- |
| **Devín** (old village) | Low 1–2 storey family houses, white, cream, ochre and pale pink render, steep red tile roofs, small gardens; a few cottages on Devínska Kobyla | `h` old village house: plain two-light windows, steep gabled or hipped roofs, 94 % red tiles, no flat modern houses |
| **Dúbravka** (Dúbravka estate, Podvornice, Krčace) | 1960s–80s estate: 4–5 storey walk-ups, 6–8 storey yellow/cream blocks with red hipped tile roofs, 9–15 storey insulated panel towers, older family houses, schools and services | `w` walk-ups in a warm Dúbravka palette; `d` warm yellow/cream blocks with balcony rows and red hipped roofs (6–8 floors); `b` tall panel blocks with coloured balconies (9+ floors); `v` family houses; `c` large public buildings |
| **Záluhy** (south-east Dúbravka, new blocks) | Newer 5–14 storey flats and offices with glass balconies beside older family houses; schools and services | `n` new flats with glass balconies for blocks of 4+ floors; `v` family houses; `c` large public buildings; `g` glass offices where the map already marks them |
| **Dlhé diely** (OSM boundary in `DLHE_DIELY`) | 1987–93 panel estate: curved and straight 4–12 storey blocks in pastel yellow, peach, pink, cream and pale green, bands, loggias; houses on the surrounding slopes | `e` panel block with concrete joints, painted floor bands, pastel render and loggias every fourth bay; `k` family houses on the slopes (three fifths tiled, rest modern flat-roofed); `c` large public buildings; `f`/`g` low shops and offices |
| **Old Karlova Ves and Kútiky** | 4–5 storey pale flat-roofed walk-ups with one orange, red, purple or blue accent, balconies and stair panels; 8–19 storey old point towers; villas and family houses on the slopes around Kútiky | `r` flat-roofed walk-ups with pale render and bright balcony rails; `n` tall new flats for 10+ floors; `k` hillside family houses (tiled or modern); `c` large public buildings |
| **Riviéra and Botanická záhrada** | Modern 4–14 storey flats with glass balconies, offices, university buildings, shops, older villas around the gardens | `n` new flats; `k` family houses; `c` large university/public buildings; `g` glass offices from the map; `f` low shops |
| **Staré Grunty, Mlynská dolina and the SAV campus** | 1960s–80s university and research pavilions with continuous ribbon windows and concrete/cream spandrels; newer glass science park; 5–15 storey student halls | `c` campus/institutional slab with continuous ribbon windows, pale concrete/render and vertical glass strips; `n` smaller modern flats; `c` for large residential slabs; `g` where the map already marks a glass office; family houses in Slávičie údolie stay `v` |

These are choices by architectural area, not surveyed façades. The 1980s–90s panel blocks of Dlhé
diely, old Karlova Ves walk-ups and Dúbravka's hipped-roof blocks are visibly different from
Petržalka's grey panels or Ružinov's flat white blocks, so they got looks of their own (`e`, `r`
and `d`). Dúbravka and Dlhé diely are both panel estates, but the first mixes flat towers and warm
hipped-roof blocks while the second is pastel loggia panels; the two therefore keep separate looks.

## How the west is recognised

`WEST` holds simplified outlines of the three boroughs (Overture `division_area` localadmins,
simplified to about 60 m; 147 points in all). Only a building inside them gets a western look;
the Old Town, Kramáre, Patrónka and the embankments east of Karlova Ves keep their old looks.
Inside the three boroughs, `DLHE_DIELY` (OSM boundary) is tested first, then the nearest of the real
neighbourhood centres (`WEST_QUARTERS`, from OSM quarters):

- Devín `16.985, 48.1745`;
- old Karlova Ves and Kútiky `17.0505, 48.1615`;
- Staré Grunty/Mlynská dolina `17.068, 48.1585`;
- Riviéra `17.063, 48.1498`;
- Botanická záhrada `17.073, 48.1463`;
- Dúbravka `17.036, 48.1885`;
- Záluhy `17.045, 48.181`.

The old village centres at Trnávka and Prievoz in the east stay their separate `village` quarter;
Devín has its own `devin` quarter so its old houses can use `h`.

`lookAt` assigns:

- `h` to family houses in Devín; `k` to family houses in old Karlova Ves/Kútiky and on the slopes
  of Dlhé diely; `v` to the family houses of Dúbravka, Záluhy and the old east villages;
- `r` to 4–9 storey flats in old Karlova Ves/Kútiky, `n` to 10+ storey flats there;
- `e` to every 4+ storey residential block of Dlhé diely;
- `d` to 6–8 storey Dúbravka blocks, `w` to 4–5 storey walk-ups and `b` to 9+ storey towers;
- `n` to 4+ storey flats in Riviéra, Botanická záhrada and Záluhy;
- `c` to large civic and generic buildings (three or more floors, 700 m² or more, or 350 m² or
  more on the campus) of the west, and to large campus residential slabs;
- `g` where the map's own letter already says glass office; `f` stays for low shops and small
  plain buildings; `p`, `t`, `o`, `m` keep the map's letters.

## Sources

Reference pictures were used only to judge architecture, colours and roof types.

- Mapillary street photos (CC BY-SA 4.0), fetched for this audit in December 2026:
  - Devín, 29 July 2025, `hajty` (old village houses, red tile roofs, white/ochre/pink walls);
  - Dúbravka by Pekníkova/Bilíkova, 15 July 2018, `karolb` and nearby 2025 photos: yellow/cream
    8–9 storey blocks with red hipped tile roofs, 4-storey yellow walk-ups, white/green flat
    towers behind, cropped sports ground;
  - Dlhé diely around Karloveská/Majerníkova, 11 September 2018, `netron`: pastel panel blocks,
    loggias, orange and yellow bands, curved white blocks;
  - old Karlova Ves around Karloveská/Námestie sv. Františka, 9 February 2017 (`brano`) and 15 May
    2025 (`jose1711`): white/grey 4–5 storey flat-roofed blocks with orange, purple and red
    stair/balcony panels;
  - university campus Staré Grunty / Mlynská dolina, 6 April and 11 May 2017 (`michalp`): white and
    grey horizontal slab pavilions, glass strips, car parks;
  - Devín, Kútiky, Dúbravka, Záluhy and Patrónka from other 2016–2025 contributors as a cross-check.
  No Mapillary image is saved in the repo; they are references only.
- Esri World Imagery satellite views (reference only, saved outside the repo) of Dúbravka,
  Karlova Ves and Devín at zoom 16–17: roof colours of the Dúbravka blocks (red hipped roofs beside
  white flat roofs), the curved rows of Dlhé diely, the dense red-roofed village of Devín and the
  green university campus.
- Overture Maps building classes, heights and outlines (December 2026 extract); OSM/Nominatim
  quarter centres and boundaries for Dlhé diely and the three boroughs.
- No Google Street View imagery was used for this change.

## Guesses

- Borough and neighbourhood boundaries are simplified; Dlhé diely uses the OSM administrative
  boundary, the other quarters use real centres and nearest distance. Buildings right on a border
  may get a neighbouring look.
- The split of Dúbravka blocks by height (4–5 walk-up `w`, 6–8 hipped `d`, 9+ tower `b`) is an
  impression from Mapillary and satellite, not a survey of every block. Some 6–8 storey Dúbravka
  blocks are flat-roofed in reality and are drawn with a hipped roof; some 9-storey blocks are
  hipped and drawn flat. Dúbravka's low walk-ups near Bilíkova are yellow like the `d` blocks.
- Colours, window rhythm, balcony shares, roof tile shading and the share of gabled versus hipped
  roofs in Devín and on the slopes are picked from the area palettes, not per house.
- The `n` new-flat look (pale render, glass balconies, brown/grey/green accents) is shared by
  Riviéra, Botanická záhrada, Záluhy and the taller old Karlova Ves blocks.
- `c` institutional slabs share one concrete/cream palette with ribbon windows across campus,
  research, school and public buildings; real façades vary.
- The ribbon-window shader is a simplification of real window bands (one glazed strip with
  mullions per floor, no individual opening lights).
- The `g` glass office letter from `tools/osm/slovak.py` is kept where present, even in the west;
  small low shops keep plain `f`.

## Tests

`slovakAreas.test.ts` checks the western looks (Devín `h`, Dúbravka `d`/`b`/`w`, Dlhé diely `e`,
Karlova Ves `r`/`n`, Riviéra `n`, campus `c`, buildings just outside the west untouched) and
builds one mesh of each new look, checking roofs, heights and under 300 triangles. The old east
tests are unchanged.
