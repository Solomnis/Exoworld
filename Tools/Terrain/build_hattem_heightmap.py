"""
Hoogtekaart van Hattem rond 1535 voor een Unreal-landschap.

Bron: AHN4 DTM (maaiveld zonder gebouwen) via PDOK, 1 m per pixel, uitsnede in RD (EPSG:28992).
Stappen:
  1. gaten (gebouwen, water) en moderne werken (Apeldoorns Kanaal 1829, jachthaven) weghalen;
  2. die gaten opvullen vanuit de omgeving (piramide-inpainting: grof gemiddelde, daarna gladstrijken);
  3. water dat in 1535 bestond (IJssel, oude rivierarm, stadsgracht) een bodem geven onder de oever;
  4. wegschrijven als 16-bit PNG + RAW voor Unreal, met een JSON met de schaal en de RD-oorsprong.

Gebruik:  python build_hattem_heightmap.py [--download]
Uitvoer:  Art/Terrain/Hattem_1535/ (heightmap_2541x2033.png/.r16, heightmap.json, preview.png)
"""
import json, sys, urllib.request
from pathlib import Path
import numpy as np
import tifffile
from PIL import Image
from scipy import ndimage

REPO = Path(__file__).resolve().parents[2]
RAW = REPO / "Art/Terrain/Hattem_raw"
OUT = REPO / "Art/Terrain/Hattem_1535"

# Uitsnede: 20 x 16 landschapscomponenten van 127 quads = 2540 x 2032 m, 2541 x 2033 hoekpunten.
X0, Y0, W, H = 200000, 497699, 2541, 2033          # linksonder (RD), breedte/hoogte in pixels (1 m)
Y1 = Y0 + H                                          # bovenkant (noord)
DTM = RAW / "dtm1_m2.tif"
URL = ("https://service.pdok.nl/rws/ahn/wcs/v1_0?SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage"
       f"&COVERAGEID=dtm_05m&FORMAT=image/tiff&SUBSET=x({X0},{X0+W})&SUBSET=y({Y0},{Y1})&SCALEFACTOR=0.5")

# Unreal: Z-schaal van de landschapsactor in cm. Hoogte(cm) = (waarde - 32768) / 128 * ZSCALE.
# 25 -> bereik -64..+64 m rond NAP, stap 0,2 cm.
ZSCALE = 25.0

# Moderne werken die weg moeten (RD-polylijnen met een breedte in m, of rechthoeken).
# begint pas onder de rivier: waar het kanaal in de IJssel uitkwam, wordt het weer rivier
CANAL = [(201420, 499560), (201420, 499300), (201425, 499050), (201460, 498960), (201530, 498830),
         (201600, 498700), (201700, 498570), (201800, 498490), (201900, 498430), (202000, 498360),
         (202100, 498270), (202180, 498150), (202230, 498000), (202260, 497850), (202280, 497690)]
CANAL_HALF_WIDTH = 32.0   # water + kanaaldijken
REMOVE_BOXES = [(201090, 499080, 201400, 499330),     # jachthaven (xmin, ymin, xmax, ymax)
                (200990, 499030, 201100, 499160)]     # sportbaan

# Water dat in 1535 al bestond: een punt erin (RD), diepte in m onder de oever.
# Punten gekozen uit de lijst van grote watervlakken (zie --list). Niet bewaard (onzeker of modern, ❓):
# het meer ten zuidoosten (201800-202200, 497850-498450) en het meer ten westen van de stad (200380-200820).
KEEP_WATER = [((202034, 499333), 3.5, "IJssel"),
              ((202067, 499523), 3.5, "IJssel (noordelijk deel)"),
              ((201232, 499680), 2.0, "uiterwaardwater west"),
              ((201632, 499692), 2.0, "uiterwaardwater midden"),
              ((201541, 499107), 1.5, "oude rivierarm")]
# Stadsgracht: smalle stukken water rond de binnenstad (de huidige gracht volgt grotendeels de oude loop).
MOAT_BOX = (201060, 498540, 201580, 498980)
MOAT_DEPTH = 1.2


def rd_to_px(x, y):
    return (x - X0), (Y1 - y)      # kolom, rij (rij 0 = noord)


def polyline_mask(points, half_width):
    rr, cc = np.mgrid[0:H, 0:W]
    mask = np.zeros((H, W), bool)
    for (xa, ya), (xb, yb) in zip(points, points[1:]):
        ca, ra = rd_to_px(xa, ya); cb, rb = rd_to_px(xb, yb)
        # alleen in de omhullende van dit stuk rekenen
        r0, r1 = int(max(0, min(ra, rb) - half_width - 2)), int(min(H, max(ra, rb) + half_width + 2))
        c0, c1 = int(max(0, min(ca, cb) - half_width - 2)), int(min(W, max(ca, cb) + half_width + 2))
        if r0 >= r1 or c0 >= c1:
            continue
        r, c = rr[r0:r1, c0:c1], cc[r0:r1, c0:c1]
        dx, dy = cb - ca, rb - ra
        t = np.clip(((c - ca) * dx + (r - ra) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
        d = np.hypot(c - (ca + t * dx), r - (ra + t * dy))
        mask[r0:r1, c0:c1] |= d <= half_width
    return mask


def inpaint(a, hole):
    """Vult hole op vanuit de rest: piramide (gemiddelde van bekende pixels), daarna Jacobi-gladstrijken."""
    if not hole.any():
        return a
    levels = []
    val, known = np.where(hole, 0.0, a), (~hole).astype('f8')
    while min(val.shape) > 8:
        levels.append((val, known))
        h2, w2 = (val.shape[0] + 1) // 2, (val.shape[1] + 1) // 2
        pv = np.zeros((h2 * 2, w2 * 2)); pk = np.zeros_like(pv)
        pv[:val.shape[0], :val.shape[1]] = val * known; pk[:val.shape[0], :val.shape[1]] = known
        s = pv.reshape(h2, 2, w2, 2).sum((1, 3)); k = pk.reshape(h2, 2, w2, 2).sum((1, 3))
        val, known = np.where(k > 0, s / np.maximum(k, 1e-9), 0.0), (k > 0).astype('f8')
    est = np.where(known > 0, val, val[known > 0].mean() if (known > 0).any() else 0.0)
    for val, known in reversed(levels):
        up = np.kron(est, np.ones((2, 2)))[:val.shape[0], :val.shape[1]]
        est = np.where(known > 0, val, up)
        holes = known == 0
        for _ in range(12):   # gladstrijken binnen de gaten
            sm = ndimage.uniform_filter(est, 3, mode='nearest')
            est[holes] = sm[holes]
    return est


def main():
    if "--download" in sys.argv or not DTM.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        print("AHN downloaden...")
        urllib.request.urlretrieve(URL, DTM)
    a = tifffile.imread(DTM).astype('f8')
    assert a.shape == (H, W), a.shape
    nodata = ~((a > -50) & (a < 200))
    print(f"AHN: {a[~nodata].min():.1f} .. {a[~nodata].max():.1f} m NAP, {nodata.mean()*100:.1f}% zonder waarde")

    # 1. moderne werken weg
    remove = polyline_mask(CANAL, CANAL_HALF_WIDTH)
    for xa, ya, xb, yb in REMOVE_BOXES:
        ca, ra = rd_to_px(xa, yb); cb, rb = rd_to_px(xb, ya)
        remove[max(0, ra):rb, max(0, ca):cb] = True

    # 2. water dat blijft: componenten van "geen waarde" (zonder de verwijderde stukken) met een zaadpunt
    labels, n = ndimage.label(nodata & ~remove)
    water = np.zeros((H, W), bool)
    depth = np.zeros((H, W))
    for (x, y), d, name in KEEP_WATER:
        c, r = rd_to_px(x, y)
        lab = labels[int(r), int(c)]
        if lab == 0:
            print(f"  waarschuwing: zaadpunt {name} ({x},{y}) ligt niet in water")
            continue
        comp = labels == lab
        if d >= 3.0:
            # rivier: kribben (19e eeuw) wegwerken door de oeverlijn te sluiten
            comp = ndimage.binary_closing(comp, structure=np.ones((3, 3)), iterations=18) | comp
        water |= comp
        dist = ndimage.distance_transform_edt(comp)
        depth = np.maximum(depth, np.where(comp, d * np.clip(dist / 15.0, 0.25, 1.0), 0))
        print(f"  water: {name}, {comp.sum()} m2")

    # stadsgracht: langgerekte stukken (vult < 25% van de eigen omhullende) binnen MOAT_BOX
    objs = ndimage.find_objects(labels)
    bx0, by0, bx1, by1 = MOAT_BOX
    c0, r0 = rd_to_px(bx0, by1); c1, r1 = rd_to_px(bx1, by0)
    moat_area = 0
    for i, sl in enumerate(objs):
        if sl is None or sl[0].start < r0 or sl[0].stop > r1 or sl[1].start < c0 or sl[1].stop > c1:
            continue
        comp = labels[sl] == i + 1
        area = comp.sum()
        if area > 300 and area < 0.25 * comp.size:
            sub = np.zeros((H, W), bool); sub[sl] = comp
            water |= sub
            depth = np.maximum(depth, np.where(sub, MOAT_DEPTH, 0))
            moat_area += area
    print(f"  water: stadsgracht, {moat_area} m2")

    hole = nodata | remove
    filled = inpaint(a, hole)
    # gebouwgaten en verwijderde werken iets gladder laten aansluiten
    soft = ndimage.binary_dilation(hole & ~water, iterations=3)
    sm = ndimage.gaussian_filter(filled, 2.0)
    filled[soft] = sm[soft]
    # 3. waterbodem onder de oever
    final = np.where(water, filled - depth, filled)

    OUT.mkdir(parents=True, exist_ok=True)
    q = np.clip(np.round(final * 100.0 / ZSCALE * 128.0 + 32768.0), 0, 65535).astype('<u2')
    Image.fromarray(q, mode='I;16').save(OUT / f"heightmap_{W}x{H}.png")
    q.tofile(OUT / f"heightmap_{W}x{H}.r16")
    np.save(OUT / "water_mask.npy", water)
    meta = {"rd_origin_bottom_left": [X0, Y0], "rd_top_left": [X0, Y1], "width_px": W, "height_px": H,
            "meters_per_px": 1.0, "zscale_cm": ZSCALE, "height_formula": "Z_cm = (v - 32768) / 128 * zscale_cm",
            "unreal_axes": "X = oost, Y = zuid (rij 0 = noord); Z = NAP",
            "min_m": float(final.min()), "max_m": float(final.max()),
            "removed": ["Apeldoorns Kanaal (1829) + dijken", "jachthaven"],
            "water_kept": [n for _, _, n in KEEP_WATER]}
    (OUT / "heightmap.json").write_text(json.dumps(meta, indent=2), encoding='utf-8')

    # voorbeeld
    gy, gx = np.gradient(final)
    shade = np.clip((-gx * 0.7 + gy * 0.7) / np.sqrt(gx**2 + gy**2 + 1) * 0.6 + 0.6, 0, 1)
    h = np.clip(final / 30.0, 0, 1)
    rgb = np.stack([0.35 + 0.6 * h, 0.55 + 0.25 * h, 0.35 + 0.1 * h], -1) * shade[..., None]
    rgb[water] = rgb[water] * 0.4 + np.array([0.1, 0.2, 0.5])
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype('u1')).save(OUT / "preview.png")
    print(f"Klaar: {final.min():.1f} .. {final.max():.1f} m, water {water.sum()} m2 -> {OUT}")


if __name__ == "__main__":
    main()
