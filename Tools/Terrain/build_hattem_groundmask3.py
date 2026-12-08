"""Derde bodemmasker voor Hattem 1535 (grond v2): keien, karrensporen en de afstand tot de hartlijn van de weg.

Kanalen (0..255):
  R = keien      Markt en hoofdstraten (veldkeien in aarde); huizen dekken de rest af
  G = spoor      sterkte van de karrensporen: vol op de oude wegen buiten de stad, zwakker in de straten, 0 op de keien
  B = buiten     1 = weg buiten de stad (grasstrook tussen de sporen), 0 = straat in de stad
  A = goot      1 = middengoot toegestaan: keienstraten binnen de muur, niet op de Markt, in de poorten of open ruimtes
                (visuele review c, 2026-11-23; het materiaal tekent de goot met landlat op de hartlijn)
Los bestand landlat_4096.png (grijs, ongecomprimeerd in Unreal): afstand tot de hartlijn van de dichtstbijzijnde weg,
met teken: 128 = hartlijn, +-127 = +-RANGE_M meter. Het materiaal tekent daarmee twee geulen op vaste afstand,
scherper dan het masker zelf (0,6 m per pixel). Apart omdat blokcompressie (BC7) de geulen hoekig zou maken.

Bronnen: Art/Terrain/Hattem_raw/nwb.json (wegen), Art/Terrain/Hattem_1535/{heightmap.json, blockout.json, water_mask.npy}
Uitvoer: Art/Terrain/Hattem_1535/landmask3_4096.png, landlat_4096.png (+ landmask3_preview.png)

Gebruik:  python Tools/Terrain/build_hattem_groundmask3.py     (daarna setup_landscape_material.py in de editor)
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).parent))
from build_hattem_landmask import OLD_ROADS, T, NWB, smooth_noise, ramp, gevelstrook, DIJKPOORT_RD, DIJKPOORT_LINK, DIJKPOORT_CUT, VEERPAD_HQ01   # noqa: E402

SIZE = 4096
RANGE_M = 4.0                     # bereik van het hartlijnkanaal (+-)
MARKT_RD = (201372.0, 498751.0)   # midden van de Markt (Unreal 4190, 880)
MARKT_R = 42.0
# hoofdstraten met keien (de as tussen de poorten en naar de kerk); de rest van de stad is aangestampte aarde
KEIEN_STRATEN = {"Markt", "Kerkstraat", "Kruisstraat", "Ridderstraat", "Kerkhofstraat"}
KEIEN_BREED_M = 9.0               # ruim: de gevels dekken de rest af
STRAAT_SPOOR = 0.55               # sterkte van de sporen in de straten binnen de muur


def main():
    meta = json.loads((T / "heightmap.json").read_text(encoding="utf-8"))
    W, H = meta["width_px"], meta["height_px"]
    X0, Y1 = meta["rd_top_left"]
    blk = json.loads((T / "blockout.json").read_text(encoding="utf-8"))
    water = np.load(T / "water_mask.npy")
    sx, sy = SIZE / W, SIZE / H                 # pixels per meter

    def px(x, y):
        return ((x - X0) * sx, (Y1 - y) * sy)

    ring_img = Image.new("L", (SIZE, SIZE), 0)
    ImageDraw.Draw(ring_img).polygon([px(*p) for p in blk["ring"]], fill=255)
    town = np.asarray(ring_img) > 0

    def in_town(x, y):
        u, v = px(x, y)
        return 0 <= int(u) < SIZE and 0 <= int(v) < SIZE and town[int(v), int(u)]

    # --- wegen verzamelen: oude wegen buiten de stad en alle straten binnen de muur
    lines, names_in = [], set()
    for f in json.load(open(NWB, encoding="utf-8"))["features"]:
        name = f["properties"].get("sttNaam")
        g = f["geometry"]
        for line in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
            pts = [(p[0], p[1]) for p in line]
            inside = sum(in_town(*p) for p in pts) >= max(1, len(pts) // 2)
            if inside:
                names_in.add(name)
                lines.append((name, pts, True))
            elif name in OLD_ROADS:
                if name == "Geldersedijk":                 # feedback 1: niet naast de brug door de gracht (zie landmask)
                    pts = [q for q in pts if math.dist(q, DIJKPOORT_RD) > DIJKPOORT_CUT]
                    if len(pts) < 2:
                        continue
                lines.append((name, pts, False))
    lines.append(("Geldersedijk", list(DIJKPOORT_LINK), False))   # brug -> begin van de Gelderse Dijk
    lines.append(("Veerpad", VEERPAD_HQ01, False))                  # HQ01 (order 002, speeltest T-3): brug -> veerstoep
    print("straten binnen de muur:", sorted(n for n in names_in if n))

    # --- bemonsteren langs de hartlijnen (elke 0,25 m): punt, richting, soort
    P, Tn, K, Wd = [], [], [], []
    kei_img = Image.new("L", (SIZE, SIZE), 0)
    kd = ImageDraw.Draw(kei_img)
    for name, pts, inside in lines:
        a = np.array(pts, dtype="f8")
        if inside and name in KEIEN_STRATEN:
            kd.line([px(*p) for p in pts], fill=255, width=int(round(KEIEN_BREED_M * sx)))
        for p0, p1 in zip(a[:-1], a[1:]):
            L = float(np.hypot(*(p1 - p0)))
            if L < 1e-6:
                continue
            t = (p1 - p0) / L
            n = max(1, int(L / 0.25))
            for i in range(n):
                P.append(p0 + t * (i + 0.5) * L / n)
                Tn.append(t)
                K.append(inside)
                Wd.append(OLD_ROADS.get(name, 3.5))
    P, Tn, K, Wd = np.array(P), np.array(Tn), np.array(K), np.array(Wd)
    tree = cKDTree(P)

    # --- per pixel dichtbij een weg: afstand met teken tot de hartlijn
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    rdx = X0 + (xx + 0.5) / sx
    rdy = Y1 - (yy + 0.5) / sy
    near_img = Image.new("L", (SIZE, SIZE), 0)
    nd = ImageDraw.Draw(near_img)
    for _, pts, _ in lines:
        nd.line([px(*p) for p in pts], fill=255, width=int(round((RANGE_M * 2 + 2) * sx)))
    near = np.asarray(near_img) > 0
    q = np.stack([rdx[near], rdy[near]], -1)
    dist, idx = tree.query(q, workers=-1)
    rel = q - P[idx]
    t = Tn[idx]
    lat = t[:, 0] * rel[:, 1] - t[:, 1] * rel[:, 0]          # kruisproduct: links van de rijrichting = positief
    lateral = np.zeros((SIZE, SIZE))
    lateral[near] = np.clip(lat / RANGE_M, -1, 1)
    inside_px = np.zeros((SIZE, SIZE), bool)
    inside_px[near] = K[idx]
    half = np.zeros((SIZE, SIZE))
    half[near] = Wd[idx] / 2
    d_abs = np.full((SIZE, SIZE), 99.0)
    d_abs[near] = dist

    # --- keien: Markt + hoofdstraten, alleen binnen de muur, rafelige rand
    mx, my = MARKT_RD
    markt = ramp(MARKT_R + 4 - np.hypot(rdx - mx, rdy - my), 0, 8)
    kei = np.maximum(np.asarray(kei_img, dtype="f8") / 255.0, markt)
    kei = ndimage.gaussian_filter(kei, 2.0) * town
    # Poorten v4 punt 4 (2026-11-14): keien door elke poort, van 14 m binnen de poort tot 6 m erbuiten (tot de brug),
    # 5 m breed; ook buiten de muur (de poortweg werd het eerst bestraat ⚠️). Daar geen karrensporen (spoor * (1 - kei)).
    gate_img = Image.new("L", (SIZE, SIZE), 0)
    gd = ImageDraw.Draw(gate_img)
    for g in blk["gates"]:
        if "yaw_deg" not in g:
            continue
        gx, gy = g["pos"]
        oa = math.radians(g["yaw_deg"])
        ox, oy = math.cos(oa), math.sin(oa)
        gd.line([px(gx - ox * 14, gy - oy * 14), px(gx + ox * 6, gy + oy * 6)], fill=255, width=int(round(5.0 * sx)))
        if g["name"] == "Dijkpoort":    # 2026-11-15: hofje + voorpoort (SM_Poort_Dijkpoort_Voorpoort): keien tot de brug
            gd.line([px(gx + ox * 6, gy + oy * 6), px(gx + ox * 22, gy + oy * 22)], fill=255, width=int(round(5.0 * sx)))
            # het hof zelf (x 3,9..11,0, y ±7,5 in het stelsel van de poort; +Y = links van naar buiten) bestraat
            hof = [(xl, yl) for xl, yl in ((3.9, -7.0), (11.0, -7.0), (11.0, 7.0), (3.9, 7.0))]
            gd.polygon([px(gx + ox * xl - oy * yl, gy + oy * xl + ox * yl) for xl, yl in hof], fill=255)
    kei = np.maximum(kei, ndimage.gaussian_filter(np.asarray(gate_img, dtype="f8") / 255.0, 2.0))
    rag = smooth_noise((SIZE, SIZE), 6, 11)
    kei = np.clip((kei - 0.5) * 2.2 + 0.5 + (rag - 0.5) * 0.9, 0, 1)

    # kerkhof (stap 7d, 2026-11-20): gras, geen keien
    kh_mask = np.zeros((SIZE, SIZE))
    if blk.get("kerkhof"):
        kimg = Image.new("L", (SIZE, SIZE), 0)
        ImageDraw.Draw(kimg).polygon([px(*q) for q in blk["kerkhof"]["poly"]], fill=255)
        kh_mask = ndimage.gaussian_filter(np.asarray(kimg, dtype="f8") / 255.0, 1.5)
        kei = kei * (1 - kh_mask)
    # open ruimtes (2026-11-20): geen keien en geen karrensporen op werf, hof, boomgaard, varkenshof en wal
    if blk.get("open_spaces"):
        oimg = Image.new("L", (SIZE, SIZE), 0)
        for osp in blk["open_spaces"]:
            ImageDraw.Draw(oimg).polygon([px(*q) for q in osp["poly"]], fill=255)
        os_mask = ndimage.gaussian_filter(np.asarray(oimg, dtype="f8") / 255.0, 1.5)
        kei = kei * (1 - os_mask)
        kh_mask = np.maximum(kh_mask, os_mask)

    # --- sporen: binnen de wegbreedte, uitlopend aan de rand; niet op de keien, niet in het water
    spoor = ramp(half + 0.6 - d_abs, 0, 0.6)
    spoor *= np.where(inside_px, STRAAT_SPOOR, 1.0)
    spoor *= (1 - kei)
    spoor *= (1 - kh_mask)
    water_big = np.asarray(Image.fromarray(water.astype("u1") * 255, "L").resize((SIZE, SIZE), Image.NEAREST)) > 0
    spoor[water_big] = 0
    # af en toe is het spoor uitgewist (vertrapt, drooggevallen): lange vlekken langs de weg
    spoor *= 0.55 + 0.45 * ramp(smooth_noise((SIZE, SIZE), 18, 12), 0.35, 0.6)
    buiten = (~inside_px & near).astype("f8")
    buiten = ndimage.gaussian_filter(buiten, 1.5)

    # --- middengoot (2026-11-23): alleen in de straten binnen de muur, langs de hartlijn; loopt dood 4 m voor de Markt
    # en 6 m voor de poortdoorgangen (daar ligt een drempel/stoep), niet op kerkhof of open ruimtes
    goot = (inside_px & near & (d_abs < 1.5)).astype("f8")
    goot *= ramp(np.hypot(rdx - mx, rdy - my) - MARKT_R, 0, 4)
    for g in blk["gates"]:
        gx, gy = g["pos"]
        goot *= ramp(np.hypot(rdx - gx, rdy - gy) - 14, 0, 6)
    goot *= (1 - kh_mask)
    goot = ndimage.gaussian_filter(goot, 1.0) * ramp(kei, 0.4, 0.8)

    chans = [kei, spoor, buiten, goot]
    out = Image.merge("RGBA", [Image.fromarray((np.clip(c, 0, 1) * 255).round().astype("u1"), "L") for c in chans])
    out.save(T / f"landmask3_{SIZE}.png")
    lat8 = np.where(near, lateral * 0.5 + 0.5, 0.5)
    # G = onder een dak (2026-11-25, gevonden bij "regenplassen op paden": binnen boerderijen werd de grond nat met
    # plassen die de lucht spiegelden): gebouwvoetprints (huizen, boerderijen, schaapskooi, kasteel, kerk, torens), 1 m
    # naar binnen afgezwakt zodat de grond tot net onder de dakrand nog nat wordt. Het landschapsmateriaal vermenigvuldigt
    # natgevoeligheid en plassen met (1 - G).
    _, foot = gevelstrook(blk, X0, Y1, W, H, SIZE)
    px_m = W / SIZE
    # poortdoorgangen (verfijnronde 6): de grond onder de poortboog (lokaal X +-6 m, Y +-2,2 m) ook als "onder een dak"
    gimg = Image.new("L", (SIZE, SIZE), 0)
    for g in blk["gates"]:
        a = math.radians(g["yaw_deg"]); ca, sa = math.cos(a), math.sin(a)
        pts = [(g["pos"][0] + u * ca - v * sa, g["pos"][1] + u * sa + v * ca) for u, v in ((-6, -2.2), (6, -2.2), (6, 2.2), (-6, 2.2))]
        ImageDraw.Draw(gimg).polygon([((x - X0) / px_m, (Y1 - y) / (H / SIZE)) for x, y in pts], fill=1)
    foot = foot | np.asarray(gimg, bool)
    dak = ndimage.binary_erosion(foot, iterations=max(1, int(round(0.6 / px_m))))
    dak = ndimage.gaussian_filter(dak.astype("f8"), 0.6 / px_m)
    to8 = lambda c: Image.fromarray((np.clip(c, 0, 1) * 255).round().astype("u1"), "L")
    # B = maaiveld (m NAP / 25,5): MF_EW_Nat houdt naar boven gerichte vlakken binnen een voetprint alleen droog als ze laag
    # liggen (vloer, < maaiveld + 1,2 m); daken blijven nat
    hm = (np.frombuffer((T / f"heightmap_{W}x{H}.r16").read_bytes(), dtype="<u2").reshape(H, W).astype("f8") - 32768)         / 128.0 * meta["zscale_cm"] / 100.0
    hm = np.asarray(Image.fromarray(hm.astype("f4"), "F").resize((SIZE, SIZE), Image.BILINEAR))
    Image.merge("RGB", [to8(lat8), to8(dak), to8(hm / 25.5)]).save(T / f"landlat_{SIZE}.png")
    print(f"  onder een dak: {(dak > 0.5).mean() * 100:.2f}% van de kaart")

    # voorbeeld: keien grijs, sporen als twee donkere lijnen
    geul = np.clip(1 - np.abs(np.abs(lateral * RANGE_M) - 0.72) / 0.3, 0, 1) * spoor
    prev = np.stack([0.45 + 0.2 * kei - 0.35 * geul, 0.5 + 0.1 * kei - 0.3 * geul, 0.3 + 0.3 * kei - 0.2 * geul], -1)
    prev[water_big] = [0.15, 0.25, 0.45]
    Image.fromarray((np.clip(prev, 0, 1) * 255).astype("u1")).resize((2048, 2048)).save(T / "landmask3_preview.png")
    print(f"Masker 3 klaar: keien {kei.mean() * 100:.2f}%, sporen {(spoor > 0.3).mean() * 100:.2f}%, "
          f"goot {(goot > 0.5).mean() * 100:.2f}%, {len(lines)} weglijnen, {len(P)} hartlijnpunten")


if __name__ == "__main__":
    main()
