# S7 Stock, the London Underground train

Model: `public/models/s7.glb` (meshopt-compressed, about 240 KB), four meshes that
`src/components/game/trainLayer.ts` strings into seven-car trains: `cab` and `mid` (15,000 and
10,500 triangles), and `cabFar` and `midFar` (about 200 each) for when the map is zoomed out.

Andrej chose this train for every Underground line in the game, on 1 January 2027. The Elizabeth
line keeps its own (`tools/blender/class345-sources.md`).

## Source

[Bombardier S7 Stock London Underground](https://sketchfab.com/3d-models/bombardier-s7-stock-london-underground-a719cfbf1ded43f8bb163acd1e60034d)
by GrimPhoenix, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The credit is
`S7_CREDIT` in `src/game/trains.ts`, which the Credits screen shows. The file Andrej sent (29 MB)
is not in the repository.

It holds one driving car of 590,000 triangles, with its inside. `prepare_s7.py` leaves the inside
out, makes the windows solid so that they can light up at night, and thins out the rest. The
middle car is the half without the cab, twice.

    python tools/blender/s7/prepare_s7.py bombardier_s7_stock_london_underground.glb raw.glb
    npx @gltf-transform/cli optimize raw.glb public/models/s7.glb --compress meshopt \
      --instance false --palette false --flatten false --join false --simplify false

The extra flags keep the mesh names and materials, which the game looks up.

## Drawn by the script, not taken from the source

Wheels, bogies, the boxes under the floor, the roof fans, the coupler, the blank destination
display, and the two far-away cars. Only the Circle, District, Hammersmith & City and Metropolitan
lines have trains like this in real life (the Metropolitan's have eight cars).
