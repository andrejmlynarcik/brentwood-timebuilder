# Stadiums, sports halls, the Pasienky pool and Tri veže

Built in December 2026. The sports grounds and the three towers that the map
data names (or draws without a name) but that had no hand-made model. Drawn by
`tools/blender/bratislava/sport.py` from the real plot outlines and heights in
`public/data/bratislava/tiles`; models are `public/models/ba_<plot id>.glb`,
keyed `#<plot id>` in `models.ts`, and are not landmarks of their own (the two
ice arenas, Nepela and Dzurilla, remain the stadium landmarks).

## Models

| Key | Plot | Name in the map data | Top (m) | Look |
|-----|------|----------------------|---------|------|
| nfs | 1025070 | Národný futbalový štadión (map name "Beauty Palace") | 16.5 base, 26.4 roof | National Football Stadium on Tehelné pole: pale base storey on the real outline with glazed bays, white fins, a dark concourse ribbon, a wide blue-glazed hero entrance with white canopy and the name "NÁRODNÝ FUTBALOVÝ ŠTADIÓN"; above it a curved silver membrane shell (standing seams, glowing blue foot line) that drops low at the north-west end and is clad in aluminium there; a white ring roof open over the pitch with a silver outer band, standing ribs, white fascia and trusses, LED ribbon board and 12 floodlight bars hung under the inner rim; inside, two blue tiers split by pale stair aisles, a pale walkway, a dark glazed skybox wall with white mullions and an LED strip, a back wall; 105 x 68 m mown-striped pitch with full markings, centre circle, corner arcs, two goals with nets, corner flags, LED boards ("SLOVAN BRATISLAVA" on the main side), two glass dugouts and the players' tunnel |
| pasienky | 1027620 | Štadión Pasienky | 9.8 back of terraces, 20.8 roof, 35.8 pylons | old oval stadium on an earth bank: white perimeter wall with plinth, dark strip and eight glass admission gates; red 6-lane running track with white lane lines and a finish line, green infield and long-jump runway/sand pit; five stepped blue terrace tiers with pale concrete risers and pale radial aisles, 105 x 68 m striped pitch with full markings, goals, nets and corner flags; on the west (+v) side a main stand with a named back facade ("ŠTADIÓN PASIENKY", glazed entrance, skybox ribbon, cornice), a white cantilevered roof whose front edge sweeps back and up at the ends, dark underside with trusses, six steel back columns, a dark-glazed press box; four white ticket booths; a dark scoreboard at the north-west end with concrete legs, red LED border and "INTER BRATISLAVA" / "1962"; and four tapering concrete floodlight pylons with bright 4 x 3 lamp banks ("toothbrushes") that glow at night |
| plavaren | 1025200 | Plaváreň Pasienky | 10.4 | indoor pool hall: white walls, seams, glazed bays, white barrel roof with glazed gable ends, "PLAVÁREŇ PASIENKY" |
| mala_hala | 1025071 | Malá hala | 10.4 | grey panelled sports hall, glazed bays, grey barrel roof, "MALÁ HALA" |
| mladost | 1027634 | Športová hala Mladosť | 10.4 | pale hall, glazed bays, white barrel roof, "MLADOSŤ" |
| triveze | 1025098 | Tri Veže (map name "Aloha Poke Bar") | 9 podium, 74 towers | shop podium (dark base, glazed shops, first-floor windows, "TRI VEŽE" board) carrying three slender 24-storey towers with pale walls, glass windows, glass-railed balconies, terracotta corner piers, rim parapets and roof units |

Triangle counts: nfs 4,429, pasienky 4,031, plavaren 690, mala_hala 653,
mladost 481, triveze 5,001 (three towers and a podium in one model). The two
stadiums are over the ordinary 4,000-triangle guide because they carry their
stands, pitch, roof and lights; both stay around 4,000.

## Sources

- Outlines, heights, names: `public/data/bratislava/tiles` (Overture Maps);
  OpenStreetMap names and tags: Národný futbalový štadión (stadium, soccer),
  Štadión Pasienky, Plaváreň Pasienky (3 levels), Malá hala, Športová hala
  Mladosť, Tri veže (apartments, 24 levels, 74 m).
- National Football Stadium (Tehelné pole): StadiumDB
  `<https://stadiumdb.com/stadiums/svk/stadion_tehelne_pole>` (opened 2019,
  22,500 seats, two tiers, front rows 7.65 m from the pitch, membrane roof
  and facade, north end lower and clad in aluminium) and its photo gallery
  (aerial roof views, interior roof-truss view), viewed December 2026 as
  reference only. Also the StadiumDB design page and Wikipedia.
- Štadión Pasienky: StadiumDB
  `<https://stadiumdb.com/stadiums/svk/stadion_pasienky>` (opened 1962,
  13,401 seats, all stands but the main one raised on artificial hills round
  an athletics track), its 2011 photo gallery (blue seats, red track, the dark
  scoreboard with red lettering, the four "toothbrush" floodlights) and Esri
  World Imagery satellite view of the ground (reference only, not saved),
  viewed December 2026.

## Guesses

- Tehelné pole: the stadium was built on the plot's real outline of 54 points
  for its 16.5 m base storey, but the membrane shell, roof and bowl use a
  smooth rounded-rectangle plan fitted inside that outline (half-axes
  103.5 x 98.5 m, roof 104 x 99 m) because the plot outline has notches that
  are not part of the stadium. The base storey, the 26.4 m roof height, the
  stand depths and the 16-aisle layout are fitted to the reference photos,
  not surveyed. The low aluminium-clad end is put at the north-west (+u) end
  of the long axis. Floodlights are 12 LED bars under the inner roof rim;
  the real number and shape of light fittings is simplified. The white
  canopy and glazed hero entrance with the stadium name on the south-west
  side are a reasonable entrance, not a measured one. The interior skybox
  wall, tunnel and dugouts are placed on the main side.
- Pasienky: the Overture plot (area about 6,400 m²) is only the crescent of
  the main stand, not the whole stadium, so the model is centred on the plot
  middle and draws the whole bowl (about 184 x 142 m to the outer wall) at
  the real stadium's axes. Oval dimensions, five terrace steps, the 8-aisle
  layout, the swept roof (front at 16.7–17.8 m, back at 20.2 m), 6 columns and
  the press box are fitted to the aerial and photo references; exact stand
  heights and row counts were not surveyed. The main stand is put on the
  +v (west-south-west) side and the scoreboard at the +u (north-north-west)
  end. The pylons stand at the four diagonal corners, 35.8 m tall, with a 4
  x 3 grid of lamps; the real pylon heights, head shape and lamp count are
  simplified. Ticket booths, press box, facade bays and the long-jump pit
  are typical for such a ground, not measured.
- The three halls (Plaváreň Pasienky, Malá hala, Mladosť) are modelled as one
  type: panelled walls, glazed bays, barrel roofs with glazed ends and a name
  board. Their real roofs differ (flat or saw-tooth in places) and the pool
  hall's real facade is more glazed.
- Tri veže: the podium follows the plot outline (9 m high); the three towers
  are 74 m (24 storeys) placed in a row at 30 % of the outline's long axis,
  17 x 22 m in plan. Their real orientation, colours (pale render with
  terracotta details) and the balcony pattern are impressions, not surveyed.
- The "Beauty Palace" and "Aloha Poke Bar" names in the map data belong to
  businesses inside these buildings; the models show the buildings themselves.
- No stadiumdb / Esri / Google picture is stored in the repo: they were viewed
  only as references, and the stadiums are not landmarks with photo cards.
