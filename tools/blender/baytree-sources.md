# The Baytree Centre, Brentwood

Model: `public/models/baytree.glb` (meshopt-compressed, 12,812 triangles, 137 KB).
Built by `tools/blender/build_baytree.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference photo

- [Baytree and Becket's Chapel](https://commons.wikimedia.org/wiki/File:Baytree_and_Becket%27s_Chapel_-_geograph.org.uk_-_3359817.jpg)
  by Glyn Baker (Geograph 3359817), CC BY-SA 2.0.

What the photo gives (and the model follows):

- The west entrance of the centre seen from beside the fenced Becket's Chapel ruins:
  a wide glazed entrance with dark mullions and double doors under a dark green sign
  reading "the baytree" in white lowercase letters with a roundel-like dot.
- A white rendered block with large upper windows immediately north-west of the
  entrance, and a red-brick block with a glazed corner further south-east.
- An orange-clad shop unit at the southern end of the west frontage.
- Paved pedestrian ground between the chapel railings and the entrance.

## Footprint and guesses

- Footprint: game plot 205, OpenStreetMap way 156883797 (`building=retail`), in
  `public/data/brentwood.json` (OpenStreetMap contributors, ODbL), about 7,594 m².
  The Y-shaped outline wraps the chapel garden courtyard on its west side (the
  re-entrant notch between the north-west and north-east arms). The model builds
  the full outline as one brick prism (eaves about 6.2 m, parapet to about 7.2 m)
  with a flat grey roof slab, shallow pitched grey roofs over the four mall arms,
  roof plant boxes and vents, and a brick parapet with stone coping following the
  outline.
- Shopfront glazing with fascia bands runs around most of the perimeter; the
  south-west corner units get orange fascias (from the photo). Upper ribbon windows
  run along the longer frontages. The white rendered panels follow the photo's
  white block by the west entrance.
- Entrances are placed at the five natural points of the outline: west (from the
  photo, with the green sign), south to South Street, east, and the two High Street
  ends of the north arms. The south, east and north entrances repeat the west
  entrance treatment; they were not photographed for this model.
- The tall white residential tower visible at the edge of the Glyn Baker photo is
  outside the plot (separate building) and is not included. A paved apron and trees
  mark the chapel-garden side of the west entrance.
