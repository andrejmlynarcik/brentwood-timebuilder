# Brentwood outskirts, Harold Wood and Harold Hill: major buildings

13 models, `mj_<OSM way>.glb`, in the same manifest format as Hornchurch (`manifest.json`). Metres, origin at the outline centroid, ground at 0, rotation 0.

| OSM way | Building | Triangles | Height (m) | Open photo |
|---|---|---|---|---|
| 166492603 | Warley HQ, Eagle Way | 1964 | 26.0 | no, Street View only |
| 147077329 | St Peter's Church, South Weald | 2168 | 25.8 | yes |
| 148522808 | Christ Church, Warley | 2499 | 18.4 | no, Street View only |
| 156974580 | Essex Regiment Chapel, Warley | 3583 | 15.1 | no, Street View only |
| 122723622 | All Saints Church, Hutton | 1011 | 16.4 | yes |
| 148527915 | St Peter's Church, Hutton | 1244 | 13.6 | no, Street View only |
| 262524154 | Central Park Leisure Centre, Harold Hill | 749 | 8.8 | no, Street View only |
| 1540857502 | Harold Hill Library | 1089 | 7.6 | no, Street View only |
| 132535061 | Harold Wood Station | 1493 | 9.1 | no, Street View only |
| 881280435 | St Peter's Church, Harold Wood | 2432 | 18.2 | no, Street View only |
| 772430679 | St George's Church, Harold Hill | 1505 | 8.4 | no, Street View only |
| 147246389 | Brentwood Town Hall, Ingrave Road | 1818 | 18.5 | no, Street View only |
| 160272330 | Tesco Extra, Harold Wood | 891 | 9.2 | yes |

## Check before using

- 122723622 All Saints and 148527915 St Peter's are two different churches in Hutton. OSM writes the second as St Peters, Hutton.
- 160272330 Tesco Extra is at Gallows Corner, on the edge of Harold Wood.
- 166492603 Warley HQ was being turned into flats when the Street View pictures were taken, so its details may change.
- 132535061 Harold Wood Station is only the street building; platforms and footbridge are not in the outline.

## Left out

- Brentwood Centre (way 25967700): trees and walls hide it from the road.
- Hutton Hall (way 1203977951): hidden behind trees.
- The Clock Tower, Warley (way 1289192804): hidden behind hedges.
- Thorndon Hall (way 170236089): no street view.
- Polyclinic site (way 135879632): the only street view shows the old hospital from 2008.
- 1 London Road (way 111051378), Immanuel Church (way 157112716) and Holy Cross and All Saints (way 527477086): not modelled, lower priority than the 13 chosen.
- Brentwood library, station, hospital, cathedral, St Thomas, Brentwood School and the churches in the town: already in other folders.

Heights are judged from storeys and doors, not measured. Rebuild with `bash run.sh mj_ outskirts`, then `python ../major-tools/notes.py outskirts`.
