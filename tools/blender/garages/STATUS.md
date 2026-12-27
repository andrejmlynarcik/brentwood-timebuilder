# Garages: finished 27 Dec 2026

141 models: 133 on game plots (`gr_<plot>.glb`) and 8 without a plot (`gr_new_1` to `gr_new_8`, key null, outline in the manifest). `manifest.json` lists them, each has a `-sources.md`, pictures are in `previews/` (`overview.png` shows all from above, laid out in rows). The largest has 742 triangles. Where a sign was seen, the name is letters in the GLB.

Of the 210 garages on the list, 147 are covered by 140 of the models (some share a building or were listed twice). Gallows Corner Motors (`gr_13705`) was added. 12 are closed, 48 were not found and 3 could not be tied to a building.

## Without a game plot

| File | Garage | Outline from |
|---|---|---|
| `gr_new_1` | RTA Autos (listed on 140290) | height survey, about 1 m |
| `gr_new_2` | AK Auto (listed on 21725) | height survey, about 1 m |
| `gr_new_3` | Autocraft (130737) | height survey, about 1 m |
| `gr_new_4` | D&A Autos (122490) | height survey, about 1 m |
| `gr_new_5` | Arrow Tyres (70515) | height survey, about 1 m |
| `gr_new_6` | Startrite (130800) | height survey, about 1 m |
| `gr_new_7` | Whitesbridge (139608) | OpenStreetMap |
| `gr_new_8` | 3 Lions (71076) | OpenStreetMap |

Inside `plots.json` and `garages.blend` they are numbered 900001 to 900008.

## Wrong plots on the list (listed → used)

- **Brentwood, Ongar, Ingatestone**: 116643 → 116648; 116673 → 116642; 117647 → 117653; 117653 and 117657 → 117693; 26764 → 26829; 41417 → 41433; 41433 Balgores Motors → 41446 (now Steer Brentwood); 28723 → 889; 111179 → 109564; 116020 → 116006; 118404 → 118410; 143405 → 122489; 127759 → 127760; 125112 → 125129; 111992 → 112006.
- **Billericay, Laindon**: 53845 → 53848; 131703 → 131752; 131653 → 131697; 52951 → 52946 (guess); 43190 PK Autos shares 43181.
- **Upminster, Hornchurch**: 103203 → 103206; 107841 → 107856; 125198 → 125201; 121776 → 121852; 121720 → 121721; 121721 → 121706; 96497 → 96489; 71972 → 102584; 60033 → 102585; 72231 → 72271; 91034 → 91060; 91883 → 70530.
- **Romford, Collier Row**: 59778 → 59774; 72849 and 72870 → 72859; 140234 → 140244; 59090 → 62412.
- **Gidea Park, Harold Wood, Harold Hill**: 13910 → 14021; 11765 → 11803; 13705 Wymans → 11786; 20046 → 19913; 14739 → 10951; 10961 → 21090 (guess, the pin is also near 21087); 24107 → 24028 (guess).

## Wrong names and kinds in the game

- Names: 92906 "Stanford Rivers Service Station" is Roding Garage. 125975 "Computer Talk Ltd" is KSW Auto Services. 107856 "Cranham Car Dealership", 125201 "MJS BLING BEAUTIQUE", 96489 "Fairclean" (J & J Tyres), 11786 "Dummy Dashers clothing" (Wymans), 52951 "BILLERICAY FUEL EXPRESS (OPT)" and 91883 "ATS Euromaster" are also wrong for the garage. Most other garages have no name in the game.
- Garage names that changed: 41423 is now JSW Autoworks, 41433 Brentwood MOT Centre, 41446 Steer Brentwood, 71861 Richmond Road Garage, 117653 BEST4U Motors, 117693 Brentwood Service & Repair Centre, 70530 Birchwood Motor Centre, 19913 Steer Harold Wood, 13951 Steer Faringdon, 62412 Romford Car Body Repairs.
- Kind "home" but a garage: 116648, 116642, 23862, 24988, 106887, 24028, 118231, 109564, 116006, 125129, 143388, 100660, 103206, 112006, 48825, 43181, 43178, 52946, 133662, 135511, 109734, 121852, 121721, 72271, 17734, 71861, 72859, 60166, 55591, 60949, 62412, 11324, 10951.
- Kind "small": 37988, 144703, 91036, 70530. The others are "generic" or "shop".

## Left out

- **Closed for good (8)**: 20125 Road Runner Tyres, 38587 Shenfield Auto Services, 41472 ATS Euromaster, 75375 Buffalo Autos, 76004 Elm Park Tyres (now D's Tyres), 118211 Redbridge Diesels, 125971 S X Tyre Services, 130021 P & P Motor Engineers.
- **Closed for now (4)**: 22654 Brentwood Vehicle Repairs, 52787 M & I Autos, 103547 Freeway Engines, 143390 Repair Refurb Your Ride.
- **There, but I could not settle which building (3)**: 59496 Allen & Hall Motor Engineers (its pin is inside the large block 59514), 72199 Grove Garage (behind 84 Douglas Road, perhaps 72156 or 72162), 96482 Dymond MOT (138 to 146 Upminster Road, perhaps 96519 or near 96537).
- **Moved (1 of the 48)**: 64302 Romford Clutch and Service Centre is now at Old Stable Yard, Sandpit Lane, Brentwood; no plot found there.
- **Not found on the map, or no building visible (the other 47)**: 11799 LED Tyres, 11821 Gem-Tech Motors, 13505 MJC Garages, 13753 JDM Automotive, 18539 Mercury, 19784 Andrew Everett Garage, 22343 Brentwood Car & Commercial MOT Centre, 22403 Leecotts Motors, 24049 Ashwells Body Repair, 30631 Pro-Stripe Bodyworks, 38599 Mountnessing Coachworks, 41425 Halfords Autocentre, 41431 Emerald Automotive, 46779 Sun Street Garage, 53906 C P Autos, 54705 Collier Row Service Centre, 55420 B P Garage, 55611 D J T MOT Test Centre, 59797 BTB Garage, 59844 Universal Motors, 62783 F Slate Vehicle Repairs, 62799 P & R Motors, 72730 Romford Garage, 79390 Car Repairs Romford, 82198 Chase Autos UK, 83425 BB Motors Solution, 84841 J Enkel & Sons, 92732 Glenwood Autos, 95771 A & S Automotive, 100935 C & S Autos, 103459 Kavanagh Motors, 110506 GWS Bodyshop, 111353 Xtreme Customs, 111994 Paul Waters Motor Co, 115424 Stimpson Car Resprays, 117646 Brentwood Classic Workshops, 119318 S D Autos, 121713 Wilson's Bodywork, 124541 S & S Vehicle Services, 125981 ChipsAway, 130777 Laindon Panel Craft, 130808 Amethyst MOT Centre, 140494 Sudden Impact, 140549 Coachworks, 143399 M S Motortech, 144761 Kerbside Motors, 144765 Oakdene Autos.

## Guesses worth knowing

Every `-sources.md` says what was guessed; backs and sides are mostly plain guesses shaped by the height survey.

- **Front not seen (31)**, a plain workshop front was drawn: 10951, 13950, 17734, 24028, 30676, 52946, 53848, 53931, 70530, 72725, 102584, 102585, 103519, 109564, 109734, 111961, 111962, 116642, 116648, 118231, 121704, 121706, 122489, 130877, 140801 and `gr_new_1`, `2`, `4`, `5`, `7`, `8`.
- **Sign wording guessed**: 72026 (REPAIRS), 76018, 103206, 117693, 121852, 140244. Sign seen but not readable, left blank: 19908, 71854, 130754.
- **125975 KSW Auto Services**: which unit in the courtyard is the garage is not known.
- **19743**: the height survey shows almost no building there.
- **140415**: the small part at the front right corner is drawn as a 3 m flat roof, a guess.

## Sources

- Open photos (Wikimedia Commons, Geograph and Mapillary, 2015 or later) were used for 17 models: 11791, 15815, 23862, 43178, 55445, 55586, 55591, 56331, 59774, 60949, 63775, 63991, 72859, 92906, 100660, 127760, 133662. Credits are in the manifest. For the others `credit` is null.
- Google Maps and Street View were only looked at. No Google image is in this folder, the models or the previews.
- Heights and roof shapes come from Environment Agency LIDAR. If the models go into the game, show this once: "Contains Environment Agency information © Environment Agency and database right, Open Government Licence v3.0". The outlines of `gr_new_7` and `gr_new_8` need "© OpenStreetMap contributors".

## Rebuild and checks

- `blender --background --python build_garages.py`, then `render_previews.py`, `overview.py` and `write_notes.py` (usage in the first lines). A build of all plots replaces every GLB and `garages.blend`.
- Previews of the new ones come out as `gr_90000n.png` and must be renamed to `gr_new_n.png`.
- Render with one or two Blender processes. With six at once most pictures came out black; I did not find out why.
- 27 Dec: `ta_core.py` here has a new `clip()`. The old one lost roof corners or covered yards on some plots (41423, 125975, 92906, 140415 and others). `pubs/`, `harold/` and other sets have their own copies with the old code; I did not change them. The same roof check on `pubs/` and `harold/` found no missing roof parts (the open yards at 11039 and 16264 are meant to be open). The other sets were not checked for it.
- Last checks: `check.py` no problems in 141 models, `check_open.py` no open or overhanging roofs.
