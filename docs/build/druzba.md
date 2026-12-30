# Fontána Družba on Námestie slobody

Built in December 2026. The round fountain on Námestie slobody in Staré Mesto,
the largest fountain in Bratislava. It is a landmark (`druzba`) with its own
model, card photo and checked story.

- **Plot:** 1042530, added to `tools/osm/bratislava/extra_plots.json` from OSM
  way 39993536 (amenity=fountain, natural=water): 1,550 m², centre
  [17.11172, 48.152116], 26-point outline simplified from OSM. The tiles were
  rebuilt with `tools/osm/tiles.py` (42,527 ids kept, the fountain became
  1042530 - the first new id) and `index.ts` / `search.ts` rerun.
- **Model:** `public/models/ba_druzba.glb`, 2,056 triangles, 45 m across and
  13.2 m high, drawn by `tools/blender/bratislava/fountains.py` from the plot
  outline: paved surround, 1 m thick stone basin rim 0.85 m high, water disc,
  round stone pedestal and a 9 m light-steel "linden flower" (a big centre
  bulb, four large and four smaller petals), eight water jets and four low
  rim lamps.
- **Photo:** `src/assets/places/bratislava/druzba.jpg` by Roman Paholík,
  CC BY-SA 3.0, via Wikimedia Commons (File:BA downtown 20.jpg), credited in
  `photos.ts`.
- **Search:** "Fontána Družba", aliases "Družba", "Friendship Fountain",
  "Námestie slobody fountain" in `tools/osm/bratislava/extra_names.json`.

## Story (checked December 2026)

Námestie slobody in Staré Mesto is one of Bratislava's largest squares, about
200 x 200 m. In the Middle Ages vineyards stood here; the square probably
arose in the 17th century with the summer archbishop's palace, now the
Government Office of the Slovak Republic. In the socialist era it was
Gottwaldovo námestie; a Gottwald monument stood in one corner from 1980 and was
removed by blasting on 25 November 1990, and the square was renamed Námestie
slobody on 1 April 1991. The concrete square, opened on 13 November 1980,
holds the largest fountain in Bratislava, Družba (Friendship): its basin is 45
metres across and in its centre is a 9-metre metal sculpture of a linden
flower weighing 12 tonnes. The fountain was out of service from 2007 to 2023
and was restored in the square's renewal begun in 2021.

Sources: sk.wikipedia.org (Námestie slobody (Bratislava)), read December 2026.

## Guesses

- The sculpture is modelled as nine lathed steel bulbs in a ring; the real
  linden flower is a welded steel form with more petals and folded leaves.
- Jet heights, the number of jets (8) and rim lamps (4), the 0.85 m rim and the
  basin depths are chosen to fit the outline and the photo, not surveyed.
- Whether the water is shown running depends on the model only: the jets are
  always drawn, though the real fountain was still for years before 2023.
