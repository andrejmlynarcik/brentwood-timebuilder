"""The schools, nurseries and university buildings of Bratislava's western boroughs (Karlova Ves,
Dubravka and Devin), drawn on their real plots with the architectural look of their district and kind.
Usage (inside Blender, or with blender --background --python):
    blender --background --python tools/blender/bratislava/west_schools.py -- <raw folder> [plot ids...]
Then compress each raw ba_<plot>.glb with gltf-transform optimize --compress meshopt and run register.py.
Sources and guesses are in docs/build/west-schools.md.
"""
import glob
import json
import math
import os
import sys

import bpy
from mathutils import Vector
from shapely.geometry import Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from centres import outer, plan, plant, roof  # noqa: E402
from kit import House, axes, export  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
try:
    OUT
except NameError:
    OUT = os.path.join(REPO, "public", "models")
try:
    ONLY
except NameError:
    ONLY = None


def all_plots():
    out = {}
    for f in glob.glob(os.path.join(REPO, "public", "data", "bratislava", "tiles", "*_*.json")):
        for p in json.load(open(f, encoding="utf8"))["plots"]:
            if p["k"] != "park":
                out[p["id"]] = p
    return out


PLOTS = all_plots()


def plot_shape(pid):
    p = PLOTS[pid]
    return {"c": p["c"], "h": p["h"], "a": p["a"], "k": p["k"], "y": p.get("y"), "n": p.get("n"), "g": [p["g"]]}


COLOURS = dict(
    Wall="ece7d8", Wall2="d8c9a4", Accent="c8673f", Accent2="5d8798", Trim="e8e2d5", Frame="f5f3ec",
    Glass="4d6d7a", GlassDk="314b56", GlassBlue="6f8d9b", Shop="597d8d", Plinth="8f8b81", Brick="9b5942",
    Flat="898781", Roof="8b8a84", Vent="a4a6a3", White="f4f2ec", Dark="343b3d", Letters="2f383a", Leaf="4f7a4a",
    Wood="9a7958", Metal="84898a", Solar="34495e", Red="a74332", Orange="d67c42", Blue="3f6e8a", Yellow="d6ab43",
    Grey="8d9091",
)
GLOW = {"Glass": 0.05, "GlassBlue": 0.05, "GlassDk": 0.04, "Shop": 0.25, "Letters": 0.15, "White": 0.04}

# Palettes are impressions from Mapillary and satellite views of the west (docs/build/west-schools.md).
PALETTES = {
    "nursery_warm": dict(Wall="f1e4c4", Wall2="e8cb86", Accent="d5773f", Accent2="5f8fa1", Trim="ece5d5", Frame="f7f5ef", Glass="516f7c", Plinth="b0644a"),
    "nursery_mint": dict(Wall="e8efe4", Wall2="c7ddcc", Accent="d97a4a", Accent2="6b98a4", Trim="eaf0e8", Frame="f7f5ef", Glass="506e7a", Plinth="a35a46"),
    "nursery_blue": dict(Wall="e8eef1", Wall2="c6d9e0", Accent="e0a03f", Accent2="4f7d95", Trim="e9eef0", Frame="f7f5ef", Glass="4c6c7b", Plinth="9a5b48"),
    "school_warm": dict(Wall="eae0c2", Wall2="dcc17c", Accent="cf6f3f", Accent2="4f8096", Trim="ece6d8", Frame="f5f3ed", Glass="4b6976", Plinth="925f48"),
    "school_pastel": dict(Wall="ece8dd", Wall2="c9d6d8", Accent="d87c54", Accent2="e0b052", Trim="f0ece2", Frame="f6f4ee", Glass="4d6c79", Plinth="9b8f82"),
    "school_white": dict(Wall="f1efe9", Wall2="d8d9d5", Accent="c55d43", Accent2="4f7f95", Trim="f4f2ec", Frame="faf9f5", Glass="4a6774", Plinth="8f8f8a"),
    "school_modern": dict(Wall="eeedeb", Wall2="d2d6d8", Accent="b9825a", Accent2="4f7a90", Trim="f1f1ee", Frame="f8f8f4", Glass="3f5f6d", Shop="4b7488", Plinth="8c9092"),
    "school_village": dict(Wall="ece2c9", Wall2="d7bc8e", Accent="9a6d4f", Accent2="6c8b6d", Trim="efe8d8", Frame="f7f5ef", Glass="4d6a73", Plinth="896552"),
    "campus_white": dict(Wall="e9e7e1", Wall2="d4d4ce", Accent="5b8498", Accent2="a58f78", Trim="e6e1d8", Frame="f6f5f0", Glass="4a6572", Plinth="8e908e"),
    "campus_cream": dict(Wall="e9dfcf", Wall2="cbbba3", Accent="5c8091", Accent2="b26f4e", Trim="e8e1d4", Frame="f4f1e8", Glass="4d6873", Plinth="8f877d"),
    "campus_grey": dict(Wall="dfe1df", Wall2="c2c8c9", Accent="51768a", Accent2="9aa4a5", Trim="e6e7e4", Frame="f2f2ef", Glass="45616e", Plinth="898d8d"),
    "campus_modern": dict(Wall="eef0f1", Wall2="c8d4d8", Accent="4e7d94", Accent2="b9936d", Trim="eef1f1", Frame="f8f8f4", Glass="3a5c6d", Shop="4a7286", Plinth="8d9294"),
    "tower_white": dict(Wall="e7e5df", Wall2="ccd0d0", Accent="547b8f", Accent2="d3b367", Trim="e9e7df", Frame="f2f1eb", Glass="45616d", Plinth="8b8e8d"),
    "tower_blue": dict(Wall="e3e8ea", Wall2="bdd2db", Accent="467b96", Accent2="d49a55", Trim="e8edee", Frame="f0f2f0", Glass="3c5d6d", Plinth="878e90"),
    "tower_warm": dict(Wall="e9e3d7", Wall2="d3c5b0", Accent="a87858", Accent2="527c90", Trim="ece7dd", Frame="f1ede4", Glass="47626d", Plinth="8a857d"),
}

# (plot id): name on the entrance, kind, palette, optional choices.
# Names are ASCII, as on the lettering (the Blender font has no Slovak diacritics). A blank name is an
# annex or building of a site whose main block carries the name.
WEST = {
    # ---------------------------------------------------------------- Devin
    1043271: dict(name="MATERSKA SKOLA KREMELSKA", kind="nursery", palette="nursery_warm", height=5.2),
    1043643: dict(name="ZS A MS DEVIN", kind="school", palette="school_village", height=6.2, floors=2),
    # ---------------------------------------------------------------- Dubravka: nurseries
    1046041: dict(name="MATERSKA SKOLA CABANOVA", kind="nursery", palette="nursery_warm"),
    1047402: dict(name="MATERSKA SKOLA PRI KRIZI", kind="nursery", palette="nursery_mint"),
    1047438: dict(name="MATERSKA SKOLA OZVOLDIKOVA", kind="nursery", palette="nursery_blue"),
    1048441: dict(name="MATERSKA SKOLA GALBAVEHO", kind="nursery", palette="nursery_warm"),
    1048611: dict(name="MATERSKA SKOLA USIAKOVA", kind="nursery", palette="nursery_mint"),
    1048741: dict(name="MATERSKA SKOLA SEKURISOVA", kind="nursery", palette="nursery_blue"),
    1047508: dict(name="MATERSKA SKOLA FEDAKOVA", kind="nursery", palette="nursery_warm"),
    1050127: dict(name="MATERSKA SKOLA DAMBORSKEHO", kind="nursery", palette="nursery_mint"),
    1050205: dict(name="MATERSKA SKOLA BAZOVSKEHO", kind="nursery", palette="nursery_blue"),
    1048195: dict(name="MATERSKA SKOLA SVANTNEROVA", kind="nursery", palette="nursery_warm"),
    1050296: dict(name="CIRKEVNA MS G. B. MOLLOVEJ", kind="nursery", palette="nursery_mint"),
    # ---------------------------------------------------------------- Dubravka: schools
    1048526: dict(name="BRITISH INTERNATIONAL SCHOOL", kind="school", palette="school_modern", mode="modern", vents=4),
    1048525: dict(name="", kind="school", palette="school_modern", mode="modern"),
    1050314: dict(name="GYMNAZIUM BILIKOVA", kind="school", palette="school_warm"),
    1050313: dict(name="", kind="school", palette="school_warm"),
    1050307: dict(name="SUKROMNA ZS WONDERSCHOOL", kind="school", palette="school_pastel"),
    1048717: dict(name="ZAKLADNA SKOLA NEJEDLEHO", kind="school", palette="school_warm"),
    1047412: dict(name="ZAKLADNA SKOLA PRI KRIZI", kind="school", palette="school_pastel"),
    1047417: dict(name="SPS ELEKTROTECHNICKA ADLERA", kind="school", palette="school_warm"),
    1046848: dict(name="SPOJENA SKOLA DOLINSKEHO", kind="school", palette="school_pastel"),
    1048152: dict(name="ZAKLADNA SKOLA SOKOLIKOVA", kind="school", palette="school_warm"),
    1051703: dict(name="ZAKLADNA SKOLA BENOVSKEHO", kind="school", palette="school_pastel"),
    1051710: dict(name="", kind="school", palette="school_white"),
    1051707: dict(name="PEDAGOGICKA AKADEMIA", kind="school", palette="school_white"),
    1051729: dict(name="ZS POTRAVINARSKA", kind="school", palette="school_pastel"),
    1050248: dict(name="SPOJENA SKOLA BAGAROVA", kind="school", palette="school_white"),
    1050246: dict(name="KONZERVATORIUM ALKANA", kind="school", palette="school_pastel"),
    1050073: dict(name="PLAVECKA AKADEMIA", kind="school", palette="school_pastel"),
    # ---------------------------------------------------------------- Karlova Ves: nurseries
    1049275: dict(name="MATERSKA SKOLA MAJERNIKOVA", kind="nursery", palette="nursery_mint"),
    1050795: dict(name="MATERSKA SKOLA L. FULLU", kind="nursery", palette="nursery_warm"),
    1052073: dict(name="MATERSKA SKOLA ADAMIHO", kind="nursery", palette="nursery_blue"),
    1052444: dict(name="MATERSKA SKOLA POD ROVNICAMI", kind="nursery", palette="nursery_mint"),
    1052235: dict(name="MATERSKA SKOLA L. SARU", kind="nursery", palette="nursery_warm"),
    1051960: dict(name="MATERSKA SKOLA KOLISKOVA", kind="nursery", palette="nursery_blue"),
    1050978: dict(name="CENTRUM HAPPY", kind="nursery", palette="nursery_warm", height=4.6),
    1051199: dict(name="MATERSKA SKOLA SUCHOHRADSKA", kind="nursery", palette="nursery_mint"),
    1051203: dict(name="", kind="nursery", palette="nursery_mint"),
    1051224: dict(name="", kind="nursery", palette="nursery_warm"),
    1051238: dict(name="MATERSKA SKOLA BORSKA", kind="nursery", palette="nursery_warm"),
    1053237: dict(name="MS POHODICKA", kind="nursery", palette="nursery_blue", height=6.2),
    # ---------------------------------------------------------------- Karlova Ves: schools and art schools
    1049322: dict(name="SKOLA SV. FRANTISKA", kind="school", palette="school_white"),
    1051241: dict(name="SPOJENA SKOLA SV. FRANTISKA", kind="school", palette="school_white"),
    1051237: dict(name="", kind="school", palette="school_white"),
    1049362: dict(name="GYMNAZIUM ESPRIT", kind="school", palette="school_modern", mode="modern"),
    1049360: dict(name="", kind="school", palette="school_modern", mode="modern"),
    1052933: dict(name="", kind="school", palette="school_white"),
    1052937: dict(name="", kind="school", palette="school_white"),
    1052940: dict(name="", kind="school", palette="school_white"),
    1052941: dict(name="", kind="school", palette="school_white"),
    1052944: dict(name="", kind="school", palette="school_white"),
    1050887: dict(name="ZAKLADNA SKOLA A. DUBCEKA", kind="school", palette="school_pastel"),
    1049554: dict(name="ZAKLADNA SKOLA KARLOVESKA 61", kind="school", palette="school_white"),
    1049589: dict(name="ZUS JOZEFA KRESANKA", kind="school", palette="school_warm"),
    1052947: dict(name="ZUS JOZEFA KRESANKA", kind="school", palette="school_white"),
    1052244: dict(name="GYMNAZIUM LADISLAVA SARU", kind="school", palette="school_white"),
    1052233: dict(name="", kind="school", palette="school_white"),
    1052319: dict(name="SPOJENA SKOLA TILGNEROVA", kind="school", palette="school_pastel"),
    1052289: dict(name="SKOLA FADRUSZOVA", kind="school", palette="school_white"),
    1051567: dict(name="PANEUROPSKA ZS", kind="school", palette="school_modern", mode="modern"),
    1053543: dict(name="SUP VYDRU", kind="school", palette="school_modern", mode="modern"),
    1053500: dict(name="SOS VETERINARNA", kind="school", palette="school_pastel"),
    1052808: dict(name="", kind="school", palette="school_pastel"),
    1053775: dict(name="SPOJENA SKOLA SVRCA", kind="school", palette="school_pastel"),
    1053551: dict(name="SPOJENA SKOLA MOKROHAJSKA", kind="school", palette="school_white"),
    1054256: dict(name="", kind="school", palette="school_white"),
    1054264: dict(name="", kind="school", palette="school_white"),
    1000926: dict(name="SPOJENA SKOLA DUBRAVSKA CESTA", kind="school", palette="school_pastel"),
    1000900: dict(name="", kind="school", palette="school_pastel"),
    # ---------------------------------------------------------------- Comenius University and STU
    1053888: dict(name="STU BLOK A", kind="tower", palette="tower_white"),
    1053896: dict(name="STU BLOK B", kind="tower", palette="tower_white"),
    1053890: dict(name="STU BLOK C", kind="tower", palette="tower_white"),
    1053897: dict(name="STU BLOK D", kind="tower", palette="tower_white"),
    1053889: dict(name="STU BLOK E", kind="tower", palette="tower_white"),
    1053892: dict(name="", kind="campus", palette="campus_grey"),
    1053893: dict(name="", kind="campus", palette="campus_grey"),
    1053894: dict(name="", kind="campus", palette="campus_grey"),
    1053895: dict(name="", kind="campus", palette="campus_grey"),
    1053884: dict(name="STU FEI", kind="campus", palette="campus_grey"),
    1053877: dict(name="FIIT STU", kind="campus", palette="campus_modern", mode="modern"),
    1053875: dict(name="FMFI UK", kind="campus", palette="campus_white", height=10.0, floors=4, vents=6),
    1053785: dict(name="PAVILON G", kind="campus", palette="campus_cream"),
    1053789: dict(name="AULA B1", kind="campus", palette="campus_cream"),
    1053790: dict(name="PAVILON B1", kind="campus", palette="campus_cream"),
    1053804: dict(name="PAVILON B2", kind="campus", palette="campus_cream"),
    1053815: dict(name="AULA CH1", kind="campus", palette="campus_cream"),
    1053816: dict(name="PAVILON CH1", kind="campus", palette="campus_cream"),
    1053831: dict(name="PAVILON CH2", kind="campus", palette="campus_cream"),
    1053840: dict(name="VEDECKY PARK UK", kind="campus", palette="campus_modern", mode="modern"),
    1053838: dict(name="", kind="campus", palette="campus_modern", mode="modern"),
    1053732: dict(name="UNIVERZITNY SPORT UK", kind="campus", palette="campus_grey"),
    1053866: dict(name="STU NANOTECHNOLOGIE", kind="campus", palette="campus_grey"),
    1053868: dict(name="NUKLEARNE CENTRUM", kind="campus", palette="campus_white"),
    # ---------------------------------------------------------------- University halls
    1053392: dict(name="INTERNAT LUDOVITA STURA", kind="campus", palette="campus_cream", floors=6, height=19.0, vents=4),
    1053380: dict(name="INTERNAT L. STURA VB-A", kind="tower", palette="tower_blue", vents=2),
    1053367: dict(name="MANZELSKE INTERNATY UK", kind="campus", palette="campus_cream", floors=4, height=11.0, vents=4),
    1054007: dict(name="ATRIOVE DOMKY UK", kind="campus", palette="campus_cream", floors=4, height=13.0, vents=5),
    1053787: dict(name="STUDENTSKY DOMOV DRUZBA", kind="tower", palette="tower_warm", balconies=True, vents=3),
    1053795: dict(name="", kind="tower", palette="tower_blue", vents=2),
}


class West(House):
    def pane(self, mat, w, s0, s1, z0, z1, d):
        return super().pane(mat, w, s0, s1, z0, z1, d * 2.2)


def colours(palette):
    return {**COLOURS, **PALETTES[palette]}


def height_of(s, cfg):
    if "height" in cfg:
        return cfg["height"]
    kind = cfg["kind"]
    if kind == "nursery":
        if s["h"] <= 7.4:
            return max(4.2, s["h"] - 0.35)
        return 6.1 if s["a"] >= 950 else 5.0
    if kind == "tower":
        return max(12.0, s["h"] - 1.0)
    return max(4.2, s["h"] - 0.5)


def floors_of(s, cfg, z):
    if cfg.get("floors"):
        return cfg["floors"]
    if cfg["kind"] == "nursery":
        return 1 if z < 5.6 else 2
    n = max(1, round((z - 0.7) / 3.0))
    if cfg["kind"] == "tower":
        return max(5, min(16, n))
    return max(1, min(12, n))


def window(h, w, a, b, z0, z1, frame="Frame", glass="Glass"):
    h.pane(frame, w, a - 0.12, b + 0.12, z0 - 0.12, z1 + 0.12, 0.065)
    h.pane(glass, w, a, b, z0, z1, 0.085)
    m = (a + b) / 2
    h.pane(frame, w, m - 0.055, m + 0.055, z0, z1, 0.105)
    zt = z0 + (z1 - z0) * 0.68
    h.pane(frame, w, a, b, zt - 0.04, zt + 0.04, 0.105)


def ribbon(h, w, a, b, z0, z1, frame="Frame", glass="Glass", trim="Trim", bay=2.2, lod=False):
    if b - a < 0.8:
        return
    h.pane(frame, w, a - 0.05, b + 0.05, z0 - 0.10, z1 + 0.10, 0.065)
    h.pane(glass, w, a, b, z0, z1, 0.085)
    if lod:
        return
    n = max(1, min(14, round((b - a) / max(1.0, bay * 0.48))))
    for i in range(1, n):
        s = a + (b - a) * i / n
        h.pane(frame, w, s - 0.045, s + 0.045, z0, z1, 0.105)
    zt = z0 + (z1 - z0) * 0.72
    h.pane(frame, w, a, b, zt - 0.035, zt + 0.035, 0.105)
    h.pane(trim, w, a - 0.12, b + 0.12, z0 - 0.25, z0 - 0.10, 0.06)


def entrance(h, w, cfg, z, floors, kind, m=None, ew=None):
    """Steps, glass doors, a canopy on two posts and the name over it."""
    if w.len < 2.2:
        return None
    m = cfg.get("door_at", 0.5) * w.len if m is None else m
    ew = ew or cfg.get("door_w") or (min(4.4, max(2.4, w.len * 0.17)) if kind == "nursery" else min(5.8, max(3.0, w.len * 0.13)))
    ew = min(ew, w.len - 0.5)
    e0, e1 = m - ew / 2, m + ew / 2
    u = Vector((w.a.x, w.a.y))
    # steps and landing
    for dep, wid, top in ((0.75, ew + 1.4, 0.12), (0.45, ew + 0.8, 0.25)):
        at = w.p(m, 0, dep)[:2]
        h.block("Plinth", at, u, wid, 1.1 if dep == 0.45 else 1.6, 0, top)
    zc = cfg.get("canopy")
    if zc is None:
        zc = min(z - 0.9, 3.2 if floors >= 2 else 2.9)
    dh = min(2.75, zc - 0.12)
    if dh < 1.9:
        dh = max(1.8, zc - 0.04)
    h.pane("Frame", w, e0, e1, 0.28, dh, 0.10)
    mid = (e0 + e1) / 2
    h.pane("Shop", w, e0 + 0.12, mid - 0.07, 0.40, dh - 0.22, 0.13)
    h.pane("Shop", w, mid + 0.07, e1 - 0.12, 0.40, dh - 0.22, 0.13)
    h.pane("Frame", w, mid - 0.07, mid + 0.07, 0.28, dh, 0.16)
    h.pane("Frame", w, e0, e1, dh - 0.20, dh - 0.06, 0.16)
    # canopy
    at = w.p(m, zc, 0.9)[:2]
    h.block("Accent", at, u, ew + 1.1, 1.8, zc, zc + 0.22)
    h.block("Trim", w.p(m, zc - 0.16, 0.96)[:2], u, ew + 1.2, 1.9, zc - 0.16, zc)
    for s in (e0 - 0.42, e1 + 0.42):
        h.block("Trim", w.p(s, (zc + 0.22) / 2, 1.68)[:2], u, 0.16, 0.16, 0, zc + 0.22)
    name = cfg.get("name", "")
    if name:
        th = min(0.58, max(0.28, z - zc - 0.68))
        at_z = zc + 0.40
        if at_z + th > z - 0.18:
            at_z = max(0.4, z - 0.18 - th)
        h.text(w, m, at_z, th, name, "Letters", 0.24, most=max(3.5, min(w.len - 0.9, ew + 3.6)))
    return e0, e1


def facade_band(h, w, z0, z1, mat, x0, x1, d=0.05):
    if z1 > z0 + 0.02 and x1 > x0 + 0.2:
        h.pane(mat, w, x0, x1, z0, z1, d)


def build_school(h, s, cfg):
    p = plan(s)
    if p.is_empty or p.area < 20:
        return
    if p.area > 4500 or len(p.exterior.coords) > 55:
        q = p.simplify(1.4 if p.area > 9000 else 0.8, preserve_topology=True)
        if q.geom_type == "Polygon" and q.area > p.area * 0.72:
            p = q
    many = len(p.exterior.coords) > 36
    lod = cfg.get("lod", False) or p.area > 3500 or many
    kind = cfg["kind"]
    mode = cfg.get("mode") or ("nursery" if kind == "nursery" else "ribbon" if kind in ("campus", "tower") else "windows")
    if kind == "school" and many:
        mode = "ribbon"
    z = height_of(s, cfg)
    floors = floors_of(s, cfg, z)
    base = 0.68 if kind != "nursery" else 0.82
    floor_h = (z - base) / floors
    h.shell("Wall", p, 0, z)
    walls = outer(h, p)
    if not walls:
        return
    front = max(walls, key=lambda w: w.len)
    e = None
    if front.len > 2.5:
        e = entrance(h, front, cfg, z, floors, kind)
    e0, e1 = e if e else (1e9, 1e9)

    bay_by_kind = {"nursery": 3.0, "school": 4.0, "campus": 4.8, "tower": 4.2}
    bay = cfg.get("bay") or bay_by_kind.get(kind, 4.0)

    for w in walls:
        if w.len < 1.0:
            continue
        # plinth
        base_mat = "Plinth" if kind in ("campus", "tower") else "Plinth"
        h.pane(base_mat, w, 0, w.len, 0, base, 0.06)
        h.pane("Trim", w, 0, w.len, base - 0.10, base + 0.06, 0.07)
        # floor bands
        if not lod:
            for f in range(1, floors):
                zb = base + f * floor_h
                facade_band(h, w, zb - 0.10, zb + 0.10, "Wall2", 0, w.len)
        facade_band(h, w, z - 0.34, z - 0.10, "Wall2", 0, w.len)
        # vertical coloured piers on the ends of nursery and modern fronts
        if mode == "nursery" and w.len > 3.0:
            h.pane("Accent2", w, 0, min(0.9, w.len * 0.18), base, z - 0.12, 0.085)
            h.pane("Accent2", w, w.len - min(0.9, w.len * 0.18), w.len, base, z - 0.12, 0.085)
        if mode == "modern" and w is front and w.len > 6:
            h.pane("Accent2", w, 0, min(1.2, w.len * 0.15), base, z - 0.10, 0.085)
            h.pane("Accent2", w, w.len - min(1.2, w.len * 0.15), w.len, base, z - 0.10, 0.085)
        if mode == "ribbon":
            margin = 0.42
            for f in range(floors):
                z0 = base + f * floor_h
                bottom = z0 + floor_h * 0.26
                top = min(z0 + floor_h * 0.79, z0 + floor_h * 0.26 + 1.75)
                if top - bottom < 0.7:
                    bottom = z0 + floor_h * 0.24
                    top = z0 + floor_h * 0.76
                gap = w is front and f == 0 and w.len > 6
                if gap:
                    left = (margin, max(margin, e0 - 0.48))
                    right = (min(w.len - margin, e1 + 0.48), w.len - margin)
                    for a, b in (left, right):
                        if b - a > 0.9:
                            ribbon(h, w, a, b, bottom, top, bay=bay, lod=lod)
                else:
                    ribbon(h, w, margin, w.len - margin, bottom, top, bay=bay, lod=lod)
                # horizontal spandrel stripe below each ribbon
                if not lod:
                    facade_band(h, w, z0 + floor_h * 0.10, z0 + floor_h * 0.22, "Wall2", margin, w.len - margin, 0.075)
            if cfg.get("balconies") and w is front and not lod:
                for f in range(floors):
                    z0 = base + f * floor_h
                    h.pane("Accent2", w, 0.45, w.len - 0.45, z0 + 0.10, z0 + 0.42, 0.12)
                    h.pane("Frame", w, 0.45, w.len - 0.45, z0 + 0.42, z0 + 0.52, 0.13)
        else:
            margin = 0.42
            n = max(1, min(10 if lod else 18, round((w.len - 2 * margin) / bay)))
            bw = (w.len - 2 * margin) / n
            for f in range(floors):
                z0 = base + f * floor_h
                zc = z0 + floor_h * 0.27
                wh = min(1.80, floor_h * 0.50)
                if mode == "nursery":
                    wh = min(1.65, floor_h * 0.50)
                    zc = z0 + floor_h * 0.25
                elif mode == "modern":
                    wh = min(2.0, floor_h * 0.58)
                    zc = z0 + floor_h * 0.22
                top = min(zc + wh, z0 + floor_h - 0.28)
                for i in range(n):
                    a0 = margin + i * bw + min(0.32, bw * 0.12)
                    b0 = margin + (i + 1) * bw - min(0.32, bw * 0.12)
                    if w is front and f == 0 and b0 > e0 - 0.45 and a0 < e1 + 0.45:
                        continue
                    if b0 - a0 < 0.55:
                        continue
                    window(h, w, a0, b0, zc, top, glass="GlassBlue" if mode == "nursery" and i % 4 == 0 else "Glass")
                    # a coloured panel under every third nursery bay, and under modern windows
                    if mode == "nursery" and i % 3 == 1:
                        h.pane("Accent", w, a0 - 0.05, b0 + 0.05, z0 + floor_h * 0.08, zc - 0.18, 0.075)
                    if mode == "modern" and i % 4 == 2:
                        h.pane("Accent", w, a0 - 0.08, b0 + 0.08, z0 + floor_h * 0.07, zc - 0.15, 0.075)
                    if mode == "windows" and i % 4 == 1 and f == 0:
                        h.pane("Accent2", w, a0 - 0.10, b0 + 0.10, base + 0.18, zc - 0.20, 0.075)
        # stair or corner accent strip on the main front
        if w is front and w.len > 10 and kind != "nursery":
            sx = w.len * cfg.get("stair_at", 0.18)
            sw = min(1.7, max(1.0, w.len * 0.08))
            a0, b0 = max(0.5, sx - sw / 2), min(w.len - 0.5, sx + sw / 2)
            if not (a0 < e1 + 0.5 and b0 > e0 - 0.5 and floors == 1):
                h.pane("Accent", w, a0, b0, 0.05, z - 0.10, 0.125)
                for f in range(floors):
                    z0 = base + f * floor_h
                    bottom = z0 + floor_h * 0.28
                    top = min(z0 + floor_h * 0.78, bottom + 1.45)
                    h.pane("Frame", w, a0 + 0.28, b0 - 0.28, bottom, top, 0.145)
                    h.pane("GlassBlue", w, a0 + 0.38, b0 - 0.38, bottom + 0.10, top - 0.10, 0.16)
    if cfg.get("roof") == "pitched":
        h.roof(cfg.get("roof_mat", "Roof"), p, z, slope=cfg.get("roof_slope", 0.6), eaves=cfg.get("eaves", 0.5),
               most=cfg.get("roof_most"))
        return
    roof(h, p, z, rim=0.6)
    if not lod:
        plant(h, p, z, seed=int(s.get("id", 7)), vents=cfg.get("vents", 4 if kind != "tower" else 2), lights=0, solar=cfg.get("solar", 0))


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], [int(x) for x in args[1:]] or None
    os.makedirs(OUT, exist_ok=True)
    for pid, cfg in WEST.items():
        if ONLY and pid not in ONLY:
            continue
        if pid not in PLOTS:
            print("MISSING PLOT", pid)
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = plot_shape(pid)
        s["id"] = pid
        print("#", pid, cfg.get("name", ""), cfg["kind"], cfg.get("palette"))
        h = West(**colours(cfg["palette"]))
        build_school(h, s, cfg)
        export(h, f"ba_{pid}", s["c"], OUT, GLOW)


if __name__ == "__main__":
    main()
