# Hornchurch: major buildings

13 models, `mj_<OSM way>.glb`, in the same manifest format as Hornchurch (`manifest.json`). Metres, origin at the outline centroid, ground at 0, rotation 0.

| OSM way | Building | Triangles | Height (m) | Open photo |
|---|---|---|---|---|
| 962654977 | Harrow Lodge Leisure Centre, Hornchurch Road | 905 | 11.2 | no, Street View only |
| 206608389 | Langtons House, Billet Lane | 4318 | 12.6 | yes |
| 93267460 | Hornchurch Library, North Street | 1543 | 10.2 | no, Street View only |
| 201092725 | Hornchurch Fire Station, North Street | 1222 | 17.5 | no, Street View only |
| 790188359 | Hornchurch Police Station, Station Lane | 1858 | 8.2 | no, Street View only |
| 1197161489 | St George's Health and Wellbeing Hub, Suttons Lane | 2266 | 10.2 | no, Street View only |
| 558026831 | St Alban RC Church, Langdale Gardens | 874 | 20.6 | no, Street View only |
| 688937560 | St Mary Mother of God RC Church, Hornchurch Road | 1731 | 17.0 | no, Street View only |
| 688932323 | Holy Cross Church, Hornchurch Road | 610 | 17.0 | yes |
| 559572243 | The Railway Hotel, Station Lane | 4050 | 15.1 | no, Street View only |
| 733558834 | Harrow Lodge House, Harrow Lodge Park | 2122 | 10.4 | no, Street View only |
| 1136006003 | Fairkytes Arts Centre, Billet Lane | 1432 | 12.9 | no, Street View only |
| 679074249 | Hornchurch Station, Station Lane | 779 | 6.9 | no, Street View only |

## Check before using

- 93267460 Library: Street View has only a 2008 picture of the front, so the front may have changed since.
- 1136006003 Fairkytes: the OSM outline joins several small rear wings; their heights are judged.
- 206608389 Langtons House: the outline joins the house and its hall. The garden side has an open photo; the courtyard side is partly judged.
- 1298834059 (no name in OSM, near Emerson Park station): I could not tell what it is, so it is not modelled.

## Left out

- Sainsbury's, Lidl, Queen's Theatre, the Robert Beard centre and St Andrew's: already in `hornchurch\`.
- Abbs Cross Sports Centre: hidden behind the school from every public view.
- English Martyrs RC, Emerson Evangelical, Capel Nelmes and the telephone exchange: next in line if more are wanted.

Heights are judged from storeys and doors, not measured. Rebuild with `bash run.sh mj_ hornchurch`, then `python ../major-tools/notes.py hornchurch`.
