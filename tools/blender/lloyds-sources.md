# Lloyds Bank, High Street (Wilsons Corner), Brentwood

Model: `public/models/lloyds.glb` (meshopt-compressed, 6,544 triangles, 75 KB).
Built by `tools/blender/build_lloyds.py` in Blender 5.1 with the shared `lowpoly.py`
helpers, exported as GLB and run through `gltf-transform optimize --compress meshopt`
(glTF-Transform 4.5.1).

## Reference photo

- [Wilsons Corner, Brentwood](https://www.geograph.org.uk/photo/50657) by John
  Winfield (Geograph 50657), CC BY-SA 2.0, taken 8 September 2005. The bank is at
  the right edge of the frame, partly cropped; the crop was enlarged for detail.

What the photo gives (and the model follows):

- A two-storey red-brick bank building with pale stone quoins at the corners and
  stone dressings around tall multi-pane sash windows on the first floor.
- A white stone string band between floors and a dentil cornice below the eaves
  of the brown tile pitched roof.
- A projecting white fascia/canopy band over the recessed ground-floor banking
  glass, with white mullions.
- A square clock turret at the west corner with stone quoins, sash windows on two
  levels, a white clock stage with dark ironwork clock faces (about ten past ten)
  on the front and west faces, and a pyramidal slate cap with a finial.
- Black downpipes on the frontage.

## Footprint and guesses

- Footprint: game plot 627, OpenStreetMap, in `public/data/brentwood.json`
  (OpenStreetMap contributors, ODbL), about 321 m²: a narrow rectangle about
  35 x 9 m rotated about 60 degrees, its long south-western edge on the High Street
  frontage near Wilsons Corner. The model fills the plot with the bank block
  (eaves about 7.6 m, ridge about 10.3 m, turret top about 13.9 m).
- Estimates: the turret's exact position (west corner, from the photo), the rear
  and side window spacing, the ground-floor door position (centre-left of the
  frontage), the clock hands (about ten past ten, from the photo), and roof plant
  boxes along the ridge. The ground-floor banking interior is not modelled.
