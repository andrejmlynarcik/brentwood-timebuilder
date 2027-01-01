# Waste and recycling companies

Trash collection, scrap and recycling companies are a kind of business the player can buy, like garages and petrol stations. The lists, sources and models are below; figures are in `TUNING.waste` in `src/game/economy.ts` as placeholders.

## Gameplay

- Each listed plot is flagged `waste` as a tile loads (`src/game/waste.ts`, Bratislava's in `src/game/bratislava/places.ts`), takes the name in the list, and is run like any other business (`Trade` / `Business` = `waste`, crowd = waste-collection contracts from homes and businesses; staff = collectors; stock = disposal, landfill tax and fuel).
- A built waste company also counts as one garbage team for the council's garbage service (`tally()` adds it to `stations.garbage`), so it clears the streets even without hired collectors, like a council depot. Running the business earns the contracts profit on top.
- OLO, Grove Farm and ?pep have hand-made GLB models; the other waste companies use the city's ordinary building model from their plot outlines.

## Sites

### Brentwood

| Plot | Name | Source |
| ---- | ---- | ------ |
| 22005 | Grove Farm Recycling Centre | Grove Farm, Brook Street (the licensed scrap-metal yard of South East Metals and RJ Waste skip hire; satellite and Street View January 2027, reference only). `tools/blender/waste/grovefarm.py`, `wa_22005.glb` (37 KB meshopt): dark blue-grey corrugated steel shed with shallow dark grey gable roof and pale roof lights, two roller shutters, personnel door, dark green GROVE FARM RECYCLING / SCRAP METAL ? SKIP HIRE boards; fenced yard with yellow bay lines, blue site office cabin, coloured skips, crushed-car bales, scrap heaps, an orange material handler, weighbridge plate and roadside RECYCLING sign. |
| 23055 | Coxtie Green Recycling Centre | Coxtie Green Road CM14 5PN, Essex County Council's household waste recycling centre operated by Veolia Environmental Services (OpenStreetMap way 147249667; Love Essex, January 2027). The long shed plot at the site. |
| 28703 | G J Bowmer Waste Disposal | G J Bowmer (Waste Disposal) Limited, Brentwood; tile name GJ Bowmer (Overture). |
| 98278 | Gerpins Lane Recycling Centre | Gerpins Lane Reuse and Recycling Centre, Rainham, East London Waste Authority (OpenStreetMap way 182862927). |

### Bratislava

| Plot | Name | Source |
| ---- | ---- | ------ |
| 1042099 | OLO | Iv?nska cesta 22, OLO a.s. head office/customer centre; January 2027 Street View and satellite (reference only). `tools/blender/bratislava/olo.py`, `ba_1042099.glb`. |
| 1071421 | ?pep likvid?cia odpadu | ?pep waste-disposal shed; January 2027 satellite and Street View (reference only). `tools/blender/bratislava/spep.py`, `ba_1071421.glb`. |

### London

| Plot | Name | Source |
| ---- | ---- | ------ |
| 2050446 | Western Riverside Refuse and Recycling Centre | Smugglers Way, Wandsworth (Western Riverside Waste Authority), named in the Overture tiles. |
| 2164210 | Veolia | Veolia depot, Old Kent Road area, named in the Overture tiles. |
| 2230182 | Northumberland Wharf Waste Transfer Station | Tower Hamlets, named in the Overture tiles. |
| 2230898 | Bywaters | Bywaters waste management and recycling depot, Bow, named in the Overture tiles. |

## Guesses and simplifications

- Colours and materials of Grove Farm, OLO and ?pep follow the January 2027 Street View and satellite views; they are representative summaries, not measured elevations.
- Sign wording on Grove Farm combines the real address and trades (`GROVE FARM RECYCLING`, `SCRAP METAL ? SKIP HIRE`); the green board is a chosen colour, not a sampled brand logo. OLO's yellow/grey colours and stacked letters follow the front seen in Street View.
- Waste-company positions, prices and profits are placeholders for Andrej to tune.
