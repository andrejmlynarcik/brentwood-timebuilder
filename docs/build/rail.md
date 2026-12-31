# Bratislava's main railway station and its stations and depots

Built on 31 December 2026. `tools/blender/bratislava/rail.py` draws Bratislava hlavná stanica,
its station restaurant and annex, the other station buildings on the map, and the tram/rail
depots and workshops. Files are `public/models/ba_<plot>.glb`, registered by `register.py`
under `#<plot id>`; the main station is the existing landmark `station` (`ba_station.glb`).

## Stations (11 plots)

| Plot | Model / name | Top | Notes |
|---|---|---|---|
| 1009670 | **BRATISLAVA HLAVNA STANICA** (`ba_station.glb`, landmark `station`) | 7.8 m | cream historic station hall on its real outline, window bays, glazed central entrance portal with canopy, **clock disc** and name board, hipped red tile roof; replaces the old landmark file |
| 1009669 | **RESTAURACIA HLAVNA STANICA** | 6.4 m | low cream station restaurant with windows, entrance and tile roof |
| 1009689 | annex | 9.4 m | cream station annex with glazed entrance |
| 1005562 | **BRATISLAVA PETRZALKA** | 5.9 m | white station building, tile roof |
| 1027692 | **BRATISLAVA NOVE MESTO** | 6.8 m | cream station with clock disc |
| 1020612 | **BRATISLAVA FILIALKA** | 4.0 m | small old cream station house |
| 1055857 | **BRATISLAVA PREDMESTIE** | 9.6 m | white station with clock disc and name |
| 1056001 | **BRATISLAVA VINOHRADY** | 6.8 m | cream station house |
| 1064013 | **BRATISLAVA LAMAC** | 6.8 m | white station house |
| 1054303 / 1054305 | Železná studienka | 2.6 m | small cream platform shelters (the two mapped stop buildings) |

`Bratislava-Rača` lies just beyond the map's top tile (48.2091 N, north of the 48.2085 N grid
edge), so it has no plot and no model. `Chipping Ongar station` (the Epping Ongar heritage
station in the UK) **is already on the Brentwood map** as landmark `ongarstation`, plot 100859,
with model `og_139733329.glb` and its photo/credit/story; it is not duplicated here.

## Depots and workshops (21 plots)

- **Vozovňa Krasňany** tram depot (`1069111`, 15,934 m², 7.4 m) — a long brick/cream vehicle
  shed with **"VOZOVNA KRASNANY"**, plus the small dispatch building `1069103`
  **"VYPRAVNA ELEKTRICIEK"**.
- **Ústredné dielne električiek** tram workshops, Vajnory (`1032323`, 11,985 m²; `1032320`) —
  long grey workshop shed with **"USTREDNE DIELNE ELEKTRICIEK"** and the small workshop.
- **Depo Bratislava východ** (`1074597`, `1074612`, `1074368`, `1074556`, `1074553`) — the two
  named tiny depot sheds plus three workshop/storage sheds around the yard, **"DEPO BRATISLAVA
  VYCHOD"**.
- **Vozovňa Petržalka** (`1013686`, `1013691`) — two tram depot sheds, **"VOZOVNA PETRZALKA"**.
- **Depo Kopčany** (`1003246`, `1003259`, `1003247`, `1003249`, `1003256`, `1003258`,
  `1003252`) — the seven sheds of the Kopčany depot yard, **"DEPO KOPCANY"** on the largest.
- **Rušňové depo Bratislava hl.** (`1019425`, `1020036`) — two grey railway workshop sheds near
  the main station tracks, **"RUSNOVE DEPO"**.
- **Depo Petržalského metra** (`1007508`) — the low shed at the unfinished metro depot,
  **"DEPO PETRZALSKEHO METRA"**.

Depot sheds use the panelled big-box/industrial `shed()` builder with grey or brick walls,
dark blue/red fascias, glazing and roof plant; very small outbuildings get a flat-roofed hut.

## Sources and guesses

- Station and depot names/coordinates: Overture building class `train_station`, Overture
  places (`Bratislava hlavná stanica`, `Bratislava-Petržalka`, `Bratislava-Nové Mesto`,
  `Filiálka`, `predmestie`, `Vinohrady`, `Lamač`, `Železná studienka`, `Vozovňa Krasňany`,
  `Ústredné dielne električiek`, `Depo Bratislava východ`, `Vozovňa Petržalka`, `Depo Kopčany`,
  `Rušňové depo Bratislava hl.`, `Depo Petržalského metra`) and tile names.
- **Guesses:** station and depot styles are typical historic station/campus sheds with tile
  roofs/clock discs or panelled industrial walls, not photo surveys. The exact depot shed
  functions, which nearby generic buildings belong to Depo Bratislava východ/Vozovňa Petržalka/
  Rušňové depo (chosen from the nearest large plots to the mapped place points), window
  rhythm, colours and sign sides are guessed. Small platform shelters at Železná studienka are
  treated as tiny flat-roofed huts. The actual rail vehicles and tracks are not part of these
  models (tracks are drawn by the game's rail layer).
