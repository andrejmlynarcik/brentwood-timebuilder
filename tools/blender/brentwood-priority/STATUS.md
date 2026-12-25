# Brentwood priority buildings: finished

23 models: the Rising Sun, Wilsons Corner (with The Brentwood Kitchen), the chapel ruin, and 20 High Street buildings the game has no outline for. `manifest.json` lists them; each has a `bp_<id>-sources.md`; pictures are in `previews/` (`sheet.png` shows all, `overview.png` shows them in place from above, without the pub).

## Priority buildings

- **Rising Sun pub** (`bp_612.glb`, key `#612`): built on the game's outline, as asked. That outline is slightly wrong: the Ongar Road side is 2 to 2.5 m too far out and the north-west side about 1 m too far out. Closer outline, measured from LIDAR (about 1 m accuracy): `[[0.300619,51.625159],[0.30074,51.625105],[0.300876,51.625199],[0.300775,51.625265]]`. The pub is white-rendered, not red brick. The free-standing sign by the road is not included.
- **The Brentwood Kitchen** (`bp_new_tbk.glb`, key null): the game has no plot here, so the outline is new. It covers the whole Wilsons Corner building with the clock tower. The street canopy reaches 2.3 m past the outline.
- **Chapel of St Thomas à Becket** (`bp_chapel.glb`, key `chapel`): the real ruin with its true outline. It lies 7 to 10 m west of the game's present 12 x 12 m box, so the box must be replaced, not just filled. No gravestones can be seen in the photos, so none were added.

## High Street gaps

New buildings, all with key null:

| Gap | Models |
|---|---|
| North 0.295025 to 0.295784 | `bp_new_8` Pair of houses behind the trees |
| North 0.297168 to 0.29729 | `bp_new_9` 143-149 High Street |
| South 0.297864 to 0.298423 | `bp_new_10` Taste of India and Balti House and Hart Street; `bp_new_11` New Lemongrass and Roosters Piri Piri |
| North 0.29894 to 0.299062 | `bp_new_7` Garden of Eden, Mr Shish and Midpoint Café Bistro |
| South 0.300902 to 0.30123 | `bp_new_12` Saint Francis Hospice shop; `bp_new_13` Las Tapas and Gadget Guru; `bp_new_14` Whittakers and Creatures Great & Small |
| North 0.302169 to 0.302531 | `bp_new_4` Timpson, former bike shop and Claire's Nails; `bp_new_5` Heart of Gold and Yorkshire Building Society; `bp_new_6` Former Edinburgh Woollen Mill |
| South 0.302179 to 0.302899 | `bp_new_15` Playroom building; `bp_new_16` Holland & Barrett and Bonds; `bp_new_17` Starbucks, Boots Hearingcare and British Heart Foundation |
| North 0.303638 to 0.305081 | `bp_new_1` Health Heart and Miracles Café block; `bp_new_2` Re:loved and Leila brasserie; `bp_new_3` Home Fix Store |
| South 0.303967 to 0.304085, and just east | `bp_new_20` Toni & Guy, Vision Express and The Bowl and Moores Place; `bp_new_19` Khoya and dental practice |
| South 0.304356 to 0.304551 | `bp_new_18` The Dairyman |

**No building** (left empty):

- North 0.29287 to 0.294559: trees, hedge and car park.
- North 0.295025 to 0.295784: mostly trees and a drive; only the pair of houses at its start (`bp_new_8`).
- North 0.297651 to 0.297771: Weald Road junction.
- North 0.30536 to 0.305611: open paved space with plane trees.
- South 0.293155 to 0.294002: trees and the Halcyon Place junction; the new flats already have an outline.
- South 0.296325 to 0.297502: fenced empty site.
- South 0.302179 to 0.302899: partly the chapel's open ground.
- South 0.303967 to 0.304085: partly a lane.
- South 0.305372 to 0.305533: trees in front of plot 641.

## Good to know

- New outlines were drawn from LIDAR and an aerial view and are accurate to about 1 m. None overlaps a game outline.
- Rear walls are mostly guessed. No open photo was used for the 20 High Street buildings: their fronts follow Google Street View, used only for looking. No Google image is in this folder.
- `bp_new_1` is newer than the LIDAR survey, so its height is judged from its storeys.
- Small sheds behind the shops are not modelled. The single-storey Kodak Express strip beside plot 631 is partly inside that plot's outline, so it was left out.
- Credits needed: Environment Agency LIDAR (OGL v3.0), OpenStreetMap contributors (ODbL), and the photo credits in `manifest.json`.

## Checks

All passed on the final files (`check.py`, `check_open.py`):

- Under 5000 triangles each; the largest is the chapel with 3100.
- Ground at 0, height and position as in `manifest.json`.
- At most 1.6 m past the outline and 0.3 m short of it. The clock tower block was allowed 2.45 m because of its street canopy.
- No holes in roofs or floors.
- Notes and picture present for every model; I looked at every front, and at the backs during the build.

Not tested: loading them in the game itself.
