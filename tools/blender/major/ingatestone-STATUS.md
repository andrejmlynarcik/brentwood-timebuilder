# Ingatestone and Fryerning: major buildings

10 models, `mj_<OSM way>.glb`, in the same manifest format as Hornchurch (`manifest.json`). Metres, origin at the outline centroid, ground at 0, rotation 0.

| OSM way | Building | Triangles | Height (m) | Open photo |
|---|---|---|---|---|
| 82135100 | Ingatestone Hall, Hall Lane | 3277 | 13.2 | yes |
| 82135104 | Ingatestone Hall gatehouse and cottages, Hall Lane | 2378 | 16.2 | yes |
| 144047266 | St Mary the Virgin, Fryerning | 2227 | 20.5 | yes |
| 145466842 | St Mary, Buttsbury | 1274 | 14.5 | yes |
| 139785952 | Ingatestone Railway Station | 808 | 10.0 | yes |
| 141009299 | Ingatestone Elim Church, High Street | 659 | 6.8 | no, Street View only |
| 141009301 | Ingatestone Fire Station, High Street | 739 | 9.0 | no, Street View only |
| 82135020 | St John and St Erconwald, Roman Road | 1226 | 12.0 | no, Street View only |
| 275310723 | Fryerning Hall, Blackmore Road | 1630 | 11.6 | no, Street View only |
| 193402162 | Fryerning Parish Rooms, Mill Green Road | 658 | 6.6 | no, Street View only |

## Check before using

- 82135104 is called Ingatestone Hall Cottages in OSM. It includes the gatehouse with the clock turret. The archway is open, so a road can run through it.
- 193402162 Parish Rooms: only the roof and gables show above the hedge, so treat it as approximate.

## Left out

- Anglo European School (relation 1907578): 103 corners and mostly hidden from the road, so I could not match its blocks to the outline.
- Christie Hall and Mill Green Gospel Hall: no clear view from the road.
- St Edmund and St Mary, the United Reformed Church, library and community hall: already in `ingatestone\`.

Heights are judged from storeys and doors, not measured. Rebuild with `bash run.sh mj_ ingatestone`, then `python ../major-tools/notes.py ingatestone`.
