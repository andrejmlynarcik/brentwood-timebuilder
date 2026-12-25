# Upminster: major buildings

11 models, `mj_<OSM way>.glb`, in the same manifest format as Hornchurch (`manifest.json`). Metres, origin at the outline centroid, ground at 0, rotation 0.

| OSM way | Building | Triangles | Height (m) | Open photo |
|---|---|---|---|---|
| 206348902 | Upminster Tithe Barn, Hall Lane | 288 | 9.6 | no, Street View only |
| 856992438 | Upminster Windmill, St Mary's Lane | 2140 | 24.2 | yes |
| 292740529 | Waitrose, St Mary's Lane | 403 | 6.8 | no, Street View only |
| 855193688 | Upminster Methodist Church, Hall Lane | 2030 | 12.6 | no, Street View only |
| 855186954 | Upminster Baptist Church, Springfield Gardens | 1220 | 8.3 | yes |
| 406039505 | Catholic Church of St Joseph, Champion Road | 1260 | 16.4 | yes |
| 93267453 | Upminster Library, Corbets Tey Road | 744 | 7.2 | no, Street View only |
| 562549475 | All Saints' Church, Cranham | 1220 | 20.0 | yes |
| 679072544 | Upminster Bridge Station, Upminster Road | 786 | 9.6 | yes |
| 321648605 | New Windmill Hall, St Mary's Lane | 1055 | 6.6 | no, Street View only |
| 321514552 | St Luke's Church, Front Lane, Cranham | 1248 | 17.4 | no, Street View only |

## Check before using

- 856992438 Windmill: the OSM outline is the round stage, not the tower, so the tower inside it is sized from photos. The sails reach about 4 m past the outline; allow for that when placing.
- 321514552 has no name in OSM. The sign on the building reads St Luke's.
- 321648605 New Windmill Hall: I could only see the car park side, so treat it as approximate.

## Left out

- Upminster station, St Laurence and Trinity URC: already in `upminster\`.
- Cranham Hall: behind gates and trees, with no public view of the house.
- Coopers' Company and Coborn School: the main block is hidden behind trees from the road.
- St Joseph's and Branfil primary schools: next in line if more are wanted.

Heights are judged from storeys and doors, not measured. Rebuild with `bash run.sh mj_ upminster`, then `python ../major-tools/notes.py upminster`.
