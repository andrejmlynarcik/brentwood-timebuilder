# Sainsbury's superstore, 51 William Hunter Way, Brentwood

Model: `public/models/sainsburys.glb` (meshopt-compressed, about 553 KB). Built
by `tools/blender/build_sainsburys.py` in Blender with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress
meshopt --join false` (glTF-Transform 4.5.1). The `--join false` flag keeps the
two root nodes separate: `Sainsburys` (the exterior) and `SainsburysInterior`
(the cutaway interior). Materials used for interaction are picked by name in
`src/components/game/glbLayer.ts`: `SAI_EnterGlow` / `SAI_EnterGlass` on the
exterior entrance portal and `SAI_ExitGlow` / `SAI_ExitGlass` on the lobby exit
portal.

## Reference

The following were used as modelling reference only and are not redistributed;
no photo credit is registered.

- Portakabin case-study photographs of the first-floor extension over the
  customer entrance: the south-east corner from William Hunter Way, the
  entrance lobby, the upper concourse and the cafe interior.
- Essex Live's preview photographs of the Argos store inside the superstore.
- Annotated Google satellite crops of the store (south-east corner, east half,
  whole roof) and the adjacent customer car park.
- Current Google Street View imagery of the William Hunter Way frontage (the
  single-storey brick range, shop windows, grey roof, car-park deck behind).
- OpenStreetMap way 147247984 (name "Sainsbury's", building height 7.4 m
  recorded) supplied the plot outline, centroid and the mapped entrance nodes
  on the east side; the model uses the game's plot 192 polygon as the footprint.

All lettering and logos are omitted for a later signage pass: the fascia panels
and the orange bands on the white corner block are blank brand-coloured panels
(no store or cafe lettering), the Argos fascia is a blank red panel, the poster
and menu boards are blank, and the notice panels on the frontage are blank.

## What the reference shows and the model follows

- Plot 192 fills the whole store complex. The model is built in a local frame
  rotated 30 degrees anticlockwise from east (so +s runs along the long axis of
  the store, +t runs into its depth) and placed at the OSM centroid
  (51.622266, 0.302556) with the frame written into the mesh.
- South frontage (William Hunter Way): a low red-brick strip range with a white
  fascia band, grey-framed shop windows with sills and piers between, customer
  doors and blank notice panels, under a grey mono-pitch roof. Above and behind
  it stands the tall red-brick main sales hall with high windows, two long pale
  roof-light strips with steel glazing bars, roof plant and a pipe run.
- East hall: white north-light ridges with pale north-light strips running
  along the store, over a long brick east elevation with small high square
  windows, a concrete eaves band, downpipes, a blank blue sign panel and a
  roller door.
- South-east corner: red-brick ground floor with the glazed entrance under a
  ribbed white canopy; above it the white-clad first-floor block (cafe, lobby
  and storage) with wrapping ribbon glazing in grey frames, white panel seams,
  a deep parapet coping and blank orange fascia panels on the south and east
  faces. To the left of the entrance are the blue store-entrance canopy and the
  fenced trolley bay with rows of orange and blue trolleys.
- North-east: the grey concrete car-park deck block with dark opening slots,
  columns, parapet coping and low grey roof ridges, plus a stair/lift tower at
  its south-east corner.
- North-west: white bulk-store wing with brick base, grey roof and vents, and
  a loading canopy on steel posts over roller doors in the service yard, with
  bins and a small tank.
- Over the east hall: an octagonal lantern with glazed drum and shallow cap.
- On the forecourt: the glass bus shelter with curved blue roof, steel posts,
  bench and blank name board, plus steel bollards along the footway.

## Interior (cutaway, shown when the entrance is clicked)

The `SainsburysInterior` node is a cutaway in the same frame, viewed from a
fixed elevated camera looking north-west across the store:

- Main sales floor: cream tiled floor with grey circulation band, aisles of
  white shelving stocked with colourful product blocks and blank orange
  end-cap promo boards, fresh produce tables along the west wall and islands,
  a bakery counter with blank menu board, the long chilled wall with blue
  fascia, glass doors and freezer chests, four checkouts and four self-service
  tills, the customer service desk and low gondolas in the east sales floor.
- Argos concession: teal walls, red fascia panel on the glass partition, grey
  carpet, white square columns with bright light panels, white display tables
  of small boxed stock, wall shelving and a collection counter.
- Entrance lobby: grey tiled floor with pale inlay lines, rows of nested orange
  and blue trolleys in steel bays, hanging tube lights, the orange gradient
  welcome wall on the west side with a blank poster, a white-and-glass
  partition under the staircase, and the bright portal to the outside.
- Stair up to the raised cafe: grey steps with glass balustrades and steel
  handrail, arriving at the tiled concourse beside the cafe.
- Cafe: wood floor, wood-slat north wall with warm accent panels and blank
  cafe posters, red booths with pendant lights, yellow and red chairs around
  square tables, blue lockers, a pool table and a foosball table, the servery
  with display case, coffee machine and blank menu boards, glazed balustrade
  on the east side, orange gradient wall at the west end of the concourse, and
  an exposed oval galvanised duct on hangers.

## Footprint and guesses

- Footprint: game plot 192, OSM way 147247984, used unchanged for the shell.
- Entrance/exit portals: the glazed entrance under the ribbed canopy (s 35-42,
  t -43) is the clickable exterior entrance with the orange portal frame and
  blue glass; the lobby's framed doorway at the front of the cutaway (s 35-42,
  t -42.5) is the clickable exit. Both also accept a click within a finger-sized
  radius (24 CSS px) of the portal centre so they stay easy to hit at map zoom,
  and the interior view hides map labels and pins, widens the lens on narrow
  screens and leaves with Esc or the Leave button.
- Interior layout: the sales floor, checkouts, chilled wall, produce and
  bakery are typical of a superstore of this size and are not individually
  photographed; the Argos concession follows the preview photos and its mapped
  position; the lobby and cafe follow the Portakabin case-study photos. The
  staircase, fixture positions, proportions and the raised cafe slab are
  estimates fitted to the building's massing and the game's interior camera.
- The cafe's supporting block, service wall and blank menu boards are
  simplified cutaway devices so the raised floor reads from the fixed camera.
- Roof detail (plant counts, vents, skylight lengths and the lantern's exact
  footprint) is read from the satellite crop and simplified to low-poly boxes.
- The bus shelter position in front of the store and the bollard spacing are
  estimated from Street View; no external models or textures are used.
