# Ongar Road remaining buildings, Brentwood (east section)

17 hand-made models in `public/models/og3_<plotid>.glb` (meshopt-compressed, 9-24 KB each),
built by `tools/blender/ongar3/build_ongar3.py` with the shared `rf_core.py` / `rw2_core.py`
house helpers on the game plots in `public/data/brentwood.json` (plot ids are the 0-based
indices). They model every remaining building with a frontage on Ongar Road between the
Doddinghurst Road junction and the High Street end.

## Reference

Google Street View imagery (viewed January 2027) from points along Ongar Road, and Google
satellite roof views (viewed January 2027), were used as modelling references only and are not
redistributed; no photo credit is registered.

## Buildings

- **1726-1729 Ongar Road** - four 1930s buff-brick semi-detached houses, arranged as two pairs:
  two-storey canted bay windows, arched cream porch surrounds, white casement windows, brown
  hipped tile roofs with chimneys, rear single-storey extensions and tarmac side drives.
- **1693 Brentwood Lock & Safe Co ltd** - single-storey white-rendered workshop under a brown
  tiled roof, long dark-framed shop windows, dark glazed door, orange "CALL OUT" signs, black
  plinth, rear yard and low boundary wall.
- **1694-1701 Ongar Road** - eight two-storey cottages: 1694 is a wider pebbledash end house;
  1695 a cream rendered end cottage; 1696 white render with an arched porch; 1697 red brick;
  1698 stock brick; 1699 cream render; 1700 red brick; 1701 cream render with an arched porch.
  Slate roofs, brick chimney stacks, sash/casement windows and small porches follow the Street
  View terrace.
- **574 Endways Court** - two-storey brown-brick residential court with a cream rendered end
  section, hipped slate roof, white windows, four doors with slab canopies, chimneys, and a
  paved frontage with boundary wall.
- **770 Pinney Talfourd Solicitors, 78 Ongar Road** - two-storey flat-roofed office block with
  ivory/grey walls, blue-glazed ribbon windows, entrance canopy and name lettering, roof
  lights and plant boxes.
- **771 Ongar Road** - long two-storey flat-roofed commercial/industrial building: light-grey
  walls, rows of industrial windows, loading shutters, two rows of flat-roof skylights, roof
  plant and the dark pavement hoarding seen in Street View.
- **769 Ongar Road Fish Bar (193 Ongar Road)** - two-storey white-painted brick fish bar:
  navy fascia with "Ongar Road Fish Bar" lettering, white-framed shop windows, blue/yellow
  menu posters, dark glazed door, projecting FISH BAR sign, white sash windows, slate roof
  and brick chimney.

## Guesses and simplifications

- Plot outlines are the game plots (OSM); unnamed plots keep their blank names and are keyed
  `#<plot>` in `src/game/glbModels.ts`.
- Rear elevations, exact rear extensions, boundary walls and interior yard layouts are
  simplified; where Street View showed a hoarding (771) the building behind it follows the
  satellite roof plan. Position of doors/windows on the cottage row follows the visible
  frontages, with minor variation where bays/porches are hidden by parked cars or hedges.
