# Walkthrough interiors: Botanical Garden and Bratislava Zoo

Built in December 2026. The two western landmarks `botanicka` (plot 1053833) and `zoo` (plot
1000620) now keep their exterior models from `west.py` and add enterable cutaway interiors,
following the same pattern as the castle, St Martin's, Reduta and museum and the Caffe 4U.

- Script: `tools/blender/bratislava/west_walkthroughs.py` (extends the exteriors with a glowing
  entrance door, adds nodes `BotanickaInterior` and `ZooInterior`, and exports both meshes).
- Files: `public/models/ba_botanicka.glb`, `public/models/ba_zoo.glb`, compressed with
  **`gltf-transform meshopt` only** (not `optimize`, which would merge/drop the `*Interior` node
  and the `Enter/Exit` material names).
- Camera entries for plots **1053833** and **1000620** in `INTERIOR_VIEWS` (`glbLayer.ts`), with the
  printed build yaw 155.299° for the conservatory and 101.943° for the zoo.
- Test: `bratislava.test.ts` now checks both new models for an `*Interior` node and
  `EnterGlass`/`ExitGlass` materials, alongside the four existing interiors.

## Botanical Garden (plot 1053833)

The exterior is the comb-shaped glasshouse complex from `west.py`. The glowing entrance sits in
the central gable of the south pavilion front; clicking it opens a cutaway of the main
glasshouse hall, 36 m long and 18 m wide, with:

- a central stone-tiled path between gravel beds, low box-edged planting beds full of flowers;
- the glass back wall on a stone plinth with dark green iron mullions, transoms and a glazed
  pitched roof behind the cutaway, with iron trusses and beams;
- a round stone-rimmed pond with blue water, lilies and a small fountain jet in the middle;
- tall potted palms (curved trunks and spreading fronds), broad-leaved banana-like plants, a
  large ficus tree, a cactus corner, flowering beds, hanging baskets and benches;
- six visitors, a sign board at the entrance path, and a glowing exit door at the left end.

The camera view is `{ eye: [0, 27, 11.5], target: [0, -1.5, 3.1], yaw: 155.299, whole: true }`.

## Bratislava Zoo (plot 1000620)

The exterior is the entrance strip with the steel animal gate and ticket house from `west.py`.
The glowing entrance is the ticket-house front door; the walkthrough opens a cutaway visitor
centre, 26 m by 11.2 m, with:

- a warm tiled floor, cream plaster, a deep green lower wall band and timber ceiling beams;
- a ticket desk with counter, glass screens, cash register and a red rope queue, a visitor and a
  child at the desk;
- three turnstiles with lit number boards and a green sign above them, and a green welcome panel
  on the back wall;
- a zoo gift shop along the right wall: shelves of plush animals, mugs and boxes, a display table
  with folded shirts and a guide book; another visitor;
- cut-out animal silhouettes on the back wall (a giraffe, an elephant and a big cat, in dark
  versions of the entrance silhouettes);
- potted trees, two benches, pendant globe lamps and a glowing exit door on the right wall.

The camera view is `{ eye: [0, 20, 9.6], target: [0, -1.2, 2.6], yaw: 101.943, whole: true }`.

## Sources and guesses

- Existing landmark sources (Commons photos, sk/en Wikipedia and zoo.sk) remain behind the
  exterior cards; no new photos are added.
- The interiors are **guessed**: the real Botanical Garden has several separate glasshouses and
  outdoor beds, and the real zoo ticket hall and shop are not open to this survey. The cutaway
  rooms are an impression of a tropical glasshouse (palms, pond, beds, iron-and-glass roof) and of
  a family zoo visitor centre (tickets, turnstiles, gift shop, animal signs), not measured plans.
  Room sizes, arrangement, colours, plant species, shop stock, people and signs are invented for
  the game. The real zoo's ticket house is a low building, so the interior is presented as an
  attached visitor centre rather than claiming to be its literal floor plan.
- The glowing entrance position on the exterior is placed on the existing front door/gable.
