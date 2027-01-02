# All Bratislava public transport lines (January 2027)

The game now runs every public transport line of the Bratislava DPB network on the map:
**73 lines ? 4 tram, 54 bus and 15 trolleybus** (including the 19 night bus/trolleybus lines
`N21`, `N29`, `N31`, `N33`, `N34`, `N37`, `N44`, `N47`, `N53`, `N55`, `N61`, `N70`, `N72`, `N74`,
`N80`, `N91`, `N93`, `N95`, `N99`) with **883 stops on the map** (916 stop records in
`tools/osm/bratislava/lines.json` before the map's 25 m road check and duplicate merging).

## What changed

- **`tools/osm/bratislava/lines.py`** no longer limits itself to the day-line list around the Old
  Town/Petrzalka: it collects every OSM `route=tram|bus|trolleybus` relation in the Bratislava
  network at the hub stops, plus the extra stop nodes that carry lines 20, 23, 26, 27 and 36, and
  writes all 73 lines to `tools/osm/bratislava/lines.json` with the real DPB stop codes, names
  and tram tracks. It reads the wide `bratislava_overture_west` extract and the OSM reply cache
  (`tools/osm/bratislava/lines.py <overture-west-folder> <reply-cache>`).
- **`tools/osm/network.py`** builds all 73 lines into `src/game/bratislava/busLines.json` and
  `public/data/bratislava/network.json`. A short line with only two or three stops on the map
  (line 131, Hlavna stanica ? Cintorin Slavicie) now keeps its one stretch instead of being
  dropped; line 36 (OC Bory ? Strm? v??ky) is included too.
- **`tools/osm/drives.ts`** planned drives for every one of the 73 lines; all trips fit the
  roads/tracks (73 bus lines, 819 kB of drives).
- **`src/game/bratislava/fleet.ts`** adds `LINE_STOCK` entries for the 27 new lines (8 additional
  day lines 27, 33, 49, 68, 131, 163, 184, 191 + the 19 night lines), so every line has a real
  vehicle type and the buses.test.ts check that every line has a stock and every stock is used
  passes.

## Vehicle types on the new lines

The existing 46 lines keep the imhd.sk daily-record types already in `LINE_STOCK`. The 27 added
lines use the common DPB vehicle types for their kind: SOR NS 12 / NS 18 / NB 18, Otokar Kent C
18,75, Iveco Urbanway 12M and Ro?ero First for buses; ?koda 27Tr / 31Tr, 30Tr and Trollino 24 for
trolleybuses; trams keep the existing ?koda/Tatra types. Night lines use the types of their day
counterparts or the common bus/trolleybus types. These are reasoned guesses pending the
imhd.sk daily vehicle records, and are noted here as such; the vehicle models themselves already
exist in `src/components/game/mhdModels.ts` for every stock id (no new 3D model was needed).

## Stops and derived data

The single generic stop model (`buildStop` in `vehicleModels.ts`) is copied to every stop of every
line as GAME_RULES.md requires; there is no bespoke stop furniture. After the rebuild, the
Bratislava derived data was rerun: `index.ts` (tile stop counts), `search.ts`, `walks.ts`,
`bridges.py`, `lamps.ts` (24,462), `hidden.ts` (1,387), `forecourts.ts` (474), `carparks.ts`
(93,602 bays in 4,574 of 4,908 car parks) and `roadsigns.ts`. `flyovers.py` ran with 0 crossings and no change, since the road network itself is unchanged
(12,541 roads, same road shapes as before); only the stops/drives changed. The reserved bay in
front of Strecnianska 18 returned to [17.102669, 48.104488], synced in `parked.ts` and
`reservedBays.test.ts`.

## Sources and guesses

- Lines, directions, stop members and tram tracks: OpenStreetMap route relations fetched by
  `lines.py` (cached in the temporary OSM reply folder), mapped to the Overture infrastructure
  stop names and coordinates.
- Stop names/coordinates: Overture Maps infrastructure extract (`bratislava_overture_west`).
- Vehicle type choices on the 27 new lines: DPB fleet conventions, not yet checked against
  imhd.sk daily records (as noted above); line frequencies (`buses` count) follow network.py's
  existing formula (one vehicle per ~8 stops, clamped 2..6), not a timetable.
- Line 131's three-stop trip is retained deliberately; it may be a partial OSM relation.
