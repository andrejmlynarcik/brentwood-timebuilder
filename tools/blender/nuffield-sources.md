# Nuffield Health Brentwood Hospital, Warley Hill, Brentwood

Model: `public/models/nuffield.glb` (meshopt-compressed, 4,527 triangles, 46 KB).
Built by `tools/blender/build_nuffield.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference

The hospital's own website photograph of its entrance (nuffieldhealth.com/hospitals/
brentwood) was used as a modelling reference only and is not redistributed; no photo
credit is registered because that photograph is not freely licensed. The photograph
is current (post-2015), so the entrance signage is modelled.

What the photograph shows (and the model follows):

- An entrance pavilion at the east frontage: a white rendered block with a steep
  slate pitched roof and dark fascia soffit, a tall glazed gable window with white
  mullions rising into the gable, and a flat white canopy on slender white columns
  over glass double doors.
- Green "Nuffield Health" lettering on the wall beside the doors.
- The main hospital block behind: pale panel-clad walls with horizontal strip
  windows (dark glass, white frames) on two floors and a flat roof with railings.

## Footprint and guesses

- Footprint: game plot 242, OpenStreetMap way 170991726 (`building=hospital`),
  in `public/data/brentwood.json` (OpenStreetMap contributors, ODbL), about
  3,436 m²: a bent complex outline about 74 x 76 m (bbox) with two inner
  courtyards. The model builds the outline as one pale rendered prism (eaves
  about 7.2 m) with a flat grey roof slab, railing band and plant boxes, sash
  windows on the outer elevations, and the entrance pavilion (about 12 x 9 m,
  ridge about 10.4 m) projecting from the east edge toward the Crescent Drive
  car park, with a paved apron in front.
- Estimates: window spacing on the unphotographed elevations, roof plant positions,
  and the exact pavilion position along the east edge (placed at the south-east
  portion of the edge, facing the car park nearest Crescent Drive).
