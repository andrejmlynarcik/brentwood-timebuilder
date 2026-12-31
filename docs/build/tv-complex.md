# Slovak Television, the Kamzík tower and its neighbours, the Passenger Port, the Government Office and Slovak flags

Built in December 2026.

## Slovak Television complex (Mlynská dolina, Karlova Ves)

`tools/blender/bratislava/stv.py` builds six buildings of the STV/RTVS areal on their real tile
outlines, using the `west_schools.py` campus builder plus a custom high-rise:

| Plot | Model | What it is | Tris |
| --- | --- | --- | --- |
| 1053950 | `ba_1053950.glb` | low production building, 4 floors, about 14 m, 96 × 174 m outline; modern pale grey/glass ribbon facade, entrance and **"SLOVENSKA TELEVIZIA"** sign | 2,750 |
| 1053932 | `ba_1053932.glb` | 4-storey low base plus the **107.5 m, 28-storey programme tower (BTP)** with pale concrete slab, blue glazing strips, white corner piers, **STV** letters, roof plant and short antenna mast (top 130.6 m) | 2,485 |
| 1053931 | `ba_1053931.glb` | long low areal building, campus ribbon windows | 1,227 |
| 1053921 | `ba_1053921.glb` | low areal building, cream campus palette | 498 |
| 1053953 | `ba_1053953.glb` | low areal building, grey campus palette | 898 |
| 1053941 | `ba_1053941.glb` | small areal building | 696 |

Sources: Overture building outlines/classes (office/commercial, 4 floors for 1053950; 28 floors
for 1053932); sk.wikipedia *Budova tvorby programu RTVS* / *Budova Slovenskej televízie* and
register-architektury.sk (complex begun 1965/1968, first stage 1970, programme tower added 1975,
107.5 m, 28 floors); STVR history page. Satellite view of the areal used for orientation only.
Guesses: the BTP slab is placed centrally inside the large low base footprint; exact slab size,
window grid, colours, antenna height above the 107.5 m roof and the low buildings' entrance side
are not surveyed. The other TV areal buildings are given simple campus palettes.

## Kamzík television tower (landmark `kamzik`, plot 1054591)

`tools/blender/bratislava/kamzik.py` draws the 194 m tower, top 194 m:

- pale 12-sided concrete/glass plinth and lobby with a warm glazed entrance;
- four pale steel box-section legs in a square/diamond plan, following a waisted profile from
  the base through a ring of beams and crossed braces up to the pod, with trim and diagonal
  lattice members;
- **the shaft is enclosed, not hollow**: inside the four outer legs a faceted drum is fully clad
  in alternating dark and blue glass panels, with eight dark iron ribs per segment, iron
  collars at every floor and three warm glazed landing-light strips; the glass/iron skin runs
  from the base (7 m) through the pod and up to the 152 m upper platform;
- the glazed restaurant/observation pod around 61–84 m: stacked tapering glass drums (blue and
  dark glass), white floor slabs, 12 vertical white mullions per ring, a warm glazed restaurant
  strip at about 70 m and a roof canopy;
- upper iron/glass drum and maintenance platforms, then a red-and-white steel mast, white
  antenna panels and a top spike and red beacon reaching 194 m.

Triangle count: 6,836 (a landmark, above the ordinary 4,000 guide because of the glass-and-iron
shaft, external lattice and pod). The tower was redrawn again on 31 December 2026 so the shaft
is covered by glass and iron as Andrej asked, instead of reading as hollow.

Sources: sk.wikipedia *Televízna veža na Kamzíku* and bratislavaregion.travel / komarch.sk
(built 1967–1975, 194 m, highest building in Bratislava, hill 433 m, restaurant and viewing floor
at about 70 m, authors Stanislav Májek, Jakub Tomašák, D. Ferenčík and Juraj Kozák, square concrete
core, steel lattice structure); Wikimedia Commons photo `File:Bratislava - Fernsehturm (b).JPG`
by **C.Stadler/Bwag, CC BY-SA 4.0**, saved at 800 px as `src/assets/places/bratislava/kamzik.jpg`
and credited in `photos.ts`; aliases in `extra_names.json`.
Guesses: the number of ring beams, exact leg profile, pod diameter, glass band positions and
mast segments are simplified from the photo; the tower is anchored at the real plot centre
(1054591, 194 m per Overture; the tile height 180 m was not used).

### Buildings around the tower

`kamzik.py` also draws **23 nearby buildings** keyed `#<plot id>` on their real tile outlines:
the technical and visitor buildings of the Kamzík complex within about 350 m, including the
large white/glass building 1054590 (modern campus look), 1054536/1054537/1054534/1054589/
1054592/1054593/1054594/1054595/1054596/1054597 (grey/white technical blocks and dark flat kiosk),
1054598/1054600/1054601/1054603/1054535/1054538/1054606/1054607/1054610/1054611 (small pitched
wood/plaster houses, kiosks and buffets), the larger 1054599 block and **Centrum ekovýchovy**
(1054605), plus kiosks named **Bufet u Krka** (1054610) and **Bufet Kamzík** (1054611).
Tiny shelters under 25 m² and the tower plot itself are excluded. Palettes are guessed from
their use; the small houses/kiosks get pitched red or dark roofs.

## Passenger Port (Osobný prístav, plot 1010812)

`tools/blender/bratislava/pristav.py`: two-storey pale modernist terminal on the real 57 × 19 m
outline by Fajnorovo nábrežie, with blue glazing, pale pilasters, flat roof, entrance and
**"OSOBNY PRISTAV"** sign; 987 triangles. Sources: Overture/tile name *Osobný prístav*; vtedy.sk
(1968 two-storey passenger terminal by Hungarian planners EM-31), lod.sk and sk.wikipedia
*Prístav Bratislava*. Guesses: colours, window grid, entrance side and sign; the real building's
redevelopment is not modelled.

## Government Office and Parliament; Slovak national flag

- **Government Office of the Slovak Republic** (Úrad vlády SR, plot 1011373, Námestie slobody):
  `tools/blender/bratislava/government.py` builds a three-storey pale stone administrative block
  on the real irregular outline (56 × 121 m), with windows, plinth, entrance, roof plant,
  **"URAD VLADY SLOVENSKEJ REPUBLIKY"** lettering and a roof mast carrying the Slovak flag; 3,240
  triangles. Guesses: façade rhythm, colour and entrance side; the outline and height
  come from the map.
- **Parliament** (plot 1006073): the existing landmark model `ba_parliament.glb` was rebuilt from
  `landmarks.py` with the corrected flag.
- **Flag:** the flags on Parliament and on the Presidential Palace (Grassalkovich Palace) were
  horizontal white–blue–red tricolours without the coat of arms, which read as the Russian flag.
  `slovak_flag()` in `landmarks.py` (and the copy in `government.py`) now draws the **Slovak
  national flag**: white, blue and red stripes with the red shield, white border, white double
  cross on three blue hills at the hoist, on both faces of each flag. The Parliament and
  President models were rebuilt and compressed again (2,583 and 8,600 triangles).
