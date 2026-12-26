"""Cuts the letters of a bold font into triangles and saves them in glyphs.json.

Only needed to add characters or change the font: pip install fonttools mapbox_earcut numpy
Usage: python tools/signs/make_glyphs.py /usr/share/fonts/opentype/inter/Inter-Bold.otf

Units: 1 is the height of a capital letter. The font is Inter Bold (SIL Open Font License 1.1).
"""
import json
import sys
from pathlib import Path

import mapbox_earcut
import numpy as np
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 &'’.,-|!+/()éÉ£ÖÜÈÊÂ@"
STEPS = 3  # straight pieces per curve: enough to look round from the street


class Outline(BasePen):
    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.rings = []

    def _moveTo(self, p):
        self.rings.append([p])

    def _lineTo(self, p):
        self.rings[-1].append(p)

    def _curveToOne(self, b, c, d):
        a = self.rings[-1][-1]
        for i in range(1, STEPS + 1):
            t = i / STEPS
            k = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t**3)
            self.rings[-1].append(tuple(sum(w * p[j] for w, p in zip(k, (a, b, c, d))) for j in (0, 1)))


def area(ring):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1])) / 2


def inside(p, ring):
    hit = False
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]:
            hit = not hit
    return hit


def main():
    font = TTFont(sys.argv[1])
    glyphs, cmap, cap = font.getGlyphSet(), font.getBestCmap(), font["OS/2"].sCapHeight
    out = {}
    for ch in CHARS:
        pen = Outline(glyphs)
        glyphs[cmap[ord(ch)]].draw(pen)
        rings = [r[:-1] if r[0] == r[-1] else r for r in pen.rings]
        rings = [r for r in rings if len(r) > 2 and abs(area(r)) > 1]
        depth = [sum(inside(r[0], o) for o in rings if o is not r) for r in rings]
        verts, tris = [], []
        for r, d in zip(rings, depth):
            if d % 2:
                continue
            holes = [h for h, e in zip(rings, depth) if e == d + 1 and inside(h[0], r)]
            pts = np.array([p for ring in [r, *holes] for p in ring], dtype=np.float64)
            ends = np.cumsum([len(ring) for ring in [r, *holes]]).astype(np.uint32)
            idx = mapbox_earcut.triangulate_float64(pts, ends).reshape(-1, 3)
            for a, b, c in idx.tolist():
                turn = (pts[b][0] - pts[a][0]) * (pts[c][1] - pts[a][1]) - (pts[c][0] - pts[a][0]) * (pts[b][1] - pts[a][1])
                tris += [len(verts) + i for i in ((a, b, c) if turn > 0 else (a, c, b))]
            verts += [[round(float(x) / cap, 3), round(float(y) / cap, 3)] for x, y in pts]
        out[ch] = {"w": round(glyphs[cmap[ord(ch)]].width / cap, 3), "v": verts, "t": tris}
    path = Path(__file__).with_name("glyphs.json")
    path.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(path, len(out), "characters", sum(len(g["v"]) for g in out.values()), "points")


main()
