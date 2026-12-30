"""East Bratislava landmarks, drawn with architectural detail: Nivy, Nivy Tower, Polus,
R1 Centrum, Avion / Kaufland, the Dzurilla and Nepela ice stadiums and McDonald's Avion drive-thru.

Run inside Blender 5.x (bpy), either from the live Blender MCP or with
``blender --background --python east.py``. The module is self-contained: it needs only
bpy, bmesh and mathutils. Outlines are the simplified (0.6 m) local-metre plot rings from
public/data/bratislava/tiles, with the plot's ``c`` at the origin, x east, y north, z up.

    OUT = r"<folder for raw glbs>"   # optional; defaults to public/models
    ONLY = ["nivy", ...]             # optional; defaults to all of them
    exec(open("tools/blender/bratislava/east.py", encoding="utf8").read())

Then compress each raw file:
    bun x @gltf-transform/cli optimize RAW/ba_<name>.glb public/models/ba_<name>.glb --compress meshopt

Materials are plain PBR colours (no picture textures, no drawn logos); brands appear as
coloured boards with their name in Blender FONT lettering. Sources and guesses are in
docs/build/east-landmarks.md.
"""
import json
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

try:
    HERE
except NameError:
    HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
try:
    OUT
except NameError:
    OUT = os.path.join(REPO, "public", "models")
try:
    ONLY
except NameError:
    ONLY = None
os.makedirs(OUT, exist_ok=True)

PLOTS = json.loads(r"""{"nivy": {"id": 1021598, "h": 13.8, "name": "Nivy", "c": [17.128648, 48.14686], "ring": [[-12.4, -65.88], [-13.52, -67.65], [-15.23, -68.09], [-32.46, -67.54], [-43.9, -64.0], [-44.72, -60.91], [-62.47, -58.25], [-63.73, -60.69], [-65.81, -61.24], [-88.47, -60.02], [-90.03, -59.25], [-93.82, -53.5], [-118.63, -49.3], [-140.98, -35.15], [-140.54, -30.84], [-158.36, -27.52], [-160.44, -25.09], [-161.19, -20.67], [-147.15, 68.87], [-95.23, 87.11], [-52.22, 80.36], [-51.25, 86.55], [3.49, 78.04], [1.34, 63.01], [32.31, 58.37], [33.8, 67.65], [111.27, 55.6], [109.86, 46.1], [118.63, 44.88], [121.3, 6.3], [165.35, -0.55], [183.69, -73.73], [155.32, -69.53], [160.67, -80.69], [141.65, -89.76], [126.65, -87.22], [130.58, -62.12], [129.69, -61.9], [79.03, -54.16], [75.02, -79.7], [34.24, -73.18], [26.59, -77.82], [5.94, -71.96], [4.46, -70.97], [3.86, -68.42]]}, "nivytower": {"id": 1021653, "h": 125.0, "name": "Nivy Tower", "c": [17.130034, 48.146214], "ring": [[23.4, -17.58], [-13.3, -11.94], [-13.07, -10.5], [-27.93, -8.29], [-23.92, 17.24], [27.63, 9.29]]}, "polus": {"id": 1025820, "h": 7.4, "name": "Polus", "c": [17.13987, 48.168526], "ring": [[-99.02, -45.32], [-103.03, -43.22], [-108.0, -38.58], [-111.72, -31.61], [-112.61, -25.65], [-112.01, -19.57], [-109.64, -13.82], [-105.7, -8.62], [-100.65, -5.2], [-102.58, -1.88], [-95.45, 7.41], [-96.04, 7.74], [-15.6, 132.98], [-14.78, 132.32], [-6.46, 145.25], [55.12, 106.12], [65.29, 69.42], [54.08, 66.99], [71.46, -12.6], [87.43, -9.06], [99.31, -51.4], [51.85, -124.58], [41.52, -118.28], [-48.5, -95.4], [-43.83, -76.71], [-49.4, -73.18], [-38.63, -57.15], [-60.39, -43.22], [-77.25, -69.31], [-80.59, -66.66], [-80.37, -68.42], [-86.39, -69.75], [-91.14, -47.09]]}, "dzurilla": {"id": 1028775, "h": 10.4, "name": "Zimn\u00fd \u0161tadi\u00f3n Vladim\u00edra Dzurillu", "c": [17.150151, 48.155549], "ring": [[25.55, 43.11], [34.54, -36.26], [-25.55, -43.0], [-34.61, 36.37]]}, "r1": {"id": 1031729, "h": 4.6, "name": "R1 centrum", "c": [17.155895, 48.169586], "ring": [[-27.48, 99.82], [-20.2, 90.31], [-19.61, 90.64], [90.55, -52.51], [26.59, -99.71], [-90.32, 52.29]]}, "mcd": {"id": 1041961, "h": 4.4, "name": "McDonald's", "c": [17.179091, 48.166904], "ring": [[15.75, -12.16], [4.68, -19.23], [-15.75, 11.94], [-4.75, 19.23]]}, "avion": {"id": 1041968, "h": 7.4, "name": "Kaufland", "c": [17.181151, 48.165269], "ring": [[-3.86, 102.03], [2.67, 105.46], [8.47, 94.18], [2.01, 90.75], [18.27, 59.58], [22.73, 61.79], [27.34, 58.7], [31.42, 53.5], [34.24, 43.22], [33.87, 40.46], [29.56, 38.03], [40.48, 17.91], [79.48, 37.8], [85.35, 35.59], [87.8, 40.79], [97.9, 36.81], [95.75, 31.61], [149.82, 10.17], [134.08, -32.06], [129.54, -30.29], [123.53, -45.65], [131.25, -48.86], [129.1, -53.94], [132.74, -55.27], [122.04, -82.46], [118.77, -81.14], [101.24, -126.57], [63.88, -112.53], [60.54, -121.37], [29.41, -109.77], [34.99, -93.3], [-19.46, -121.37], [-18.72, -123.14], [-37.21, -130.99], [-42.34, -119.16], [-33.87, -114.85], [-69.23, -46.87], [-74.87, -47.75], [-76.81, -36.37], [-81.41, -37.14], [-83.34, -26.31], [-80.67, -24.76], [-108.08, 28.41], [-117.44, 23.66], [-122.86, 37.03], [-114.99, 41.12], [-149.67, 108.0], [-127.32, 119.6], [-123.53, 112.31], [-102.36, 123.36], [-98.5, 116.18], [-77.18, 127.12], [-73.61, 120.16], [-51.03, 131.76], [-54.3, 138.06], [-44.57, 142.93], [-41.3, 136.63], [-25.7, 144.7]]}, "nepela": {"id": 1025046, "h": 13.4, "name": "Plzensk\u00e1 Piv\u00e1re\u0148 na Zim\u00e1ku", "c": [17.135905, 48.160057], "ring": [[-76.14, 5.2], [-45.16, 25.2], [-45.53, 26.2], [-7.06, 49.52], [26.52, 68.2], [27.85, 67.1], [30.75, 68.87], [75.1, -4.31], [72.72, -5.86], [73.46, -8.84], [54.6, -20.78], [41.52, -28.63], [40.93, -27.75], [15.75, -43.0], [16.34, -44.22], [3.27, -52.17], [2.9, -51.4], [-30.23, -70.08]]}, "avionpark": {"id": 1041965, "h": 7.4, "name": "H&M", "c": [17.180385, 48.167425], "ring": [[-47.61, -111.2], [-41.6, -122.15], [-20.28, -111.2], [-16.71, -118.17], [5.87, -106.56], [2.6, -100.26], [12.33, -95.4], [15.6, -101.7], [31.2, -93.63], [14.56, -61.68], [19.68, -58.59], [22.73, -63.01], [24.51, -61.68], [23.25, -59.91], [27.63, -57.15], [30.45, -55.71], [31.42, -57.26], [55.71, -41.01], [63.51, -38.25], [61.8, -33.83], [63.06, -32.5], [63.06, -30.51], [61.8, -29.29], [60.17, -29.18], [58.24, -24.65], [94.78, -0.77], [19.16, 115.51], [-22.21, 88.76], [-18.05, 82.68], [-31.49, 73.95], [-27.34, 67.54], [-94.19, 24.32], [-32.16, -70.64], [-36.1, -73.95], [-31.27, -81.25], [-53.04, -100.7], [-52.37, -102.14], [-54.89, -103.8], [-50.29, -112.64], [-47.61, -111.2]]}, "mileticova": {"id": 1024717, "h": 4.4, "name": "", "c": [17.13719, 48.153176], "ring": [[46.5, -10.83], [-3.42, 49.74], [-40.04, 19.46], [-25.92, 1.88], [-21.76, 5.31], [-16.19, -1.44], [-10.55, 3.21], [-3.64, -4.86], [-8.62, -9.51], [-6.54, -12.38], [-18.5, -23.21], [-39.59, 1.11], [-33.28, 6.52], [-42.71, 17.47], [-52.37, 9.62], [-0.82, -51.07], [46.5, -10.83]]}}""")


def hexcol(h, rough=1.0, metal=0.0):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c), rough, metal


# name: (hex, roughness, metallic)
PALETTE = {
    "Glass": ("2f5f7a", 0.16, 0.25), "GlassDk": ("1f3c50", 0.14, 0.30), "GlassLt": ("8fbcd8", 0.14, 0.35),
    "GlassSky": ("a9c6d9", 0.16, 0.45), "GlassBlue": ("1c5b96", 0.14, 0.30), "GlassAtrium": ("2e6fa8", 0.14, 0.35),
    "Shop": ("e7c987", 0.30, 0.00), "ShopWarm": ("f2d7a0", 0.30, 0.00), "ShopCool": ("a9c8d6", 0.25, 0.10),
    "DriveGlass": ("f4dfae", 0.30, 0.00),
    "Frame": ("ecebe3", 0.60, 0.10), "White": ("f5f2e8", 0.65, 0.00), "Letters": ("fdfbf2", 0.45, 0.00),
    "CanopyWhite": ("f2f0e8", 0.60, 0.05),
    "Seam": ("bcae90", 0.85, 0.00), "Stone": ("d9c9a6", 0.85, 0.00), "StoneDk": ("b8a783", 0.85, 0.00),
    "StoneLt": ("e6d8b8", 0.85, 0.00), "Portal": ("35393c", 0.55, 0.15), "Dark": ("23272b", 0.60, 0.10),
    "Charcoal": ("2b2c2d", 0.55, 0.10), "Iron": ("3b4045", 0.55, 0.35), "Steel": ("b9c0c4", 0.40, 0.55),
    "SteelDk": ("6f7a82", 0.45, 0.45), "Mullion": ("3b6c93", 0.35, 0.45), "Band": ("5b86ad", 0.35, 0.40),
    "Silver": ("c3c9ce", 0.30, 0.80),
    "Roof": ("7f868c", 0.80, 0.10), "RoofWhite": ("f0eee8", 0.65, 0.05), "RoofDk": ("5c646b", 0.80, 0.10),
    "RoofPlant": ("a7adb1", 0.65, 0.30), "Vent": ("8d979d", 0.60, 0.40), "RoofLight": ("9cc2d8", 0.20, 0.20),
    "Solar": ("22344f", 0.30, 0.30), "Plinth": ("8a8f92", 0.85, 0.00), "Pave": ("cfc8b8", 0.90, 0.00),
    "Wall": ("f2efe7", 0.85, 0.00), "Cream": ("e8e1d2", 0.85, 0.00), "WallGrey": ("d9d9d5", 0.85, 0.00),
    "WallWarm": ("e9e5db", 0.85, 0.00), "WhitePanel": ("e4e3df", 0.80, 0.05),
    "BlueRoof": ("2b4c8c", 0.35, 0.25), "Orange": ("ef7d22", 0.45, 0.00), "Red": ("d2202e", 0.50, 0.00),
    "Pink": ("e83e8c", 0.50, 0.00), "Yellow": ("f4c52a", 0.50, 0.00), "SignYellow": ("f2b21c", 0.45, 0.00),
    "FlagBlue": ("2b6fc4", 0.70, 0.00), "Blue": ("1d55a5", 0.55, 0.00), "Navy": ("17305c", 0.55, 0.00),
    "Brown": ("8a5a3c", 0.70, 0.00), "Bronze": ("6f5a44", 0.60, 0.40), "Green": ("4f7a4a", 0.80, 0.00),
    "Panel": ("394d62", 0.70, 0.10), "PanelDk": ("273544", 0.70, 0.10), "ArenaStripe": ("1e5aa8", 0.55, 0.10),
    "Menu": ("f3ead6", 0.60, 0.00), "MenuRed": ("c9272e", 0.55, 0.00), "MenuGreen": ("3a9a55", 0.55, 0.00),
    "GlassArena": ("465a67", 0.10, 0.45), "Grass": ("6f9a4e", 0.95, 0.00), "Tree": ("4c7a3c", 0.95, 0.00),
    "Track": ("b5533c", 0.90, 0.00),
    "Wood": ("b58b5a", 0.75, 0.00), "WoodDk": ("8a6640", 0.75, 0.00),
    "Brick": ("8a4736", 0.90, 0.00), "RoofSlate": ("34383b", 0.60, 0.10),
    "MeshBlue": ("2144b8", 0.45, 0.25), "MeshLine": ("3d68dc", 0.40, 0.30), "MeshDk": ("14297a", 0.50, 0.20),
    "RoofGlass": ("d8e4e7", 0.35, 0.10), "RoofPale": ("c2d5d9", 0.35, 0.10), "RoofWhite": ("e8ebe8", 0.40, 0.05),
    "RoofBlue": ("a6c2ce", 0.35, 0.10), "AwningRed": ("c23b2e", 0.80, 0.00), "AwningGreen": ("2b9a86", 0.80, 0.00),
    "GoodsRed": ("c8452f", 0.90, 0.00), "GoodsGreen": ("5a9a3c", 0.90, 0.00), "GoodsOrange": ("e08a2e", 0.90, 0.00),
    "GoodsYellow": ("e2c33e", 0.90, 0.00), "Counter": ("e9e4d8", 0.80, 0.00), "MarketRed": ("9e2a24", 0.70, 0.00),
    "MarketWall": ("cfc9bc", 0.85, 0.00),
}
GLOW = {
    "Glass": 0.05, "GlassAtrium": 0.04, "GlassBlue": 0.03, "Shop": 0.30, "ShopWarm": 0.30, "ShopCool": 0.20,
    "DriveGlass": 0.32, "Letters": 0.35, "Menu": 0.10, "Orange": 0.18, "Pink": 0.12, "Yellow": 0.08,
    "Red": 0.07, "Blue": 0.06, "FlagBlue": 0.04, "SignYellow": 0.16,
}


# ------------------------------------------------------------------------------- geometry
def signed_area(poly):
    return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
               for i in range(len(poly))) / 2.0


def ccw(poly):
    return list(poly) if signed_area(poly) > 0 else list(reversed(poly))


def offset(poly, d):
    """Offset a ring outwards by d (negative = inwards), mitred at the corners."""
    p = ccw(poly)
    n = len(p)
    out = []
    for i in range(n):
        a, b, c = Vector(p[i - 1]), Vector(p[i]), Vector(p[(i + 1) % n])
        e, f = b - a, c - b
        if e.length < 1e-6:
            e = f.copy()
        if f.length < 1e-6:
            f = e.copy()
        e.normalize()
        f.normalize()
        ne = Vector((e.y, -e.x))
        nf = Vector((f.y, -f.x))
        den = 1 + ne.dot(nf)
        if den < 0.25:
            den = 0.25
        q = b + (ne + nf) * (d / den)
        out.append((q.x, q.y))
    return out


def inside(poly, p):
    x, y = p
    c = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def edge_dist(poly, p):
    x, y = p
    best = 1e9
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / L2))
        best = min(best, math.hypot(x - (ax + dx * t), y - (ay + dy * t)))
    return best


class Wall:
    """A vertical wall seen from outside: s runs left to right, d is outward."""

    def __init__(self, m, left, right):
        self.m = m
        self.o = Vector((left[0], left[1]))
        r = Vector((right[0], right[1]))
        self.len = (r - self.o).length
        self.a = (r - self.o).normalized()
        self.n = Vector((self.a.y, -self.a.x))

    def p(self, s, z, d):
        q = self.o + self.a * s + self.n * d
        return (q.x, q.y, z)

    def quad(self, mat, s0, s1, z0, z1, d):
        if s1 < s0:
            s0, s1 = s1, s0
        return self.m.face(mat, [self.p(s0, z0, d), self.p(s1, z0, d), self.p(s1, z1, d), self.p(s0, z1, d)],
                           (self.n.x, self.n.y, 0))

    def poly(self, mat, pts, d):
        return self.m.face(mat, [self.p(s, z, d) for s, z in pts], (self.n.x, self.n.y, 0))

    def slab(self, mat, pts, d0, d1):
        fs = self.m.loft(mat, [self.p(s, z, d0) for s, z in pts], [self.p(s, z, d1) for s, z in pts])
        if d0 == 0:
            self.m.bm.faces.remove(fs[0])
        return fs

    def rect(self, mat, s0, s1, z0, z1, d0, d1):
        return self.slab(mat, [(s0, z0), (s1, z0), (s1, z1), (s0, z1)], d0, d1)


class Builder:
    def __init__(self):
        self.bm = bmesh.new()
        self.mats = {k: hexcol(*v) for k, v in PALETTE.items()}
        self.names = list(PALETTE)

    # ---- solid primitives
    def face(self, mat, pts, out=None):
        vs = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self.names.index(mat)
        f.normal_update()
        if out is not None and f.normal.dot(Vector(out)) < 0:
            f.normal_flip()
        return f

    def solid(self, mat, verts, faces, recalc=True):
        vs = [self.bm.verts.new(v) for v in verts]
        fs = []
        for fc in faces:
            try:
                f = self.bm.faces.new([vs[i] for i in fc])
            except ValueError:
                continue
            f.material_index = self.names.index(mat)
            fs.append(f)
        if recalc and fs:
            bmesh.ops.recalc_face_normals(self.bm, faces=fs)
        return fs

    def loft(self, mat, a, b):
        n = len(a)
        return self.solid(mat, list(a) + list(b),
                          [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])

    def prism(self, mat, poly, z0, z1):
        return self.loft(mat, [(p[0], p[1], z0) for p in poly], [(p[0], p[1], z1) for p in poly])

    def box(self, mat, x0, x1, y0, y1, z0, z1):
        return self.prism(mat, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)

    def block(self, mat, at, u, long, wide, z0, z1):
        v = Vector((-u.y, u.x))
        c = Vector(at)
        q = [c + u * (i * long / 2) + v * (j * wide / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return self.prism(mat, [(p.x, p.y) for p in q], z0, z1)

    def ring(self, mat, poly, z0, z1, d0=0.0, d1=0.5):
        """Parapet wall around a polygon between offsets d0 (outer) and d1 (inner)."""
        o, i = offset(poly, d0), offset(poly, d1)
        n = len(o)
        v = [(*p, z) for z in (z0, z1) for r in (o, i) for p in r]
        fs = []
        for k in range(n):
            j = (k + 1) % n
            fs += [(k, j, n + j, n + k), (2 * n + k, 2 * n + j, 3 * n + j, 3 * n + k),
                   (k, j, 2 * n + j, 2 * n + k), (n + k, n + j, 3 * n + j, 3 * n + k)]
        return self.solid(mat, v, fs)

    def beam(self, mat, p0, p1, w=0.3, t=0.3):
        a, b = Vector(p0), Vector(p1)
        axis = b - a
        if axis.length < 1e-4:
            return
        axis.normalize()
        ref = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
        u = axis.cross(ref).normalized()
        v = axis.cross(u).normalized()
        r0 = [a + u * (w / 2) * sx + v * (t / 2) * sy for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        r1 = [b + u * (w / 2) * sx + v * (t / 2) * sy for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return self.loft(mat, [tuple(p) for p in r0], [tuple(p) for p in r1])

    def plate(self, mat, pts3, thick=0.4):
        """A horizontal plate with a top, underside and edges, from points (x, y, z)."""
        n = len(pts3)
        top = [(p[0], p[1], p[2] + thick / 2) for p in pts3]
        bot = [(p[0], p[1], p[2] - thick / 2) for p in pts3]
        faces = [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        return self.solid(mat, top + bot, faces)

    # ---- walls
    def wall(self, left, right):
        return Wall(self, left, right)

    def wall_out(self, a, b, want):
        w = Wall(self, a, b)
        if w.n.dot(Vector(want)) < 0:
            w = Wall(self, b, a)
        return w

    def ring_walls(self, poly):
        A = signed_area(poly)
        sign = 1 if A > 0 else -1
        out = []
        n = len(poly)
        for i in range(n):
            a, b = poly[i], poly[(i + 1) % n]
            dx, dy = b[0] - a[0], b[1] - a[1]
            if math.hypot(dx, dy) < 0.05:
                continue
            want = (sign * dy, -sign * dx)
            w = Wall(self, a, b)
            if w.n.x * want[0] + w.n.y * want[1] < 0:
                w = Wall(self, b, a)
            out.append(w)
        return out

    # ---- surface detail
    def band_faces(self, mat, poly, z0, z1, d=0.06):
        A = signed_area(poly)
        sign = 1 if A > 0 else -1
        n = len(poly)
        for i in range(n):
            a, b = poly[i], poly[(i + 1) % n]
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy)
            if L < 1e-4:
                continue
            nx, ny = sign * dy / L, -sign * dx / L
            self.face(mat, [(a[0] + nx * d, a[1] + ny * d, z0), (b[0] + nx * d, b[1] + ny * d, z0),
                            (b[0] + nx * d, b[1] + ny * d, z1), (a[0] + nx * d, a[1] + ny * d, z1)], (nx, ny, 0))

    def seam_lines(self, poly, z0, z1, step=6.5, mat="Seam", d=0.045, least=7.0):
        for w in self.ring_walls(poly):
            if w.len < least:
                continue
            n = max(1, round(w.len / step))
            for i in range(1, n):
                s = w.len * i / n
                w.quad(mat, s - 0.055, s + 0.055, z0, z1, d)

    def mullions(self, w, a, b, z0, z1, step=2.8, mat="Steel", t=0.055, d=0.11):
        n = max(1, round((b - a) / step))
        for i in range(n + 1):
            s = a + (b - a) * i / n
            w.quad(mat, max(a, s - t), min(b, s + t), z0, z1, d)

    def window(self, w, s, wide, z0, z1, glass="Glass", frame="Steel", d=0.08, cols=2):
        a, b = s - wide / 2, s + wide / 2
        w.quad(glass, a, b, z0, z1, d)
        f, dd = 0.09, d + 0.025
        w.quad(frame, a, a + f, z0, z1, dd)
        w.quad(frame, b - f, b, z0, z1, dd)
        w.quad(frame, a + f, b - f, z0, z0 + f, dd)
        w.quad(frame, a + f, b - f, z1 - f, z1, dd)
        for i in range(1, cols):
            c = a + (b - a) * i / cols
            w.quad(frame, c - 0.035, c + 0.035, z0, z1, dd)

    # ---- lettering
    def text(self, wall, s, z, h, word, mat="Letters", d=0.1, most=None):
        """Flat lettering on a wall, centred on s, foot at z (as in kit.House.text)."""
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.size, cu.resolution_u, cu.align_x = word, h * 1.4, 1, "CENTER"
        cu.offset = h * 0.04
        ob = bpy.data.objects.new("t", cu)
        bpy.context.scene.collection.objects.link(ob)
        me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        if me and me.vertices:
            xs = [v.co.x for v in me.vertices]
            k = min(1.0, most / max(0.01, max(xs) - min(xs))) if most else 1.0
            vs = [self.bm.verts.new(wall.p(s + v.co.x * k, z + v.co.y * k + h * (1 - k) / 2, d)) for v in me.vertices]
            n = Vector((wall.n.x, wall.n.y, 0))
            for p in me.polygons:
                try:
                    f = self.bm.faces.new([vs[i] for i in p.vertices])
                except ValueError:
                    continue
                f.normal_update()
                if f.normal.dot(n) < 0:
                    f.normal_flip()
                f.material_index = self.names.index(mat)
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.curves.remove(cu)

    # ---- roof plant
    def roof_plant(self, ring, z, seed=1, vents=6, lights=0, solar=0, clear=(), margin=5.0):
        rnd = random.Random(seed)
        xs = [p[0] for p in ring]
        ys = [p[1] for p in ring]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        placed = list(clear)

        def ok(x, y, r):
            pts = [(x + r, y), (x - r, y), (x, y + r), (x, y - r), (x + r * 0.7, y + r * 0.7),
                   (x - r * 0.7, y - r * 0.7), (x + r * 0.7, y - r * 0.7), (x - r * 0.7, y + r * 0.7)]
            for q in pts:
                if not inside(ring, q) or edge_dist(ring, q) < margin:
                    return False
            for cx, cy, cr in placed:
                if math.hypot(x - cx, y - cy) < r + cr + 0.9:
                    return False
            return True

        def find(r, tries=900):
            for _ in range(tries):
                x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
                if ok(x, y, r):
                    return x, y
            return None

        u = Vector((1, 0))
        for _ in range(vents):
            size = rnd.choice((1.5, 2.1, 2.7))
            spot = find(size * 1.15)
            if not spot:
                continue
            x, y = spot
            ht = 0.7 + size * 0.22
            self.block("RoofPlant", (x, y), u, size * 1.8, size, z, z + ht)
            self.block("Vent", (x, y), u, size * 1.15, size * 0.65, z + ht, z + ht + 0.28)
            placed.append((x, y, size * 1.35))
        for _ in range(lights):
            spot = find(3.7)
            if not spot:
                continue
            x, y = spot
            self.block("SteelDk", (x, y), u, 6.3, 2.9, z, z + 0.35)
            self.block("RoofLight", (x, y), u, 5.7, 2.3, z + 0.35, z + 0.72)
            placed.append((x, y, 4.0))
        for _ in range(solar):
            spot = find(2.5)
            if not spot:
                continue
            x, y = spot
            a, b, c, d = (x - 2.5, y - 0.9), (x + 2.5, y - 0.9), (x + 2.5, y + 0.9), (x - 2.5, y + 0.9)
            self.face("Solar", [(a[0], a[1], z + 0.35), (b[0], b[1], z + 0.35), (c[0], c[1], z + 1.0), (d[0], d[1], z + 1.0)], (0, 0, 1))
            placed.append((x, y, 3.0))

    # ---- export
    def export(self, name, at, glow=GLOW):
        for f in list(self.bm.faces):
            if f.calc_area() < 1e-6:
                self.bm.faces.remove(f)
        used = {f.material_index for f in self.bm.faces}
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        me = bpy.data.meshes.new(name)
        for n, (c, rough, metal) in self.mats.items():
            mname = "BA_" + n
            m = bpy.data.materials.get(mname) or bpy.data.materials.new(mname)
            m.use_nodes = True
            s = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            s.inputs["Base Color"].default_value = (*c, 1)
            s.inputs["Roughness"].default_value = rough
            s.inputs["Metallic"].default_value = metal
            k = glow.get(n.split(".")[0])
            if k:
                s.inputs["Emission Color"].default_value = (*c, 1)
                s.inputs["Emission Strength"].default_value = k
            else:
                s.inputs["Emission Strength"].default_value = 0.0
            m.diffuse_color = (*c, 1)
            me.materials.append(m)
        self.bm.to_mesh(me)
        self.bm.free()
        ob = bpy.data.objects.new(name, me)
        ob["origin_lat"], ob["origin_lon"] = at[1], at[0]
        bpy.context.scene.collection.objects.link(ob)
        me.calc_loop_triangles()
        lo = [min(v.co[i] for v in me.vertices) for i in range(3)]
        hi = [max(v.co[i] for v in me.vertices) for i in range(3)]
        tris = len(me.loop_triangles)
        for o in bpy.context.scene.objects:
            o.select_set(o is ob)
        bpy.context.view_layer.objects.active = ob
        path = os.path.join(OUT, name + ".glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True)
        dims = [round(hi[i] - lo[i], 2) for i in range(3)]
        print("EXPORT", name, "tris", tris, "used mats", len(used), "bbox", [round(x, 2) for x in lo], [round(x, 2) for x in hi], "dims", dims)
        return tris


def canopy_bay(h, w, z_attach, z_peak, z_edge, depth):
    """A curved glass-and-steel canopy over one long facade: glass shell, ribs, edge beam, posts."""
    prof = [(0.0, z_attach), (0.14, z_attach + (z_peak - z_attach) * 0.62), (0.36, z_peak - 0.15),
            (0.60, z_peak), (0.82, z_peak - 0.55), (1.0, z_edge)]
    prof = [(d * depth, z) for d, z in prof]
    N = max(3, round(w.len / 5.2))
    for i in range(N):
        s0, s1 = w.len * i / N, w.len * (i + 1) / N
        for (d0, za), (d1, zb) in zip(prof, prof[1:]):
            h.face("GlassSky", [w.p(s0, za, d0), w.p(s1, za, d0), w.p(s1, zb, d1), w.p(s0, zb, d1)], (0, 0, 1))
    for i in range(N + 1):
        s = w.len * i / N
        for (d0, za), (d1, zb) in zip(prof, prof[1:]):
            h.face("Steel", [w.p(s - 0.09, za, d0), w.p(s + 0.09, za, d0), w.p(s + 0.09, zb, d1), w.p(s - 0.09, zb, d1)], (0, 0, 1))
    # ridge strip and outer valance
    dr, zr = prof[3]
    for i in range(N):
        s0, s1 = w.len * i / N, w.len * (i + 1) / N
        h.face("Steel", [w.p(s0, zr - 0.05, dr - 0.12), w.p(s1, zr - 0.05, dr - 0.12), w.p(s1, zr + 0.12, dr + 0.08), w.p(s0, zr + 0.12, dr + 0.08)], (0, 0, 1))
        de, ze = prof[-1]
        h.face("Steel", [w.p(s0, ze - 0.5, de), w.p(s1, ze - 0.5, de), w.p(s1, ze, de), w.p(s0, ze, de)], (w.n.x, w.n.y, 0))
    # posts at every other rib, under the shell
    dp, zp = prof[4]
    for i in range(1, N, 2):
        s = w.len * i / N
        foot = w.p(s, 0.18, depth * 0.92)
        top = w.p(s, zp - 0.25, dp * 0.84)
        h.beam("SteelDk", foot, top, 0.30, 0.26)


# ============================================================================== Nivy
def build_nivy():
    P = PLOTS["nivy"]
    ring = P["ring"]
    h = Builder()
    H, ROOF = 13.6, 14.35
    # limestone body
    h.prism("Stone", ring, 0, H)
    h.band_faces("Plinth", ring, 0, 1.05, 0.05)
    h.band_faces("Seam", ring, 7.75, 7.95, 0.045)
    h.band_faces("Steel", ring, 13.1, 13.62, 0.10)
    h.seam_lines(ring, 1.2, 13.1, step=6.4, mat="Seam", d=0.04, least=7.0)

    # shopfronts under the canopy on the south side; simpler ribbon glazing and docks elsewhere
    for w in h.ring_walls(ring):
        south = w.n.y < -0.55
        if south and w.len >= 8:
            a, b = 0.5, w.len - 0.5
            w.quad("Glass", a, b, 1.2, 5.3, 0.07)
            w.quad("Portal", a, b, 1.05, 1.3, 0.12)
            w.quad("Steel", a, b, 5.3, 5.7, 0.13)
            w.quad("Steel", a, b, 3.55, 3.67, 0.115)
            h.mullions(w, a, b, 1.2, 5.3, 2.7, "Steel", 0.055, 0.11)
            if w.len >= 24 and w.p(w.len / 2, 0, 0)[0] < -90:
                canopy_bay(h, w, 11.9, 15.1, 13.1, 12.2)
        elif w.len >= 14:
            a, b = 0.8, w.len - 0.8
            w.quad("GlassDk", a, b, 1.2, 4.4, 0.06)
            w.quad("Portal", a, b, 1.05, 1.25, 0.10)
            w.quad("Steel", a, b, 4.4, 4.62, 0.10)
            h.mullions(w, a, b, 1.2, 4.4, 3.4, "Steel", 0.055, 0.095)
            if w.n.y > 0.45 or abs(w.n.x) > 0.65:
                nd = max(1, int(w.len // 28))
                for k in range(nd):
                    s = w.len * (k + 0.5) / nd
                    w.quad("Dark", s - 1.7, s + 1.7, 0.15, 4.0, 0.075)
                    w.quad("Yellow", s - 1.98, s - 1.84, 0.1, 1.1, 0.11)
                    w.quad("Yellow", s + 1.84, s + 1.98, 0.1, 1.1, 0.11)

    # roof parapet and the public park: lawn, the 550 m running loop and trees along it
    h.ring("Frame", ring, H, ROOF, 0.08, 0.55)
    h.face("Roof", [(x, y, H + 0.12) for x, y in offset(ring, -0.6)], (0, 0, 1))
    c, tilt = Vector((-20.0, 4.0)), Vector((0.989, -0.15))
    side = Vector((-tilt.y, tilt.x))

    def loop(a, b, n=40):
        pts = [c + tilt * (a * math.cos(math.tau * i / n)) + side * (b * math.sin(math.tau * i / n)) for i in range(n)]
        return [(p.x, p.y) for p in pts]

    def band(mat, outer, inner, z):
        for i in range(len(outer)):
            j = (i + 1) % len(outer)
            h.face(mat, [(*outer[i], z), (*outer[j], z), (*inner[j], z), (*inner[i], z)], (0, 0, 1))

    band("Grass", loop(126, 49), loop(92, 24), H + 0.24)
    band("Track", loop(116.5, 41.5), loop(113.5, 38.5), H + 0.36)
    rnd = random.Random(7)
    for i in range(48):
        t = math.tau * (i + rnd.uniform(-0.3, 0.3)) / 48
        a, b = rnd.choice(((121, 45), (105, 33), (98, 28)))
        p = c + tilt * (a * math.cos(t)) + side * (b * math.sin(t))
        r, top = rnd.uniform(1.5, 2.3), rnd.uniform(4.2, 6.2)
        rim = [(p.x + r * math.cos(k * math.pi / 2), p.y + r * math.sin(k * math.pi / 2), H + top * 0.5) for k in range(4)]
        for k in range(4):
            q0, q1 = rim[k], rim[(k + 1) % 4]
            out = (q0[0] + q1[0] - 2 * p.x, q0[1] + q1[1] - 2 * p.y, 0)
            h.face("Tree", [q0, q1, (p.x, p.y, H + top)], out)
            h.face("Tree", [q0, q1, (p.x, p.y, H + 0.9)], out)
    h.roof_plant(ring, H, seed=11, vents=7, lights=0, solar=0, clear=[(-20 + k * 24, 4 - k * 3.6, 34) for k in range(-4, 5)], margin=5.0)

    # three white rounded pods with a ribbon window, bulging out over Mlynske nivy
    prof = [(-9.0, H), (-8.0, 16.3), (0.5, 16.3), (4.2, 14.2), (5.6, 11.6), (5.6, 8.9), (4.2, 7.3), (0.0, 6.6)]
    for x0, x1 in ((-90, -64), (-34, -10), (33, 76)):
        w = max((q for q in h.ring_walls(ring) if q.n.y < -0.9 and x0 < q.p(q.len / 2, 0, 0)[0] < x1), key=lambda q: q.len)
        L = min(26.0, max(w.len, 20.0))
        s0 = (w.len - L) / 2
        cuts = [(0.0, 0.45), (1.6, 0.82), (4.0, 1.0), (L - 4.0, 1.0), (L - 1.6, 0.82), (L, 0.45)]

        def at(cut, k):
            ds, f = cut
            d, z = prof[k]
            return w.p(s0 + ds, 11.0 + (z - 11.0) * (0.5 + f / 2), d * f)

        for a, b in zip(cuts, cuts[1:]):
            for k in range(len(prof) - 1):
                d, z = prof[k][0] + prof[k + 1][0], (prof[k][1] + prof[k + 1][1]) / 2 - 11.4
                out = (w.n.x * max(d, 0), w.n.y * max(d, 0), z * 2) if k else (-w.n.x, -w.n.y, 0.2)
                h.face("GlassDk" if k == 4 else "RoofWhite", [at(a, k), at(b, k), at(b, k + 1), at(a, k + 1)], out)
        for cut_, sgn in ((cuts[0], -1), (cuts[-1], 1)):
            h.face("RoofWhite", [at(cut_, k) for k in range(len(prof))], (w.a.x * sgn, w.a.y * sgn, 0))

    # dark grey entrance portal with "nivy" on the 51 m south wall
    w = max((q for q in h.ring_walls(ring) if q.n.y < -0.9 and 40 < q.len < 60), key=lambda q: q.len)
    sc, pw, ph, pd = w.len * 0.5, 30.0, 8.4, 1.6
    a, b = sc - pw / 2, sc + pw / 2
    w.slab("Portal", [(a, 0), (a + 1.9, 0), (a + 1.9, ph), (a, ph)], 0, pd)
    w.slab("Portal", [(b - 1.9, 0), (b, 0), (b, ph), (b - 1.9, ph)], 0, pd)
    w.slab("Portal", [(a + 1.9, 6.3), (b - 1.9, 6.3), (b - 1.9, ph), (a + 1.9, ph)], 0, pd)
    w.rect("Shop", a + 1.9, b - 1.9, 0.15, 6.3, 0.25, 0.55)
    w.quad("Portal", a + 1.9, b - 1.9, 2.95, 3.12, 0.57)
    nd = max(2, round((pw - 3.8) / 2.4))
    for i in range(1, nd):
        s = a + 1.9 + (pw - 3.8) * i / nd
        w.quad("Portal", s - 0.07, s + 0.07, 0.2, 6.3, 0.57)
        if abs(s - sc) < 2.6:
            w.quad("Dark", s - 0.10, s + 0.10, 0.15, 3.0, 0.575)
    for dk in (sc - 1.5, sc + 1.5):
        w.quad("Dark", dk - 0.06, dk + 0.06, 0.15, 2.98, 0.575)
    # header: name, small tenant plaques, parking sign
    fz = pd + 0.045
    h.text(w, a + 5.8, 6.72, 1.1, "nivy", "Letters", fz + 0.03, most=5.4)
    cols = ["White", "FlagBlue", "White", "Yellow", "White", "Red"]
    for i, c in enumerate(cols):
        s = a + 10.7 + i * 1.55
        w.quad(c, s, s + 0.55, 7.05, 7.6, fz)
    w.slab("Blue", [(a + 22.6, 6.66), (a + 24.2, 6.66), (a + 24.2, 7.98), (a + 22.6, 7.98)], pd, pd + 0.09)
    h.text(w, a + 23.4, 6.78, 0.95, "P", "Letters", pd + 0.13)

    return h.export("ba_nivy", P["c"])


def barrel_vault(h, cx, cy, length, width, z0, rise, mat, along_x=True, bays=3, seg=6, capmat=None, ribs=0.0):
    """A shallow barrel roof: curved shell in bays, optional ribs across and filled ends above z0."""
    def pt(k, t, z_off=0.0, half=None):
        ang = -math.pi / 2 + math.pi * t
        off = math.sin(ang) * (half if half is not None else width / 2)
        zz = z0 + rise * math.cos(ang) + z_off
        return (cx + k, cy + off, zz) if along_x else (cx + off, cy + k, zz)

    for b in range(bays):
        k0, k1 = -length / 2 + length * b / bays, -length / 2 + length * (b + 1) / bays
        for j in range(seg):
            t0, t1 = j / seg, (j + 1) / seg
            h.face(mat, [pt(k0, t0), pt(k1, t0), pt(k1, t1), pt(k0, t1)], (0, 0, 1))
    for k in (-length / 2, length / 2):
        for j in range(seg):
            t0, t1 = j / seg, (j + 1) / seg
            b0, b1 = pt(k, t0, half=width / 2), pt(k, t1, half=width / 2)
            q0, q1 = b0, b1
            r0 = (b0[0], b0[1], z0)
            r1 = (b1[0], b1[1], z0)
            if capmat:
                if abs(q0[2] - z0) > 1e-4:
                    h.face(capmat, [r0, r1, q1], None)
                if abs(q1[2] - z0) > 1e-4:
                    h.face(capmat, [r0, q1, q0], None)
    if ribs:
        for b in range(bays + 1):
            k = -length / 2 + length * b / bays
            for j in range(seg):
                t0, t1 = j / seg, (j + 1) / seg
                a0, a1 = pt(k - ribs, t0, 0.08), pt(k + ribs, t0, 0.08)
                b0, b1 = pt(k - ribs, t1, 0.08), pt(k + ribs, t1, 0.08)
                h.face("SteelDk", [a0, a1, b1, b0], (0, 0, 1))


# ============================================================================== Nivy Tower
def build_nivytower():
    P = PLOTS["nivytower"]
    ring = P["ring"]
    h = Builder()
    PH, PTOP, TT, TOP = 13.2, 14.05, 117.6, 125.8

    # glass podium with white floor bands and mullions
    h.prism("GlassDk", ring, 0, PH)
    for w in h.ring_walls(ring):
        if w.len > 8:
            w.quad("Shop", 0.8, w.len - 0.8, 0.35, 4.25, 0.15)
            w.quad("ShopCool", 0.8, w.len - 0.8, 4.75, 8.65, 0.06)
            n = max(2, round((w.len - 0.6) / 2.4))
            for i in range(n + 1):
                s = 0.3 + (w.len - 0.6) * i / n
                w.quad("Frame", s - 0.06, s + 0.06, 0.25, 13.1, 0.19)
    h.band_faces("Plinth", ring, 0, 0.8, 0.13)
    h.band_faces("Frame", ring, 4.25, 4.8, 0.18)
    h.band_faces("Frame", ring, 8.65, 9.2, 0.18)
    h.band_faces("Frame", ring, 12.5, 13.25, 0.2)
    h.ring("Frame", ring, PH, PTOP, 0.18, 0.65)

    # tower shaft: blue curtain wall, horizontal floor bands, vertical mullions, pale corner piers
    tower = offset(ring, -6.0)
    h.prism("GlassBlue", tower, 13.0, TT)
    z = 17.0
    while z < TT - 1.0:
        h.band_faces("Band", tower, z - 0.17, z + 0.17, 0.09)
        z += 3.85
    for w in h.ring_walls(tower):
        if w.len < 6:
            continue
        n = max(1, round(w.len / 2.55))
        for i in range(n + 1):
            s = 0.15 + (w.len - 0.3) * i / n
            w.quad("Mullion", s - 0.05, s + 0.05, 14.0, TT - 0.2, 0.11)
        for s in (0.16, w.len - 0.16):
            w.quad("Frame", s - 0.17, s + 0.17, 13.2, TT, 0.14)

    # stepped crown
    u = Vector((0.988, -0.153)).normalized()
    c0 = Vector((-0.15, -0.15))
    h.block("GlassDk", c0 + u * 1.0, u, 33.0, 15.5, TT, 122.0)
    h.block("Frame", c0 + u * 1.0, u, 33.8, 16.3, 121.8, 122.35)
    h.block("GlassBlue", c0 - u * 7.0, u, 18.0, 14.8, 122.2, 126.0)
    h.block("Frame", c0 - u * 7.0, u, 18.6, 15.4, 125.8, 126.4)
    h.block("SteelDk", c0 + u * 9.5, u, 5.0, 11.5, 121.8, 124.2)
    for k in (-5.0, 0.0, 5.0):
        h.block("Frame", c0 - u * 7.0 + Vector((-u.y, u.x)) * k, Vector((-u.y, u.x)), 18.8, 0.35, 122.2, 126.2)

    # two roof units on the north terrace
    h.block("RoofPlant", (-13, 13.2), Vector((1, 0)), 2.4, 1.5, PH, PH + 0.8)
    h.block("RoofPlant", (8, 10.4), Vector((1, 0)), 2.4, 1.5, PH, PH + 0.8)

    # entrance front: south wall, plaza, glass vestibule, folded white canopy on V columns, NIVY plaque
    w = max((q for q in h.ring_walls(ring) if q.n.y < -0.9), key=lambda q: q.len)
    sc = w.len * 0.5
    plaza = [w.p(sc - 16, 0, 0.5)[:2], w.p(sc + 16, 0, 0.5)[:2], w.p(sc + 16, 0, 12.5)[:2], w.p(sc - 16, 0, 12.5)[:2]]
    h.prism("Pave", plaza, 0.0, 0.2)
    # glass vestibule
    s0, s1, d1 = sc - 7.5, sc + 7.5, 5.0
    vest = [w.p(s0, 0, 0.3)[:2], w.p(s1, 0, 0.3)[:2], w.p(s1, 0, d1)[:2], w.p(s0, 0, d1)[:2]]
    h.prism("Glass", vest, 0.2, 6.3)
    roofp = [w.p(s0 - 0.35, 0, 0.15)[:2], w.p(s1 + 0.35, 0, 0.15)[:2], w.p(s1 + 0.35, 0, d1 + 0.35)[:2], w.p(s0 - 0.35, 0, d1 + 0.35)[:2]]
    h.prism("Frame", roofp, 6.3, 6.75)
    # front and side glazing frames
    wf = Wall(h, w.p(s0, 0, d1 + 0.03)[:2], w.p(s1, 0, d1 + 0.03)[:2])
    wf.quad("Shop", 0.1, wf.len - 0.1, 0.3, 6.25, 0.035)
    h.mullions(wf, 0.1, wf.len - 0.1, 0.25, 6.3, 1.88, "Frame", 0.065, 0.06)
    wf.quad("Frame", 0.08, wf.len - 0.08, 3.25, 3.38, 0.065)
    wf.quad("Dark", wf.len / 2 - 1.45, wf.len / 2 - 1.35, 0.25, 3.25, 0.07)
    wf.quad("Dark", wf.len / 2 + 1.35, wf.len / 2 + 1.45, 0.25, 3.25, 0.07)
    wf.quad("Frame", wf.len / 2 - 0.04, wf.len / 2 + 0.04, 0.25, 3.25, 0.072)
    for s_side, sign in ((s0, -1), (s1, 1)):
        # side walls of the vestibule, facing outwards sideways
        side = h.wall_out(w.p(s_side, 0, 0.3)[:2], w.p(s_side, 0, d1)[:2], (w.a.x * sign, w.a.y * sign))
        side.quad("GlassDk", 0.08, side.len - 0.04, 0.3, 6.25, 0.03)
        h.mullions(side, 0.08, side.len - 0.04, 0.25, 6.3, 1.56, "Frame", 0.06, 0.055)
    # folded white canopy: a kite of two triangular plates
    def wp(s, d, z):
        return w.p(s, z, d)
    A, B, C, D = wp(sc - 15.5, 1.5, 8.4), wp(sc + 1.0, 11.8, 10.6), wp(sc + 14.0, 1.5, 8.9), wp(sc - 1.0, 3.8, 9.8)
    h.plate("CanopyWhite", [A, B, D], 0.45)
    h.plate("CanopyWhite", [B, C, D], 0.45)
    # four V columns (eight slanted struts) under the canopy
    v_bases = [(sc - 10.8, 9.8, 9.45), (sc - 4.0, 6.6, 9.65), (sc + 4.0, 6.9, 10.05), (sc + 10.2, 10.0, 10.05)]
    for bi, (s, d, zt) in enumerate(v_bases):
        foot = wp(s, d, 0.2)
        for off in (-1.7, 1.7):
            top = wp(s + off, d - 2.2, zt + (0.12 if off > 0 else 0.0))
            h.beam("SteelDk", foot, top, 0.34, 0.28)
    # black NIVY plaque on the limestone wall left of the glass hall
    sp = sc - 10.6
    w.slab("Dark", [(sp - 0.8, 1.3), (sp + 0.8, 1.3), (sp + 0.8, 5.7), (sp - 0.8, 5.7)], 0.15, 0.34)
    for k, ch in enumerate("NIVY"):
        h.text(w, sp, 4.55 - 0.96 * k, 0.7, ch, "Letters", 0.385, most=0.85)

    return h.export("ba_nivytower", P["c"])


# ============================================================================== Polus
def build_polus():
    P = PLOTS["polus"]
    ring = P["ring"]
    h = Builder()
    H, ROOF = 9.0, 9.7
    h.prism("Wall", ring, 0, H)
    h.band_faces("Plinth", ring, 0, 1.1, 0.05)
    h.band_faces("Seam", ring, 4.45, 4.6, 0.045)
    h.band_faces("Seam", ring, 8.1, 8.25, 0.045)
    h.band_faces("Steel", ring, 8.65, 9.05, 0.10)
    h.seam_lines(ring, 1.2, 8.6, step=7.2, mat="Seam", d=0.04, least=8.0)
    for w in h.ring_walls(ring):
        if w.len >= 26:
            for frac in (0.25, 0.75):
                s = w.len * frac
                w.quad("GlassDk", s - 1.3, s + 1.3, 6.45, 7.95, 0.06)
                w.quad("Steel", s - 1.38, s + 1.38, 6.37, 6.48, 0.085)
                w.quad("Steel", s - 1.38, s + 1.38, 7.92, 8.03, 0.085)
    h.ring("Frame", ring, H, ROOF, 0.12, 0.60)
    h.roof_plant(ring, H, seed=22, vents=8, lights=4, solar=6, clear=[(-3, -96, 23)], margin=6.0)

    # glazed blue entrance atrium with an angled blue roof, orange "Polus", brown portal and pink P
    w = h.wall_out(ring[22], ring[23], (-0.25, -0.97))
    sc = w.len * 0.5
    s0, s1 = sc - 15.0, sc + 15.0
    bot = [w.p(s0, 0, 0.2), w.p(s1, 0, 0.2), w.p(s1, 0, 9.6), w.p(s0, 0, 9.6)]
    top = [w.p(s0, 11.2, 0.2), w.p(s1, 11.2, 0.2), w.p(s1, 11.2, 11.5), w.p(s0, 11.2, 11.5)]
    h.loft("GlassAtrium", bot, top)

    def fpt(s, z, extra=0.0):
        return w.p(s, z, 9.6 + (11.5 - 9.6) * (z / 11.2) + extra)

    for i in range(11):
        s = s0 + (s1 - s0) * i / 10
        h.face("Steel", [fpt(s - 0.07, 0, 0.06), fpt(s + 0.07, 0, 0.06), fpt(s + 0.07, 10.9, 0.06), fpt(s - 0.07, 10.9, 0.06)],
               (w.n.x, w.n.y, 0))
    for z in (3.6, 7.2):
        h.face("Steel", [fpt(s0, z - 0.06, 0.08), fpt(s1, z - 0.06, 0.08), fpt(s1, z + 0.06, 0.08), fpt(s0, z + 0.06, 0.08)],
               (w.n.x, w.n.y, 0))
    # dark blue roof, folded up from the glass front to the wall
    h.plate("BlueRoof", [w.p(s0 - 0.3, 11.35, 12.0), w.p(s1 + 0.3, 11.35, 12.0), w.p(s1 + 0.3, 13.9, 0.15), w.p(s0 - 0.3, 13.9, 0.15)], 0.4)
    # blue fascia cube carrying the orange name
    w.rect("BlueRoof", sc - 11.0, sc + 11.0, 11.15, 14.5, 8.8, 11.9)
    w.quad("Steel", sc - 11.05, sc + 11.05, 11.05, 11.24, 11.93)
    h.text(w, sc + 0.4, 12.15, 2.1, "Polus", "Orange", 11.95, most=18.5)
    # brown portal on the right third of the atrium
    psc = sc + 7.6
    w.slab("Brown", [(psc - 4.3, 0), (psc - 3.5, 0), (psc - 3.5, 5.9), (psc - 4.3, 5.9)], 9.3, 11.7)
    w.slab("Brown", [(psc + 3.5, 0), (psc + 4.3, 0), (psc + 4.3, 5.9), (psc + 3.5, 5.9)], 9.3, 11.7)
    w.slab("Brown", [(psc - 3.5, 5.05), (psc + 3.5, 5.05), (psc + 3.5, 5.9), (psc - 3.5, 5.9)], 9.3, 11.7)
    w.quad("Shop", psc - 3.5, psc + 3.5, 0.18, 5.05, 11.56)
    w.quad("Dark", psc - 3.5, psc + 3.5, 2.95, 3.1, 11.575)
    w.quad("Dark", psc - 0.07, psc + 0.07, 0.18, 3.0, 11.58)
    # brown inner frame edge of the portal header
    w.quad("Brown", psc - 3.5, psc + 3.5, 5.9, 6.08, 11.74)

    # pink P parking pylon on the forecourt left of the atrium (double-sided)
    o_p = w.p(sc - 20.5, 0, 4.8)[:2]
    w_pf = Wall(h, o_p, (o_p[0] + w.a.x * 2.6, o_p[1] + w.a.y * 2.6))
    w_pb = Wall(h, (o_p[0] + w.a.x * 2.6, o_p[1] + w.a.y * 2.6), o_p)
    for w_p in (w_pf, w_pb):
        h.beam("SteelDk", w_p.p(1.3, 0.0, 0.0), w_p.p(1.3, 4.0, 0.0), 0.28, 0.28)
        w_p.rect("Pink", 0.0, 2.6, 3.9, 6.6, -0.15, 0.15)
        w_p.quad("Pink", 0.02, 2.58, 3.9, 6.6, 0.162)
        h.text(w_p, 1.3, 4.3, 1.75, "P", "Letters", 0.185, most=1.7)

    return h.export("ba_polus", P["c"])


# ============================================================================== R1 Centrum
def build_r1():
    P = PLOTS["r1"]
    ring = P["ring"]
    h = Builder()
    H, ROOF, ENT = 5.4, 6.1, 7.6
    h.prism("WallWarm", ring, 0, H)
    h.band_faces("Plinth", ring, 0, 0.85, 0.05)
    h.band_faces("Seam", ring, 3.1, 3.22, 0.045)
    h.band_faces("Steel", ring, 5.05, 5.45, 0.10)
    h.seam_lines(ring, 0.9, 5.4, step=8.0, mat="Seam", d=0.04, least=8.0)

    # the long north-east facade faces Roznavska
    w = max((q for q in h.ring_walls(ring) if q.n.x > 0.4 and q.n.y > 0.4), key=lambda q: q.len)
    L = w.len
    sc = L * 0.5
    bays = [(5.0, 39.0), (44.0, 77.0), (103.5, 136.5), (141.5, 175.5)]
    for a, b in bays:
        w.quad("ShopCool", a, b, 0.55, 3.15, 0.08)
        w.quad("GlassDk", a, b, 3.15, 4.3, 0.07)
        w.quad("SteelDk", a, b, 3.1, 3.22, 0.10)
        w.quad("Frame", a, b, 4.3, 4.44, 0.115)
        w.quad("Plinth", a, b, 0.35, 0.55, 0.115)
        h.mullions(w, a, b, 0.55, 4.3, 2.9, "SteelDk", 0.06, 0.115)

    # flat canopy along the whole shop front, dark edge band
    w.rect("Frame", 2.5, L - 2.5, 4.42, 4.72, 0.0, 2.0)
    w.quad("Charcoal", 2.5, L - 2.5, 4.60, 4.76, 2.03)
    w.quad("Red", 2.5, L - 2.5, 4.52, 4.58, 2.035)

    # dark charcoal entrance portal with white R1 CENTRUM lettering
    a, b = sc - 9.5, sc + 9.5
    w.slab("Charcoal", [(a, 0), (a + 1.5, 0), (a + 1.5, ENT), (a, ENT)], 0, 2.2)
    w.slab("Charcoal", [(b - 1.5, 0), (b, 0), (b, ENT), (b - 1.5, ENT)], 0, 2.2)
    w.slab("Charcoal", [(a + 1.5, 5.5), (b - 1.5, 5.5), (b - 1.5, ENT), (a + 1.5, ENT)], 0, 2.2)
    w.rect("Shop", a + 1.5, b - 1.5, 0.2, 5.5, 0.4, 0.75)
    w.quad("Dark", a + 1.5, b - 1.5, 2.95, 3.1, 0.78)
    h.mullions(w, a + 1.5, b - 1.5, 0.2, 5.5, 2.1, "Charcoal", 0.065, 0.79)
    w.quad("Dark", sc - 1.55, sc - 1.42, 0.2, 2.95, 0.80)
    w.quad("Dark", sc + 1.42, sc + 1.55, 0.2, 2.95, 0.80)
    h.text(w, sc - 4.4, 5.82, 1.35, "R1", "Letters", 2.27, most=4.8)
    h.text(w, sc + 2.8, 6.05, 0.95, "CENTRUM", "Letters", 2.27, most=10.6)

    # line of flags on poles just ahead of the canopy
    flags = ["FlagBlue", "Yellow", "White", "Yellow", "FlagBlue", "White"]
    for k, soff in enumerate((-31, -25, -19, 19, 25, 31)):
        sp = sc + soff
        foot, top = w.p(sp, 0.0, 2.4), w.p(sp, 6.8, 2.4)
        h.beam("Steel", foot, top, 0.14, 0.14)
        fcol = flags[k]
        fc = w.p(sp + 0.10, 6.65, 2.4)
        f1 = w.p(sp + 2.05, 6.55, 2.4)
        f2 = w.p(sp + 2.05, 5.35, 2.4)
        f3 = w.p(sp + 0.10, 5.45, 2.4)
        h.face(fcol, [fc, f1, f2, f3], (w.n.x, w.n.y, 0))

    # rooftop R1 CENTRUM sign on the front parapet line
    w.rect("Charcoal", sc - 8.5, sc + 8.5, 5.75, 8.35, -6.1, -5.5)
    h.text(w, sc, 6.22, 1.42, "R1 CENTRUM", "Letters", -5.44, most=15.6)
    for sp in (sc - 7.0, sc, sc + 7.0):
        h.beam("SteelDk", w.p(sp, 5.4, -5.8), w.p(sp, 5.95, -5.8), 0.22, 0.22)

    # the back and ends: high showroom windows, loading doors
    for q in h.ring_walls(ring):
        if q is w or q.len < 25:
            continue
        if q.n.x < -0.4 and q.n.y < -0.4:
            nd = 3
            for k in range(nd):
                s = q.len * (k + 0.5) / nd
                q.quad("Dark", s - 2.2, s + 2.2, 0.15, 3.6, 0.07)
                q.quad("Yellow", s - 2.48, s - 2.34, 0.1, 1.1, 0.10)
                q.quad("Yellow", s + 2.34, s + 2.48, 0.1, 1.1, 0.10)
        else:
            for frac in (0.3, 0.5, 0.7):
                h.window(q, q.len * frac, 2.6, 2.55, 4.1, glass="GlassDk", frame="SteelDk", d=0.07, cols=2)

    h.ring("Frame", ring, H, ROOF, 0.10, 0.55)
    roof_sign = w.p(sc, 0, -5.8)[:2]
    h.roof_plant(ring, H, seed=33, vents=9, lights=5, solar=8, clear=[(roof_sign[0], roof_sign[1], 11.0)], margin=6.5)

    return h.export("ba_r1", P["c"])


# ============================================================================== Avion / Kaufland
def build_avion():
    P = PLOTS["avion"]
    ring = P["ring"]
    h = Builder()
    H, ROOF = 9.0, 9.8
    h.prism("WallGrey", ring, 0, H)
    h.band_faces("Plinth", ring, 0, 1.2, 0.05)
    h.band_faces("Seam", ring, 4.5, 4.65, 0.045)
    h.band_faces("Seam", ring, 8.2, 8.35, 0.045)
    h.band_faces("SteelDk", ring, 8.95, 9.3, 0.10)
    h.seam_lines(ring, 1.3, 8.9, step=9.0, mat="Seam", d=0.04, least=9.0)

    w_sw = h.wall_out(ring[35], ring[36], (-0.89, -0.46))
    w_sd = h.wall_out(ring[41], ring[42], (-0.89, -0.46))

    for q in h.ring_walls(ring):
        if q.len >= 35:
            for frac in (0.3, 0.7):
                h.window(q, q.len * frac, 3.2, 6.0, 7.4, glass="GlassDk", frame="SteelDk", d=0.06, cols=2)
        if q.n.y > 0.5 and q.len > 16:
            nd = max(1, int(q.len // 26))
            for k in range(nd):
                s = q.len * (k + 0.5) / nd
                q.quad("Dark", s - 1.9, s + 1.9, 0.12, 3.8, 0.07)
                q.quad("Yellow", s - 2.16, s - 2.03, 0.1, 1.1, 0.10)
                q.quad("Yellow", s + 2.03, s + 2.16, 0.1, 1.1, 0.10)

    # --- curved glass rotunda on the south-west facade
    sc_rot = w_sw.len - 21.0
    C = Vector(w_sw.p(sc_rot, 0, 0.0)[:2])
    o, t = w_sw.n.copy(), w_sw.a.copy()
    R = 13.0
    NA = 10
    angs = [math.radians(-78 + 156 * i / NA) for i in range(NA + 1)]

    def arc_a(a, rad, z=0.0):
        p = C + o * (math.cos(a) * rad) + t * (math.sin(a) * rad)
        return (p.x, p.y, z)

    def arc(i, rad, z=0.0):
        return arc_a(angs[i], rad, z)

    def radial(i):
        a = angs[i]
        return o * math.cos(a) + t * math.sin(a)

    for i in range(NA):
        rdir = radial(i) + radial(i + 1)
        h.face("GlassAtrium", [arc(i, R, 0.25), arc(i + 1, R, 0.25), arc(i + 1, R, 11.3), arc(i, R, 11.3)], (rdir.x, rdir.y, 0))
        h.face("SteelDk", [(C.x, C.y, 11.3), arc(i, R, 11.3), arc(i + 1, R, 11.3)], (0, 0, 1))
    # vertical mullions and horizontal glazing bars
    for i in range(NA + 1):
        a = angs[i]
        tan = -o * math.sin(a) + t * math.cos(a)
        p = C + o * (math.cos(a) * (R + 0.07)) + t * (math.sin(a) * (R + 0.07))
        h.face("Steel", [(p.x - tan.x * 0.11, p.y - tan.y * 0.11, 0.3), (p.x + tan.x * 0.11, p.y + tan.y * 0.11, 0.3),
                         (p.x + tan.x * 0.11, p.y + tan.y * 0.11, 11.3), (p.x - tan.x * 0.11, p.y - tan.y * 0.11, 11.3)],
               (math.cos(a) * o.x + math.sin(a) * t.x, math.cos(a) * o.y + math.sin(a) * t.y, 0))
    for z in (3.9, 7.9):
        for i in range(NA):
            pm = radial(i) + radial(i + 1)
            h.face("Steel", [arc(i, R + 0.08, z - 0.13), arc(i + 1, R + 0.08, z - 0.13), arc(i + 1, R + 0.08, z + 0.13), arc(i, R + 0.08, z + 0.13)],
                   (pm.x, pm.y, 0))
    # entrance doors in the two middle glazing bays
    for i in (4, 5):
        pm = radial(i) + radial(i + 1)
        a0 = angs[i] + (angs[i + 1] - angs[i]) * 0.03
        a1 = angs[i] + (angs[i + 1] - angs[i]) * 0.97
        h.face("Shop", [arc_a(a0, R + 0.10, 0.3), arc_a(a1, R + 0.10, 0.3), arc_a(a1, R + 0.10, 3.35), arc_a(a0, R + 0.10, 3.35)],
               (pm.x, pm.y, 0))
        h.face("Dark", [arc(i, R + 0.12, 3.35), arc(i + 1, R + 0.12, 3.35), arc(i + 1, R + 0.12, 3.62), arc(i, R + 0.12, 3.62)],
               (pm.x, pm.y, 0))
    # sweeping curved canopy ring above the rotunda (two levels of steel, white top)
    ca = [math.radians(-86 + 172 * i / NA) for i in range(NA + 1)]

    def carp(i, rad, z):
        a = ca[i]
        p = C + o * (math.cos(a) * rad) + t * (math.sin(a) * rad)
        return (p.x, p.y, z)

    for i in range(NA):
        rdir = radial(i) + radial(i + 1)
        h.face("CanopyWhite", [carp(i, R + 0.3, 9.45), carp(i + 1, R + 0.3, 9.45), carp(i + 1, R + 4.6, 9.45), carp(i, R + 4.6, 9.45)], (0, 0, 1))
        h.face("Steel", [carp(i, R + 0.3, 8.95), carp(i, R + 4.6, 8.95), carp(i + 1, R + 4.6, 8.95), carp(i + 1, R + 0.3, 8.95)], (0, 0, -1))
        h.face("Steel", [carp(i, R + 4.6, 8.95), carp(i + 1, R + 4.6, 8.95), carp(i + 1, R + 4.6, 9.45), carp(i, R + 4.6, 9.45)],
               (rdir.x, rdir.y, 0))
    # dark glazing strip just under the canopy, a steel ring beam
    for i in range(NA):
        pm = radial(i) + radial(i + 1)
        h.face("SteelDk", [arc(i, R + 0.16, 8.52), arc(i + 1, R + 0.16, 8.52), arc(i + 1, R + 0.16, 9.0), arc(i, R + 0.16, 9.0)], (pm.x, pm.y, 0))

    # --- signs on the south-west facade
    sK = 30.0
    w_sw.rect("Red", sK - 7.0, sK + 7.0, 5.6, 8.7, 0.2, 0.58)
    h.text(w_sw, sK, 6.22, 1.95, "Kaufland", "Letters", 0.64, most=12.6)
    w_sw.rect("White", 6.8, 20.2, 5.6, 8.6, 0.10, 0.22)
    h.text(w_sw, 13.5, 6.05, 2.15, "AVION", "Navy", 0.27, most=12.2)

    sc = w_sd.len * 0.5
    w_sd.rect("White", sc - 8.5, sc + 8.5, 5.5, 8.2, 0.2, 0.52)
    h.text(w_sd, sc - 4.25, 6.15, 1.55, "SPORTS", "Navy", 0.58, most=7.4)
    h.text(w_sd, sc + 4.2, 6.15, 1.55, "DIRECT", "Red", 0.58, most=7.6)

    h.ring("Frame", ring, H, ROOF, 0.12, 0.65)
    h.roof_plant(ring, H, seed=44, vents=11, lights=7, solar=8, clear=[(C.x, C.y, 20.0)], margin=8.0)

    return h.export("ba_avion", P["c"])


# ============================================================================== Dzurilla stadium
def build_dzurilla():
    P = PLOTS["dzurilla"]
    ring = P["ring"]
    h = Builder()
    H, ROOF, RISE = 10.0, 10.15, 3.5
    h.prism("Panel", ring, 0, H)
    h.band_faces("Plinth", ring, 0, 1.05, 0.05)
    h.band_faces("PanelDk", ring, 1.05, 2.85, 0.055)
    h.band_faces("ArenaStripe", ring, 2.85, 4.15, 0.09)
    h.band_faces("PanelDk", ring, 6.25, 6.42, 0.05)
    h.band_faces("PanelDk", ring, 8.2, 8.36, 0.05)
    h.band_faces("SteelDk", ring, 9.25, 10.02, 0.09)
    h.seam_lines(ring, 4.2, 9.1, step=5.6, mat="PanelDk", d=0.04, least=7.0)
    h.seam_lines(ring, 1.15, 2.8, step=5.6, mat="Charcoal", d=0.035, least=7.0)

    # long axis m runs north to south, e points east across the 60.5 m width
    m = Vector((0.1125, -0.99365)).normalized()
    e = Vector((-m.y, m.x))
    C0 = Vector((-0.02, 0.05))
    halfL, halfW = 39.8, 30.1

    # --- barrel-vault roof along the long axis
    bays, seg = 8, 8

    def pt(p, t, lift=0.0, wscale=1.0):
        q = halfW * wscale * math.sin(t)
        zz = ROOF - 0.12 + (RISE + 0.12) * wscale * math.cos(t) + lift
        b = C0 + m * p + e * q
        return (b.x, b.y, zz)

    for b in range(bays):
        p0, p1 = -halfL + 2 * halfL * b / bays, -halfL + 2 * halfL * (b + 1) / bays
        for j in range(seg):
            t0, t1 = -math.pi / 2 + math.pi * j / seg, -math.pi / 2 + math.pi * (j + 1) / seg
            mat = "Roof" if 2 <= j <= 5 else "RoofDk"
            h.face(mat, [pt(p0, t0), pt(p1, t0), pt(p1, t1), pt(p0, t1)], (0, 0, 1))
    # steel ribs on the bay lines, end gable infill under the vault
    for b in range(bays + 1):
        p = -halfL + 2 * halfL * b / bays
        for j in range(seg):
            t0, t1 = -math.pi / 2 + math.pi * j / seg, -math.pi / 2 + math.pi * (j + 1) / seg
            a0, a1 = pt(p - 0.14, t0, 0.07), pt(p + 0.14, t0, 0.07)
            b0, b1 = pt(p - 0.14, t1, 0.07), pt(p + 0.14, t1, 0.07)
            h.face("SteelDk", [a0, a1, b1, b0], (0, 0, 1))
    for p_end, sgn in ((-halfL, -1), (halfL, 1)):
        for j in range(seg):
            t0, t1 = -math.pi / 2 + math.pi * j / seg, -math.pi / 2 + math.pi * (j + 1) / seg
            q0, z0 = halfW * math.sin(t0), ROOF + RISE * math.cos(t0)
            q1, z1 = halfW * math.sin(t1), ROOF + RISE * math.cos(t1)
            a = C0 + m * p_end + e * q0
            b2 = C0 + m * p_end + e * q1
            tri = [(a.x, a.y, z0), (b2.x, b2.y, z1), (C0.x + m.x * p_end, C0.y + m.y * p_end, ROOF)]
            h.face("PanelDk", tri, (m.x * sgn, m.y * sgn, 0))
    # ridge strip and three ridge ventilator units
    for b in range(bays):
        p0, p1 = -halfL + 2 * halfL * b / bays, -halfL + 2 * halfL * (b + 1) / bays
        h.face("ArenaStripe", [pt(p0, -0.06, 0.09), pt(p1, -0.06, 0.09), pt(p1, 0.06, 0.09), pt(p0, 0.06, 0.09)], (0, 0, 1))
    for p in (-24.0, 0.0, 24.0):
        at = C0 + m * p
        h.block("SteelDk", at, e, 6.2, 2.6, ROOF + RISE - 0.55, ROOF + RISE + 0.25)
        h.block("Vent", at, e, 5.2, 1.7, ROOF + RISE + 0.25, ROOF + RISE + 0.7)

    # --- long east and west walls; east side faces the road (w_east runs south to north)
    walls = h.ring_walls(ring)
    w_east = max((q for q in walls if q.n.x > 0.9), key=lambda q: q.len)
    w_west = max((q for q in walls if q.n.x < -0.9), key=lambda q: q.len)
    L = w_east.len
    sc = L * 0.5

    # coloured event / sponsor panels flanking the entrance
    for s0 in (3.0, 9.2, 15.4):
        w_east.rect("FlagBlue", s0, s0 + 5.6, 4.9, 8.9, 0.0, 0.10)
        w_east.quad("White", s0 + 0.5, s0 + 5.1, 5.5, 5.9, 0.115)
        w_east.quad("Yellow", s0 + 0.5, s0 + 3.4, 6.4, 6.8, 0.115)
    for s0, col in ((L - 19.4, "Red"), (L - 12.9, "White"), (L - 6.4, "FlagBlue")):
        w_east.rect(col, s0, s0 + 5.6, 4.9, 8.9, 0.0, 0.10)
        w_east.quad("White" if col != "White" else "FlagBlue", s0 + 0.7, s0 + 4.9, 5.6, 6.1, 0.115)
        w_east.quad("Yellow" if col != "White" else "Red", s0 + 0.7, s0 + 3.6, 6.7, 7.15, 0.115)
    for frac in (0.16, 0.5, 0.84):
        s = w_west.len * frac
        h.window(w_west, s, 2.4, 6.9, 8.8, glass="GlassDk", frame="SteelDk", d=0.06, cols=2)

    # --- glazed entrance pavilion projecting east, dark fascia with stadium name
    p0, p1, dep, pz = sc - 11.0, sc + 11.0, 5.2, 6.4
    h.prism("Plinth", [w_east.p(p0 - 1.6, 0, 0.0)[:2], w_east.p(p1 + 1.6, 0, 0.0)[:2],
                       w_east.p(p1 + 1.2, 0, dep + 2.0)[:2], w_east.p(p0 - 1.2, 0, dep + 2.0)[:2]], 0.0, 0.12)
    h.prism("Pave", [w_east.p(p0 - 1.2, 0, 0.1)[:2], w_east.p(p1 + 1.2, 0, 0.1)[:2],
                     w_east.p(p1 + 0.8, 0, dep + 1.6)[:2], w_east.p(p0 - 0.8, 0, dep + 1.6)[:2]], 0.12, 0.24)
    bot = [w_east.p(p0, 0.24, 0.05), w_east.p(p1, 0.24, 0.05), w_east.p(p1, 0.24, dep), w_east.p(p0, 0.24, dep)]
    top = [(x, y, pz) for x, y, _ in bot]
    h.loft("GlassDk", bot, top)
    wf = Wall(h, w_east.p(p0, 0, dep + 0.03)[:2], w_east.p(p1, 0, dep + 0.03)[:2])
    wf.quad("Shop", 0.15, wf.len - 0.15, 0.4, 5.25, 0.035)
    h.mullions(wf, 0.15, wf.len - 0.15, 0.35, 5.3, 1.82, "Portal", 0.07, 0.06)
    wf.quad("Portal", 0.1, wf.len - 0.1, 3.15, 3.3, 0.065)
    for sgn in (-1.5, 1.5):
        wf.quad("Dark", wf.len / 2 + sgn - 0.07, wf.len / 2 + sgn + 0.07, 0.35, 3.15, 0.075)
    # dark fascia with white lettering
    wf.rect("Charcoal", -0.35, wf.len + 0.35, 5.32, 7.45, -0.1, 0.42)
    wf.quad("FlagBlue", -0.35, wf.len + 0.35, 5.32, 5.5, 0.44)
    h.text(wf, wf.len / 2, 5.95, 1.2, "DZURILLA", "Letters", 0.47, most=14.5)
    # side walls of the pavilion
    side_w = h.wall_out(w_east.p(p0, 0, 0.05)[:2], w_east.p(p0, 0, dep)[:2], (-w_east.a.x, -w_east.a.y))
    side_e = h.wall_out(w_east.p(p1, 0, 0.05)[:2], w_east.p(p1, 0, dep)[:2], (w_east.a.x, w_east.a.y))
    for sd in (side_w, side_e):
        sd.quad("Glass", 0.15, sd.len - 0.2, 0.4, 5.25, 0.035)
        sd.quad("Portal", 0.1, sd.len - 0.15, 5.25, 5.42, 0.07)
        h.mullions(sd, 0.2, sd.len - 0.2, 0.35, 5.3, 1.65, "Portal", 0.06, 0.06)
    # flat canopy roof over the pavilion
    can = [w_east.p(p0 - 0.9, 0, -0.2)[:2], w_east.p(p1 + 0.9, 0, -0.2)[:2],
           w_east.p(p1 + 0.9, 0, dep + 1.5)[:2], w_east.p(p0 - 0.9, 0, dep + 1.5)[:2]]
    h.prism("CanopyWhite", can, 7.45, 7.82)
    h.band_faces("SteelDk", can, 7.38, 7.46, 0.02)
    for sp in (p0 + 1.2, sc, p1 - 1.2):
        h.beam("SteelDk", w_east.p(sp, 0.1, dep + 1.15), w_east.p(sp, 7.4, dep + 1.15), 0.20, 0.20)

    # --- Jozef Barinka's steel sculpture: a blade that curls up from its foot to a long thin tip
    base = Vector((w_east.p(sc + 16.0, 0, 10.6)[0], w_east.p(sc + 16.0, 0, 10.6)[1]))
    h.block("Plinth", base, e, 2.2, 2.2, 0.0, 0.35)
    h.block("Charcoal", base, e, 1.2, 1.2, 0.35, 1.05)

    def sb(q, z):
        return (base.x + m.x * q, base.y + m.y * q, z)

    curve = [(0.0, 1.0), (0.45, 1.9), (0.95, 2.7), (1.1, 3.6), (0.75, 4.5), (0.0, 5.3), (-0.8, 6.2), (-1.5, 7.3)]
    for i, ((q0, z0), (q1, z1)) in enumerate(zip(curve, curve[1:])):
        h.beam("SteelDk", sb(q0, z0), sb(q1, z1), 0.78 - i * 0.1, 0.34 - i * 0.035)
    h.beam("Steel", sb(-0.9, 1.7), sb(0.9, 2.5), 0.5, 0.12)
    h.beam("Steel", sb(0.3, 1.5), sb(1.5, 2.3), 0.4, 0.12)

    return h.export("ba_dzurilla", P["c"])


# ============================================================================== McDonald's Avion
def _mcd_pylon(h, center):
    v = Vector((0.831, 0.556)).normalized()
    c = Vector(center)
    for off in (-0.85, 0.85):
        p = c + v * off
        h.beam("SteelDk", (p.x, p.y, 0.0), (p.x, p.y, 4.5), 0.30, 0.30)
    front = Wall(h, c - v * 1.5, c + v * 1.5)
    back = Wall(h, c + v * 1.5, c - v * 1.5)
    for w in (front, back):
        w.rect("Red", 0.0, 3.0, 4.25, 7.55, -0.26, 0.26)
        w.quad("Red", 0.02, 2.98, 4.25, 7.55, 0.272)
        w.quad("Yellow", 0.04, 2.96, 4.25, 5.0, 0.278)
        w.quad("Yellow", 0.04, 2.96, 7.36, 7.53, 0.278)
        w.quad("Yellow", 0.04, 0.10, 5.0, 7.36, 0.278)
        w.quad("Yellow", 2.90, 2.96, 5.0, 7.36, 0.278)
        h.text(w, 1.5, 4.43, 0.30, "DRIVE-THRU", "Charcoal", 0.286, most=2.5)
        h.text(w, 1.5, 5.78, 0.50, "McDonald's", "Letters", 0.288, most=2.72)
        w.quad("Menu", 0.45, 2.55, 5.22, 5.34, 0.282)
        w.quad("Menu", 0.45, 2.55, 6.72, 6.80, 0.282)


def _mcd_menu(h, center, seed):
    v = Vector((0.831, 0.556)).normalized()
    c = Vector(center)
    front = Wall(h, c - v * 1.2, c + v * 1.2)
    back = Wall(h, c + v * 1.2, c - v * 1.2)
    for w in (front, back):
        for sx in (0.35, w.len - 0.35):
            h.beam("SteelDk", w.p(sx, 0.0, 0.0), w.p(sx, 1.4, 0.0), 0.16, 0.16)
        w.rect("Charcoal", 0.0, w.len, 1.15, 3.35, -0.22, 0.22)
        w.quad("MenuRed", 0.07, w.len - 0.07, 2.9, 3.28, 0.235)
        w.quad("Menu", 0.07, w.len - 0.07, 1.22, 2.88, 0.235)
        h.text(w, w.len / 2, 2.97, 0.24, "McDonald's", "Letters", 0.248, most=2.0)
        cols = ("MenuRed", "Yellow", "MenuGreen", "MenuRed")
        for r in range(3):
            z0 = 1.30 + r * 0.50
            for k in range(4):
                x0 = 0.2 + k * 0.55
                col = cols[(r + k + seed) % 4]
                w.quad(col, x0, x0 + 0.34, z0 + 0.14, z0 + 0.40, 0.242)
                w.quad("Seam", x0 + 0.04, x0 + 0.38, z0, z0 + 0.08, 0.242)


def build_mcd():
    P = PLOTS["mcd"]
    ring = P["ring"]
    h = Builder()
    H, ROOF = 4.55, 6.3
    # red-brown brick walls and a dark sloped roof, as in the street photos of the Galvaniho/Ivanska cesta branch
    h.prism("Brick", ring, 0, H)
    h.band_faces("Plinth", ring, 0, 0.45, 0.055)
    h.band_faces("Charcoal", ring, 0.45, 0.56, 0.075)
    h.band_faces("Charcoal", ring, 3.02, 3.16, 0.085)
    eave, crown = offset(ring, 0.5), offset(ring, -1.35)
    h.loft("RoofSlate", [(x, y, H) for x, y in eave], [(x, y, H + 1.75) for x, y in crown])
    h.plate("RoofSlate", [(x, y, H + 1.75) for x, y in crown], 0.16)

    w_sw = h.wall_out(ring[1], ring[2], (-0.831, -0.556))   # drive-thru side, faces the lane (SW)
    w_ne = h.wall_out(ring[3], ring[0], (0.831, 0.556))   # customer side
    w_se = h.wall_out(ring[0], ring[1], (0.538, -0.843))
    w_nw = h.wall_out(ring[2], ring[3], (-0.553, 0.834))

    # --- SW: two drive-thru hand-out bays with ledges, name on the fascia
    for s in (10.6, 19.6):
        w_sw.rect("Charcoal", s - 2.15, s + 2.15, 0.84, 2.78, 0.055, 0.17)
        w_sw.quad("DriveGlass", s - 1.86, s + 1.86, 1.02, 2.58, 0.178)
        w_sw.quad("Charcoal", s - 0.06, s + 0.06, 1.02,2.58, 0.186)
        w_sw.quad("Charcoal", s - 1.86, s + 1.86, 1.02, 1.1, 0.186)
        w_sw.rect("Steel", s - 1.75, s + 1.75, 0.84, 0.93, 0.17, 0.52)
        w_sw.quad("Yellow", s - 2.15, s + 2.15, 0.7, 0.8, 0.175)
    for s in (4.2, 26.0, 33.0):
        w_sw.rect("Charcoal", s - 1.5, s + 1.5, 0.95, 2.45, 0.055, 0.14)
        w_sw.quad("ShopCool", s - 1.25, s + 1.25, 1.1, 2.3, 0.148)
    h.text(w_sw, 15.1, 3.72, 0.5, "DRIVE-THRU", "Letters", 0.092, most=9.8)
    h.text(w_sw, 29.4, 3.78, 0.5, "McDonald's", "Letters", 0.092, most=6.6)

    # --- white name letters standing on the dark roof edge, facing the lane and the drive-thru
    for w_s in (w_ne, w_sw):
        if w_s.len > 10:
            h.text(w_s, w_s.len * 0.5, H + 0.16, 0.66, "McDonald's", "Letters", 0.56, most=min(w_s.len - 4.0, 7.4))

    # --- NE: customer entrance with glazed shopfront and a dark vestibule canopy
    for a, b in ((4.4, 12.2), (25.6, 33.4)):
        w_ne.rect("Charcoal", a - 0.25, b + 0.25, 0.34, 2.98, 0.055, 0.15)
        w_ne.quad("Shop", a, b, 0.5, 2.84, 0.158)
        h.mullions(w_ne, a, b, 0.5, 2.84, 2.6, "Charcoal", 0.075, 0.168)
        w_ne.quad("Charcoal", a, b, 0.5, 0.62, 0.17)
        w_ne.quad("Charcoal", a, b, 2.7, 2.84, 0.17)
    e0, e1 = 14.3, 23.7
    w_ne.rect("Charcoal", e0 - 0.3, e1 + 0.3, 0.2, 3.1, 0.055, 0.18)
    w_ne.quad("ShopWarm", e0, e1, 0.34, 2.94, 0.19)
    h.mullions(w_ne, e0, e1, 0.34, 2.94, 2.35, "Charcoal", 0.08, 0.20)
    w_ne.quad("Charcoal", e0, e1, 0.34, 0.5, 0.205)
    w_ne.quad("Charcoal", e0, e1, 2.78, 2.94, 0.205)
    midw = (e0 + e1) / 2
    for sb in (midw - 1.45, midw + 1.45):
        w_ne.quad("Dark", sb - 0.07, sb + 0.07, 0.34, 2.6, 0.212)
    w_ne.quad("Dark", midw - 1.38, midw - 1.26, 0.34, 2.6, 0.212)
    w_ne.quad("Dark", midw + 1.26, midw + 1.38, 0.34, 2.6, 0.212)
    # vestibule canopy: dark slab with a steel front edge
    w_ne.rect("Charcoal", e0 - 0.9, e1 + 0.9, 3.05, 3.32, -0.05, 2.3)
    w_ne.quad("Steel", e0 - 0.9, e1 + 0.9, 3.06, 3.17, 2.33)
    w_ne.quad("RoofSlate", 4.0, 33.8, 3.18, 3.24, 0.12)

    # --- SE end: shop window
    w_se.rect("Charcoal", 3.1, 10.05, 0.86, 2.95, 0.055, 0.16)
    w_se.quad("Shop", 3.4, 9.75, 1.05, 2.8, 0.168)
    h.mullions(w_se, 3.4, 9.75, 1.05, 2.8, 3.17, "Charcoal", 0.075, 0.178)
    w_se.quad("Charcoal", 3.4, 9.75, 1.05, 1.17, 0.18)

    # --- NW end: window, service door, bollards
    w_nw.rect("Charcoal", 2.4, 7.0, 0.9, 2.7, 0.055, 0.15)
    w_nw.quad("ShopCool", 2.65, 6.75, 1.05, 2.55, 0.158)
    h.mullions(w_nw, 2.65, 6.75, 1.05, 2.55, 2.05, "Charcoal", 0.07, 0.168)
    w_nw.rect("Charcoal", 8.2, 10.2, 0.12, 2.5, 0.055, 0.13)
    w_nw.quad("Dark", 8.42, 9.98, 0.18, 2.38, 0.14)
    for sx in (7.6, 10.8):
        h.beam("Yellow", w_nw.p(sx, 0.0, 0.45), w_nw.p(sx, 1.0, 0.45), 0.15, 0.15)

    # --- roof plant: two HVAC units on the flat top of the roof
    h.roof_plant(ring, H + 1.92, seed=7, vents=2, lights=0, solar=0, clear=[], margin=2.6)

    # --- forecourt: tall pylon sign, two double-sided menu boards
    _mcd_pylon(h, (-25.2, 13.0))
    _mcd_menu(h, (-14.7, 0.4), 0)
    _mcd_menu(h, (-5.8, -12.9), 1)

    return h.export("ba_1041961", P["c"])


# ============================================================================== Avion parking house (H&M plot)
def build_avionpark():
    """The second part of Avion (plot 1041965, called H&M in the map): the car park whose upper decks
    wear a vivid blue perforated mesh over an open white arcade, with white ribbed cladding and dark
    louvre bands on the other sides, as in the 2018-2025 street photos of the north-east car park."""
    P = PLOTS["avionpark"]
    ring = P["ring"]
    h = Builder()
    BASE, LVL, LEVELS = 5.6, 3.3, 3
    H, TOP = BASE + LVL * LEVELS, BASE + LVL * LEVELS + 0.4
    h.prism("WallGrey", ring, 0, H)
    h.ring("Steel", ring, H, TOP, 0.0, 0.5)
    roof_in = offset(ring, -0.5)
    h.face("Roof", [(x, y, TOP - 0.15) for x, y in roof_in], (0, 0, 1))
    for w in h.ring_walls(ring):
        if w.len < 3:
            continue
        if w.n.x > 0.35:  # the blue mesh parking facade over an open arcade
            w.quad("Dark", 0.0, w.len, 0.0, BASE, 0.03)
            for k in range(1, LEVELS + 1):  # deck edges inside the arcade
                w.quad("Charcoal", 0.0, w.len, BASE + k * LVL - 0.55, BASE + k * LVL - 0.05, 0.05)
            w.rect("White", 0.0, w.len, BASE - 1.15, BASE, 0.0, 0.30)  # head beam
            w.quad("Plinth", 0.0, w.len, 0.0, 0.35, 0.10)
            n = max(1, round(w.len / 8.4))
            for i in range(n + 1):
                s = w.len * i / n
                a = max(0.0, min(w.len - 0.9, s - 0.45))
                w.rect("White", a, a + 0.9, 0.0, BASE - 1.15, 0.0, 0.36)
            w.quad("MeshBlue", 0.0, w.len, BASE, H, 0.06)
            k = max(1, round(w.len / 2.6))
            for i in range(1, k):
                s = w.len * i / k
                w.quad("MeshLine", s - 0.07, s + 0.07, BASE, H, 0.10)
            for j in range(LEVELS + 1):
                z = BASE + j * LVL
                w.quad("MeshDk", 0.0, w.len, max(BASE, z - 0.18), min(H, z + 0.10), 0.11)
            w.quad("Steel", 0.0, w.len, H - 0.22, H + 0.06, 0.14)
        else:  # white ribbed cladding with dark louvre bands
            w.quad("WhitePanel", 0.0, w.len, 0.0, H, 0.06)
            w.quad("Plinth", 0.0, w.len, 0.0, 0.6, 0.10)
            k = max(1, round(w.len / 2.4))
            for i in range(1, k):
                s = w.len * i / k
                w.quad("Seam", s - 0.03, s + 0.03, 0.6, H, 0.085)
            for z0, z1 in ((BASE + 2.45, BASE + 3.15), (BASE + 5.15, BASE + 5.65)):
                w.quad("Charcoal", 1.0, max(1.2, w.len - 1.0), z0, z1, 0.11)
                for j in range(1, 3):
                    zz = z0 + (z1 - z0) * j / 3
                    w.quad("Steel", 1.0, max(1.2, w.len - 1.0), zz - 0.04, zz + 0.04, 0.13)
            w.quad("Steel", 0.0, w.len, H - 0.25, H, 0.14)
    h.roof_plant(ring, TOP - 0.15, seed=13, vents=3, lights=0, solar=3, clear=[], margin=8.0)
    return h.export("ba_1041965", P["c"])


# ============================================================================== Trhovisko Miletičova
def _stall(h, c, u, v, mat, hl, hv, eave, ridge, counter, goods, ends="Steel"):
    """One stall of the roofed market: a small gabled translucent roof, a counter and a pile of goods."""
    def P(a, b, z):
        q = c + u * a + v * b
        return (q.x, q.y, z)

    def P2(a, b):
        q = c + u * a + v * b
        return (q.x, q.y)
    v3 = Vector((v.x, v.y, 0))
    for sgn in (1, -1):
        h.face(mat, [P(-hl, sgn * hv, eave), P(hl, sgn * hv, eave), P(hl, 0, ridge), P(-hl, 0, ridge)],
               (v3.x * sgn, v3.y * sgn, 0.9))
    for sgn in (1, -1):  # gable infill at the two ends
        e, w = P(sgn * hl, 0, ridge), P(sgn * hl, -hv, eave)
        h.face("Steel", [w, P(sgn * hl, hv, eave), e], (u.x * sgn, u.y * sgn, 0))
    bb = hv * 0.42
    def box4(mat, q, z0, z1):
        h.solid(mat, [(x, y, z0) for x, y in q] + [(x, y, z1) for x, y in q],
                [tuple(range(4)), tuple(range(4, 8))] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)])
    box4(counter, [P2(-1.7, bb - 0.45), P2(1.7, bb - 0.45), P2(1.7, bb + 0.45), P2(-1.7, bb + 0.45)], 0.16, 1.04)
    box4(goods, [P2(-1.4, bb - 0.32), P2(1.4, bb - 0.32), P2(1.4, bb + 0.32), P2(-1.4, bb + 0.32)], 1.04, 1.28)


def build_mileticova():
    """Trhovisko Miletičova: the roofed open-air market. Real plot outline and the shape of the stall
    rows from the aerial view; rows of small translucent gabled stall roofs with one red row and one
    green aisle crossing (as seen from above), counters and goods, steel posts and the name board."""
    P = PLOTS["mileticova"]
    ring = P["ring"]
    h = Builder()
    xs = [p[0] for p in ring]
    ys = [p[1] for p in ring]
    A = max(ring, key=lambda p: p[0])          # east corner
    B = max(ring, key=lambda p: p[1])          # north corner
    C = min(ring, key=lambda p: p[0])          # west corner
    D = min(ring, key=lambda p: p[1])          # south corner
    c0 = (Vector(A) + Vector(C)) / 2
    u = (Vector(B) - Vector(A)).normalized()   # long axis, east corner to north corner
    v = (Vector(C) - Vector(B)).normalized()   # short axis, north corner to west corner
    long, wide = (Vector(B) - Vector(A)).length, (Vector(C) - Vector(B)).length
    h.prism("Pave", ring, 0.0, 0.16)
    # low pale walls at the two short ends, with a gate where the green aisle runs
    mu, mv = 3.2, 2.6
    nrows, nst = 6, max(4, round((long - 2 * mu) / 6.2))
    lu, pv = (long - 2 * mu) / nst, (wide - 2 * mv) / nrows
    hv = max(2.4, (pv - 1.6) / 2)
    eave, ridge = 2.75, 4.0
    reds = ("RoofGlass", "RoofPale", "RoofWhite", "RoofBlue", "RoofGlass", "RoofPale")
    goods = ("GoodsRed", "GoodsGreen", "GoodsOrange", "GoodsYellow")
    green_col = nst // 2
    for r in range(nrows):
        b = -wide / 2 + mv + (r + 0.5) * pv
        for i in range(nst):
            a = -long / 2 + mu + (i + 0.5) * lu
            cc = c0 + u * a + v * b
            if i == green_col:
                mat = "AwningGreen"
            elif r == 2:
                mat = "AwningRed"
            else:
                mat = reds[(i * 5 + r * 7 + (i * r) % 3) % len(reds)]
            _stall(h, cc, u, v, mat, (lu - 0.35) / 2, hv, eave, ridge, "Counter", goods[(i + 2 * r) % 4])
        # one steel ridge post pair at each end of the row, and the eaves gutter along the row
        for sgn in (1, -1):
            a = sgn * (long / 2 - mu + 1.0)
            for side in (1, -1):
                pc = c0 + u * a + v * (b + side * hv)
                hp = h.block("Steel", (pc.x, pc.y), u, 0.3, 0.3, 0.16, eave + 0.1)
    # name boards on the two long street sides, standing at the hall edge above the stalls
    for want, board, word, mat, z0, high in (
        ((-0.84, -0.54), "MarketRed", "TRHOVISKO MILETIČOVA", "Letters", 4.3, 0.95),
        ((0.84, 0.54), "MarketRed", "MILETIČKA", "Letters", 4.3, 0.95),
    ):
        w = max((q for q in h.ring_walls(ring) if q.n.dot(Vector(want)) > 0.8), key=lambda q: q.len)
        if w.len < 20:
            continue
        wide_b = min(w.len - 4.0, len(word) * high * 0.72 + 2.6)
        s0, s1 = w.len / 2 - wide_b / 2, w.len / 2 + wide_b / 2
        w.rect(board, s0, s1, z0, z0 + high + 0.35, -0.05, 0.30)
        w.quad("Letters", s0 + 0.08, s1 - 0.08, z0 + high + 0.27, z0 + high + 0.33, 0.31)
        h.text(w, w.len / 2, z0 + 0.2, high, word, mat, 0.34, most=wide_b - 1.2)
        for sp in (s0 + 0.4, s1 - 0.4):
            h.beam("Steel", w.p(sp, 0.16, 0.05), w.p(sp, z0 + 0.1, 0.05), 0.18, 0.18)
    return h.export("ba_mileticova", P["c"])


# ============================================================================== Nepela Arena
def _stripe(h, w, mat, p0, p1, width=0.55, d=0.16):
    """A slanted band on a wall face, from (s, z) p0 to p1."""
    s0, z0 = p0
    s1, z1 = p1
    ds, dz = s1 - s0, z1 - z0
    L = math.hypot(ds, dz)
    if L < 1e-4:
        return
    ns, nz = -dz / L * width / 2, ds / L * width / 2
    w.poly(mat, [(s0 + ns, z0 + nz), (s0 - ns, z0 - nz), (s1 - ns, z1 - nz), (s1 + ns, z1 + nz)], d)


def _wall_canopy(h, w, mat, s0, s1, z0, z1, dep, edge=None):
    poly = [w.p(s0, 0, -0.05)[:2], w.p(s1, 0, -0.05)[:2],
            w.p(s1, 0, dep)[:2], w.p(s0, 0, dep)[:2]]
    h.prism(mat, poly, z0, z1)
    if edge:
        h.band_faces(edge, poly, z0 - 0.04, z1 + 0.02, 0.035)


def build_nepela():
    P = PLOTS["nepela"]
    ring = P["ring"]
    h = Builder()
    H, TOP = 20.2, 20.75

    # glass-and-steel body on the real 120 x 87 m plot outline, flat roof with a light coping
    h.prism("GlassArena", ring, 0, H)
    roof_in = offset(ring, -0.55)
    h.face("Roof", [(x, y, H + 0.12) for x, y in roof_in], (0, 0, 1))
    h.ring("Frame", ring, H, TOP, 0.0, 0.55)
    h.band_faces("Plinth", ring, 0, 0.55, 0.07)
    h.band_faces("SteelDk", ring, 10.45, 10.58, 0.065)
    h.band_faces("SteelDk", ring, 15.25, 15.38, 0.065)

    # the hall is rotated about 31.5 degrees: u runs along the long axis (south-west to north-east),
    # v across it towards the Kalinciakova (north-west) side
    u = Vector((0.851, 0.525)).normalized()
    v = Vector((-0.525, 0.851)).normalized()
    se_n = -v
    walls = h.ring_walls(ring)

    def midp(w):
        q = w.p(w.len * 0.5, 0, 0)
        return Vector((q[0], q[1])).dot(u)

    w_sw = max((q for q in walls if q.n.dot(-u) > 0.9), key=lambda q: q.len)
    ne_like = [q for q in walls if q.n.dot(u) > 0.9]
    se_walls = [q for q in walls if q.n.dot(se_n) > 0.9]
    nw_walls = [q for q in walls if q.n.dot(v) > 0.85]
    grey_se = [q for q in se_walls if midp(q) > 38.0]
    glass_se = [q for q in se_walls if midp(q) <= 38.0]

    # --- north-west (rear) facade: dark glazing below, blue curtain wall above
    for w in nw_walls:
        if w.len < 4:
            continue
        w.quad("GlassDk", 0.35, w.len - 0.35, 0.55, 4.50, 0.085)
        h.mullions(w, 0.35, w.len - 0.35, 0.55, 4.50, step=3.8, mat="Portal", t=0.07, d=0.115)
        w.quad("Charcoal", 0.2, w.len - 0.2, 4.50, 5.68, 0.105)
        h.mullions(w, 0.3, w.len - 0.3, 5.68, H - 0.35, step=4.8, mat="SteelDk", t=0.05, d=0.075)
    # service doors on the two longest rear walls
    for w in sorted(nw_walls, key=lambda q: -q.len)[:2]:
        sc = w.len * 0.5
        w.quad("Dark", sc - 2.0, sc + 2.0, 0.15, 3.9, 0.12)
        w.quad("Portal", sc - 2.0, sc - 1.86, 0.15, 3.9, 0.135)
        w.quad("Portal", sc + 1.86, sc + 2.0, 0.15, 3.9, 0.135)
        w.quad("Portal", sc - 1.86, sc + 1.86, 3.76, 3.9, 0.135)

    # --- south-east (Trnavska cesta) glass walls: lit shopfronts, red fascia, curtain wall above
    glass_se.sort(key=lambda q: -q.len)
    for k, w in enumerate(glass_se):
        if w.len < 5:
            w.quad("Charcoal", 0.05, w.len - 0.05, 4.50, 5.68, 0.105)
            w.quad("Red", 0.05, w.len - 0.05, 5.55, 6.0, 0.145)
            continue
        shop = ("ShopCool", "ShopWarm", "Shop", "ShopCool")[k % 4]
        w.quad(shop, 0.4, w.len - 0.4, 0.55, 4.50, 0.09)
        h.mullions(w, 0.4, w.len - 0.4, 0.55, 4.50, step=3.4, mat="Portal", t=0.07, d=0.115)
        w.quad("Charcoal", 0.2, w.len - 0.2, 4.50, 5.68, 0.11)
        w.quad("Red", 0.15, w.len - 0.15, 5.55, 6.0, 0.15)
        h.mullions(w, 0.3, w.len - 0.3, 6.02, H - 0.35, step=3.0, mat="SteelDk", t=0.05, d=0.075)
        w.quad("Dark", w.len - 1.5, w.len - 0.1, 6.02, H + 0.3, 0.17)

    big_se = [w for w in glass_se if w.len > 8]
    if len(big_se) >= 1:
        w = big_se[0]
        w.rect("Charcoal", 3.0, 31.0, 4.64, 5.55, 0.12, 0.34)
        w.quad("Dark", 14.2, 19.8, 0.15, 3.25, 0.12)
        w.quad("Portal", 14.2, 14.36, 0.15, 3.25, 0.135)
        w.quad("Portal", 19.64, 19.8, 0.15, 3.25, 0.135)
        _wall_canopy(h, w, "Charcoal", 7.0, 27.0, 4.38, 4.62, 2.0, "Red")
    if len(big_se) >= 2:
        w = big_se[1]
        w.quad("Yellow", 4.0, 7.4, 4.78, 5.30, 0.125)
        w.quad("FlagBlue", 22.0, 25.4, 4.78, 5.30, 0.125)
        _wall_canopy(h, w, "Charcoal", 8.0, 21.0, 4.38, 4.62, 1.9, "Red")
    if len(big_se) >= 3:
        w = big_se[2]
        _wall_canopy(h, w, "Charcoal", 3.0, 12.3, 4.38, 4.62, 1.8, "Red")
    if len(big_se) >= 4:
        w = big_se[3]
        w.quad("White", 4.5, 8.5, 4.78, 5.30, 0.125)

    # --- grey metal-panel end of the hall (north-east side and the last 29 m of Trnavska frontage)
    def clad_grey(w, windows=()):
        if w.len >= 4:
            w.quad("ShopCool", 0.35, w.len - 0.35, 0.55, 4.50, 0.09)
            h.mullions(w, 0.35, w.len - 0.35, 0.55, 4.50, step=4.2, mat="Portal", t=0.07, d=0.115)
        w.quad("Charcoal", 0.15, w.len - 0.15, 4.50, 5.68, 0.11)
        w.quad("Red", 0.1, w.len - 0.1, 5.55, 6.0, 0.15)
        w.quad("RoofPlant", 0.0, w.len, 6.02, H - 0.02, 0.16)
        if w.len >= 5:
            n = max(1, round(w.len / 4.8))
            for i in range(1, n):
                s = w.len * i / n
                w.quad("SteelDk", s - 0.06, s + 0.06, 6.05, H - 0.05, 0.18)
            for z in (10.58, 15.38):
                w.quad("SteelDk", 0.05, w.len - 0.05, z - 0.055, z + 0.055, 0.18)
        for (s0, s1, z0, z1) in windows:
            w.quad("SteelDk", s0 - 0.14, s1 + 0.14, z0 - 0.14, z1 + 0.14, 0.185)
            w.quad("GlassDk", s0, s1, z0, z1, 0.195)
            h.mullions(w, s0, s1, z0, z1, step=3.3, mat="SteelDk", t=0.075, d=0.205)

    for w in ne_like:
        wins = []
        if w.len > 40:
            wins = [(8.0, 26.0, 15.1, 16.5), (46.0, 64.0, 15.1, 16.5)]
        clad_grey(w, wins)
    for w in grey_se:
        wins = [(4.5, 17.5, 15.1, 16.5)] if w.len > 15 else []
        clad_grey(w, wins)

    # --- south-west (Odbojarov) entrance front: glass veil with the white faceted frame and red base
    L = w_sw.len
    w_sw.quad("ShopCool", 2.6, 50.6, 0.65, 4.50, 0.09)
    h.mullions(w_sw, 2.6, 50.6, 0.65, 4.50, step=3.3, mat="Portal", t=0.07, d=0.115)
    w_sw.quad("Charcoal", 2.4, 51.0, 4.50, 4.88, 0.115)
    # event banners and poster panels behind the glass
    w_sw.quad("Pink", 6.8, 10.2, 0.95, 3.55, 0.125)
    w_sw.quad("Blue", 11.2, 13.6, 0.95, 3.55, 0.125)
    w_sw.quad("White", 16.5, 19.5, 1.0, 3.4, 0.125)
    w_sw.quad("FlagBlue", 23.0, 26.0, 1.0, 3.4, 0.125)
    # the glass stops at a slanting edge; below it a dark recess, cut by red planes towards the corner
    w_sw.quad("Charcoal", 0.4, L - 0.4, 4.88, 6.4, 0.14)
    w_sw.poly("Red", [(44.0, 4.9), (52.0, 4.9), (L - 0.4, 6.5), (L - 0.4, 7.5), (56.0, 6.0)], 0.17)
    w_sw.poly("Red", [(75.4, 0.55), (79.4, 0.55), (84.6, 6.3), (80.6, 6.0)], 0.18)
    w_sw.poly("Red", [(44.6, 0.55), (47.6, 0.55), (51.8, 4.9), (48.8, 4.9)], 0.18)
    # main entrance portal, doors and transom
    w_sw.rect("Portal", 54.0, 72.0, 0.15, 4.86, 0.0, 0.34)
    w_sw.quad("ShopCool", 55.1, 70.9, 0.45, 3.40, 0.355)
    h.mullions(w_sw, 55.1, 70.9, 0.45, 3.40, step=2.25, mat="Portal", t=0.07, d=0.37)
    w_sw.quad("GlassDk", 58.8, 67.2, 0.15, 3.25, 0.365)
    for hs in (62.83, 63.17):
        w_sw.quad("Steel", hs - 0.035, hs + 0.035, 0.9, 2.0, 0.385)
    w_sw.quad("Portal", 55.1, 70.9, 3.40, 3.62, 0.37)
    w_sw.rect("Red", 52.6, 54.0, 0.2, 4.86, 0.05, 0.38)
    w_sw.rect("Red", 72.0, 73.4, 0.2, 4.86, 0.05, 0.38)
    # entrance canopy and the dark sign board with the name, as in the 2019 photo
    _wall_canopy(h, w_sw, "Charcoal", 52.4, 73.6, 4.48, 4.76, 2.6, "Red")
    w_sw.rect("Charcoal", 50.8, 75.2, 4.86, 6.22, 0.05, 0.48)
    w_sw.quad("Red", 50.8, 75.2, 6.22, 6.40, 0.455)
    h.text(w_sw, 63.0, 5.12, 0.80, "ZIMNÝ ŠTADIÓN ONDREJA NEPELU", "Letters", 0.52, most=23.0)
    # white frame: two rows of tilted panes between a top beam, a broken middle line and the lower edge
    FR, FD = "Frame", 0.24
    top = [(0.4 + (L - 0.8) * i / 9, 19.4) for i in range(10)]
    mid = [(0.4, 12.6), (8.6, 12.0), (19.4, 12.4), (28.0, 11.2), (39.6, 11.8), (47.4, 10.4), (60.0, 11.0), (68.0, 10.2), (L - 0.4, 13.0)]
    low = [(0.4, 7.0), (11.0, 6.4), (17.6, 6.7), (30.4, 6.3), (37.6, 6.6), (50.0, 5.9), (57.6, 6.2), (70.6, 6.6), (L - 0.4, 8.0)]
    for line, wide in ((top, 0.75), (mid, 0.6), (low, 0.7)):
        for a, b in zip(line, line[1:]):
            _stripe(h, w_sw, FR, a, b, wide, FD)
    for i, (a, b) in enumerate(zip(mid, low)):
        up = (a[0] + (0 if i in (0, 8) else (-1.8, 1.8)[i % 2]), 19.4)
        _stripe(h, w_sw, FR, a, up, 0.55, FD)
        _stripe(h, w_sw, FR, b, a, 0.55, FD)
    h.mullions(w_sw, 0.7, L - 0.7, 6.4, 19.05, step=3.0, mat="SteelDk", t=0.045, d=0.075)

    # --- roof: four big air-handling units, a row of glazed rooflights and small extracts
    def local(p, q):
        b = u * p + v * q
        return (b.x, b.y)

    for p in (-27.0, -9.0, 9.0, 27.0):
        at = local(p, -9.0)
        h.block("RoofPlant", at, u, 11.0, 5.4, H + 0.05, H + 1.75)
        h.block("Vent", at, u, 8.6, 3.6, H + 1.75, H + 2.25)
        h.block("RoofDk", at, u, 7.2, 2.4, H + 2.25, H + 2.42)
    for p in (-38.0, -23.0, -8.0, 7.0, 22.0):
        at = local(p, 19.5)
        h.block("SteelDk", at, u, 9.2, 3.2, H + 0.05, H + 0.38)
        h.block("RoofLight", at, u, 8.4, 2.5, H + 0.38, H + 0.62)
    for p, q in ((-40.0, -24.0), (34.0, 22.0), (-2.0, -27.0)):
        h.block("Vent", local(p, q), u, 2.6, 2.0, H + 0.05, H + 0.95)

    return h.export("ba_nepela", P["c"])


MODELS = {
    "nivy": build_nivy, "nivytower": build_nivytower, "polus": build_polus, "r1": build_r1, "avion": build_avion,
    "avionpark": build_avionpark, "mileticova": build_mileticova,
    "dzurilla": build_dzurilla, "nepela": build_nepela, "mcd": build_mcd,
}


def main():
    for key, fn in MODELS.items():
        if ONLY is None or key in ONLY:
            fn()


if __name__ == "__main__":
    main()
