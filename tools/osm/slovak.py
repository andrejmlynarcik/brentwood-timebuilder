"""What tiles.py does differently for Bratislava: how tall each building is, what it looks like,
and what its name says about it."""
import re, statistics
from shapely import STRtree

# The parts of the districts, by name, for the map tiles nearest to them.
AREAS = [
    ("Staré Mesto", 17.1085, 48.1437), ("Hrad", 17.1000, 48.1420), ("Vydrica", 17.0975, 48.1405),
    ("Obchodná", 17.1125, 48.1485), ("Dunajská", 17.1190, 48.1455), ("Eurovea", 17.1230, 48.1410),
    ("Downtown", 17.1275, 48.1435), ("Blumentál", 17.1200, 48.1535), ("Námestie slobody", 17.1112, 48.1530),
    ("Hlavná stanica", 17.1065, 48.1585), ("Palisády", 17.1025, 48.1475), ("Slavín", 17.0996, 48.1530),
    ("Horský park", 17.0925, 48.1565), ("Mudroňova", 17.0890, 48.1480), ("Machnáč", 17.0850, 48.1545),
    ("Kalvária", 17.0975, 48.1605), ("Koliba", 17.1064, 48.1690), ("Vinohrady", 17.1150, 48.1640),
    ("Sad Janka Kráľa", 17.1097, 48.1348), ("Incheba", 17.0990, 48.1345), ("Lido", 17.1255, 48.1345),
    ("Dvory", 17.1035, 48.1240), ("Háje", 17.1149, 48.1200), ("Ovsište", 17.1300, 48.1217),
    ("Lúky", 17.1035, 48.1055), ("Draždiak", 17.1155, 48.1065), ("Lúky juh", 17.1150, 48.0975),
    ("Janíkov dvor", 17.1040, 48.0915), ("Slnečnice", 17.1140, 48.0910), ("Kopčany", 17.0875, 48.1133),
    ("Matadorka", 17.0936, 48.1200), ("Stará Petržalka", 17.0895, 48.1260), ("Kapitulský dvor", 17.0790, 48.1236),
    ("Antolská", 17.1240, 48.1010),
    # Ružinov
    ("Nivy", 17.1314, 48.1500), ("Mlynské nivy", 17.1413, 48.1445), ("Ružová dolina", 17.1425, 48.1514),
    ("Starý Ružinov", 17.1382, 48.1562), ("Štrkovec", 17.1491, 48.1604), ("Trávniky", 17.1576, 48.1535),
    ("Ružinov", 17.1645, 48.1493), ("Ostredky", 17.1686, 48.1603), ("Pošeň", 17.1715, 48.1530),
    ("Trnávka", 17.1668, 48.1695), ("Prievoz", 17.1679, 48.1430), ("Pálenisko", 17.1542, 48.1348),
    ("Vlčie hrdlo", 17.1754, 48.1290), ("Vlčie hrdlo", 17.1580, 48.1080),
    # Nové Mesto
    ("Kramáre", 17.0900, 48.1679), ("Ahoj", 17.1139, 48.1775), ("Vtáčnik", 17.1180, 48.1683),
    ("Slovany", 17.1299, 48.1729), ("Zátišie", 17.1372, 48.1743), ("Ľudová štvrť", 17.1347, 48.1694),
    ("Tehelné pole", 17.1322, 48.1615), ("Pasienky", 17.1439, 48.1663), ("Mierová kolónia", 17.1584, 48.1749),
    # West: Karlova Ves, Dúbravka and Devín
    ("Karlova Ves", 17.0385, 48.1635), ("Dlhé diely", 17.0465, 48.1565), ("Kútiky", 17.0295, 48.1605),
    ("Riviéra", 17.0360, 48.1560), ("Botanická záhrada", 17.0410, 48.1520), ("Patrónka", 17.0285, 48.1670),
    ("Staré Grunty", 17.0080, 48.1630),
    ("Dúbravka", 17.0360, 48.1885), ("Záluhy", 17.0240, 48.1900), ("Bory", 17.0510, 48.1875),
    ("Devín", 16.9850, 48.1745), ("Devínska Kobyla", 17.0000, 48.1830),
]

SAYS = [
    ("civic", r"škol|školk|gymnázi|\b(zš|mš|sš)\b|kostol|chrám|kaplnk|kláštor|nemocnic|poliklini|ambulanci|\búrad|"
              r"veľvyslanec|embassy|múze|museum|galéri|gallery|divadl|theat|internát|univerzit|universit|fakult|"
              r"faculty|knižnic|library|minist|súd\b|polícia|hasič|radnic|palác|škôlk|akadémi|academy|school|"
              r"church|jasl|filharm|parlament|štadión|športov|zimný|plaváreň|telocvič|dom kultúry|centrum voľného|"
              r"štátny ústav|inštitút|synag|cintorín|stanica"),
    ("shop", r"reštaur|restaur|krčm|\bpub\b|\bbar\b|kaviar|caf[eé]|coffee|pizz|potravin|lekáreň|tesco|billa|lidl|"
             r"kaufland|yeme|hostin|pivn|bistro|\bshop|obchod|market|drogéri|pekár|cukrár|kníh|predajň|fresh|"
             r"jedl|burger|kebab|sushi|vináreň|optik|kvet"),
]

# Names of things that are no business of a passer-by.
NOT_NAMES = re.compile(r"^(blok|vchod|garáž|trafostanica|výmenník|kotolňa|sklad|unimobunka)\b|^[\d/ .-]+$", re.I)


def in_box(c, x0, y0, x1, y1):
    return x0 <= c[0] <= x1 and y0 <= c[1] <= y1


class Heights:
    """The height of a building, from the map where it says, and otherwise from its neighbours."""

    def __init__(self, buildings, parts, geom):
        self.parts = [(geom(p), p) for p in parts]
        self.part_tree = STRtree([g for g, _ in self.parts])
        known = []
        for b in buildings:
            g = geom(b)
            h = self.told(b, g)
            if h and g.area > 70:
                known.append((g.centroid, h))
        self.known = known
        self.tree = STRtree([p for p, _ in known])

    def one(self, b):
        if b["height"]:
            return b["height"]
        return b["num_floors"] * 3 + 1.4 if b["num_floors"] else None

    def told(self, b, g):
        h = self.one(b)
        if not b["has_parts"]:
            return h
        # Towers on a low base, and the like: the height most of the ground is covered to.
        tops, area = 0, 0
        for i in self.part_tree.query(g, predicate="intersects"):
            shape, p = self.parts[i]
            top = self.one(p)
            if top and shape.intersection(g).area > 0.5 * shape.area:
                tops += top * shape.area
                area += shape.area
        return tops / area if area > 0.3 * g.area else h

    def of(self, b, g, kind):
        h = self.told(b, g)
        if h:
            return min(180, max(2.4, h))
        if kind == "small" or g.area < 45:
            return 3
        near = [self.known[i] for i in self.tree.query(g.centroid.buffer(70), predicate="intersects")]
        if len(near) >= 3:
            return min(26, statistics.median(h for _, h in near))
        return 7.5 if g.area < 400 else 9


def style(b, c, area, h, kind, old_town, petrzalka, outer):
    """One letter for what an ordinary building looks like: p panel block, t tenement of the 19th
    and early 20th century, o the walled town, f plain flat-roofed block, m new flats, g glass
    offices, v villa. The letters are read by src/components/game/houses/slovak.ts."""
    floors = (h - 1.4) / 3
    cls = b["class"]
    if kind == "small":
        return None
    if old_town:
        return "o"
    if in_box(c, 17.1168, 48.1373, 17.1345, 48.1493) and floors > 6 and not petrzalka and c[1] < 48.1455:
        return "m" if cls in ("apartments", "residential") else "g"
    if cls in ("office", "commercial") and floors > 4.5:
        return "g"
    if petrzalka:
        if c[1] < 48.0945 and floors > 1.6:
            return "m"
        if floors > 3.4 and cls in ("apartments", "residential", None, "dormitory"):
            return "p"
        return "v" if area < 260 and floors < 3.6 and kind == "home" else "f"
    if floors > 7.5:
        return "p" if cls in ("apartments", "residential", "dormitory") else "f"
    if outer:  # Nové Mesto and Ružinov: family houses between plain blocks of the 1950s and later
        return "v" if area < 480 and floors < 4.6 and kind == "home" else "f"
    west = c[0] < 17.1035 or c[1] > 48.1560
    if west:
        return "v" if area < 480 and floors < 4.6 else "f" if floors < 7.5 and area > 700 else "t"
    # The town outside the walls: tenements, with a plain block of the 1930s to 1970s here and there.
    block = (int(c[0] * 1100) * 7919 + int(c[1] * 1700) * 104729) % 100
    return "f" if area > 1500 or block < 26 or kind == "civic" and area > 900 else "t"
