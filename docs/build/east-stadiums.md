# East-district stadiums — Ružinov

Built in December 2026. Football grounds are real grounds whose names end in
`FC` in `src/game/plotNames.ts`, listed in `src/game/leagues.ts`, and belong to
a club in `src/game/football.ts`. The one stadium in the east batch is an ice
rink: it is a landmark with a hand-made model, a photo, a checked story and its
own label, but it is not a football club ground and is not in the leagues.

## Stadiums

| Plot | Name | Use | Place | Model | Tris | Top | Photo |
|------|------|-----|-------|-------|------|-----|-------|
| 1028775 | Zimný štadión Vladimíra Dzurillu | Ice hockey / public skating / curling | Ružinov | `ba_dzurilla.glb` | 983 | 14.35 m | `dzurilla.jpg` |

## Story (checked December 2026)

- **Zimný štadión Vladimíra Dzurillu** — Zimný štadión Vladimíra Dzurillu on
  Ružinovská in Ružinov, by Štrkovec lake, stands where an open ice rink opened
  on 14 December 1940. The present arena opened in 1979 with about 3,500 seats
  and has held the name of Olympic gold-medal goaltender Vladimír Dzurilla
  since 1986. It has been home to HK Ružinov 99, has Slovakia's only curling
  hall, and the statue of Dzurilla stands before it. Sources: Wikipedia
  (Zimný štadión Vladimíra Dzurillu), Ružinov borough and rskruzinov.sk, and
  Aktuality's history of the old stadium. The earlier draft's "Štedrá street"
  and "HC Slovan junior teams" were wrong and have been removed.

The card photo, `dzurilla.jpg`, shows Jozef Barinka's statue of Dzurilla in
front of the stadium: Peter Zelizňák (photo), CC BY-SA 3.0, 9 May 2009,
Wikimedia Commons `File:Bratislava_Ruzinov_Zimny_stadion.jpg` (2592×3888,
scaled to 1280×1920). The hall itself was modelled with reference to the 2011
photo of the stadium by Pavol Frešo, CC BY 2.0, Wikimedia Commons
`File:Zimný_štadión_Vladimíra_Dzurillu_(2011).jpg`.

## Model

`public/models/ba_dzurilla.glb` is drawn by `tools/blender/bratislava/east.py`
(`build_dzurilla()`), with the plot centre at the origin, x east, y north, z
up, and then compressed with `gltf-transform optimize --compress meshopt`.

- **Body** — dark blue-grey panelled hall on the real plot outline (about
  60.5 m across, 87 m long), walls to 10.0 m, with a dark plinth, a darker
  panel band from 2.85 to 4.15 m, a coloured arena stripe, steel fascia band,
  vertical panel seams and coloured event/sponsor panels flanking the entrance.
  The west wall has three high windows.
- **Roof** — a shallow barrel vault across the full length: eight bays by
  eight segments rising from 10.0 m at the eaves to 13.65 m at the ridge, with
  steel ribs on the bay lines, filled end gables and three ridge ventilator
  units taking the height to 14.35 m.
- **East entrance pavilion** — a glazed pavilion projecting 5.2 m from the east
  wall, 22 m wide, with dark mullions and doors, a dark fascia carrying white
  "DZURILLA" lettering and a flat canopy at 7.45–7.82 m.
- **Statue** — an abstract bronze-and-steel hockey player with a stick on a
  dark plinth in the east forecourt, at about (38.8, 20.6) m in the plot's own
  coordinates.

## Guesses

- The roof rise (10.0 m eaves to 13.65 m ridge, vents to 14.35 m), pavilion
  depth and canopy height are estimated from the 2011 photo and satellite
  views; the roof is a smooth barrel vault, not a measured copy of every real
  truss.
- The statue's position in the forecourt, its pose and its relative scale are
  read from the card photo and the map, not surveyed; the real rink has a
  training hall added in 2008–09 that is not part of this plot's outline and is
  not modelled.
- Colours are close matches to the photo and are not sampled; the event panels
  are plain colour blocks without sponsor names.
