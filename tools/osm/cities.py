"""What the map scripts need to know about each city. Say which one with the environment variable
CITY, as the scripts in TypeScript do (src/game/city.ts, which holds the same grid):
    CITY=bratislava python3 tools/osm/tiles.py <folder>
"""
import os
from types import SimpleNamespace

NAME = os.environ.get("CITY", "brentwood")
KY = 110540  # metres per degree of latitude, as in src/game/traffic.ts

CITIES = {
    "brentwood": SimpleNamespace(
        west=201_600, south=51_577_500, step=(7_200, 4_500), cols=range(-9, 37), rows=range(-13, 32),
        kx=69200, data="public/data", first_id=10_000, lines="src/game/busLines.json",
        extra="tools/osm/extra_plots.json", bbox=(0.1368, 51.5190, 0.4680, 51.7215), merged=(), under=(), below=(),
    ),
    "bratislava": SimpleNamespace(
        west=17_047_400, south=48_078_000, step=(6_700, 4_500), cols=range(-11, 20), rows=range(0, 29),
        kx=74280, data="public/data/bratislava", first_id=1_000_000,  # so that no id means two plots
        lines="src/game/bratislava/busLines.json", extra="tools/osm/bratislava/extra_plots.json",
        bbox=(16.970, 48.075, 17.181, 48.210),
        districts=("Bratislava-Staré Mesto", "Bratislava-Petržalka", "Nové Mesto", "Bratislava-Ružinov",
                   "Bratislava-Karlova Ves", "Bratislava-Dúbravka", "Devín"),  # as the map data calls them
        merged=((17.1044, 48.136857), (17.104785, 48.136866)),  # the legs of the UFO, part of its model
        under=((17.105061, 48.128784),),  # a car park below the raised Panónska cesta, taller than the road is high there
        below=(((17.104019, 48.140676), 6.7),),  # houses that a raised road has to clear, with the height of their roofs
        also=((12, 13), (13, 13), (14, 12), (14, 13)),  # past the districts: the far ends of two bridges
        # Crossings the Overture lines do not meet at on the ground but the game draws crossing: (lon, lat)
        flyover_extra=((17.0393359, 48.1949441),),  # Agátová over the sunken service road in Dúbravka
    ),
    "london": SimpleNamespace(
        west=-236_000, south=51_462_000, step=(8_000, 5_000), cols=range(0, 27), rows=range(0, 20),
        kx=69300, data="public/data/london", first_id=2_000_000,  # unique London ids, no Brentwood collision
        lines="src/game/london/busLines.json", extra="tools/osm/london/extra_plots.json",
        bbox=(-0.236, 51.462, -0.024, 51.559),
        merged=(), under=(), below=(), also=(),
    ),
}
city = CITIES[NAME]
W, S = city.west / 1e6, city.south / 1e6
DX, DY = city.step[0] / 1e6, city.step[1] / 1e6
KX = city.kx
