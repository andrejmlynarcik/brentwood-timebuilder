"""The buildings with a model of their own in landmarks.py, by plot id, and the streets outside the
walls that core.py models house by house, as boxes of west, south, east, north."""
LANDMARKS = {
    "castle": 1006174, "martin": 1008519, "michael": 1008615, "townhall": 1010864, "primate": 1010880,
    "bluechurch": 1012706, "theatre": 1010887, "president": 1011046, "ufo": 1008355, "newtheatre": 1014374,
    "slavin": 1006848, "reduta": 1010794, "museum": 1010813, "radio": 1011427, "station": 1009670,
    "bank": 1013141, "market": 1010926, "euroveatower": 1014273, "trinity": 1008939, "jesuit": 1010853,
    "franciscan": 1010841, "clarissine": 1008547, "carlton": 1010860, "parliament": 1006073,
    "aupark": 1008319, "eurovea": 1014262, "synagogue": 1011236, "gothictower": 1010768,
    "fountain": 1015784, "cumil": 1015785, "column": 1015783, "ganymede": 1015786,
}
CORE = [
    (17.1055, 48.1402, 17.1106, 48.1424),  # Hviezdoslavovo námestie and the streets to the river
    (17.1103, 48.1420, 17.1135, 48.1462),  # Štúrova, Laurinská and Námestie SNP
    (17.1076, 48.1455, 17.1130, 48.1490),  # Obchodná
    (17.1030, 48.1408, 17.1052, 48.1436),  # Židovská and Kapitulská under the castle
]

# The big halls and shopping centres of Petržalka, drawn by centres.py.
CENTRES = {
    "incheba": 1005883, "expoarena": 1008315, "expohall": 1008314, "expoentry": 1005885, "sportmall": 1005882, "expohotel": 1005877,
    "auparkmall": 1010760, "tescopetrzalka": 1005310, "danubia": 1003089,
}

# Boats moored on the Danube, which the map draws as buildings in the river. Drawn by boats.py.
BOATS = (1003845, 1005898, 1005914, 1005917, 1008361, 1008375, 1008377, 1010784, 1015755)
