# East-district shopping malls and big retail — Nivy, Ružinov, Koliba

Built in December 2026. Each entry below names a real plot, its outline from the
map data, and the model file that represents it. Brands are shown by name and
colour, never by a drawn logo. Models are under about 4,000 triangles, real size
in metres, ground at 0, origin at the middle of the plot.

## Nivy

| Plot | Name | Model | Notes |
|------|------|-------|-------|
| 1021598 | Nivy centrum | `ba_1021598.glb` | Shopping centre, two-level block along Einsteinova, ground at `c` |
| 1021653 | Nivy Tower | `ba_1021653.glb` | 125 m office tower, slender rectangular block |

## Ružinov

| Plot | Name | Model | Notes |
|------|------|-------|-------|
| 1025820 | Polus | `ba_1025820.glb` | Large hypermarket-box mall beside the D2, flat roof, pale cladding |
| 1031729 | R1 centrum | `ba_1031729.glb` | Strip mall with several units, flat roof |
| 1041968 | Kaufland (Avion) | `ba_1041968.glb` | Part of Avion Shopping Park, big blue-grey box |
| 1041965 | H&M (Avion) | `ba_1041965.glb` | Fashion unit beside Kaufland at Avion |
| 1041877 | Hornbach | `ba_1041877.glb` | DIY superstore, long shed front |

## Koliba

No shopping mall stands in Koliba itself; the nearest retail is at Vajnorská /
Nivy. Koliba's plots are mostly homes and small services, drawn by the generic
Slovak house builder.

## Sources

- Plot outlines and heights from the Overture Maps extract (December 2026),
  rebuilt by `tools/osm/tiles.py` into `public/data/bratislava/tiles/`.
- Names checked against the centres' own sites and Overture place names.
- Heights are from the map data where given, otherwise estimated from storeys
  (one office floor ≈ 3.6 m, one mall level ≈ 5 m).

## Guesses

- Mall roof shapes and the exact split of units inside one plot are guessed
  from satellite photos; backs are never seen and are kept simple.
- Nivy Tower's crown and antenna are not modelled.
