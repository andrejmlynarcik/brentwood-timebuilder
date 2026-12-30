# Caffe 4U on Obchodná 42 (plot 1011146)

Built in December 2026 by `tools/blender/bratislava/caffe4u.py`. The plot is the long, narrow
Old Town wing that Overture names "Caffe4U" (tile `9_15.json`, centroid 17.110808, 48.147453,
area about 300 m², 42.4 m long, 5.5–10.2 m wide). It replaces the generic Old Town model
`ba_1011146.glb` with a dedicated exterior and the first enterable cafe interior in Bratislava.

The model is compressed with `gltf-transform meshopt IN OUT` (not `optimize`), because the interior
node `Caffe4UInterior` and the `BA_EnterGlow` / `BA_EnterGlass` / `BAI_ExitGlow` / `BAI_ExitGlass`
material names must survive. Entering it uses `1011146` in `INTERIOR_VIEWS` of
`src/components/game/glbLayer.ts`: eye [0.5, 17.5, 9.2], target [0.5, -0.8, 2.15], yaw -55.77°,
`whole: true`. It is not a landmark: the plot keeps the tile name "Caffe4U" (search already lists it)
and no freely licensed photo of the cafe itself was found for a landmark card.

## What it shows

### Exterior (3,795 triangles, 14.85 m to the chimney pots)

- Real plot outline, three storeys (eaves 10.7 m), warm cream plaster "Wall", white pilaster/sill
  trim, terracotta hipped roof following the wedge outline (straight-skeleton cut at 13.35 m,
  hipped in terracotta with a tile-coloured top), three brick chimneys with caps and pots, three
  dormers on the courtyard slope, gutters.
- Courtyard (+v) side, pale blue-grey ground floor ("Wall2") with six bays divided by white
  pilasters: five wood-framed cafe windows, the glowing entrance door (bay four from the south end),
  small canopy, dark fascia board with "CAFFE 4U · KAVIAREŇ A PRAŽIAREŇ" in white Blender lettering.
- Three bistro terrace sets along the courtyard side (round wooden table on a black pedestal, two
  folding chairs with red seat and back pads), one terracotta parasol, two wooden planters with
  green shrubs.
- Obchodná street end (-u): shop window, door, dark board "CAFFE 4U" and "KÁVA · PRAŽIAREŇ ·
  COFFEE TO GO" below it.
- Back (-v) and south-east (+u) ends: plaster, wood-framed ground-floor windows and two storeys of
  framed upper windows with sills and lintels, string courses and cornices everywhere.

### Interior ("Caffe4UInterior", 5,831 triangles)

A 23 x 7.4 x 4.35 m cutaway of the room (the courtyard side and front half of the ceiling are cut
away for the camera):

- Beige square floor tiles, dark skirting, dark grey back wall behind the bar and grey damask-like
  wallpaper ("Paper" with dark diamond motifs in a grid) behind the seating and on the south end
  wall; a white soffit over the back half with a wooden edge beam.
- Long reddish-brown wooden bar (front counter with three routed grooves and a brass foot rail, back
  counter, three shelves). On the counter: six coffee bags, a glass pastry case with five cakes, a
  till with screen, a three-group steel espresso machine with cups on top and steam wand, a grinder
  with bean hopper, two siphon brewers. On the shelves: rows of coffee bags (white, black, kraft,
  red) and white cups; three black menu boards with chalk lines.
- A red electric drum roaster in the front left corner: base cabinet, steel drum with brass ring and
  dark glass face, inverted brass hopper, exhaust pipe to the soffit, round cooling tray with
  coffee and stirrer arms, control panel with two lamps and a chalk plate.
- Grey upholstered banquette along the wallpapered wall under a large black-framed mirror (with pale
  reflections), seven red and charcoal cushions, two seated guests.
- Three round wooden tables along the banquette and three in the middle, each with a cup and saucer
  (some with a black menu card), and nine grey shell chairs with wooden legs. A barista behind the
  bar and one guest standing at it.
- Five globe pendant lamps with warm globes on brass holders; a large wood-framed window with pale
  courtyard light and two potted plants on its sill; a tall plant in a white pot and a black A-frame
  chalkboard near the roaster; the glowing `ExitGlass`/`ExitGlow` door on the left end wall.

## Sources (all viewed December 2026, reference only; none saved in the repo)

- Caffe4U's own site: `caffe4u.sk/o-nas` and `caffe4u.sk/kontakt` (opened 2014 as the first cafe
  and roastery on Obchodná; coffee roasted on site on electric roasters; the cafe at Obchodná 42;
  the street-side pin 17.1112891, 48.1473931 comes from its contact page).
- Šálka kávy review of Caffe4U, 5 May 2019, `salkakavy.sk/caffe4u` and its seven photos:
  the entrance in a passage off Obchodná under a hanging sign; the courtyard terrace with pale
  blue-grey walls, wooden-framed cafe windows, red-cushioned folding chairs, terracotta parasol
  and a black A-frame "Caffe4U / Coffee to go" board; the interior with the reddish wooden bar,
  espresso machine, grinder, siphon, pastry case, coffee bags, black menu boards, white globe
  pendant lights, beige floor tiles, grey shell chairs with wooden legs on round wooden tables,
  big wood-framed windows, dark grey walls and grey damask wallpaper, grey banquette with red and
  dark cushions, large black-framed mirror, plants on the windowsill, and the black spiral-bound
  menu booklet.
- Esri World Imagery satellite view of the block round Obchodná 42 (reference only, not saved):
  shows the long diagonal wing on the plot, its terracotta roof and the courtyard on its north-east
  side.
- Plot outline, name "Caffe4U", height 13.4 m: Overture data in `public/data/bratislava/tiles/9_15.json`.

## Guesses and changes

- The interior is a compact 23 m cutaway although the wing is 42 m long: the review calls the cafe
  small and cosy, so only part of the wing is used for the room; the rest would be back rooms.
  The room is drawn as one open space with the front half of the ceiling cut away, as with the other
  enterable interiors in Bratislava.
- Exact dimensions, furniture arrangement, number of tables and chairs, shelf stock, the roaster's
  model, the wallpapered motif pattern, floor tile size and the reflected shapes in the mirror are
  guessed from the photos and the review. The cafe is a roastery, so a drum roaster was added at the
  front left; the review's photos do not show where the real roaster stands.
- The courtyard terrace, bistro sets, parasol, planters, the street-end shop window and the
  "KÁVA · PRAŽIAREŇ · COFFEE TO GO" line are modelled from the review's terrace photo and the
  cafe's street presence; the exact bay of the glowing door and the sign wording on the courtyard
  fascia ("CAFFE 4U · KAVIAREŇ A PRAŽIAREŇ") are our arrangement.
- The wing's real roof shape, dormers, chimneys and courtyard facade could only be inferred from the
  satellite footprint and the courtyard photo; the upper storeys follow the usual Old Town look of
  cream plaster, white trim and terracotta tiles.
