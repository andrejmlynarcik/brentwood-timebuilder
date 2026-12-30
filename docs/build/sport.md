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
| nfs | 1025070 | Národný futbalový štadión (map name "Beauty Palace") | 16.5 wall, 36.9 with masts | closed oval bowl on the real outline: white fins on a pale wall, dark concourse band, white ring roof round an open green pitch, blue and grey tiers, four corner floodlight masts |
| pasienky | 1027620 | Štadión Pasienky | 9 wall, 22.6 with masts | old open stadium: pale terraces with blue seat bands, terracotta track and green pitch, cantilevered white roof on steel columns over the main stand, two steel-masted floodlights, "ŠTADIÓN PASIENKY" on the long wall |
| plavaren | 1025200 | Plaváreň Pasienky | 10.4 | indoor pool hall: white walls, seams, glazed bays, white barrel roof with glazed gable ends, "PLAVÁREŇ PASIENKY" |
| mala_hala | 1025071 | Malá hala | 10.4 | grey panelled sports hall, glazed bays, grey barrel roof, "MALÁ HALA" |
| mladost | 1027634 | Športová hala Mladosť | 10.4 | pale hall, glazed bays, white barrel roof, "MLADOSŤ" |
| triveze | 1025098 | Tri Veže (map name "Aloha Poke Bar") | 9 podium, 74 towers | shop podium (dark base, glazed shops, first-floor windows, "TRI VEŽE" board) carrying three slender 24-storey towers with pale walls, glass windows, glass-railed balconies, terracotta corner piers, rim parapets and roof units |

Triangle counts: nfs 1,247, pasienky 1,999, plavaren 690, mala_hala 653,
mladost 481, triveze 5,001 (three towers and a podium in one model).

## Sources

- Outlines, heights, names: `public/data/bratislava/tiles` (Overture Maps);
  OpenStreetMap names and tags: Národný futbalový štadión (stadium, soccer),
  Štadión Pasienky, Plaváreň Pasienky (3 levels), Malá hala, Športová hala
  Mladosť, Tri Veže (apartments, 24 levels, 74 m).

## Guesses

- Tehelné pole: the real stadium is a white rounded bowl with four tall corner
  masts and a translucent roof; the model keeps the real plot outline scaled
  into concentric rings (roof at 98.5 %, roof opening at 60 %, upper tier to
  50 %, lower tier to 44.5 %, pitch inside). The 16.5 m of the map became the
  outer wall head, with the masts to about 37 m (real masts are taller). Stand
  detail, the concourse band and the number of fins are simplified.
- Pasienky: the real stadium has an old main stand with a cantilevered roof on
  the west side and open terraces elsewhere; the model puts the covered stand
  on one long side with four columns, blue strips for seats, a track ring and
  four masts to about 23 m.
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
