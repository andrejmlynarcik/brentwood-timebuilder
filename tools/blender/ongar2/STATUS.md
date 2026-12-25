# Chipping Ongar, second pass

Finished 25 Dec 2026. 26 models made on the game's own outlines, for buildings that OpenStreetMap lacks or that the first pass left out.

- Rebuild: `bash run.sh og2_ ongar2`, then `python write_notes.py`, then `check.py` (see its first line).
- Files: `og2_<plot>.glb`, `og2_<plot>-sources.md`, `manifest.json`, `previews/`, `ongar2.blend`.
- 12 models have open photos. The other 14 use Street View only (viewed, not saved into this folder); their manifest `credit` is null.

## Outline does not match, or building not seen

- 100758 (M P Architects LLP): the land is behind a developer's hoarding and may have been cleared. The model is a plain guess. Best left out until someone checks.
- 100778 (off Carters Yard): hidden by trees from every view. The model is a plain guess.
- 100769: 4 x 8 m, beside the Sainsbury's entrance. Probably a trolley shelter, not a shop. Modelled as an open shelter; not seen clearly.
- 100767, 100772, 100771, 103112, 103145: seen only partly, over walls or between buildings.

## Names in the game that look wrong

- 100700 "Ongar Bakery": the outline holds a pub (the Cock Tavern) and two shops, a florist and one with a blue "Tech Planet" sign. No bakery seen.
- 103108 "The Cheesemonger": the signs seen are a bed shop and Top Nails.
- 103111 "Ongar Jazz Club": a pair of houses.
- 103124 "Everyday": brown-brick building with covered windows and no sign.
- 103129 "Carly Kent": the sign on the main shop is a hospice charity shop. The row holds several shops.
- 102995 "Vanity Rose", 103125 "The Green Room", 103128 "The Mogul Restaurant": each outline covers several buildings, and these signs were not seen.
- 100771 "Ongar Telephone Exchange", 100762, 100767, 100772, 100773, 100775, 103112, 103116, 103145: marked as shops, but they are not shops.

## Overlap with OpenStreetMap

100751, 100758, 100762 and 100771 stand where OpenStreetMap has ways that the first pass left out (offices and the telephone exchange). They were not modelled in `ongar\`, so nothing is doubled.
