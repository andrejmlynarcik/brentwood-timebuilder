# Shenfield and Hutton: major buildings

10 models, `mj_<OSM way>.glb`, in the same manifest format as Hornchurch (`manifest.json`). Metres, origin at the outline centroid, ground at 0, rotation 0.

| OSM way | Building | Triangles | Height (m) | Open photo |
|---|---|---|---|---|
| 147863007 | St Mary the Virgin, Shenfield | 1426 | 23.9 | yes |
| 914443185 | Hutton and Shenfield Union Church, Roundwood Avenue | 2473 | 11.4 | no, Street View only |
| 170991726 | Nuffield Health Brentwood Hospital, Shenfield Road | 2657 | 9.8 | no, Street View only |
| 241223849 | Hutton Poplars Hall, Poplar Drive | 3194 | 18.4 | no, Street View only |
| 201769495 | Mount Avenue Banqueting Suite, Mount Avenue | 980 | 7.9 | no, Street View only |
| 201769472 | The Burrows Building, Rayleigh Road | 2328 | 16.2 | no, Street View only |
| 180489665 | The Hutton Junction, Rayleigh Road | 2197 | 11.4 | no, Street View only |
| 201769537 | Herrington House School, Mount Avenue | 2521 | 9.4 | no, Street View only |
| 1203369022 | Hutton Free Church (The Christian Centre), Hanging Hill Lane | 912 | 6.1 | yes |
| 241223844 | Booths Court, Hutton | 3911 | 12.0 | no, Street View only |

## Check before using

- 914443185 Union Church: I could only see the front doorway and lower gable, so the rest is judged from the outline.
- 1203369022 is named Hutton Free Church in OSM; the 2023 photo at the same place shows a sign reading The Christian Centre. I treated them as one building.

## Left out

- Shenfield High School (way 345301226, no name in OSM): 97 corners and mostly hidden from the road, so I could not match its blocks to the outline.
- 1117559932 and 500681376: large unnamed outlines with no clear view.
- Shenfield station, library, parish hall, Friends Meeting House and the Green Dragon: already in `shenfield\`.
- Brentwood Community Hospital: already in `brentwood-rest\`.

Heights are judged from storeys and doors, not measured. Rebuild with `bash run.sh mj_ shenfield`, then `python ../major-tools/notes.py shenfield`.
