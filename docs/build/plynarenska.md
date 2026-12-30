# The remaining buildings along Plynárenská street

Built in December 2026. The buildings along Plynárenská in Ružinov (between
Košická and Mlynské nivy) that had no model after the Mlynské nivy quarter
batch (PR #78). Drawn by `tools/blender/bratislava/plynarenska.py` from the
real plot outlines and heights in `public/data/bratislava/tiles`; models are
`public/models/ba_<plot id>.glb`, keyed `#<plot id>` in `models.ts`, and are
not landmarks of their own.

## Models (14)

| Key | Plot | Map name / kind | Top (m) | Look |
|-----|------|-----------------|---------|------|
| tower_a | 1026769 | home p | 36.3 | pale residential tower, glass windows, glass-railed balconies on every third bay |
| tower_b | 1026781 | home p | 45.3 | the same, taller |
| tower_c | 1026812 | home p | 46.8 | the same, taller |
| tower_d | 1026408 | home p | 26.8 | single residential tower, balconies on every second bay |
| block_a | 1026758 | home f | 18.7 | grey-panel apartment block, balconies |
| house_a | 1026767 | home f | 19.4 | pale town house, balconies on every third bay |
| house_b | 1026764 | home v | 13.4 | smaller pale house |
| house_c | 1026760 | home v | 7.4 | small pale house with a few balconies |
| office_3pollis | 1026763 | 3pollis, generic f | 7.4 | small pale office with blue-glass windows in a frame grid |
| parking | 1026759 | Parkovací dom Plynárenská, generic f | 10.4 | pale parking house: three open dark parking bands with slab edges and columns, glazed stair core, navy "P" board, roof units |
| hall | 1026776 | generic f | 4.4 | low grey panelled hall with glazed bays and a flat roof |
| shop_old | 1026397 | shop f | 4.4 | low old shop building, grey panels, windows |
| shed_a | 1026403 | generic f | 4.4 | low pale outbuilding, windows |
| shed_b | 1026396 | home v | 4.4 | low pale outbuilding, windows |

Triangle counts: 174 - 5,109 (the tallest towers).

## Sources and guesses

- Outlines, heights and names: `public/data/bratislava/tiles` (Overture Maps);
  OpenStreetMap confirms the street, the parking house name and the plots.
- Only the parking house has a custom facade; all the others use the game's
  residential (`homes`) and frame-grid (`grid`) builders with their own
  colours, bay widths and balcony rhythms. The three towers are treated as
  pale residential towers with balconies on every third bay (storey 3.2 m,
  4.2 m ground floor) - their real facades, balcony patterns and whether
  some are panel blocks repainted, were not checked against photos.
- The low hall 1026776 is drawn with the big-box builder (grey panels, glazed
  bays, flat roof); its real use (garage / storage) is not known from the data.
- The transformer stations and the smallest sheds (1026398, 1026401, 1026405,
  1026407, 1026395) were left to the generic code.
