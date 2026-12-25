# Toby Carvery Brentwood ("The Artichoke"), Ingrave Road, Brentwood

Model: `public/models/tobycarvery.glb` (meshopt-compressed, about 891 KB). Built
by `tools/blender/build_tobycarvery.py` in Blender 5.1 with the shared
`lowpoly.py` helpers, exported as GLB and run through `gltf-transform optimize
--compress meshopt --join false --palette false --simplify false --instance
false` (glTF-Transform 4.5.1). `--join false` keeps the two root nodes separate:
`TobyCarvery` (the exterior) and `TobyCarveryInterior` (the cutaway interior);
`--palette false` and `--instance false` keep the per-material names and the two
single meshes intact. Materials used for interaction are picked by name in
`src/components/game/glbLayer.ts`: `TBY_EnterGlow` / `TBY_EnterGlass` on the
porch entrance doors and `TBY_ExitGlow` / `TBY_ExitGlass` on the interior lobby
doorway. All other materials are prefixed `TBY_`.

## Reference

The following were used as modelling reference only and are not redistributed;
no photo credit is registered.

- Current Google Street View imagery of Ingrave Road (the road frontage, the
  projecting porch and the two-storey mock-Tudor block, the totem sign at the
  corner) and of the side lane and rear car park (cream rear walls, service
  door, shutter, louvres, wheelie bins, the dark brown metal-clad store with
  roof railings, the tall lamp/CCTV pole and the brown boundary fence).
- Google satellite imagery of the site, registered on the plot corners and
  rotated to the building's long axis, for the roof plan and massing.
- Photographs of the interior of Toby Carvery Brentwood / The Artichoke
  (TripAdvisor guest photos, Alamy stock photos of the restaurant) and Toby
  Carvery brand press/include photographs of the carvery deck, bar and dining
  rooms.
- OpenStreetMap way 199417991 (name "Toby Carvery Brentwood") supplied the
  centroid and mapped tags; the game's plot 597 polygon (OSM height 9 m) is the
  footprint.

Signs carry simple block-stroke lettering: "TOBY / CARVERY" on the red box
sign above the porch and on the totem, "HOME OF THE ROAST" on the porch gable
and the fence banner, "THANK YOU / FOR VISITING" on the totem's lower panel,
"CAR PARK" on a small post sign at the lane entrance and "TOBY CARVERY" on the
lobby header. No logos, photographs or textures are used.

## What the reference shows and the model follows

- Plot 597 is a 33.6 m x 17.8 m rectangle running ENE from the Ingrave Road
  frontage (t = -8.9) to the car park behind (t = +8.9). The model is built in
  a local frame rotated 22.34 degrees anticlockwise from east (+s along the
  long axis, +t toward the car park) and placed at the OSM centroid
  (51.618882, 0.308739) with the frame written into the mesh.
- Front (road) wing: long single-storey cream-rendered range on a grey plinth
  with a grey hipped slate roof and deep eaves. Four projecting bay windows
  with olive-taupe surrounds, pilasters, panelled bases and white multi-pane
  casements with pale curtains, plus a smaller window near the east end; two
  windows and a downpipe on the west gable.
- Rear range: taller cream-rendered block behind the west wing with a dark
  hipped roof and a pale rectangular roof light on the front slope, a grey
  roller shutter, louvre grille and small high windows on the car-park side,
  and windows and a downpipe on the lane side.
- Kitchen and annex: low white flat-roofed blocks between the rear range and
  the east block, with grey roof-mounted condensers, a flue stack and a duct
  run; on the car-park side a service door with bulkhead lamp, louvres and
  small windows.
- East end: two-storey mock-Tudor block with cream roughcast between brown
  timber studs and corner braces, a bressummer rail and wall plate, dark brown
  hipped tile roof, a tall cream chimney stack with two pots, and white uPVC
  windows (some with taupe ground-floor surrounds). Projecting gabled entrance
  porch with timber posts, bargeboards, gable studs, a hanging lantern, a red
  "TOBY CARVERY / HOME OF THE ROAST" sign box above and the clickable entrance
  doors in the porch.
- Frontage: paved terrace with dark grey picket fence and posts (gap at the
  porch), red "HOME OF THE ROAST / TOBY CARVERY" banner on the fence, three
  dark-wood picnic tables with white and red parasols in front of the east
  block, hanging baskets on brackets, and the red-and-white "TOBY CARVERY"
  totem sign with round disc logo and "THANK YOU FOR VISITING" panel at the
  east corner. A small "CAR PARK" post sign stands at the lane entrance.
- Rear yard: brown board fence and slatted gate, red and green wheelie bins
  against the rear wall, the dark brown metal-clad store with ribbed door
  strips and roof railings, and the tall grey lamp/CCTV pole with bracket arm,
  lamp head and camera.

## Interior (cutaway, shown when the entrance is clicked)

The `TobyCarveryInterior` node is a cutaway of the ground floor in the same
frame, seen from an elevated camera on the road side (front and east walls cut
low, rear and west walls kept full height):

- Entrance lobby: tiled floor with brass inlay lines, coir mat, host desk with
  a little brass lamp and reservation book, low burgundy screens with dark wood
  caps and brass-ball newel posts, and the clickable exit doorway with orange
  portal frame and blue glazed leaves built into the cut frontage.
- West and central dining room: oak plank floor, dark wood pedestal tables set
  for one with a flower vase, red upholstered chairs, and cushioned window
  banquettes in the four bays.
- East dining room: red carpet with gold border lines and diamond motifs, dark
  wood tables with red chairs, and a long buttoned banquette along the rear
  wall. Both dining rooms have burgundy walls with cream dado panelling, dado
  rail, skirting and cornice, framed landscape/still-life pictures, brass wall
  lights and brass arm chandeliers with candle bulbs.
- Carvery servery along the rear wall of the west wing: cream-tiled splashback
  with brown borders, red-brown panelled back counter and customer counter
  with cream stone top, a raised steel hot deck, carving boards with
  roast beef, turkey and glazed gammon joints and fanned slices, trays of
  carrots, peas, cabbage, stuffing, cauliflower cheese, roast potatoes, red
  cabbage and creamed potato, a tray of Yorkshire puddings, steel jug, gravy
  urn, stacks of plates, a narrow glass sneeze guard, a brass gantry with
  copper heat-lamp shades, hanging copper pans, a plate rail, and three blank
  chalk menu boards ("ROASTS", "VEGETABLES", "PUDDINGS") above.
- Fireplace between bar and servery: projecting brick chimney breast with a
  stone hearth, cast-iron stove with glowing door and flue, log basket with
  embers and flame, mantel beam with candlesticks and a mantel clock, and a
  framed landscape above.
- Bar at the west end: mirrored back-bar with three shelves of coloured
  bottles and two small lamps, curved cornice with brass medallion, dark wood
  panelled front counter with brass foot rail, beer tap fonts, bar mats and
  glasses, overhead glass rack and copper pendant lamps, and five red-cushioned
  brass stools.
- Service door and wall clock on the step wall between the servery and the east
  room, a tiled service apron along the carvery queue, and east-room windows
  implied by the cut bays.

## Footprint and guesses

- Footprint: game plot 597, OSM way 199417991, used unchanged; all exterior
  parts stay inside the plot rectangle. The satellite roof plan gives the
  relative positions of the front wing, rear range, kitchen blocks, east block
  and roof light; totem, banner, parasol, table and bin positions are read
  from Street View and pulled slightly inside the plot boundary so the model
  fits.
- Entrance/exit portals: the porch doors (s 5.5-7.7, t -8.3) are the clickable
  exterior entrance with the orange portal frame and blue glass; the lobby's
  framed doorway at the front of the cutaway (s 5.9-8.0, t -7.2) is the
  clickable exit. Both also accept a click within a finger-sized radius
  (24 CSS px) of the portal centre so they stay easy to hit at map zoom, and
  the interior view hides map labels and pins, widens the lens on narrow
  screens and leaves with Esc or the Leave button.
- Interior layout: the building's uses are mapped from the public floor plan
  and photos only at a general level. The lobby with host desk, the carvery
  servery with its brass gantry and copper lamps, the brick fireplace with
  stove, the bar with back-bar bottles and stools, the burgundy paintwork with
  cream dado, the patterned red carpet in the east room and the table/chair
  style follow the Brentwood interior photos and Toby Carvery brand
  photographs; exact bay counts, table positions, picture subjects, menu board
  text lines and the servery's item-by-item arrangement are estimates fitted
  to the footprint and the fixed interior camera.
- Roof plant counts, louvre positions, chimney pots, fence picket spacing,
  picnic table and parasol placement, and the totem and banner dimensions are
  simplified low-poly readings of the photographs. No external models,
  textures or photo credit are used.
