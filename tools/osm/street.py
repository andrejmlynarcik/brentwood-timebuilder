"""Turns an Overpass extract (traffic signals, bus stops, lamps, station, platforms) into
public/data/brentwood-street.json. Kept apart from brentwood.json so plot ids never change.
Usage: python3 tools/osm/street.py <overpass.json>   (query in the docstring below)

[out:json];(node["highway"~"traffic_signals|bus_stop|street_lamp"](51.607,0.287,51.630,0.321);
node["railway"="station"](51.607,0.287,51.630,0.321);way["railway"="platform"](51.607,0.287,51.630,0.321););out geom;
"""
import json, math, sys

src = json.load(open(sys.argv[1]))
city = json.load(open("public/data/brentwood.json"))
r6 = lambda v: round(v, 6)
out = {"signals": [], "lamps": [], "stops": [], "platforms": [], "station": None, "tracks": []}
for e in src["elements"]:
    t = e.get("tags", {})
    if e["type"] == "node":
        p = [r6(e["lon"]), r6(e["lat"])]
        hw = t.get("highway")
        if hw == "traffic_signals": out["signals"].append(p)
        elif hw == "street_lamp": out["lamps"].append(p)
        elif hw == "bus_stop" and t.get("public_transport") != "stop_position":
            out["stops"].append(p + [t.get("name", "")])
        elif t.get("railway") == "station":
            out["station"] = {"c": p, "name": t.get("name", "Station"), "line": t.get("line", "")}
    elif e["type"] == "way" and t.get("railway") == "platform":
        out["platforms"].append({
            "ref": t.get("ref", ""),
            "roof": 1 if t.get("shelter") == "yes" else 0,
            "g": [[r6(n["lon"]), r6(n["lat"])] for n in e["geometry"]],
        })

# Join the rail pieces into through tracks, west to east.
rail = [[tuple(p) for p in line] for line in city["rail"]]
used = set()
def length(l): return sum(math.dist(a, b) for a, b in zip(l, l[1:]))
starts = sorted(range(len(rail)), key=lambda i: min(rail[i][0][0], rail[i][-1][0]))
for i in starts:
    if i in used or len(rail[i]) < 5: continue
    line = rail[i] if rail[i][0][0] < rail[i][-1][0] else rail[i][::-1]
    if line[0][0] > 0.28: continue
    used.add(i)
    track = list(line)
    while True:
        end = track[-1]
        cands = [(length(rail[j]), j) for j in range(len(rail)) if j not in used and end in (rail[j][0], rail[j][-1])]
        if not cands: break
        _, j = max(cands)
        used.add(j)
        nxt = rail[j] if rail[j][0] == end else rail[j][::-1]
        track += nxt[1:]
    out["tracks"].append([list(p) for p in track])

json.dump(out, open("public/data/brentwood-street.json", "w"), separators=(",", ":"))
print({k: (len(v) if isinstance(v, list) else v) for k, v in out.items()})
for t in out["tracks"]: print(len(t), t[0], t[-1])
