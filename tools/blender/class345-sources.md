# Class 345 "Aventra", the Elizabeth line train

Model: `public/models/class345.glb` (meshopt-compressed, about 5,000 triangles, 69 KB), three
meshes (`cab`, `mid`, `panto`) that `src/components/game/trainLayer.ts` strings into nine-car trains.

Built by `build_class345.py` with Blender 5.1+ (or the `bpy` package):

    python tools/blender/build_class345.py raw.glb
    npx @gltf-transform/cli optimize raw.glb public/models/class345.glb --compress meshopt \
      --instance false --palette false --flatten false --join false --simplify false

The extra flags keep the mesh names and materials, which the game looks up.

## Sources

- [Class 345 Data Sheet](https://foi.tfl.gov.uk/FOI-0416-2223/Class%20345%20Data%20Sheet%20ver%203.pdf), TfL:
  car lengths (23.615 m driving, 22.5 m others), body width 2.772 m, height 3.76 m, three
  1.45 m double doors a side, nine-car formation.
- [Elizabeth Line class 345 at Reading](https://commons.wikimedia.org/wiki/File:Elizabeth_Line_Class_345_at_Reading_(cropped).jpg)
  by David Maj, CC BY 4.0: nose, lamps, livery, doors and windows.
- [Unit 345007 at Shenfield](https://commons.wikimedia.org/wiki/File:Unit_345007_at_Shenfield_7th_July_2017_01.jpg)
  by Sunil060902, CC BY-SA 4.0: the black roof end and cab side.
- [Elizabeth line platform use](https://foi.tfl.gov.uk/FOI-0241-1819/Elizabeth%20Line%20platforms.pdf), TfL:
  platforms 3 and 4 at Brentwood in normal use.

## Guesses

Roof equipment, underframe boxes, bogie positions and the exact door spacing are estimated.
Only one pantograph is modelled per train. The direction of each platform (4 to Shenfield, 3 to
London) follows from trains keeping left; it was not found in a published source.
