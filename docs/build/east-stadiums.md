# East-district stadiums — Ružinov and Nové Mesto

Built in December 2026. Football grounds are real grounds whose names end in
`FC` in `src/game/plotNames.ts`, listed in `src/game/leagues.ts`, and belong to
a club in `src/game/football.ts`. The two stadiums in the east batch are ice
rinks: they are landmarks with a hand-made model, a photo, a checked story and
their own label, but they are not football club grounds and are not in the
leagues.

## Stadiums

| Plot | Name | Use | Place | Model | Tris | Top | Photo |
|------|------|-----|-------|-------|------|-----|-------|
| 1028775 | Zimný štadión Vladimíra Dzurillu | Ice hockey / public skating / curling | Ružinov | `ba_dzurilla.glb` | 1,100 | 14.35 m | `dzurilla.jpg` |
| 1025046 | Zimný štadión Ondreja Nepelu | Ice hockey / public skating / figure skating | Nové Mesto | `ba_nepela.glb` | 1,765 | 22.6 m | `nepela.jpg` |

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

The card photo, `nepela.jpg`, is the arena viewed from the Odbojárov corner:
Milan Csaplár, CC BY-SA 4.0, 7 May 2019, Wikimedia Commons
`File:Ondrej_nepela_arena_2019_1.jpg` (3861×2354, scaled to 1200×731). It shows
the faceted white-framed south-west entrance and the blue reflective-glass
curtain wall along Trnavská cesta, with no roof sign (a temporary "Slovnaft"
sign from 2014 is not modelled).

## Story (checked December 2026)

- **Zimný štadión Ondreja Nepelu** — Zimný štadión Ondreja Nepelu on Odbojárov
  in Nové Mesto began in December 1940 as Bratislava's first public artificial
  ice rink. Almost entirely rebuilt between 2009 and 2011 for the IIHF World
  Championship, it holds 10,055 spectators and is the home arena of HC Slovan
  Bratislava. It has been named since 1995 after Ondrej Nepela, the 1972
  Olympic figure-skating champion. Sources: sk.wikipedia.org
  (Zimný štadión Ondreja Nepelu), en.wikipedia.org (Ondrej Nepela Arena),
  bratislava.sk.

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
- **Statue** — Jozef Barinka's steel sculpture as in the card photo: a blade
  that curls up from its foot to a long thin tip, on a dark plinth in the east forecourt, at about (38.8, 20.6) m in the plot's own
  coordinates.

`public/models/ba_nepela.glb` is drawn by `tools/blender/bratislava/east.py`
(`build_nepela()`), with the plot centre at the origin, x east, y north, z up,
and then compressed with `gltf-transform optimize --compress meshopt`.

- **Body** — dark reflective-glass curtain wall on the real 18-point rotated
  plot outline (about 120 × 87 m), walls to 20.2 m, flat roof with a light
  coping to 20.75 m, dark plinth and two horizontal steel fascia bands.
- **Roof** — flat grey roof with a parapet, four large air-handling units with
  vents and caps, a row of glazed rooflights and small extract vents, taking
  the top to about 22.6 m.
- **South-east (Trnavská cesta) front** — long glazed curtain wall with white
  mullions, lit shopfront glazing below, a dark band and red fascia above it,
  dark vertical fins between the glass bays, a dark canopy and double doors; the far end toward the north-east is grey metal-clad with square
  windows and a red ground-floor strip.
- **South-west (Odbojárov) entrance front** — double-height glass curtain wall
  behind a white frame of two rows of tilted panes with a broken middle line
  and lower edge, slanting red planes below it towards the Trnavská corner, a
  dark canopy and a dark sign band with "ZIMNÝ ŠTADIÓN ONDREJA NEPELU";
  poster/event panels behind the glass.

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

- Nepela's height (20.2 m walls, 20.75 m roof, plant to 22.6 m) is a visual
  estimate from the 2019 photo and satellite views; the Overture plot height
  (13.4 m) understates the rebuilt roof, and no measured facade elevation was
  found. The faceted white entrance frame, the red base wedges and the lettering
  are idealised from the card photo rather than surveyed. The adjacent practice hall ("Malá hala", plot
  1025071) is not modelled and is left to the generic building rule.
