# Brentwood Theatre, 15 Shenfield Road, Brentwood

Model: `public/models/theatre.glb` (meshopt-compressed, 6,923 triangles, 75 KB).
Built by `tools/blender/build_theatre.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference photo

- [Brentwood Theatre, Shenfield Road, Brentwood, Essex](https://commons.wikimedia.org/wiki/File:Brentwood_Theatre,_Shenfield_Road,_Brentwood,_Essex_-_geograph.org.uk_-_34064.jpg)
  by John Winfield (Geograph 34064), CC BY-SA 2.0. This is the photo the game already
  shows in the landmark card (`src/game/media.ts`).

What the photo gives (and the model follows):

- A two-storey yellow rendered community theatre (opened 1993) with a projecting
  entrance bay facing the block-paved forecourt off Shenfield Road.
- A curved grey barrel-vaulted canopy roof overhanging the entrance front, its dark
  fascia and underside ribs visible, carried on a tall deep-blue steel column with a
  square blue capital and dark base standing at the left front.
- Grey vertical-ribbed metal cladding above the upper windows with blue three-
  dimensional block letters reading "BRENTWOOD THEATRE".
- A band of six white-framed upper windows, each divided into four panes.
- A deep blue double door on the left and a single blue door on the right, both with
  white surrounds and silver pull handles.
- A white-framed servery hatch between the doors: blue backing panels, a small poster
  and white notice in the left pane, and white stars scattered on dark blue in the
  right pane. A small blue notice board with a white header and little posters is fixed
  to the wall left of the hatch.
- Two dark floodlights on the yellow wall, a small pale sensor box on the right, and
  red-brown block paving in front.
- To the left of the entrance bay, a taller recessed yellow bay with its own blue
  double door (partly hidden behind the blue column in the photo) and a low yellow
  wall with a flat top to the right.

## Footprint and guesses

- Footprint: game plot 387, OpenStreetMap way 551333853 (`amenity=theatre`,
  `building=yes`), in `public/data/brentwood.json` (OpenStreetMap contributors, ODbL),
  about 445 m². The long south-east-facing side is the frontage; the blue column and
  the canopy overhang extend about 2.5 m beyond the OSM outline over the paving apron.
- The OSM outline is a sawtooth plan: a tall projecting centre bay, a recessed left
  bay, a narrow low right bay, and a long thin wing extending west along the rear.
  The photo shows only the front, so the following are estimated: the heights of the
  recessed bays, the curved roof profile (crown about 8.5 m), the depth of the canopy
  overhang, the 2009 backstage wing (plain yellow walls, blue doors, high windows, flat
  grey roof, plant box), the side and rear elevations, roof-top plant and flue, and
  the exact wording of the small print on the notice board.
- The "BRENTWOOD THEATRE" lettering is built from block-letter rectangles; the stars
  on the hatch are simple four-point polygons.
