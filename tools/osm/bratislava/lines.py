"""Reads the tram, bus and trolleybus lines of Bratislava from OpenStreetMap into
tools/osm/bratislava/lines.json, which network.py turns into the lines of the game. It needs only
a few dozen small requests; run it again when the lines change.
Usage: python3 tools/osm/bratislava/lines.py <folder of overture_download.py> <folder for replies>
"""
import json, os, sys, time, urllib.request
import pyarrow.parquet as pq
from shapely import wkb

src, cache = sys.argv[1], sys.argv[2]
API = "https://www.openstreetmap.org/api/0.6"
# Lines that run in the Old Town or in Petržalka by day; night lines and those that only end at
# its edge are left out.
TRAMS = {"1", "3", "4", "9"}
BUSES = set("20 21 23 25 26 29 30 31 32 35 36 37 39 40 42 43 44 45 47 50 60 61 63 70 71 72 78 80 83 84 87 88 90 91 92 93 94 95 98 99 129 147 192".split())
# Stops that between them see every one of those lines.
HUBS = {
    "Hlavná stanica", "Hodžovo nám.", "Zochova", "Most SNP", "Poštová", "Farského", "Jungmannova", "Centrum",
    "Jasovská", "Antolská", "Južné mesto", "Šafárikovo nám.", "Nové SND", "Kapitulský dvor", "Ovsište",
    "Kopčany, sídlisko", "Vlastenecké nám.", "Blumentál", "Autobusová stanica", "Račianske mýto", "Chatam Sófer",
    "Búdková", "Slavín", "Holíčska", "Americké nám.", "Pod stanicou",
    # West districts: Karlova Ves, Dúbravka and Devín
    "Patrónka", "Zoo", "Hrad Devín", "Pri kríži", "Kútiky", "OC Bory", "Dlhé diely", "Dúbravská cesta",
    "Slovanské nábr.", "Švantnerova", "Televízia",
}


def get(path):
    file = os.path.join(cache, path.replace("/", "_"))
    if not os.path.exists(file):
        ask = urllib.request.Request(f"{API}/{path}", headers={"User-Agent": "map-import/1.0"})
        with urllib.request.urlopen(ask, timeout=60) as r, open(file, "wb") as f:
            f.write(r.read())
        time.sleep(1.2)
    return json.load(open(file))["elements"]


# Vodná veža has no poles in the data, only the points on the track where line 4 stops.
places, hubs = {}, {"Vodná veža": ["11802463536", "11802463537"]}
for i in pq.read_table(f"{src}/infrastructure.parquet").to_pylist():
    ref = i["sources"][0]["record_id"].split("@")[0]
    at = wkb.loads(i["geometry"]).centroid
    name = (i["names"] or {}).get("primary")
    places[ref] = (name, round(at.x, 6), round(at.y, 6))
    if name in HUBS and i["class"] in ("bus_stop", "platform") and ref[0] == "n":
        hubs.setdefault(name, []).append(ref[1:])

routes = {}
for ids in hubs.values():
    for node in ids[:3]:
        for e in get(f"node/{node}/relations.json"):
            t = e["tags"]
            wanted = TRAMS if t.get("route") == "tram" else BUSES if t.get("route") in ("bus", "trolleybus") else ()
            if t.get("ref") in wanted and "Bratisla" in t.get("network", ""):
                routes[e["id"]] = e

lines, stops, tracks = {}, {}, {}
for e in sorted(routes.values(), key=lambda e: e["id"]):
    t = e["tags"]
    tram = t["route"] == "tram"
    codes = []
    for m in e["members"]:
        # A tram stops at a point on its track; a bus at the pole on its side of the road.
        if not m["role"].startswith("stop" if tram else "platform"):
            continue
        code = m["type"][0] + str(m["ref"])
        codes.append(code)
        if places.get(code):
            stops[code] = places[code]
    if tram:
        # The tracks come with the lines, because the Overture data lacks those over the Old Bridge.
        full = get(f"relation/{e['id']}/full.json")
        nodes = {n["id"]: (round(n["lon"], 7), round(n["lat"], 7)) for n in full if n["type"] == "node"}
        ways = {w["id"]: w for w in full if w["type"] == "way"}
        for m in e["members"]:
            if m["type"] == "way" and not m["role"] and m["ref"] in ways:
                tracks[m["ref"]] = [nodes[n] for n in ways[m["ref"]]["nodes"]]
    line = lines.setdefault(t["ref"], {"no": t["ref"], "kind": t["route"], "ways": []})
    line["ways"].append({"from": t.get("from"), "to": t.get("to"), "stops": codes})
json.dump(
    {"stops": stops, "tracks": [tracks[i] for i in sorted(tracks)], "lines": sorted(lines.values(), key=lambda l: (l["kind"] != "tram", int(l["no"])))},
    open("tools/osm/bratislava/lines.json", "w"), ensure_ascii=False, separators=(",", ":"),
)
for l in lines.values():
    print(l["kind"], l["no"], [f"{w['from']} > {w['to']} ({len(w['stops'])})" for w in l["ways"]])
