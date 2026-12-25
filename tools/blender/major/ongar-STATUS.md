# Chipping Ongar: major buildings

5 models, `mj_<OSM way>.glb`, in the same manifest format as Hornchurch (`manifest.json`). Metres, origin at the outline centroid, ground at 0, rotation 0.

| OSM way | Building | Triangles | Height (m) | Open photo |
|---|---|---|---|---|
| 1053139349 | Ongar Leisure Centre, Fyfield Road | 903 | 8.2 | no, Street View only |
| 1053139351 | The Ongar Academy, Fyfield Road | 2386 | 13.0 | no, Street View only |
| 1053139346 | Ongar Business Centre, The Gables | 2002 | 10.0 | no, Street View only |
| 1090601708 | Ongar War Memorial Medical Centre, Fyfield Road | 1648 | 13.0 | yes |
| 222580046 | Mulberry House, High Ongar | 3724 | 14.4 | yes |

## Check before using

- 1053139351 has no name in OSM. I named it from the school grounds it stands in (way 1053139350, The Ongar Academy).
- 222580046 Mulberry House stands east of the town, in High Ongar.
- 1053139349 is named Chipping Ongar Leisure Centre in OSM; the sign on the building says Ongar Leisure Centre.

## Left out

- Chipping Ongar Primary School (way 165263758): hidden behind trees and a gate, no clear view.
- St James, Marden Ash (way 148529483): a large fir tree hides most of it; only a buff-brick wall and tiled roof show.
- Ongar Signal Box (way 1540813545): no street view and no open photo found.
- Ongar Primary School, Milton Crescent: OSM has only the grounds, not a building outline.
- St Martin of Tours, Budworth Hall, the library, station and Sainsbury's: already in `ongar\`.

Heights are judged from storeys and doors, not measured. Rebuild with `bash run.sh mj_ ongar`, then `python ../major-tools/notes.py ongar`.
