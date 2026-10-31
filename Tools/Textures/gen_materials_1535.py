"""
Genereert historische oppervlakken voor 1535 als PBR-texturen (naadloos herhalend):
  Baksteen_Klein   staand verband, 23 x 11 x 5 cm, voeg 1 cm (huizen)          referentieboek §4.2
  Baksteen_Groot   staand verband, 29 x 14 x 8 cm, voeg 1 cm (muren, poorten, kerk)
  Riet             rieten dak: stengels van nok naar goot, verweerd
  Pannen           holle pannen (S-profiel), rode rivierklei, overlappende rijen
Per oppervlak: <naam>_D.png (kleur, sRGB), _N.png (normal, DirectX), _ARM.png (AO/ruwheid/metaal), _H.png (hoogte)
en tile.json met de maat van één tegel in meters (het materiaal schaalt daarop).

Gebruik:  python gen_materials_1535.py [naam ...]
Uitvoer:  Art/Textures/Era1500/<naam>/   (niet in git; dit script maakt ze opnieuw)
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Art/Textures/Era1500"
RES = 2048


def srgb_to_lin(c):
    c = np.asarray(c, dtype="f8") / 255.0
    return c ** 2.2


def lin_to_srgb8(c):
    return (np.clip(c, 0, 1) ** (1 / 2.2) * 255).round().astype("u1")


def tile_noise(shape, sigma, rng):
    """Naadloze ruis (wrap) 0..1."""
    n = ndimage.gaussian_filter(rng.standard_normal(shape), sigma, mode="wrap")
    return (n - n.min()) / (n.max() - n.min() + 1e-9)


def normal_dx(h, strength):
    """Normal map (DirectX: groen = -dh/drij) uit een hoogtekaart in pixels."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * strength
    n = np.stack([-dx, -dy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return ((n * 0.5 + 0.5) * 255).round().astype("u1")


def ao_from_height(h):
    blur = ndimage.gaussian_filter(h, 12, mode="wrap")
    return np.clip(1.0 - np.maximum(blur - h, 0) * 3.0, 0.4, 1.0)


def save(name, color_lin, height, rough, size_m, normal_strength):
    folder = OUT / name
    folder.mkdir(parents=True, exist_ok=True)
    Image.fromarray(lin_to_srgb8(color_lin), "RGB").save(folder / f"T_{name}_D.png")
    Image.fromarray(normal_dx(height, normal_strength), "RGB").save(folder / f"T_{name}_N.png")
    ao = ao_from_height(height)
    arm = np.stack([ao, np.clip(rough, 0, 1), np.zeros_like(ao)], -1)
    Image.fromarray((arm * 255).round().astype("u1"), "RGB").save(folder / f"T_{name}_ARM.png")
    hn = (height - height.min()) / (height.max() - height.min() + 1e-9)
    Image.fromarray((hn * 65535).round().astype("<u2"), "I;16").save(folder / f"T_{name}_H.png")
    (folder / "tile.json").write_text(json.dumps({"size_m": size_m}), encoding="utf-8")
    print(f"{name}: {size_m[0]} x {size_m[1]} m")


# --- baksteen in staand verband ------------------------------------------------------------
def bricks(name, L, W, H, joint, n_stretchers, n_pairs, seed, res=4096):
    global RES
    RES_saved, RES = RES, res
    rng = np.random.default_rng(seed)
    tile_w = n_stretchers * (L + joint)           # cm
    tile_h = n_pairs * 2 * (H + joint)
    px_per_cm = RES / max(tile_w, tile_h)
    Wp, Hp = int(round(tile_w * px_per_cm)), int(round(tile_h * px_per_cm))
    yy, xx = np.mgrid[0:Hp, 0:Wp] / px_per_cm   # cm
    # handgevormde stenen: randen golven ~3 mm (naadloze ruis)
    xx = xx + (tile_noise((Hp, Wp), 3, rng) - 0.5) * 0.6
    yy = yy + (tile_noise((Hp, Wp), 3, rng) - 0.5) * 0.5
    course = np.floor(yy / (H + joint)).astype(int) % (n_pairs * 2)
    yy = yy % tile_h
    in_course_y = yy - course * (H + joint)
    header = course % 2 == 1
    # strekken op k*(L+j); koppen een kwart steen verschoven, koppen recht boven elkaar (staand verband)
    unit = np.where(header, W + joint, L + joint)
    off = np.where(header, (L + joint) / 4.0, 0.0)
    xs = (xx - off) % tile_w
    idx = (xs // unit).astype(int)
    in_brick_x = xs - idx * unit
    blen = np.where(header, W, L)
    is_brick = (in_course_y < H) & (in_brick_x < blen)
    # afstand tot de rand van de steen (cm) -> afgeronde kanten
    edge = np.minimum.reduce([in_brick_x, blen - in_brick_x, in_course_y, H - in_course_y])
    brick_id = course * 1000 + idx + np.where(header, 500, 0)
    ids = np.unique(brick_id)
    # kleur per steen: rode rivierklei, variatie in oven, af en toe donker (overbakken) of geel
    base = {}
    for b in ids:
        r = rng.random()
        if r < 0.04:
            c = srgb_to_lin((88, 46, 42)) * rng.uniform(0.8, 1.1)        # overbakken, paarsbruin
        elif r < 0.06:
            c = srgb_to_lin((168, 112, 76)) * rng.uniform(0.9, 1.05)     # ondergebakken, geler
        else:
            c = srgb_to_lin((150, 70, 48)) * rng.uniform(0.75, 1.2) * np.array([1, rng.uniform(0.9, 1.1), rng.uniform(0.85, 1.15)])
        base[b] = c
    lut_keys = np.array(list(base.keys()))
    lut_vals = np.array(list(base.values()))
    order = np.argsort(lut_keys)
    pos = np.searchsorted(lut_keys[order], brick_id)
    brick_col = lut_vals[order][pos]
    grain = tile_noise((Hp, Wp), 1.2, rng)[..., None]
    blotch = tile_noise((Hp, Wp), 18, rng)[..., None]
    brick_col = brick_col * (0.82 + 0.25 * grain) * (0.9 + 0.2 * blotch)
    # verloop per steen (ongelijk gebakken) en donkere randen/afgebrokkelde hoeken
    gx = np.where(header, in_brick_x / W, in_brick_x / L)
    tilt = ((brick_id * 7919) % 97) / 97.0 - 0.5
    brick_col = brick_col * (1.0 + 0.18 * tilt[..., None] * (gx[..., None] - 0.5))
    chip = (edge < 0.6) & (tile_noise((Hp, Wp), 2.5, rng) > 0.72)
    brick_col = brick_col * np.where(chip[..., None], 0.7, 1.0)
    # kalkmortel, verweerd: grijzer en vuiler dan nieuw
    mortar = srgb_to_lin((164, 156, 140)) * (0.7 + 0.35 * tile_noise((Hp, Wp), 2, rng)[..., None]) * (0.85 + 0.2 * blotch)
    color = np.where(is_brick[..., None], brick_col, mortar)
    # hoogte: steen 4 mm boven de voeg, afgeronde rand (3 mm), putjes
    bevel = np.clip(edge / 0.3, 0, 1)
    pits = (tile_noise((Hp, Wp), 0.8, rng) > 0.86) * 0.08
    height = np.where(is_brick & ~chip, 0.4 * np.sqrt(bevel) - pits, 0.05 * tile_noise((Hp, Wp), 1, rng))
    # vuil en verwering over de hele muur (grote vlekken)
    color = color * (0.8 + 0.3 * tile_noise((Hp, Wp), 60, rng)[..., None])
    height = height * px_per_cm          # in pixels
    rough = np.where(is_brick, 0.82 + 0.1 * grain[..., 0], 0.93)
    size = [round(tile_w / 100.0, 4), round(tile_h / 100.0, 4)]
    img_size = (Wp, Hp)
    # naar vierkant RES x RES (materiaal gebruikt de echte maat uit tile.json)
    def sq(a):
        if a.ndim == 3:
            return np.stack([np.asarray(Image.fromarray(a[..., i].astype("f4")).resize((RES, RES), Image.BILINEAR)) for i in range(a.shape[2])], -1)
        return np.asarray(Image.fromarray(a.astype("f4")).resize((RES, RES), Image.BILINEAR))
    save(name, sq(color), sq(height) * RES / max(img_size), sq(rough), size, 1.0)
    RES = RES_saved


def macro_noise(seed=21):
    """T_Ruis: naadloze ruis voor variatie op grote schaal. R = fijn, G = middel, B = grof (lineair)."""
    rng = np.random.default_rng(seed)
    n = 2048
    chans = []
    for sigma in (6, 24, 80):
        a = tile_noise((n, n), sigma, rng)
        a = np.clip((a - 0.5) * 1.6 + 0.5, 0, 1)          # meer contrast
        chans.append(a)
    folder = OUT / "Ruis"
    folder.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.stack(chans, -1) * 255).round().astype("u1"), "RGB").save(folder / "T_Ruis.png")
    print("Ruis: 2048 px, R/G/B = fijn/middel/grof")


# --- riet --------------------------------------------------------------------------------------
def thatch(seed=7):
    rng = np.random.default_rng(seed)
    size_m = 1.0
    px = RES / (size_m * 100)                  # px per cm
    hmap = Image.new("F", (RES, RES), 0.0)
    cmap = Image.new("RGB", (RES, RES), (40, 34, 28))
    dh, dc = ImageDraw.Draw(hmap), ImageDraw.Draw(cmap)
    # gangen: horizontale banden van ~30 cm; in elke gang stengels die naar beneden (goot) lopen
    for layer in range(4):
        for _ in range(9000):
            x = rng.uniform(0, RES); y = rng.uniform(0, RES)
            length = rng.uniform(18, 45) * px
            ang = np.radians(90 + rng.normal(0, 6))
            w = max(1, int(rng.uniform(0.25, 0.55) * px))
            x2, y2 = x + np.cos(ang) * length, y + np.sin(ang) * length
            shade = rng.uniform(0.6, 1.0)
            tone = np.array([150, 128, 98]) * shade if rng.random() > 0.25 else np.array([118, 112, 100]) * shade  # goud/grijs verweerd
            hval = layer * 0.25 + rng.uniform(0.0, 0.25)
            for ox in (-RES, 0, RES):          # naadloos
                for oy in (-RES, 0, RES):
                    if 0 <= x + ox + 50 and x + ox - 50 <= RES and -length <= y + oy <= RES:
                        dh.line([(x + ox, y + oy), (x2 + ox, y2 + oy)], fill=float(hval), width=w)
                        dc.line([(x + ox, y + oy), (x2 + ox, y2 + oy)], fill=tuple(int(t) for t in tone), width=w)
    h = np.asarray(hmap, dtype="f8")
    h = h + 0.3 * tile_noise((RES, RES), 40, rng)          # golvende gangen
    c = np.asarray(cmap, dtype="f8")
    color = srgb_to_lin(c) * (0.8 + 0.35 * tile_noise((RES, RES), 30, rng))[..., None]
    rough = 0.88 + 0.08 * tile_noise((RES, RES), 2, rng)
    save("Riet", color, h * 6.0, rough, [size_m, size_m], 1.0)


# --- holle pannen ------------------------------------------------------------------------------
def pantiles(seed=11):
    rng = np.random.default_rng(seed)
    tile_w, gauge = 20.0, 28.0                 # cm: dekbreedte en latafstand
    cols, rows = 5, 4
    W_cm, H_cm = cols * tile_w, rows * gauge
    px = RES / max(W_cm, H_cm)
    Wp, Hp = int(round(W_cm * px)), int(round(H_cm * px))
    yy, xx = np.mgrid[0:Hp, 0:Wp] / px
    row = (yy // gauge).astype(int)
    v = (yy - row * gauge) / gauge             # 0 = bovenkant (onder de vorige rij), 1 = onderrand
    col = ((xx + (row % 2) * 0) // tile_w).astype(int)
    u = (xx % tile_w) / tile_w
    # S-profiel: holle trog (links) en bolle rol (rechts)
    profile = np.where(u < 0.62, -np.sin(np.pi * u / 0.62) * 0.9, np.sin(np.pi * (u - 0.62) / 0.38) * 1.2)
    lift = v * 1.4                              # elke pan ligt schuin op de lat: onderrand hoger
    height = (profile + lift) * px              # ~cm -> px
    edge_shadow = np.clip((1.0 - v) / 0.08, 0, 1)   # schaduwlijn onder de onderrand van de rij erboven
    ids = row * 100 + col
    tint = {i: srgb_to_lin((168, 74, 44)) * rng.uniform(0.75, 1.15) * np.array([1, rng.uniform(0.9, 1.15), rng.uniform(0.85, 1.1)])
            for i in np.unique(ids)}
    keys = np.array(list(tint.keys())); vals = np.array(list(tint.values()))
    o = np.argsort(keys)
    col_arr = vals[o][np.searchsorted(keys[o], ids)]
    moss = (tile_noise((Hp, Wp), 6, rng) > 0.78) * (u < 0.3)
    shade = 0.62 + 0.38 * (profile - profile.min()) / (profile.max() - profile.min())   # trog donker, rol licht
    color = col_arr * (0.85 + 0.25 * tile_noise((Hp, Wp), 1.5, rng)[..., None]) * (0.45 + 0.55 * edge_shadow[..., None]) * shade[..., None]
    color = np.where(moss[..., None], srgb_to_lin((84, 92, 52)), color)
    rough = np.where(moss, 0.95, 0.72 + 0.12 * tile_noise((Hp, Wp), 3, rng))
    def sq(a):
        if a.ndim == 3:
            return np.stack([np.asarray(Image.fromarray(a[..., i].astype("f4")).resize((RES, RES), Image.BILINEAR)) for i in range(3)], -1)
        return np.asarray(Image.fromarray(a.astype("f4")).resize((RES, RES), Image.BILINEAR))
    save("Pannen", sq(color), sq(height) * RES / max(Wp, Hp), sq(rough), [W_cm / 100, H_cm / 100], 1.0)


MAKERS = {
    # tegels van ~3,6 m: dezelfde steen komt veel minder vaak terug (per huis verschuift het materiaal nog)
    "Baksteen_Klein": lambda: bricks("Baksteen_Klein", 23, 11, 5, 1, 15, 30, 1),
    "Baksteen_Groot": lambda: bricks("Baksteen_Groot", 29, 14, 8, 1, 12, 20, 2),
    "Ruis": macro_noise,
    "Riet": thatch,
    "Pannen": pantiles,
}

if __name__ == "__main__":
    for n in (sys.argv[1:] or MAKERS):
        MAKERS[n]()
