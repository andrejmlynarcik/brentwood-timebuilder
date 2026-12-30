# East-district shopping malls and big retail — Nivy, Ružinov, Koliba

Built in December 2026. Each entry below names a real plot, its outline from the
map data, and the model file that represents it. Brands are shown by name and
colour, never by a drawn logo. Models are under 4,000 triangles, real size in
metres, ground at z = 0, origin at the middle of the plot `c`, rotation 0, and
compressed with `gltf-transform optimize --compress meshopt` (no textures).

All models in this batch are drawn by `tools/blender/bratislava/east.py`; the
raw files are exported from Blender and compressed into `public/models/`. The
model details, shared helpers and the photo credits are in `east-landmarks.md`.

## Nivy (Ružinov)

| Plot | Name | Model | Tris | Notes |
|------|------|-------|------|-------|
| 1021598 | Nivy centrum | `ba_nivy.glb` | 3,421 | Limestone mall and bus station on the real plot outline; south shopfronts under five steel-and-glass canopies; dark portal with "nivy" on the 51 m south wall; three white barrel-roofed halls and roof plant |
| 1021653 | Nivy Tower | `ba_nivytower.glb` | 1,072 | 13.2 m glazed podium with shopfronts; inset blue curtain-wall shaft with floor bands and mullions; stepped crown at 126.4 m; south plaza with glass vestibule, folded white canopy on V-columns and vertical "NIVY" plaque |

## Nové Mesto

| Plot | Name | Model | Tris | Notes |
|------|------|-------|------|-------|
| 1025820 | Polus | `ba_polus.glb` | 1,454 | Cream mall on the real outline with plinth, seam and steel bands, upper windows and roof plant; 30 m glazed blue south-west atrium with steel mullions and angled blue roof; blue fascia cube with orange "Polus"; brown portal; double-sided pink "P" pylon |
| 1031729 | R1 centrum | `ba_r1.glb` | 1,244 | Warm-white one-storey home and design centre; four big glazed bays on the Rožňavská front, 2.0 m flat canopy, charcoal portal with white "R1" and "CENTRUM", six coloured flags, rooftop "R1 CENTRUM" sign, loading doors and showroom windows behind |

## Ružinov

| Plot | Name | Model | Tris | Notes |
|------|------|-------|------|-------|
| 1041968 | Avion Shopping Park (Kaufland) | `ba_avion.glb` | 2,525 | Light-grey body with bands, seams, ribbon glazing, delivery doors and roof plant; curved glass rotunda (radius 13 m) on the south-west front with steel ring canopy; red "Kaufland", white "AVION" and "SPORTS DIRECT" boards |
| 1041965 | Avion parking house (map name H&M) | `ba_1041965.glb` | 2,476 | Second part of Avion: car park on the real outline with a vivid blue perforated mesh over three upper decks, an open white arcade with columns at ground level on the east and north-east sides, white ribbed cladding with two dark louvre bands on the other sides, flat roof with vents and solar panels |

H&M at Avion (1041965) is the second part of the Avion complex, the car park
behind the H&M store: since December 2026 it has its own model
`ba_1041965.glb` (drawn by `build_avionpark()` in `east.py`, registered as
`#1041965`), not a landmark. Hornbach (1041877) was named in the first draft
of this document but has no hand-made GLB and stays on the generic code.

## Koliba

No shopping mall stands in Koliba itself; the nearest retail is at Nivy /
Ružinov. Koliba's plots are mostly homes and small services, drawn by the
generic Slovak house builder.

## Sources

- Plot outlines, centres and rough heights from the Overture Maps extract
  (December 2026), rebuilt by `tools/osm/tiles.py` into
  `public/data/bratislava/tiles/`; the simplified 0.6 m rings are embedded in
  `east.py` so the builder runs anywhere.
- Names and stories checked against the centres' own sites and Wikipedia; see
  `east-landmarks.md`.
- Photos used as visual references: Jakub CA (Nivy), Ondrej.Bero (Nivy Tower),
  pavolg via Mapillary (Polus), istefanos via Mapillary (R1 street view),
  jose1711 via Mapillary (Avion rotunda), all credited in
  `src/game/bratislava/photos.ts`.

## Guesses

- Mall detail dimensions (canopy bay size, portal and atrium sizes, rotunda
  radius, fascia cubes, flag spacing, roof plant placement) are estimated from
  the photos and plot geometry, not surveyed. See the Guesses section of
  `east-landmarks.md`.
- Nivy's three barrel-roofed halls, its tenant plaques and parking sign are
  read from the photo; their exact sizes are guessed.
- Nivy Tower's crown is a simplified stepped block; the real roof screen,
  cleaning cradle and detailed plant are not modelled.
- Polus uses the 2021 street-photo façade (blue atrium, orange "Polus", pink
  "P"); later VIVO!/Polus refurbishment changes are not modelled.
- R1 centrum's façade is the least photo-verified: no free close-up photo was
  found, so the one-storey layout, four glazed bays, charcoal portal, flag line
  and roof sign follow the centre's own description and the street view.
- Avion's rotunda and signs follow the 2018 plaza photo and shop list; the
  rear, service sides and exact sign positions are guessed from the plot
  outline.
- Avion parking house: the map gives 7.4 m and two floors, but the 2018-2025
  photos show an arcade and three screened decks, so the model is 15.5 m to the
  roof rim (17.2 m with plant). The blue mesh colour, panel width (2.6 m), deck
  heights (3.3 m) and which walls are mesh (any wall facing east, normal x >
  0.35) are impressions from the photos.
- Mall roof shapes and the exact split of units inside one plot are not known
  from the map; backs are kept simple.
