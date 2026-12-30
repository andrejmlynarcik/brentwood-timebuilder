# Schools, nurseries and university buildings of the west

Built in December 2026. The 100 educational buildings of Karlova Ves, Dúbravka and Devín now have
their own detailed GLB models instead of the generic look: 24 nurseries (materské školy and
kindergartens), 46 primary, secondary, special and basic-art schools, 22 low university/research
pavilions and student halls, and 8 university towers. They are drawn by
`tools/blender/bratislava/west_schools.py`, which reads the real plot outline and height from
`public/data/bratislava/tiles/` (the same outlines the game uses) and `WEST` in that script is the
complete list of plot ids, names and styles.

Files are `public/models/ba_<plot id>.glb`, compressed with
`gltf-transform optimize --compress meshopt`; `register.py` writes them into
`src/game/bratislava/models.ts` (1,143 models after this change, +100).

## What is built

- **Devín (2):** Materská škola Kremeľská 36 (`1043271`) and the private ZŠ a MŠ Devín on
  Kremeľská 2 (`1043643`). No public primary school exists in Devín; the older school age children
  attend schools in Karlova Ves.
- **Dúbravka nurseries (11):** Cabanova (`1046041`), Pri kríži (`1047402`), Ožvoldíkova
  (`1047438`), Galbavého (`1048441`), Ušiakova (`1048611`), Sekurisova (`1048741`), Fedákova
  (`1047508`), Damborského (`1050127`), Bazovského 4 (`1050205`), Švantnerova (`1048195`) and the
  church nursery of Gianny Berettovej Mollovej (`1050296`).
- **Dúbravka schools (17):** British International School (`1048526` and its annex `1048525`),
  Gymnázium Bilíkova (`1050314` and the adjacent school building `1050313`), Súkromná ZŠ
  Wonderschool (`1050307`), ZŠ Nejedlého (`1048717`), ZŠ Pri kríži (`1047412`), SPŠ
  elektrotechnická Karola Adlera (`1047417`), Spojená škola Dolinského (`1046848`), ZŠ Sokolíkova
  (`1048152`), ZŠ Beňovského (`1051703` and the unnamed school annex `1051710`), Pedagogická a
  sociálna akadémia (`1051707`), Združená stredná škola potravinárska (`1051729`), Spojená škola
  Bagarova (`1050248`), Konzervatórium Alkana and ZUŠ Eugena Suchoňa (`1050246`), and Plavecká
  akadémia (`1050073`).
- **Karlova Ves nurseries (12):** Majerníkova (`1049275`), Ľ. Fullu (`1050795`), Adámiho
  (`1052073`), Pod Rovnicami (`1052444`), Ladislava Sáru (`1052235`), Kolískova (`1051960`),
  Centrum HAPPY (`1050978`), Suchohradská (`1051199` and the second pavilion `1051203`), Borská
  (`1051224` and main `1051238`) and the private MŠ Pohodička on Staré Grunty (`1053237`).
- **Karlova Ves schools and art schools (28):** Spojená škola sv. Františka z Assisi (`1049322`,
  `1051241`, and its building `1051237`), Gymnázium a ZŠ ESPRIT (`1049362`) and CENADA annex
  (`1049360`), ZŠ Alexandra Dubčeka (`1050887`), ZŠ Karloveská 61 (`1049554`), ZUŠ Jozefa Kresánka
  (`1049589` in Kútiky, main `1052947`, annexes `1052933`, `1052937`, `1052940`, `1052941`,
  `1052944`), Gymnázium Ladislava Sáru (`1052244` and annex `1052233`), Spojená škola Tilgnerova
  (`1052319`) with its Fadruszova branch (`1052289`), Paneurópska súkromná ZŠ (the building also
  used by Súkromné gymnázium FELIX, `1051567`), Škola umeleckého priemyslu Josefa Vydru
  (`1053543`), Súkromná SOŠ veterinárna (`1053500` and `1052808`), Spojená škola Svrčia (`1053775`),
  Spojená škola Mokrohájska (`1053551`, `1054256`, `1054264`) and Spojená škola Dúbravská cesta
  (`1000926` and the neighbouring school block `1000900`).
- **Comenius University and Slovak University of Technology (30 including student halls):** STU FEI Blocks A–E
  (`1053888`, `1053896`, `1053890`, `1053897`, `1053889`), its low pavilions (`1053892`–`1053895`,
  `1053884`) and FIIT (`1053877`); UK Faculty of Mathematics, Physics and Informatics (`1053875`)
  and the PriF UK pavilions G, B1, B2, CH1, CH2 and their auly (`1053785`, `1053790`, `1053804`,
  `1053816`, `1053831`, `1053789`, `1053815`); the University Science Park (`1053840` and
  `1053838`), university sport centre (`1053732`), nano-technology institute (`1053866`) and
  nuclear technology centre (`1053868`); student halls Ľudovíta Štúra (`1053392` and tower
  `1053380`), Manželské internáty (`1053367`), Átriové domky (`1054007`), Družba (`1053787`) and the
  unnamed hall `1053795`.

The `WEST` table in `west_schools.py` has each plot's exact name, kind (`nursery`, `school`,
`campus` or `tower`), palette, height and floor overrides; blank names mark annexes and buildings
of a site whose main block carries the name.

## How the models look

All are built on the real plot outline from the map (simplified only for the very large FMFI and
Átriové domky complexes and for irregular outlines with more than 36 corners, to stay below 4,000
triangles). Every model has:

- walls with a plinth, cornice/parapet, trims, colour bands and coloured end or stair piers;
- repeated windows with white frames, blue-grey glass, vertical mullions, transoms and sills;
  campus and tower buildings use one continuous ribbon strip per floor (the new `WIN.ribbon` code in
  `mesh.ts`/`houseLayer.ts`), schools use individual windows, nurseries large classroom windows;
- a real entrance on the longest wall: steps and landing, framed glass double doors, a coloured
  canopy on two posts, and the name in letters over it where a name is set;
- flat roofs with a rim, roof vents/plant units, and a stair/lift accent on the front;
- 100–3,933 triangles each (largest: Spojená škola Svrčia 3,933, Tilgnerova 3,870; all under
  4,000). Nursery heights are kept at 1–2 storeys (4.2–6.2 m) because the map's fallback height for
  many kindergartens was the height of a neighbouring tower block (9–26 m).

Styles and palettes (`PALETTES` in the script):

- **Nurseries:** low flat-roofed pavilions, warm cream/yellow walls with orange, teal or blue
  panels, large white-framed windows, brick-red plinth and a coloured entrance canopy (three
  palettes: warm, mint, blue).
- **Dúbravka schools:** warm cream/yellow or pastel plaster with coloured vertical piers, floor
  bands and window surrounds; modern private schools (British International School, ESPRIT,
  Paneurópska, ŠUP Vydru) use pale grey/white walls with wider glazing and wood/terracotta or blue
  accents.
- **Karlova Ves schools:** mostly white/grey plaster with terracotta, blue or ochre accents, with
  pastel or cream variants.
- **Campus and research buildings:** pale concrete/render (`campus_white`, `campus_cream`,
  `campus_grey`) with continuous horizontal ribbon glass, narrow vertical fins, plinths and flat
  roofs; the modern science park/FIIT use the lighter `campus_modern` glass palette.
- **University towers and halls:** pale white, blue-grey or warm render with ribbon windows,
  spandrel bands, vertical stair strips, roof units and (Družba) balcony bands; 9–15 storeys for
  the STU blocks and the two tall halls, 5–6 storeys for the lower halls.

## Sources

- **Outlines, heights and building classes:** Overture Maps December 2026 extract (the same wide
  extract used for the west boroughs) and `public/data/bratislava/tiles/`; OSM `amenity=school`,
  `kindergarten`, `college`, `university` and `building=school` ways/nodes in the three boroughs,
  fetched December 2026, cross-checked with the Overture `class`/`subtype` (`school`,
  `kindergarten`, `university`, `college`, `dormitory`, `education`, `campus`).
- **Completeness checks:** the official lists of
  [Karlova Ves schools](https://www.karlovaves.sk/skolstvo/zakladne-stredne-a-specialne-skoly/),
  the Dúbravka borough primary schools (ZŠ Beňovského, Nejedlého, Pri kríži, Sokolíkova) and
  nurseries, the City of Bratislava school list, `skoladevin.sk` and `devin.sk`, and school
  websites for the veterinary school and other private schools. Checked December 2026.
- **Visual references (not saved in the repo):** Mapillary street photos around the major sites
  (campus pavilions and Mlyny dormitories, 6 April/11 May 2017 by `michalp`; old Karlova Ves and
  Kútiky, 2017–2018 and 2025; Dúbravka around Bilíkova/Pekníkova 2018–2025; Devín 2025),
  Esri World Imagery satellite views of the three boroughs for footprint/roof/basic layout
  (reference only), and the school websites for colours and names. No Mapillary or satellite
  picture is copied into the repository. No Google Street View imagery was used.

## Guesses and what is left out

- **Colours, window rhythm, balconies, roofs, signs and exact heights are stylised by kind and
  palette, not surveyed building by building.** The footprint, position and general height come
  from the map. Many Overture heights for kindergartens were neighbour fallbacks and were replaced
  with 1–2 storey heights; university hall heights follow the map except where a floor count was
  needed.
- The entrance, canopy, stair strip and school name are placed on the longest wall of each model;
  the real entrance may face another street.
- Names are short ASCII forms for the Blender font (`MATERSKA SKOLA ...`, `FMFI UK`, `STU BLOK A`);
  Slovak diacritics are in the game map and in this note, not on the model lettering.
- Annexes and unnamed school buildings on a site share the palette of their main block; where the
  map names a building only by an address or does not name it (`1050313`, `1051710`, `1051237`,
  `1052233`, `1054256`, `1054264`, `1000900`), the model carries no invented name.
- Buildings included although they are not classic schools: university institutes and student
  halls, the university sport centre, nuclear technology centre, Plavecká akadémia, and the
  veterinary school buildings. Research institutes of the Slovak Academy of Sciences that are not
  teaching buildings keep the generic `c` campus look rather than a GLB.
- Left out as non-school buildings or too small to be a school: the driving school office
  (Autoškola Harmi, plot 1048606, 42 m²), the 46 m² house at 1051566 used only as the OSM address
  point of Gymnázium FELIX (the school is in the Paneurópska building, 1051567), tiny sheds and
  garages, and private nurseries that occupy flats inside ordinary apartment blocks rather than
  having a school building of their own. The parish library of the Slovak Academy of Sciences
  (Ústredná knižnica SAV, 1054162) is a library, not a school or university building.
- The Slovak school names in the council services list still do not count as council-recognised
  English names (existing limitation in `GAME_RULES.md` §15).

## Rebuild

```sh
"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" --background \
  --python tools/blender/bratislava/west_schools.py -- <raw folder> [plot ids...]
# for each raw glb:
bun x @gltf-transform/cli optimize <raw>/ba_<id>.glb public/models/ba_<id>.glb --compress meshopt
python tools/blender/bratislava/register.py
```

Then rebuild what has to stand clear of models in Bratislava (`CITY=bratislava`):
`lamps.ts`, `hidden.ts`, `forecourts.ts`, `carparks.ts`.

Tests: `src/game/bratislava/bratislava.test.ts` has a new check that every named school, nursery
or university building in the three western boroughs has a GLB model (`#<plot id>`), in addition to
the Petržalka schools test.
