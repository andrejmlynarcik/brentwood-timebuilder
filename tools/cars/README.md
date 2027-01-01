# The cars

`build.mjs` makes `public/models/cars.glb`, every car, van and lorry on the roads, in the car parks
and outside the dealerships, out of five packs Andrej downloaded from Sketchfab (all CC BY 4.0,
credited in `src/game/credits.ts`). The packs are not in the repo: keep them together in one folder
under the names in `sources.mjs`.

```
npm install --prefix /tmp/cars @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer sharp
ln -s /tmp/cars/node_modules tools/cars/node_modules   # ignored by git; remove it afterwards
node tools/cars/build.mjs <folder with the packs>      # half a minute, Node 22.18 or later
```

- `src/game/carFleet.ts` lists the kinds: how common and long each is, its paint, whether it parks.
- `sources.mjs` says which car of which pack each kind is, and where its plates and lamps are.
- `packs.mjs` cuts a pack into single cars and lays them nose forward at their real length.
- `atlas.mjs` gives each car one small texture and two meshes, about 2,000 triangles for the road and
  700 for car parks. Painted panels are greyed and marked in the texture's alpha, so each copy can have
  a colour of its own. Cars that are white, silver or black in the pack mostly keep their own paint.

To add a car, add a row to both `carFleet.ts` and `sources.mjs`, build, and run `carFleet.test.ts`.
Number plates and lights are drawn by `src/components/game/carModels.ts`, because plates differ by
city and lights only show after dark. Readable plates in a pack must end up covered or hidden.
