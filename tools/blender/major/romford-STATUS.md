# Romford: major buildings

12 models, `mj_<OSM way>.glb`, in the same manifest format as Hornchurch (`manifest.json`). Metres, origin at the outline centroid, ground at 0, rotation 0.

| OSM way | Building | Triangles | Height (m) | Open photo |
|---|---|---|---|---|
| 132636515 | Church of St Edward the Confessor, Market Place | 3028 | 40.9 | yes |
| 626744874 | St Edward the Confessor RC Church, Park End Road | 1473 | 17.7 | yes |
| 546944580 | St Andrew's Church, St Andrews Road | 1460 | 24.6 | no, Street View only |
| 132390491 | Havering Town Hall, Main Road | 3071 | 17.0 | yes |
| 93267456 | Romford Central Library, St Edwards Way | 842 | 11.3 | yes |
| 129582443 | Queen's Hospital, Rom Valley Way | 7689 | 27.2 | yes |
| 205819911 | The Brewery shopping centre, Waterloo Road | 2654 | 25.0 | yes |
| 132638365 | The Mercury Mall, Mercury Gardens | 1538 | 23.5 | yes |
| 132637872 | Romford Shopping Hall and flats, Market Place | 3040 | 17.8 | no, Street View only |
| 619276431 | Sapphire Ice & Leisure Centre, Western Road | 986 | 19.7 | yes |
| 134237108 | Romford Magistrates' Court, Main Road | 632 | 9.4 | no, Street View only |
| 134237109 | Romford Police Station, Main Road | 1972 | 15.8 | yes |

## Check before using

- 129582443 Queen's Hospital: the outline is one shape for the whole podium. The four round towers sit where the outline curves and in the matching places; two positions are judged.
- 132637872 Romford Shopping Hall: the outline covers the whole market-side block with flats above, not only the market hall.
- 205819911 The Brewery: the outline joins the shop row, Sainsbury's, cinema and spiral ramp. Shop signs change often.
- 546944580 St Andrew's: the church was partly behind blue hoardings in September 2026.
- 130345641 (Queens Hospital in OSM) is only the site area, so 129582443 is used.

## Left out

- The Liberty, Marks & Spencer, Romford station, the bus garage, Quadrant Arcade and the Golden Lion: already in `romford\`.
- Schools, Tesco Extra, Asda, Lidl and Homebase: next in line if more are wanted.

Heights are judged from storeys and doors, not measured. Rebuild with `bash run.sh mj_ romford`, then `python ../major-tools/notes.py romford`.
