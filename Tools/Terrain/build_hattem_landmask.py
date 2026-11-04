"""
Maskerkaart voor het landschapsmateriaal van Hattem (1535): waar welke bodem ligt.

Kanalen (0..255): R = modder, G = zand, B = bosgrond, A = pad (vastgetrapte grond). Gras = wat overblijft.
Regels (uit het referentieboek §5):
- modder: langs water (IJssel, oude arm, stadsgracht) en vlekken in de lage, natte uiterwaard;
- zand: de hoge Veluwerand (stuifzand/heide, 1535 veel kaler dan nu);
- bosgrond: verspreide bosjes op de hogere grond (in 1535 minder bos dan nu);
- pad: straten binnen de muur (niet onder huizen) en oude routes uit het Nationaal Wegenbestand
  (alleen wegen met een oude naam/loop, zie OLD_ROADS), plus de doorgangen van de poorten.
Uitvoer: Art/Terrain/Hattem_1535/landmask_4096.png (RGBA, lineair) + landmask_preview.png

Gebruik:  python build_hattem_landmask.py   (na build_hattem_heightmap.py en build_hattem_blockout.py)
"""
import json, math, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

REPO = Path(__file__).resolve().parents[2]
T = REPO / "Art/Terrain/Hattem_1535"
RAW = REPO / "Art/Terrain/Hattem_raw"
NWB = RAW / "nwb.json"
NWB_URL = ("https://service.pdok.nl/rws/nwbwegen/wfs/v1_0?service=WFS&version=2.0.0&request=GetFeature"
           "&typeName=wegvakken&bbox=200000,497699,202541,499732,urn:ogc:def:crs:EPSG::28992"
           "&outputFormat=application/json&srsName=EPSG:28992&count=5000")
SIZE = 4096

# Wegen met een oude loop of een naam die in de bronnen voorkomt (Hoenwaard, Hoopjes, Veen, Gaedsbergh, veer...)
OLD_ROADS = {"Geldersedijk": 4.0, "Dorpsweg": 4.0, "Hoenwaardseweg": 3.5, "Hessenweg": 4.0, "Molecaten": 3.0,
             "Koeweg": 3.0, "Eijerdijk": 3.0, "Kerkhofdijk": 3.0, "Hoopjesweg": 3.0, "Gaedsberghweg": 3.0,
             "Apeldoornseweg": 4.0, "Kleine Veerweg": 3.0, "Kleine Veerpad": 2.5, "Schellerdijk": 3.5,
             "Veldweg": 3.0, "Kleine Veen": 2.5, "Grote Veen": 2.5, "Hollewand": 3.0, "Hilsdijk": 3.0}


def smooth_noise(shape, sigma, seed):
    rng = np.random.default_rng(seed)
    n = ndimage.gaussian_filter(rng.standard_normal(shape), sigma)
    return (n - n.min()) / (n.max() - n.min() + 1e-9)


def ramp(x, a, b):
    return np.clip((x - a) / (b - a), 0, 1)


def main():
    meta = json.loads((T / "heightmap.json").read_text(encoding="utf-8"))
    W, H = meta["width_px"], meta["height_px"]
    X0, Y1 = meta["rd_top_left"]
    q = np.fromfile(T / f"heightmap_{W}x{H}.r16", dtype="<u2").reshape(H, W).astype("f8")
    h = (q - 32768) / 128.0 * meta["zscale_cm"] / 100.0
    water = np.load(T / "water_mask.npy")
    blk = json.loads((T / "blockout.json").read_text(encoding="utf-8"))

    def px(x, y):
        return (x - X0, Y1 - y)

    # --- modder: oevers + natte uiterwaard
    dist = ndimage.distance_transform_edt(~water)
    mud = ramp(14.0 - dist, 0, 10) * (~water)
    # natte plekken alleen in de uiterwaard: laag en binnen ~300 m van de IJssel (de grote watervlakken)
    labels, n = ndimage.label(water)
    sizes = ndimage.sum(water, labels, range(1, n + 1))
    river = np.isin(labels, 1 + np.flatnonzero(sizes > 30000))
    near_river = ramp(300.0 - ndimage.distance_transform_edt(~river), 0, 100)
    low = ramp(3.2 - h, 0, 0.8) * near_river
    mud = np.maximum(mud, low * ramp(smooth_noise((H, W), 14, 1), 0.5, 0.75) * 0.7)
    # stadsgracht-water binnen de stad (modern vijvertje) telt niet als oever

    # --- zand en bos op de hoge grond
    high = ramp(h, 7.0, 11.0)
    sand = high * ramp(smooth_noise((H, W), 25, 2), 0.35, 0.7)
    forest = ramp(h, 6.0, 9.0) * ramp(smooth_noise((H, W), 30, 3), 0.55, 0.7)
    sand *= (1 - forest)

    # --- paden: stad (binnen de muur, buiten de huizen) + oude wegen
    img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    d.polygon([px(*p) for p in blk["ring"]], fill=255)
    for hs in blk["houses"]:
        (cx, cy), L, Wd, a = hs["center"], hs["length"], hs["width"], math.radians(hs["yaw_deg"])
        c, s = math.cos(a), math.sin(a)
        d.polygon([px(cx + u * c - v * s, cy + u * s + v * c) for u, v in
                   ((-L/2, -Wd/2), (L/2, -Wd/2), (L/2, Wd/2), (-L/2, Wd/2))], fill=0)
    town = np.asarray(img, dtype="f8") / 255.0
    town = ndimage.binary_erosion(town > 0.5, iterations=1)    # niet tot tegen de muur

    if not NWB.exists():
        urllib.request.urlretrieve(NWB_URL, NWB)
    roads = Image.new("L", (W, H), 0)
    rd = ImageDraw.Draw(roads)
    used = set()
    for f in json.load(open(NWB, encoding="utf-8"))["features"]:
        name = f["properties"].get("sttNaam")
        if name not in OLD_ROADS:
            continue
        used.add(name)
        g = f["geometry"]
        for line in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
            rd.line([px(p[0], p[1]) for p in line], fill=255, width=int(round(OLD_ROADS[name])))
    for g in blk["gates"]:                                     # doorgang en aanloop van elke poort
        gx, gy = px(*g["pos"])
        rd.ellipse([gx - 9, gy - 9, gx + 9, gy + 9], fill=255)
    road = np.asarray(roads, dtype="f8") / 255.0
    road = ndimage.gaussian_filter(road, 1.2)                  # zachte rand: karrensporen lopen uit in gras
    path = np.clip(np.maximum(road * 1.3, town.astype("f8")), 0, 1)

    # in de stad: modder in de straten waar het laag/nat is; elders paden boven alles
    mud = mud * (1 - path * 0.6)
    sand *= (1 - path); forest *= (1 - path)

    # water: rivierbodem = modder, anders telt het als gras (leeg masker) en groeit er gras in de IJssel (2026-11-04)
    mud = np.where(water, 1.0, mud)
    sand = np.where(water, 0.0, sand); forest = np.where(water, 0.0, forest); path = np.where(water, 0.0, path)

    rgba = np.stack([mud, sand, forest, path], -1)
    total = rgba.sum(-1, keepdims=True)
    rgba = rgba / np.maximum(total, 1.0)
    # per kanaal schalen: PIL vermenigvuldigt bij het schalen van RGBA de kleur met alfa (pad), waardoor modder/zand/bos
    # buiten de paden wegvielen (fout gevonden 2026-11-02)
    chans = [Image.fromarray((rgba[..., i] * 255).round().astype("u1"), "L").resize((SIZE, SIZE), Image.BILINEAR)
             for i in range(4)]
    out = Image.merge("RGBA", chans)
    out.save(T / f"landmask_{SIZE}.png")

    # voorbeeld: gras groen, modder bruin, zand geel, bos donkergroen, pad grijsbruin
    cols = np.array([[0.32, 0.22, 0.12], [0.85, 0.75, 0.45], [0.12, 0.25, 0.1], [0.55, 0.47, 0.38]])
    grass = np.array([0.35, 0.55, 0.2])
    prev = grass * (1 - rgba.sum(-1, keepdims=True)) + (rgba[..., :, None] * cols).sum(-2)
    prev[water] = [0.15, 0.25, 0.45]
    Image.fromarray((np.clip(prev, 0, 1) * 255).astype("u1")).save(T / "landmask_preview.png")
    cover = {k: round(float(v.mean()) * 100, 1) for k, v in zip(("modder", "zand", "bos", "pad"), rgba.transpose(2, 0, 1))}
    print(f"Masker klaar ({SIZE}px), dekking %: {cover}; wegen: {sorted(used)}")


if __name__ == "__main__":
    main()
