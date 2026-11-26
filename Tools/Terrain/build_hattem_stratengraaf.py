"""Stratengraaf van Hattem 1535 (roadmap "Zelf de route bepalen", stap 1, 2026-11-26).

Grove kaart waarover een NPC zelf een route zoekt (A*, UEWStreetGraphSubsystem); elk stuk loopt hij met de navmesh.
Bronnen (al in het project):
  - NWB-wegvakken (Art/Terrain/Hattem_raw/nwb.json, PDOK, zie build_hattem_landmask.py): binnen de stadsring alle
    straten, buiten alleen de oude wegen (OLD_ROADS);
  - blockout.json: ring (stadsmuur) en poorten; wegen die de ring kruisen zonder poort in de buurt (moderne doorbraken)
    vallen weg;
  - bridges.json: bruggen als verbinding tussen hun twee einden.
Knopen worden samengevoegd binnen MERGE m. Uitvoer in Unreal-cm (x = (RD-x - 201330) * 100, y = (498760 - RD-y) * 100):
  Art/Terrain/Hattem_1535/stratengraaf.json  {"nodes": [[x, y], ...], "edges": [[i, j, lengte_cm, soort], ...],
                                              "gates": {"Dijkpoort": knoop, ...}}
  Art/Terrain/Hattem_1535/stratengraaf_preview.png
Gebruik: python Tools/Terrain/build_hattem_stratengraaf.py
"""
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[2]
T = REPO / "Art/Terrain/Hattem_1535"
NWB = REPO / "Art/Terrain/Hattem_raw/nwb.json"
MERGE = 2.0            # m: knopen dichterbij elkaar worden één
GATE_RADIUS = 18.0     # m: een kruising van de ring zo dicht bij een poort is de poortdoorgang
BRIDGE_LINK = 40.0     # m: brugeinde -> dichtstbijzijnde knoop
STEP = 12.0            # m: lange stukken in stappen (fijnere keuze, ook onderweg instappen)
HOUSE_MARGIN = 0.3     # m: zoveel binnen de gevel telt als "in het huis"

import importlib.util
spec = importlib.util.spec_from_file_location("lm", Path(__file__).with_name("build_hattem_landmask.py"))
OLD_ROADS = None
try:
    src = Path(__file__).with_name("build_hattem_landmask.py").read_text(encoding="utf-8")
    start = src.index("OLD_ROADS = {")
    end = src.index("}", start) + 1
    OLD_ROADS = eval(src[start + len("OLD_ROADS = "):end])          # noqa: S307 (eigen bestand)
except Exception:  # noqa: BLE001
    OLD_ROADS = {}


def ue(p):
    return ((p[0] - 201330.0) * 100.0, (498760.0 - p[1]) * 100.0)


def inside(pt, poly):
    x, y = pt
    c = False
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def seg_cross(a, b, c, d):
    """Snijpunt van de stukken ab en cd of None."""
    r = (b[0] - a[0], b[1] - a[1])
    s = (d[0] - c[0], d[1] - c[1])
    den = r[0] * s[1] - r[1] * s[0]
    if abs(den) < 1e-9:
        return None
    t = ((c[0] - a[0]) * s[1] - (c[1] - a[1]) * s[0]) / den
    u = ((c[0] - a[0]) * r[1] - (c[1] - a[1]) * r[0]) / den
    if 0 <= t <= 1 and 0 <= u <= 1:
        return (a[0] + t * r[0], a[1] + t * r[1])
    return None


def main():
    blk = json.loads((T / "blockout.json").read_text(encoding="utf-8"))
    ring = [tuple(p) for p in blk["ring"]]
    gates = {g["name"]: tuple(g["pos"]) for g in blk["gates"]}
    bj = json.loads((T / "bridges.json").read_text(encoding="utf-8")) if (T / "bridges.json").exists() else {}

    nodes, edges = [], {}

    def node(p):
        for i, q in enumerate(nodes):
            if math.dist(p, q) < MERGE:
                return i
        nodes.append(p)
        return len(nodes) - 1

    def add(a, b, kind):
        if a == b:
            return
        k = (min(a, b), max(a, b))
        if k not in edges:
            edges[k] = kind

    def add_line(pts, kind):
        prev = None
        for i in range(len(pts) - 1):
            p, q = pts[i], pts[i + 1]
            n = max(1, int(math.dist(p, q) // STEP))
            for k in range(n + (1 if i == len(pts) - 2 else 0)):
                t = k / n
                pt = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
                cur = node(pt)
                if prev is not None:
                    add(prev, cur, kind)
                prev = cur

    dropped = used = 0
    for f in json.load(open(NWB, encoding="utf-8"))["features"]:
        name = f["properties"].get("sttNaam") or ""
        g = f["geometry"]
        for line in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
            pts = [tuple(p[:2]) for p in line]
            ins = [inside(p, ring) for p in pts]
            if not any(ins) and name not in OLD_ROADS:
                continue
            # kruist de ring zonder poort in de buurt -> moderne doorbraak, dat stuk weg (de lijn in delen knippen)
            parts, cur = [], [pts[0]]
            for i in range(len(pts) - 1):
                cut = False
                for j in range(len(ring)):
                    x = seg_cross(pts[i], pts[i + 1], ring[j], ring[(j + 1) % len(ring)])
                    if x and min(math.dist(x, gp) for gp in gates.values()) > GATE_RADIUS:
                        cut = True
                        break
                if cut:
                    dropped += 1
                    if len(cur) > 1:
                        parts.append(cur)
                    cur = [pts[i + 1]]
                else:
                    cur.append(pts[i + 1])
            if len(cur) > 1:
                parts.append(cur)
            for part in parts:
                # buiten de muur alleen de oude wegen
                if not any(inside(p, ring) for p in part) and name not in OLD_ROADS:
                    continue
                add_line(part, "straat" if any(inside(p, ring) for p in part) else "weg")
                used += 1

    # poorten: knoop op de poort, verbonden met de dichtstbijzijnde knopen binnen en buiten
    gate_nodes = {}
    for name, gp in gates.items():
        gi = node(gp)
        gate_nodes[name] = gi
        near = sorted(((math.dist(gp, q), i) for i, q in enumerate(nodes) if i != gi), key=lambda t: t[0])
        got_in = got_out = False
        for d, i in near:
            if d > 40.0:
                break
            if inside(nodes[i], ring) and not got_in:
                add(gi, i, "poort")
                got_in = True
            elif not inside(nodes[i], ring) and not got_out:
                add(gi, i, "poort")
                got_out = True
    # bruggen
    for b in bj.get("bridges", []):
        if b.get("kind") == "sluis":
            continue
        a = math.radians(b["yaw_rd"])
        ux, uy = math.cos(a), math.sin(a)
        cx, cy = b["rd"]
        L = b["length"] / 2
        ends = [(cx - ux * L, cy - uy * L), (cx + ux * L, cy + uy * L)]
        idx = []
        for e in ends:
            near = min(((math.dist(e, q), i) for i, q in enumerate(nodes)), default=(1e9, -1))
            idx.append(near[1] if near[0] <= BRIDGE_LINK else node(e))
        add(idx[0], idx[1], "brug")

    # huizen van 1535 (blockout + huizen_v2 box/weggelaten): moderne straten lopen soms dwars door een huis; knopen en
    # stukken daarin vallen weg (test 2026-11-26: 25 onbereikbare tussenpunten in één ochtend)
    hv = json.loads((T / "huizen_v2.json").read_text(encoding="utf-8")) if (T / "huizen_v2.json").exists() else {}
    gone = set(hv.get("weggelaten", []))
    panden = hv.get("panden", {})
    rects = []
    for h in blk["houses"]:
        hid = h["id"][-6:]
        pd = panden.get(hid, {})
        if hid in gone or h["id"] in gone or pd.get("drop"):
            continue
        a = math.radians(h["yaw_deg"])
        if "box" in pd:
            x0, x1, y0, y1 = pd["box"]
        else:
            x0, x1, y0, y1 = -h["length"] / 2, h["length"] / 2, -h["width"] / 2, h["width"] / 2
        rects.append((h["center"], math.cos(a), math.sin(a), x0 + HOUSE_MARGIN, x1 - HOUSE_MARGIN,
                      y0 + HOUSE_MARGIN, y1 - HOUSE_MARGIN))

    def in_house(p):
        for (cx, cy), c, sn, x0, x1, y0, y1 in rects:
            dx, dy = p[0] - cx, p[1] - cy
            lx, ly = dx * c + dy * sn, -dx * sn + dy * c
            if x0 < lx < x1 and y0 < ly < y1:
                return True
        return False

    blocked = {i for i, q in enumerate(nodes) if in_house(q)}
    before = len(edges)
    for k in list(edges):
        a, b = k
        mid = ((nodes[a][0] + nodes[b][0]) / 2, (nodes[a][1] + nodes[b][1]) / 2)
        if edges[k] != "poort" and (a in blocked or b in blocked or in_house(mid)):
            del edges[k]
    print(f"[EW] stratengraaf: {len(blocked)} knopen in huizen, {before - len(edges)} stukken weg")

    # alleen het grootste samenhangende deel houden
    adj = {i: set() for i in range(len(nodes))}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    seen, comps = set(), []
    for i in range(len(nodes)):
        if i in seen or not adj[i]:
            continue
        stack, comp = [i], set()
        while stack:
            k = stack.pop()
            if k in comp:
                continue
            comp.add(k)
            stack.extend(adj[k] - comp)
        seen |= comp
        comps.append(comp)
    comps.sort(key=len, reverse=True)
    keep = comps[0] if comps else set()
    remap = {old: new for new, old in enumerate(sorted(keep))}
    out_nodes = [[round(c, 1) for c in ue(nodes[i])] for i in sorted(keep)]
    out_edges = [[remap[a], remap[b], round(math.dist(nodes[a], nodes[b]) * 100.0, 1), k]
                 for (a, b), k in edges.items() if a in remap and b in remap]
    out_gates = {n: remap[i] for n, i in gate_nodes.items() if i in remap}
    (T / "stratengraaf.json").write_text(json.dumps({"nodes": out_nodes, "edges": out_edges, "gates": out_gates},
                                                    ensure_ascii=False), encoding="utf-8")

    # voorbeeld
    xs = [p[0] for p in out_nodes]
    ys = [p[1] for p in out_nodes]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    S = 1400
    sc = S / max(x1 - x0, y1 - y0)
    img = Image.new("RGB", (int((x1 - x0) * sc) + 20, int((y1 - y0) * sc) + 20), (245, 242, 235))
    d = ImageDraw.Draw(img)
    pp = lambda p: (10 + (p[0] - x0) * sc, 10 + (p[1] - y0) * sc)
    d.line([pp(ue(p)) for p in ring + [ring[0]]], fill=(150, 120, 90), width=3)
    col = {"straat": (60, 60, 60), "weg": (120, 140, 80), "poort": (200, 40, 40), "brug": (40, 90, 200)}
    for a, b, _, k in out_edges:
        d.line([pp(out_nodes[a]), pp(out_nodes[b])], fill=col[k], width=2)
    for n, i in out_gates.items():
        x, y = pp(out_nodes[i])
        d.ellipse([x - 5, y - 5, x + 5, y + 5], outline=(200, 40, 40), width=2)
        d.text((x + 6, y - 6), n, fill=(200, 40, 40))
    img.save(T / "stratengraaf_preview.png")
    print(f"[EW] stratengraaf: {len(out_nodes)} knopen, {len(out_edges)} verbindingen, poorten {sorted(out_gates)}, "
          f"{len(comps)} delen (grootste gehouden, andere {sum(len(c) for c in comps[1:])} knopen weg), "
          f"{dropped} muurdoorbraken weggeknipt, {used} wegstukken")


if __name__ == "__main__":
    main()
