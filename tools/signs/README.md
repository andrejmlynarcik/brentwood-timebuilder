# Shop names on finished models

`python tools/signs/signs.py tools/signs/<town>.json` adds the names to the GLBs in `public/models/`. Run it again after a model is rebuilt or goes through `gltf-transform optimize`, which drops them. It replaces the names it added before.

The names were read in Street View (viewed only) and checked against Overture places of December 2026. Shenfield's notes are in `tools/blender/shenfield/STATUS.md`.

## Ingatestone (photos of April 2024)

- Blank, no name confirmed: 23, 25 and 66 High Street (ways 139781478, 139794748, 158592222), the former Piero's (141009803, to let), the empty units in 139781435, and The Crown (141008191), which no listing shows as trading.
- "Family Butchers" is the readable half of the sign; the butcher's own name was hidden.

## Chipping Ongar (photos of October 2026)

- Blank: the four units of plot 103125, the pink shop in 103137, the blue shop in 103108, the library.
- "Bed" in 103108 is what could be read of a longer sign.
- Plot 100700 is The Royal Oak, 99 High Street. The Cock Tavern is at 218 High Street, beside the library, and has no model.

## Upminster (photos of September 2024 to October 2026)

- Blank: 15 and 21 Station Road, the former Costa at 11, the flats over shops at 55-57, the empty unit beside the skin care clinic, 42 and 109 Corbets Tey Road, the boarded shop next to Cake Box.
- The models of the two Art Deco parades and the long curved parade have fewer shopfronts than the street. The Art Deco signs are divided evenly; on the curved parade Studio Florist and Bizara have no front of their own.
- Santa Maria Tattoo (66 Station Road) has no model.

## Hornchurch (photos of 2024 to 2026)

- Blank: the half shop beside Fruit & Veg, the former Poundland, the empty units in ways 791161703, 791161704, 1128954632 and 1135777174, and five fronts in 793014719 (Station Lane), one of which is Da Vinci's but which one couldn't be read.
- Signs under the long canopy of ways 1135777178 and 1135777179 sit on the canopy's edge (`out`), or the camera wouldn't see them.

## Romford (photos of October 2024 to September 2026)

- Blank: the west half of the High Street's north side (trees hide it), 1-2 fronts beside the Market Cafe, 45 and 49 High Street, the new flats on North Street (still to let), the arches on North Street, the former co-operative bank and the hoardings on the market place.
- Palace Amusements was last seen in 2019 and Ali Barbers in 2019, both on South Street; the other names are from 2024 or later.
- Several fronts of The Liberty stand for two or three real shops, so their signs are divided.

## Harold Hill, Harold Wood and Gidea Park (photos of October 2024 to October 2026)

- Blank, no name read: the entrances to the flats on Hilldene Avenue and Farnham Road, 14364, all of The Arcade (14304, 14309) but the hair salon, three units on Petersfield Avenue, 18513:5, and in Gidea Park 78920, 78989, 79195, 83684, 83734, 83857, 83865, 83877 and 83926.
- Older or second-hand names: Hong Kong Garden's sign is from 2018, Pin-Ups, Dogaholic and the two laundry shops from 2018, The Pantry and the pharmacy beside it from 2008 (both still listed in Overture), Tesco Express from 2015. Images (18452) and Good Year (19327) are placed from Overture alone.
- 79188, 79189 and 79190 were modelled facing away from Main Road and have been turned round. The Archers (79186), VA Clinic (79193) and Meteor (79196) still face the wrong way, and can't be turned because their outlines aren't symmetrical: their names are on the road side, on what the model has as a back wall.

## Around the town centres (photos of July 2023 to October 2026)

Files `brentwood-core.json`, `towns-a.json` and `towns-b.json`. Most buildings there are houses, flats and yards with no sign.

- Central Brentwood, blank: the two empty fronts at 7 Coptfold Road, the shop to let at 6 Ingrave Road (Lunch Bucks), the side of The Spread Eagle. The convenience store and Solar Armour on Ongar Road were last seen in 2023; both are still in Overture.
- Romford: the Brewery Walk names were last seen in 2017. VIP Nails, Dr Gadgets, Prickly Pear and The Fragrance Boutique are still in Overture, the last two placed by unit number with guessed colours. The two units between them, once Vida, are blank.
- Hornchurch: 91277 is Stirling House; the shop beside its door is for sale and blank.
- Upminster, blank: the taxi office in Wilson Close and the building beside Aldi, neither seen from a road.
- Ingatestone: Stones is now Noka, and 123976 is The New Folly, a surgery. Nothing to name around Shenfield and Ongar.
