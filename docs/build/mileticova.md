# Trhovisko Miletičova (Open Market Miletičova)

Built in December 2026. The roofed open-air market on Miletičova in Ružinov,
Bratislava's largest open-air market (locals call it Miletička). It is a
landmark with its own model, card photo and checked story.

- **Plot:** 1024717, the roofed hall (OSM `building=roof`, map kind `small`,
  4,363 m²), at the south-centre of the market area between Miletičova and
  Košická.
- **Model:** `public/models/ba_mileticova.glb`, 2,861 raw triangles, top 5.79 m,
  registered as `mileticova` in `models.ts`. Drawn by `build_mileticova()` in
  `tools/blender/bratislava/east.py` from the plot's real outline.
- **Photo:** `src/assets/places/bratislava/mileticova.jpg` by FrantisekKorbel,
  CC BY-SA 4.0, 19 July 2017, via Wikimedia Commons (File:Trhovisko
  Miletičova Bratislava.jpg), credited in `photos.ts`.
- **Search:** "Trhovisko Miletičova" plus the aliases "Open Market Miletičova",
  "Miletička", "Miletičova market" in `tools/osm/bratislava/extra_names.json`.

## What the model shows

- The hall's base slab on the real outline and six rows of stalls; each stall
  has a small translucent gabled roof (pale glass-grey, pale blue or white in a
  varied pattern), a counter and a box of goods.
- One row (row 3) has red canopies and one stall in every row (the middle
  column) has green canopies, so that from above a red and a green aisle cross
  as in the aerial view.
- Steel posts at the ends of every row, and two red boards with white letters:
  "TRHOVISKO MILETIČOVA" on the long street side facing Miletičova and
  "MILETIČKA" on the other long side.

## Story (checked December 2026)

The site on Miletičova in Ružinov is first recorded in 1884 as meat-processing
yards, rebuilt in 1924 as a modern slaughterhouse (the street was renamed from
Paarova to Miletičova around 1920 after the Serbian lawyer and journalist
Svetozár Miletić). The Central Market, at Trnavské mýto since the late 19th
century, moved here in 1975 before the House of Trade Unions (Istropolis) was
built, making the largest open and covered market in Bratislava, 2.2 hectares
in area; at first it was also a flea market for goods, live animals and used
cars. Today it has over a hundred selling places — covered counters, stalls
and sidewalk spots — run by Trhoviská Ružinov and private owners, with 18
contracted fruit and vegetable sellers plus daily sellers, busiest on Friday
and Saturday. Opening hours: April–September Mon–Fri 06:00–20:00, Sat
06:00–16:00; October–March Mon–Fri 06:00–18:00, Sat 06:00–14:00. A
reconstruction and the mixed-use Nový trh complex are planned nearby.

Sources: sk.wikipedia.org (Trhovisko Miletičova, Miletičova ulica),
Ružinovské echo (May 2025, "Kultové miesta Ružinova: Deň na Miletičke"),
visitbratislava.com (Miletičova Market) and bkis.sk.

## Sources for the model

- Outline and height: `public/data/bratislava/tiles` (Overture Maps); OSM way
  343294439 (`building=roof`, 23 points) matches the tile outline.
- Layout: aerial imagery (Esri World Imagery, looked at as reference only, not
  shipped): rows of small pale gabled stall roofs, a red row and a green row
  crossing at right angles, stalls around the edges.
- Photo and street photos (Mapillary, 2021, istefanos/pavolg) for the stalls,
  awnings and counters; the roofs are individual translucent canopies rather
  than one large roof.

## Guesses

- Row and stall counts (6 rows, 11 stalls each), stall depths, eave (2.75 m)
  and ridge (4.0 m) heights and the 0.16 m base slab are chosen to match the
  plot size and the aerial pattern, not surveyed.
- The roof colour mix, which row is red (row 3) and which aisle is green (the
  middle one) are matched to the aerial photo by eye.
- The exact wording and size of the real name boards were not read on a photo;
  "TRHOVISKO MILETIČOVA" and "MILETIČKA" with white letters on red are
  plausible signs in the market's colours.
- The model covers the roofed hall (plot 1024717). The surrounding market
  buildings (plots 1024714, 1024732, 1024740, 1024744, 1024758, 1024768, 1024772,
  1024696 and the kiosks) stay drawn by the generic code.
