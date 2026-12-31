"""London's public buildings beyond the 73 landmarks: every named hospital, hospice, health centre
and clinic of the map, and the government buildings (departments, councils, town halls, courts,
police, fire and ambulance stations, jobcentres) listed below. Each is drawn on its real
London tile outline and height with its own palette, windows, entrance, canopy, name board,
roof plant and style details (columns and pediment for courts and town halls, clock tower for
town halls, A&E and hospital signs, red engine doors for fire stations, blue lamps for police).
Keyed "#<plot id>" in src/game/london/models.ts by register.py, so no landmark card is needed.

Usage: blender --background --python tools/blender/london/public_buildings.py -- <raw folder> [plot ids...]
Then compress each raw lo_pub_<plot>.glb with gltf-transform optimize --compress meshopt into
public/models and run register.py. Sources and guesses: docs/build/london.md.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from london_kit import COLOURS as BASE, GLOW, House, axes, export, load_plots, plot_shape, poly_of  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(REPO, "public", "models")
ONLY = None

# --------------------------------------------------------------------------------------------- palettes
PALETTES = {
    "hospital": {**BASE, "Wall": "eeebe4", "Wall2": "d3cdc2", "Trim": "f7f5ef", "Frame": "fbf9f4", "Accent": "1f5c8c",
                 "Glass": "3a5c6d", "GlassBlue": "6c98ad", "Plinth": "8b877d", "Board": "f4f2ec", "SignRed": "c8102e"},
    "hospital_brick": {**BASE, "Wall": "c58463", "Wall2": "ab6d52", "Trim": "efe7da", "Frame": "f7f1e6", "Accent": "1f5c8c",
                       "Glass": "38525f", "GlassBlue": "6d95a7", "Plinth": "857b6d", "Board": "f4f2ec"},
    "clinic": {**BASE, "Wall": "e9e6de", "Wall2": "cec9bd", "Trim": "f5f3ed", "Frame": "faf8f3", "Accent": "2b6d7f",
               "Glass": "3b5c6a", "GlassBlue": "6f9bb0", "Plinth": "8c887e", "Board": "f4f2ec"},
    "hospice": {**BASE, "Wall": "d9b894", "Wall2": "bf9874", "Trim": "f2ebdf", "Frame": "f8f3e9", "Accent": "4f7a5a",
                "Glass": "38535f", "GlassBlue": "6f95a6", "Plinth": "86796a", "Board": "f4f2ec"},
    "gov": {**BASE, "Wall": "e3dccb", "Wall2": "c9bfa8", "Trim": "f4efe3", "Frame": "faf6ee", "Accent": "23445c",
            "Glass": "37586a", "GlassBlue": "6e97aa", "Plinth": "8b8476", "Board": "f4f2ec"},
    "council": {**BASE, "Wall": "dbcfb9", "Wall2": "c1b294", "Trim": "f3eee1", "Frame": "f9f5ed", "Accent": "3e4f63",
                "Glass": "385768", "GlassBlue": "6f97a9", "Plinth": "8b8273", "Board": "f4f2ec"},
    "townhall": {**BASE, "Wall": "d9cab0", "Wall2": "beac8b", "Trim": "f3eddf", "Frame": "f9f5ea", "Accent": "3e4f63",
                 "Glass": "385768", "GlassBlue": "6f97a9", "Plinth": "8b8170", "Board": "f4f2ec", "Slate": "5b656c"},
    "court": {**BASE, "Wall": "e7dfcf", "Wall2": "cbc1ad", "Trim": "f5f0e4", "Frame": "faf6ee", "Accent": "35566f",
              "Glass": "375a6c", "GlassBlue": "6f97aa", "Plinth": "8b8274", "Board": "f4f2ec"},
    "police": {**BASE, "Wall": "dfe6ea", "Wall2": "bccad2", "Trim": "f1f4f5", "Frame": "f8fafb", "Accent": "1f3f66",
               "Glass": "33556a", "GlassBlue": "6b95ab", "Plinth": "7e8890", "Board": "f4f2ec"},
    "fire": {**BASE, "Wall": "b94a3f", "Wall2": "94362e", "Trim": "f4ece0", "Frame": "faf4ea", "Accent": "f0c247",
             "Glass": "33505f", "GlassBlue": "6d93a4", "Plinth": "7e6d64", "Board": "f4f2ec", "SignRed": "c8102e"},
    "ambulance": {**BASE, "Wall": "eef0ee", "Wall2": "ccd8d2", "Trim": "f5f8f6", "Frame": "fafcfb", "Accent": "2f8a57",
                  "Glass": "35576a", "GlassBlue": "6f97aa", "Plinth": "7f8a84", "Board": "f4f2ec"},
    "jobcentre": {**BASE, "Wall": "dde3e6", "Wall2": "bccad2", "Trim": "f0f3f5", "Frame": "f7fafb", "Accent": "1f5c8c",
                  "Glass": "34576b", "GlassBlue": "6d96ab", "Plinth": "7e8890", "Board": "f4f2ec"},
}
for _pal in PALETTES.values():
    _pal.setdefault("Lamp", "f7e7b0")
    _pal.setdefault("DoorDk", "3e474b")
    _pal.setdefault("Accent", "1f5c8c")
GLOW_ON = {**GLOW, "GlassBlue": 0.06, "Accent": 0.03, "Board": 0.03, "Letters": 0.18}

# --------------------------------------------------------------------------------------------- lists
# plot id -> (name on the board, palette/style, optional height override)
HEALTH = {
    # big hospitals
    2019005: ("CHARING CROSS HOSPITAL", "hospital", 15.2),
    2199600: ("HOMERTON HOSPITAL", "hospital", 9.2),
    2061251: ("CHELSEA AND WESTMINSTER HOSPITAL", "hospital", 16.9),
    2189086: ("THE ROYAL LONDON HOSPITAL", "hospital", 8.0),
    2111841: ("UNIVERSITY COLLEGE HOSPITAL", "hospital", 16.6),
    2125928: ("EVELINA LONDON CHILDREN'S HOSPITAL", "hospital", 22.4),
    2182212: ("THE ROYAL LONDON DENTAL HOSPITAL", "hospital", 19.2),
    2127929: ("ROYAL NATIONAL THROAT, NOSE AND EAR HOSPITAL", "hospital", 6.0),
    2082267: ("ROYAL FREE HOSPITAL PEARS BUILDING", "hospital", 13.1),
    2111888: ("UNIVERSITY COLLEGE HOSPITAL NHS TRUST", "hospital", 8.0),
    2072244: ("ST JOHN & ST ELIZABETH HOSPITAL", "hospital_brick", 10.7),
    2092946: ("MARGARET THATCHER INFIRMARY", "hospital_brick", 9.6),
    2197879: ("LONDON CHEST HOSPITAL", "hospital_brick", 9.4),
    2092917: ("LISTER HOSPITAL", "hospital", 11.8),
    2080008: ("WELLINGTON HOSPITAL SOUTH", "hospital", 8.0),
    2080053: ("WELLINGTON HOSPITAL OUTPATIENTS", "hospital_brick", 18.6),
    2072326: ("WELLINGTON HOSPITAL NORTH", "hospital", 16.2),
    2096276: ("THE PRINCESS GRACE HOSPITAL", "hospital", 16.0),
    2095949: ("UNIVERSITY COLLEGE HOSPITAL AT WESTMORELAND STREET", "hospital", 8.0),
    2167006: ("ST LEONARD'S HOSPITAL", "hospital", 8.0),
    2174825: ("MILDMAY MISSION HOSPITAL", "hospital_brick", 12.8),
    2127212: ("NATIONAL HOSPITAL FOR NEUROLOGY AND NEUROSURGERY", "hospital", 8.0),
    2127464: ("EASTMAN DENTAL HOSPITAL", "hospital", 8.0),
    2127261: ("MORGAN STANLEY CLINICAL BUILDING", "hospital", 8.0),
    2109265: ("GORDON HOSPITAL", "hospital_brick", 6.0),
    2095845: ("KING EDWARD VII'S HOSPITAL", "hospital_brick", 6.0),
    2103196: ("THE PORTLAND HOSPITAL", "hospital", 6.0),
    2087559: ("THE WESTERN EYE HOSPITAL", "hospital", 6.0),
    2087547: ("WESTERN EYE HOSPITAL", "hospital", 19.2),
    2096027: ("MOORFIELDS EYE HOSPITAL", "hospital", 7.0),
    2094076: ("CLEVELAND CLINIC LONDON", "hospital", 19.0),
    2207689: ("HACKNEY HOSPITAL", "hospital", 8.0),
    2148948: ("MAURICE WOHL CLINICAL NEUROSCIENCE INSTITUTE", "hospital", 12.8),
    2061351: ("SOUTH KENSINGTON AND CHELSEA MENTAL HEALTH CENTRE", "hospital", 10.7),
    2081542: ("MARIE CURIE HOSPICE, HAMPSTEAD", "hospice", 10.9),
    2072230: ("ST JOHN'S HOSPICE", "hospice", 8.0),
    2190611: ("ST JOSEPH'S HOSPICE", "hospice", 11.2),
    2096190: ("THE HARLEY STREET CLINIC", "clinic", 8.0),
    2149184: ("GUTHRIE CLINIC", "clinic", 11.0),
    2196773: ("GYNAECOLOGY CLINIC", "clinic", 12.6),
    # health centres and clinics
    2106378: ("KENTISH TOWN HEALTH CENTRE", "clinic", 10.9),
    2210756: ("WALDRON HEALTH CENTRE", "clinic", 8.0),
    2140339: ("AKERMAN HEALTH CENTRE", "clinic", 14.8),
    2157392: ("HAROLD MOODY HEALTH CENTRE", "clinic", 8.0),
    2135338: ("FINSBURY HEALTH CENTRE", "clinic", 9.1),
    2079666: ("LISSON GROVE HEALTH CENTRE", "clinic", 12.6),
    2002854: ("WHITE CITY HEALTH CENTRE", "clinic", 6.0),
    2199419: ("LOWER CLAPTON HEALTH CENTRE", "clinic", 6.3),
    2128425: ("KILLICK STREET HEALTH CENTRE", "clinic", 8.0),
    2076039: ("VIOLET MELCHETT CLINIC", "clinic", 8.0),
    2150669: ("WALWORTH CLINIC", "clinic", 8.0),
    2172652: ("BERMONDSEY HEALTH CENTRE", "clinic", 6.0),
    2153724: ("RIVER PLACE HEALTH CENTRE", "clinic", 8.8),
    2207753: ("KENWORTHY ROAD HEALTH CENTRE", "clinic", 6.0),
    2074436: ("THE JUNCTION HEALTH CENTRE", "clinic", 6.0),
    2007592: ("EILEEN LECKY NHS CLINIC", "clinic", 8.0),
    2122672: ("PULROSS INTERMEDIATE HEALTH CENTRE", "clinic", 8.0),
    2109308: ("SOUTH WESTMINSTER CENTRE FOR HEALTH", "clinic", 8.0),
}

GOVERNMENT = {
    # central government
    2118450: ("FOREIGN, COMMONWEALTH AND DEVELOPMENT OFFICE", "gov", 12.8),
    2118510: ("MINISTRY OF DEFENCE", "gov", 21.5),
    2109559: ("MINISTRY OF JUSTICE", "gov", 24.8),
    2118021: ("HOME OFFICE", "gov", 15.1),
    2118232: ("DEPARTMENT FOR EDUCATION", "gov", 6.0),
    2118008: ("DEPARTMENT FOR TRANSPORT", "gov", 17.1),
    2118202: ("DEPARTMENT FOR WORK AND PENSIONS", "gov", 19.2),
    2118492: ("DEPARTMENT FOR ENERGY SECURITY AND NET ZERO", "gov", 25.7),
    2109617: ("DEPARTMENT OF HEALTH AND SOCIAL CARE", "gov", 6.0),
    2118146: ("DEPARTMENT FOR ENVIRONMENT, FOOD AND RURAL AFFAIRS", "gov", 8.0),
    2118460: ("DEPARTMENT FOR INTERNATIONAL DEVELOPMENT", "gov", 8.0),
    2118476: ("CABINET OFFICE", "gov", 6.0),
    2118142: ("LOCAL GOVERNMENT ASSOCIATION", "gov", 28.8),
    2109814: ("PRIVY COUNCIL OFFICE", "gov", 17.7),
    2126513: ("CIVIL AVIATION AUTHORITY HOUSE", "gov", 52.0),
    2003162: ("COMMONWEALTH BUILDING", "gov", 35.2),
    # courts
    2118315: ("SUPREME COURT", "court", 24.5),
    2142910: ("CENTRAL CRIMINAL COURT", "court", 8.0),
    2151237: ("INNER LONDON CROWN COURT", "court", 15.3),
    2164915: ("SOUTHWARK CROWN COURT", "court", 22.2),
    2217361: ("THAMES MAGISTRATES' COURT", "court", 8.7),
    2079518: ("WESTMINSTER MAGISTRATES' COURT", "court", 6.0),
    2146551: ("HIGHBURY CORNER MAGISTRATES' COURT", "court", 10.9),
    2156284: ("CAMBERWELL GREEN MAGISTRATES' COURT", "court", 10.2),
    2143079: ("ST ANDREW'S COURTHOUSE", "court", 12.8),
    # police
    2136204: ("ISLINGTON POLICE STATION", "police", 8.3),
    2118884: ("CHARING CROSS POLICE STATION", "police", 14.9),
    2125868: ("METROPOLITAN POLICE FORENSIC SCIENCE LABORATORY", "police", 14.9),
    2126954: ("HOLBORN POLICE STATION", "police", 23.1),
    2151962: ("WOOD STREET POLICE STATION", "police", 18.5),
    2036112: ("KILBURN POLICE STATION", "police", 15.8),
    2189871: ("BETHNAL GREEN POLICE STATION", "police", 6.0),
    2150622: ("WALWORTH POLICE STATION", "police", 11.1),
    2016623: ("METROPOLITAN POLICE", "police", 8.0),
    2128979: ("BRITISH TRANSPORT POLICE", "police", 6.3),
    2217164: ("BOW METCALL CENTRE", "police", 11.8),
    2108436: ("METROPOLITAN POLICE GARAGES", "police", 10.0),
    # fire and ambulance
    2125819: ("LAMBETH FIRE STATION", "fire", 23.8),
    2151481: ("LONDON FIRE BRIGADE", "fire", 18.0),
    2133756: ("WATERLOO AMBULANCE STATION", "ambulance", 9.7),
    2090277: ("CAMDEN AMBULANCE STATION", "ambulance", 6.9),
    2199624: ("HOMERTON AMBULANCE STATION", "ambulance", 6.4),
    # councils and town halls
    2054031: ("KENSINGTON TOWN HALL", "townhall", 13.9),
    2054032: ("", "townhall", 8.0),
    2182230: ("TOWER HAMLETS TOWN HALL", "townhall", 8.0),
    2001204: ("HAMMERSMITH TOWN HALL", "townhall", 8.0),
    2191034: ("HACKNEY TOWN HALL", "townhall", 11.6),
    2120569: ("CAMDEN TOWN HALL", "townhall", 12.5),
    2146116: ("ISLINGTON TOWN HALL", "townhall", 10.9),
    2166156: ("SHOREDITCH TOWN HALL", "townhall", 8.0),
    2076430: ("OLD VESTRY HALL, CHELSEA", "townhall", 8.0),
    2164943: ("SOUTHWARK COUNCIL", "council", 14.5),
    2071655: ("WESTMINSTER CITY COUNCIL, LISSON GROVE", "council", 14.0),
    2120690: ("CAMDEN COUNCIL", "council", 27.2),
    2146744: ("ISLINGTON COUNCIL", "council", 16.0),
    2213947: ("TOWER HAMLETS COUNCIL", "council", 13.2),
    2001643: ("HAMMERSMITH & FULHAM COUNCIL", "council", 10.2),
    2109155: ("WESTMINSTER CITY COUNCIL OFFICES", "council", 6.0),
    2082752: ("COUNCIL OFFICES", "council", 12.7),
    2163505: ("COUNCIL OFFICES", "council", 6.0),
    # jobcentres
    2181400: ("JOBCENTRE PLUS", "jobcentre", 9.2),
    2191082: ("JOBCENTRE PLUS", "jobcentre", 11.1),
}


# --------------------------------------------------------------------------------------------- drawing
def board(h, w, sc, z0, high, name, mat="Board", letters="Accent", wide=None, d=0.16):
    if not name:
        return
    wide = wide or min(w.len - 1.6, max(3.4, len(name) * high * 0.62 + 1.4))
    if wide > w.len - 0.6:
        wide = w.len - 0.6
    if wide < 2.0:
        return
    h.pane(mat, w, sc - wide / 2, sc + wide / 2, z0, z0 + high, d)
    h.text(w, sc, z0 + high * 0.18, high * 0.68, name, letters, d + 0.04, most=wide - 0.7)


def draw_public(h, p, name, height, style, seed=0):
    z = max(3.6, height - 0.55)
    h.shell("Wall", p, 0, z)
    walls = h.walls(p)
    floors = max(1 if z < 6.0 else 2, round((z - 0.9) / 3.1))
    main = max(walls, key=lambda q: q.len)
    modern = style in ("hospital", "clinic", "jobcentre", "gov", "police", "ambulance")
    for w in walls:
        if w.len < 1.2:
            continue
        h.pane("Plinth", w, 0, w.len, 0, 0.75, 0.07)
        h.pane("Wall2", w, 0, w.len, 0.75, 0.9, 0.05)
        h.pane("Trim", w, 0, w.len, z - 0.34, z, 0.11)
        # accent band under the roof on modern public buildings
        if modern and z > 5.5:
            h.pane("Accent", w, 0, w.len, z - 0.86, z - 0.56, 0.09)
        elif style in ("court", "townhall", "council"):
            h.pane("Wall2", w, 0, w.len, z - 1.0, z - 0.6, 0.07)
        n = max(1, int((w.len - 1.0) / 3.3))
        # main entrance reserve on the ground floor of the longest wall
        reserve = w is main and w.len > 5.5
        for f in range(floors):
            zb = 1.15 + f * (z - 1.85) / floors
            zt = zb + min(1.75, (z - 1.85) / floors * 0.62)
            for i in range(n):
                ss = (i + 0.5) * w.len / n
                if ss < 0.9 or ss > w.len - 0.9:
                    continue
                if reserve and f == 0 and abs(ss - w.len / 2) < min(3.6, w.len * 0.2):
                    continue
                h.pane("Frame", w, ss - 0.66, ss + 0.66, zb - 0.08, zt + 0.08, 0.055)
                glass = "Glass" if (i + f + seed) % 3 else "GlassBlue"
                h.pane(glass, w, ss - 0.54, ss + 0.54, zb, zt, 0.085)
                h.pane("Frame", w, ss - 0.04, ss + 0.04, zb, zt, 0.11)
                h.pane("Trim", w, ss - 0.78, ss + 0.78, zb - 0.17, zb - 0.06, 0.13)
        # slim stone/render piers on long facades
        if w.len > 10.5:
            np_ = max(2, round(w.len / 8.0))
            for i in range(1, np_):
                s = w.len * i / np_
                if reserve and abs(s - w.len / 2) < 2.2:
                    continue
                h.pane("Wall2", w, s - 0.24, s + 0.24, 0.9, z - 0.9, 0.09)
    # ---- main front: entrance, canopy, sign and style details
    w = main
    sc = w.len / 2
    classical = style in ("court", "townhall", "council")
    hw = min(2.1, w.len * 0.14)
    # recessed glazed doors
    h.pane("Frame", w, sc - hw - 0.28, sc + hw + 0.28, 0.0, 2.95, 0.09)
    h.pane("Dark", w, sc - hw, sc + hw, 0.1, 2.8, 0.13)
    h.pane("GlassBlue", w, sc - hw + 0.2, sc + hw - 0.2, 0.24, 2.66, 0.17)
    h.pane("Frame", w, sc - 0.055, sc + 0.055, 0.24, 2.66, 0.2)
    h.pane("Trim", w, sc - hw - 0.55, sc + hw + 0.55, 2.88, 3.06, 0.45)
    if style == "fire":
        # wide red engine doors instead of shop-like entrance: three folding doors across the front
        nd = max(1, min(3, int((w.len - 2.0) / 4.0)))
        for k in range(nd):
            cs = w.len * (k + 0.5) / nd
            if k == 0:
                cs = 2.9
            elif k == nd - 1 and nd > 1:
                cs = w.len - 2.9
            h.pane("Trim", w, cs - 1.62, cs + 1.62, 0.05, 3.22, 0.1)
            h.pane("SignRed", w, cs - 1.48, cs + 1.48, 0.16, 3.08, 0.14)
            for j in range(1, 4):
                zz = 0.16 + j * 0.72
                h.pane("DoorDk", w, cs - 1.48, cs + 1.48, zz - 0.03, zz + 0.03, 0.17)
            h.pane("Frame", w, cs - 0.045, cs + 0.045, 0.16, 3.08, 0.18)
        h.pane("Accent", w, 0, w.len, 3.24, 3.7, 0.16)
    if classical and w.len > 10.5:
        # portico: six columns on a low stylobate with entablature and pediment
        pw = min(7.5, w.len * 0.44)
        for k in range(6):
            xs = sc - pw / 2 + pw * k / 5
            h.pane("Trim", w, xs - 0.27, xs + 0.27, 1.25, 5.3, 0.85)
            h.pane("Wall2", w, xs - 0.34, xs + 0.34, 0.95, 1.25, 0.9)
            h.pane("Trim", w, xs - 0.36, xs + 0.36, 5.3, 5.55, 0.92)
        h.pane("Trim", w, sc - pw / 2 - 0.6, sc + pw / 2 + 0.6, 0.55, 0.95, 0.95)
        h.pane("Trim", w, sc - pw / 2 - 0.45, sc + pw / 2 + 0.45, 5.55, 6.25, 0.9)
        h.pane("Wall2", w, sc - pw / 2 - 0.25, sc + pw / 2 + 0.25, 5.75, 6.05, 0.95)
        h.shape("Trim", w, [(sc - pw / 2 - 0.55, 6.25), (sc + pw / 2 + 0.55, 6.25), (sc, 8.2)], 0.85)
        h.shape("Wall2", w, [(sc - pw / 2 + 0.3, 6.45), (sc + pw / 2 - 0.3, 6.45), (sc, 7.85)], 0.9)
    # sign board high on the main front (above the portico where there is one)
    if name and z >= 4.2:
        wide = min(w.len - 2.2, max(4.0, len(name) * 0.62 + 1.6))
        mat, letters = ("Board", "Accent")
        if style in ("police", "jobcentre", "ambulance", "fire"):
            mat, letters = ("Accent" if style != "ambulance" else "Accent"), "White"
        board(h, w, sc, z - 1.42, 0.62, name, mat=mat, letters=letters, wide=wide, d=0.14)
    # style signs and lamps
    if style == "hospital":
        # blue hospital "H" sign and a red A&E board beside the entrance (when the front is wide enough)
        if w.len > 2 * (hw + 2.6):
            h.pane("Accent", w, sc + hw + 1.1, sc + hw + 2.25, 2.0, 3.15, 0.16)
            h.pane("Board", w, sc + hw + 1.48, sc + hw + 1.87, 2.15, 3.0, 0.2)
            h.pane("Accent", w, sc + hw + 1.6, sc + hw + 1.75, 2.28, 2.87, 0.23)
        if "HOSPITAL" in name and w.len > 2 * (hw + 4.8):
            h.pane("SignRed", w, sc - hw - 4.3, sc - hw - 2.3, 2.0, 2.85, 0.17)
            h.text(w, sc - hw - 3.3, 2.11, 0.56, "A&E", "White", 0.21, most=1.7)
    elif style == "police":
        # blue lamp over the door on a bracket
        h.pane("Dark", w, sc - 0.06, sc + 0.06, 2.75, 4.35, 0.5)
        h.pane("Accent", w, sc - 0.55, sc + 0.55, 2.75, 3.3, 0.48)
        h.pane("Lamp", w, sc - 0.42, sc + 0.42, 2.85, 3.2, 0.5)
        h.pane("Accent", w, 0, w.len, z - 1.3, z - 1.05, 0.13)
    elif style == "fire":
        h.box("Metal", sc + 0.0, sc + 0.0, 0, 0, 0, 0) if False else None
    elif style == "ambulance":
        h.pane("Accent", w, 0, w.len, z - 1.3, z - 1.02, 0.13)
    # ---- roof
    h.lid("Roof", p, z)
    h.ring("Trim", p.exterior.coords[:], 0, 0.28, z - 0.02, z + 0.55)
    c, u, long, wide = axes(p)
    v = Vector((-u.y, u.x))
    # roof plant away from the edges
    for k, (i, j, l, wd, hh) in enumerate(((0.2, 0.12, 4.2, 2.5, 1.15), (-0.18, -0.1, 3.2, 2.1, 0.95),
                                          (0.02, -0.2, 2.6, 1.8, 0.8))):
        if long > 13 and wide > 8:
            q = c + u * (long * i) + v * (wide * j)
            h.block("Vent", (q.x, q.y), u, l, wd, z, z + hh)
            h.block("Dark", (q.x, q.y), u, l * 0.75, wd * 0.6, z + hh, z + hh + 0.1)
    # ---- town halls and courts get a small clock tower and a flagpole
    if style == "townhall":
        tp = c + u * (long * 0.18) - v * (wide * 0.1)
        t = 2.3
        h.box("Wall", tp.x - t, tp.x + t, tp.y - t, tp.y + t, z, z + 5.6)
        h.box("Trim", tp.x - t - 0.25, tp.x + t + 0.25, tp.y - t - 0.25, tp.y + t + 0.25, z + 5.4, z + 5.85)
        h.box("Slate", tp.x - t * 0.8, tp.x + t * 0.8, tp.y - t * 0.8, tp.y + t * 0.8, z + 5.85, z + 8.0)
        h.cone("Lead", [(tp.x - t, tp.y - t, z + 8.0), (tp.x + t, tp.y - t, z + 8.0), (tp.x + t, tp.y + t, z + 8.0), (tp.x - t, tp.y + t, z + 8.0)], (tp.x, tp.y, z + 10.2))
        for (nx, ny) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            wx = tp.x + nx * (t + 0.03)
            wy = tp.y + ny * (t + 0.03)
            ww = h.wall((wx - ny * 1.15, wy - nx * 1.15), (wx + ny * 1.15, wy + nx * 1.15))
            pts = [(1.15 + 0.95 * math.cos(2 * math.pi * k / 14), 4.55 + 0.95 * math.sin(2 * math.pi * k / 14)) for k in range(14)]
            h.shape("Board", ww, pts, 0.05)
            h.pane("Dark", ww, 1.15 - 0.07, 1.15 + 0.07, 4.55, 5.15, 0.08)
            h.pane("Dark", ww, 1.15, 1.55, 4.51, 4.65, 0.08)
    elif style == "court":
        tp = c + u * (long * 0.2)
        h.box("Wall", tp.x - 1.6, tp.x + 1.6, tp.y - 1.6, tp.y + 1.6, z, z + 4.6)
        h.box("Trim", tp.x - 1.9, tp.x + 1.9, tp.y - 1.9, tp.y + 1.9, z + 4.5, z + 4.95)
        h.cone("Lead", [(tp.x - 1.6, tp.y - 1.6, z + 4.95), (tp.x + 1.6, tp.y - 1.6, z + 4.95), (tp.x + 1.6, tp.y + 1.6, z + 4.95), (tp.x - 1.6, tp.y + 1.6, z + 4.95)], (tp.x, tp.y, z + 7.4))
    if style in ("gov", "council", "townhall", "court", "police", "ambulance", "fire") and long > 12:
        fp = c - u * (long * 0.3) + v * (wide * 0.15)
        h.box("Metal", fp.x - 0.06, fp.x + 0.06, fp.y - 0.06, fp.y + 0.06, z, z + 5.2)
        h.box("Board", fp.x, fp.x + 1.3, fp.y - 0.02, fp.y + 0.02, z + 4.3, z + 5.1)


JOBS = [(pid, name, style, height, "pub_" + str(pid)) for pid, (name, style, height) in {**HEALTH, **GOVERNMENT}.items()]


def main():
    global OUT, ONLY
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        OUT, ONLY = args[0], set(args[1:]) or None
    os.makedirs(OUT, exist_ok=True)
    made = 0
    for pid, name, style, height, file in JOBS:
        if ONLY and str(pid) not in ONLY and style not in ONLY:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        print("#", pid, style, name)
        try:
            if pid not in load_plots():
                print("MISSING", pid, name)
                continue
            s = plot_shape(pid)
            poly = poly_of(s, 0.18)
            if poly.is_empty or poly.area < 15:
                print("EMPTY", pid, name)
                continue
            h = House(**PALETTES[style])
            draw_public(h, poly, name, height, style, seed=pid)
            export(h, f"lo_{file}", s["c"], OUT, GLOW_ON)
            made += 1
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", pid)
            continue
    print("built", made, "public buildings")


if __name__ == "__main__":
    main()
