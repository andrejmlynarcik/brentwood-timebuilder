"""The buildings with a model of their own in landmarks.py, by plot id, and the streets outside the
walls that core.py models house by house, as boxes of west, south, east, north."""
LANDMARKS = {
    "castle": 1006174, "martin": 1008519, "michael": 1008615, "townhall": 1010864, "primate": 1010880,
    "bluechurch": 1012706, "theatre": 1010887, "president": 1011046, "ufo": 1008355, "newtheatre": 1014374,
    "slavin": 1006848, "reduta": 1010794, "museum": 1010813, "radio": 1011427, "station": 1009670,
    "bank": 1013141, "market": 1010926, "euroveatower": 1014273, "trinity": 1008939, "jesuit": 1010853,
    "franciscan": 1010841, "clarissine": 1008547, "carlton": 1010860, "parliament": 1006073,
    "aupark": 1008319, "eurovea": 1014262, "synagogue": 1011236, "gothictower": 1010768,
    "sng": 1010779, "esterhazy": 1010787, "dessewffy": 1010788,
    "devin": 1008370, "parkinn": 1008360, "avance": 1010798, "ministry": 1010796, "municipal": 1010800,
    "razus1": 1010777, "razus2": 1010778,
    "fountain": 1015784, "cumil": 1015785, "column": 1015783, "ganymede": 1015786,
    # East districts: Nivy, Ružinov, Koliba
    "nivy": 1021598, "nivytower": 1021653, "polus": 1025820, "r1": 1031729,
    "avion": 1041968,
    # Stadiums in Ružinov and Nové Mesto
    "dzurilla": 1028775, "nepela": 1025046,
    # The roofed open-air market in Ružinov
    "mileticova": 1024717,
    # Fontána Družba on Námestie slobody
    "druzba": 1042530,
    # West districts: Devín, Karlova Ves and Dúbravka
    "devincastle": 1042534, "botanicka": 1053833, "zoo": 1000620, "kozma": 1045479, "duchsvaty": 1048442,
    # The round church in Lúky, Petržalka, next to Lidl Lúky juh
    "kostolluky": 1010138,
    "kamzik": 1054591,
    # Tyršovo námestie and the high-rise cluster along Einsteinova, Petržalka
    "tyrsovo": 1012486, "ebc": 1012506, "spectrum": 1012465, "fuxova": 1012474, "vodotika": 1014139,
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

# The buildings round the lake Veľký Draždiak, drawn from photos by lake.py.
LAKE = {
    "drazdiakhaus": 1010205, "hauswing": 1010204, "medissimo": 1010200, "procare": 1010192, "sporthall": 1010193, "airdome": 1010195,
    "centrum": 1010194, "centrumeast": 1010271, "centrumnorth": 1010268, "centrumend": 1010269, "surfroof": 1010275, "oaza": 1010199,
    "beachroof": 1010198, "gazebo": 1010196, "university": 1010288, "podskolou": 1010286, "sutrovka": 1010290, "bufet": 1010280, "klimenta": 1010267,
    "hospitalpark": 1011990, "hospitalwest": 1011992, "hospitalmid": 1011993, "hospitaladult": 1011994, "hospitalfront": 1011995,
    "hospitaleast": 1011996, "hospitalbirth": 1011997, "hospitalwomen": 1011998, "hospitalcore": 1011999, "hospitalpath": 1012000,
    "hospitalnorth": 1012001, "hospitalround": 1012002, "hospitalgas": 1012003, "dormitory": 1011988, "antolska4": 1011989,
    "rezidencia": 1011991, "horaren": 1012020,
}

# The schools and nurseries of Petržalka, drawn by schools.py in the look of the one at Budatínska 61, with the
# name over the entrance. A site with two buildings has its name on one of them.
SCHOOLS = {
    # Built to the standard plan of the 1970s and 1980s.
    1014091: "SPOJENÁ ŠKOLA PANKÚCHOVA 6", 1014080: "ZÁKLADNÁ ŠKOLA PANKÚCHOVA 4", 1013942: "GYMNÁZIUM C. S. LEWISA",
    1012140: "ZÁKLADNÁ ŠKOLA DUDOVA 2", 1012145: "OBCHODNÁ AKADÉMIA DUDOVA 4", 1012142: "OBCHODNÁ AKADÉMIA I. KARVAŠA",
    1007789: "ZÁKLADNÁ ŠKOLA HOLÍČSKA 50", 1007589: "ZÁKLADNÁ ŠKOLA NARNIA", 1007678: "ZÁKLADNÁ ŠKOLA BUDATÍNSKA 61",
    1011959: "ŠPECIÁLNA ZÁKLADNÁ ŠKOLA", 1010695: "ZÁKLADNÁ ŠKOLA ČERNYŠEVSKÉHO 8", 1007783: "STREDNÁ ZDRAVOTNÍCKA ŠKOLA",
    1005496: "ZÁKLADNÁ ŠKOLA PROKOFIEVOVA 5", 1012370: "ZÁKLADNÁ ŠKOLA LACHOVA 1", 1011923: "ZÁKLADNÁ ŠKOLA TURNIANSKA 10",
    1012239: "ZÁKLADNÁ ŠKOLA GESSAYOVA 2", 1010630: "ŠKOLA ANIMOVANEJ TVORBY", 1005865: "ZÁKLADNÁ ŠKOLA NOBELOVO NÁM. 6",
    1008131: "SPŠ ELEKTROTECHNICKÁ HÁLOVA 16", 1007909: "ZÁKLADNÁ ŠKOLA TUPOLEVOVA 20", 1015309: "STREDNÁ ŠPORTOVÁ ŠKOLA",
    # Buildings of other shapes.
    1008197: "SPOJENÁ ŠKOLA SVÄTEJ RODINY", 1005488: "ODBORNÉ UČILIŠTE", 1005836: "GYMNÁZIUM ALBERTA EINSTEINA",
    1005741: "ŠKOLA CHRISTA BOTEVA", 1005738: "", 1010650: "BRILLIANT STARS", 1010627: "SOŠ GASTRONÓMIE", 1010632: "",
    1003526: "EVANJELICKÉ LÝCEUM", 1003549: "", 1003577: "SÚKROMNÉ GYMNÁZIUM", 1003532: "", 1007623: "CIRKEVNÉ KONZERVATÓRIUM", 1007592: "",
    1008277: "GYMNÁZIUM MERCURY", 1007683: "ŠKOLA PRE NADANÉ DETI", 1010273: "ZUŠ JÁNA ALBRECHTA", 1010299: "ZÁKLADNÁ ŠKOLA FELIX",
    1010172: "ZÁKLADNÁ ŠKOLA FELIX", 1005858: "ZUŠ FRANTIŠKA OSWALDA", 1015497: "NEMECKÁ ŠKOLA",
    # Nurseries, and the smaller buildings of schools. Those the map calls schools without a name have none here.
    1005822: "MATERSKÁ ŠKOLA BOHROVA 1", 1010154: "MATERSKÁ ŠKOLA TURNIANSKA 6", 1007602: "MATERSKÁ ŠKOLA LIETAVSKÁ 1",
    1010585: "MATERSKÁ ŠKOLA PIFFLOVA 10", 1007911: "MATERSKÁ ŠKOLA ILJUŠINOVA 1", 1008088: "MATERSKÁ ŠKOLA ŠEVČENKOVA 35",
    1007798: "MATERSKÁ ŠKOLA STREČNIANSKA 2", 1007903: "MATERSKÁ ŠKOLA HOLÍČSKA 30", 1010726: "MŠ SV. VINCENTA DE PAUL",
    1008293: "MATERSKÁ ŠKOLA MACHAROVA 1", 1007588: "MATERSKÁ ŠKOLA VYŠEHRADSKÁ 17", 1011953: "MATERSKÁ ŠKOLA BZOVÍCKA 6",
    1008266: "MATERSKÁ ŠKOLA RÖNTGENOVA 16", 1014201: "MATERSKÁ ŠKOLA ŠUSTEKOVA 33", 1012367: "MŠ MÁRIE MAZZARELLOVEJ",
    1010504: "MATERSKÁ ŠKOLA GESSAYOVA 31", 1015389: "MATERSKÁ ŠKOLA BULÍKOVA 25", 1013925: "MATERSKÁ ŠKOLA HAANOVA 9",
    1013968: "MATERSKÁ ŠKOLA JANKOLOVA 8", 1012371: "MATERSKÁ ŠKOLA LACHOVA 31", 1012050: "MATERSKÁ ŠKOLA BRADÁČOVA 4",
    1010399: "MATERSKÁ ŠKOLA ROVNIANKOVA 8", 1013607: "MATERSKÁ ŠKOLA FIALOVÁ", 1005681: "DETSKÉ CENTRUM SRDIEČKO",
    1012133: "TANEČNÁ ŠKOLA", 1011865: "ŠKÔLKA PRE NAŠE DETI",
    **dict.fromkeys((
        1007811, 1007687, 1005493, 1008132, 1007786, 1010444, 1010449, 1010517, 1012127, 1012408, 1010521, 1005683, 1005673, 1005671,
        1005686, 1010625, 1005730, 1012139, 1007974, 1005826, 1003521,
    ), ""),
}
