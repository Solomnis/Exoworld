"""Maakt de decal-texturen voor de huizen (roadmap fase 2, huizen v3 stap 4a: decals v1).

Regenstrepen onder vensterdorpels: water loopt van de dorpel af en neemt vuil, kalk en algen mee. Vier varianten naast
elkaar in één atlas (elke cel 512 x 1024 px; op de gevel ~1 m breed x tot 1,6 m lang, het bouwset-vlakje rekt mee):
  - bovenaan een vuilrand direct onder de dorpel (5-15 cm), over de hele breedte, onregelmatig;
  - druiplijnen (12-26 per cel) vanaf willekeurige punten onder de dorpel, verschillend lang, iets slingerend, smaller en
    zwakker naar beneden; een deel groenig (algen);
  - een zachte waas die naar beneden uitdooft, met ruis onderbroken; randen links/rechts zacht.
RGB = kleur van de streep (donker grijsbruin .. groengrijs), A = dekking (max ~0,75). sRGB, PNG.

Gebruik:  python Tools/Textures/make_decals.py
Uitvoer:  Art/Textures/Shared/Bouw/decals/regen_atlas.png  (Unreal: Tools/Unreal/setup_decals.py -> T_Decal_Regen)
          decals v2 (2026-11-19): roet_atlas.png (roet boven deuren) en herstel_atlas.png (herstelplekken in baksteen)
"""
from pathlib import Path

import numpy as np
import math

from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Art/Textures/Shared/Bouw/decals"
CW, CH, CELLS = 512, 1024, 4
# regenstrepen v2 (2026-11-20, gebruiker: "ziet er overal hetzelfde uit"): 8 varianten met elk een eigen karakter
# (A..H). hattem_houses.py kiest per huis een verweringsgraad en per raam een variant, lengte, breedte en verschuiving.
REGEN_KINDS = ("normaal", "zwak", "eenzijdig", "algen", "normaal", "breed", "kalk", "zwak")


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def cell(seed, kind="normaal"):
    rng = np.random.default_rng(seed)
    K = {"normaal": dict(n_drip=(12, 27), runs=True, side=None, green=0.35, reach=1.0, alpha=1.0, band=1.0, lime=0.25),
         "zwak": dict(n_drip=(4, 9), runs=False, side=None, green=0.2, reach=0.55, alpha=0.55, band=0.8, lime=0.15),
         "eenzijdig": dict(n_drip=(6, 12), runs=True, side=rng.choice([0.12, 0.88]), green=0.4, reach=1.0, alpha=1.0,
                           band=0.6, lime=0.25),
         "algen": dict(n_drip=(14, 24), runs=True, side=None, green=0.85, reach=1.0, alpha=1.0, band=1.0, lime=0.1),
         "breed": dict(n_drip=(18, 30), runs=True, side=None, green=0.3, reach=1.35, alpha=1.1, band=1.2, lime=0.2),
         "kalk": dict(n_drip=(10, 18), runs=False, side=None, green=0.0, reach=0.8, alpha=0.85, band=0.7, lime=1.0)}[kind]

    def noise(sigma, shape=(CH, CW)):
        n = ndimage.gaussian_filter(rng.standard_normal(shape), sigma, mode="reflect")
        return n / (np.abs(n).max() + 1e-6)

    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    v = yy / CH                                   # 0 = onder de dorpel, 1 = onderkant
    u = xx / CW
    edge = smoothstep(0.0, 0.08, u) * smoothstep(1.0, 0.92, u)       # zachte zijkanten

    # vuilrand onder de dorpel
    band_h = 0.05 + 0.05 * (0.5 + 0.5 * noise(30, (1, CW)))         # per kolom 5-10 % van de cel
    band = smoothstep(band_h * 1.6, band_h * 0.4, v) * (0.7 + 0.25 * noise(6)) * K["band"]

    # waas: dooft naar beneden uit, per kolom anders lang
    reach = (0.5 + 0.45 * (0.5 + 0.5 * noise(45, (1, CW)))) * K["reach"]
    wash = (1.0 - smoothstep(0.0, 1.0, v / reach)) ** 1.2 * (0.45 + 0.12 * noise(12)) * (0.6 + 0.4 * (0.5 + 0.5 * noise(70)))

    # brede banen: water loopt vooral bij de uiteinden van de dorpel en op een paar plekken ertussen af
    runs = np.zeros((CH, CW), np.float32)
    xs = [rng.uniform(0.08, 0.16), rng.uniform(0.84, 0.92)] + list(rng.uniform(0.2, 0.8, rng.integers(1, 4)))
    if K["side"] is not None:                       # eenzijdig: één zware baan aan één kant van de dorpel
        xs = [K["side"] + rng.uniform(-0.03, 0.03)]
    elif not K["runs"]:
        xs = []
    for x0 in xs:
        wid = rng.uniform(14, 48) * (1.0 + 0.5 * v)                 # wordt naar beneden iets breder (uitlopend)
        ln = rng.uniform(0.6, 1.0)
        xc = x0 * CW + 8 * noise(60, (CH, 1)) * rng.uniform(0.5, 2.0)
        prof = np.exp(-((xx - xc) / wid) ** 2) * (0.75 + 0.25 * noise(4))
        runs = np.maximum(runs, prof * (1.0 - smoothstep(0.0, 1.0, v / ln)) ** 0.8 * rng.uniform(0.55, 0.85))

    # druiplijnen
    drip = np.zeros((CH, CW), np.float32)
    green = np.zeros((CH, CW), np.float32)
    for _ in range(rng.integers(*K["n_drip"])):
        if K["side"] is not None and rng.random() < 0.7:
            x0 = (K["side"] + rng.normal(0.0, 0.08)) * CW
        else:
            x0 = rng.uniform(0.06, 0.94) * CW
        ln = rng.uniform(0.15, 0.95) ** 1.3                           # meer korte dan lange
        w0 = rng.uniform(2.5, 9.0)
        amp, per, ph = rng.uniform(1.0, 6.0), rng.uniform(80, 260), rng.uniform(0, 6.28)
        strength = rng.uniform(0.5, 0.9)
        xc = x0 + amp * np.sin(yy / per + ph) + 0.6 * amp * np.sin(yy / (per * 0.37) + 2 * ph)
        w = w0 * (1.0 - 0.6 * np.clip(v / ln, 0, 1)) + 0.5
        line = np.clip(1.0 - np.abs(xx - xc) / w, 0.0, 1.0) ** 0.8
        fall = (1.0 - smoothstep(0.0, 1.0, v / ln)) ** 0.7
        blob = smoothstep(ln * 0.97, ln * 0.85, v) + smoothstep(ln * 0.9, ln, v) * smoothstep(ln * 1.05, ln, v) * 0.6
        d = line * fall * strength * np.clip(blob, 0, 1)
        drip = np.maximum(drip, d)
        if rng.random() < K["green"]:
            green = np.maximum(green, d)

    breakup = np.clip(0.75 + 0.35 * noise(3) + 0.2 * noise(20), 0.0, 1.0)
    a = np.clip(np.maximum(np.maximum(np.maximum(band, wash), runs), drip) * breakup * edge, 0.0, 1.0) ** 0.75
    # v1 was te zwak: onder de bovenste 4 cm gemiddeld < 0,16 dekking -> in het spel onzichtbaar (2026-11-19)
    a = np.clip(a * K["alpha"], 0.0, 0.9)

    dirt = np.array([0.11, 0.095, 0.075])            # grijsbruin vuil
    algae = np.array([0.09, 0.11, 0.06])           # groengrijs
    lime = np.array([0.42, 0.40, 0.36])            # uitgeloogde kalk: lichtere randjes van de lijnen
    g = np.clip(green * 1.4, 0, 1)[..., None]
    rgb = dirt * (1 - g) + algae * g
    rim = np.clip(drip * (1 - drip) * 2.2 * (0.5 + 0.5 * noise(8)), 0, 1)[..., None] * K["lime"]
    if kind == "kalk":                              # uitgeloogde kalk: witte lijnen (Modulate x2 maakt lichter dan de gevel)
        lime = np.array([0.82, 0.80, 0.74])
        rim = np.clip(drip * 1.2, 0, 1)[..., None] * 0.9
    rgb = rgb * (1 - rim) + lime * rim
    rgb = rgb * (0.85 + 0.3 * (0.5 + 0.5 * noise(10)))[..., None]
    return np.dstack([np.clip(rgb, 0, 1), a])


def roet_cell(seed, heavy):
    """Roet boven een deur (decals v2): rook die uit de deur trekt, zwart tegen de latei en naar boven waaierend en
    uitdovend. Onderkant van de cel = bovenkant van de deuropening. Cel 512 x 1024 (placement: breedte deur + 0,6 m,
    lengte 0,4-1,9 m). heavy: herberg/smidse (donkerder, hoger, breder)."""
    rng = np.random.default_rng(seed)

    def noise(sigma, shape=(CH, CW)):
        n = ndimage.gaussian_filter(rng.standard_normal(shape), sigma, mode="reflect")
        return n / (np.abs(n).max() + 1e-6)

    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    h = 1.0 - yy / CH                              # 0 = latei (onderkant), 1 = boven
    u = xx / CW - 0.5
    # pluim: smal bij de latei (deurbreedte ~ 60 % van de cel), waaiert uit en golft
    sway = 0.04 * noise(90, (CH, 1)) + 0.02 * np.sin(h * 7 + rng.uniform(0, 6))
    half = 0.30 + 0.16 * h ** 0.8 + 0.05 * noise(40)
    side = smoothstep(half, half * 0.45, np.abs(u - sway * h))
    rise = (1.0 - smoothstep(0.0, 1.0 if heavy else 0.85, h)) ** (0.8 if heavy else 1.0)   # v2: voller (spel 2026-11-19)
    tong = np.zeros((CH, CW), np.float32)           # rooktongen: donkere banen omhoog
    for _ in range(rng.integers(3, 7)):
        x0 = rng.uniform(-0.25, 0.25)
        xc = x0 + 0.03 * noise(70, (CH, 1)) + x0 * 0.5 * h
        w = rng.uniform(0.04, 0.09) * (1 + h)
        ln = rng.uniform(0.4, 1.0)
        tong = np.maximum(tong, np.exp(-((u - xc) / w) ** 2) * (1 - smoothstep(0, ln, h)) * rng.uniform(0.5, 0.9))
    lip = smoothstep(0.08, 0.0, h) * smoothstep(0.5, 0.3, np.abs(u))          # zwart direct tegen de latei
    breakup = np.clip(0.8 + 0.12 * noise(4) + 0.35 * noise(22), 0, 1)
    a = (np.maximum(side * rise * (1.0 if heavy else 0.8), tong * rise) + lip * 0.35) * breakup
    a = np.clip(a, 0, 0.92 if heavy else 0.7)
    rgb = np.array([0.020, 0.018, 0.016]) * (0.8 + 0.4 * (0.5 + 0.5 * noise(12)))[..., None]
    rgb = rgb + np.array([0.03, 0.022, 0.012]) * smoothstep(0.3, 0.9, h)[..., None]   # uitlopend: bruiner
    return np.dstack([np.clip(rgb, 0, 1), a])


def herstel_cell(seed):
    """Herstelplek in baksteen (decals v2): later vervangen metselwerk boven een strek. De vlek beslaat de bovenste
    HERSTEL_H (0,42) van een cel van 1 x 1 m (512 x 512): rand getrapt per laag (6,5 cm) en per halve steen (11 cm),
    binnenin iets roder en schoner (vermenigvuldiger ~1,1 op rood), een lichte nieuwe voeg langs de rand.
    Modulate: kleur = 2 * rgb (0,5 = onveranderd)."""
    S = 512
    rng = np.random.default_rng(seed)

    def noise(sigma, shape=(S, S)):
        n = ndimage.gaussian_filter(rng.standard_normal(shape), sigma, mode="reflect")
        return n / (np.abs(n).max() + 1e-6)

    course, half = 0.065 * S, 0.11 * S
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    row = np.floor(yy / course)
    # per laag een linker- en rechtergrens, in halve stenen, kronkelend
    rows = int(S / course) + 1
    hl = 0.42 * S
    nrow = int(hl / course)
    left = np.zeros(rows); right = np.zeros(rows)
    lw = rng.uniform(0.06, 0.14); rw = rng.uniform(0.86, 0.94)
    for r in range(rows):
        lw = np.clip(lw + rng.choice([-1, 0, 0, 1]) * 0.11 * 0.5, 0.02, 0.3)
        rw = np.clip(rw + rng.choice([-1, 0, 0, 1]) * 0.11 * 0.5, 0.7, 0.98)
        left[r], right[r] = lw * S, rw * S
    # bovenrand ook getrapt: per halve steen een of twee lagen lager
    ncol = int(S / half) + 1
    top = np.array([rng.choice([0, 0, 1, 2]) for _ in range(ncol)]) * course
    col = np.clip((xx / half).astype(int), 0, ncol - 1)
    ri = np.clip(row.astype(int), 0, rows - 1)
    inside = (xx >= left[ri]) & (xx <= right[ri]) & (yy >= top[col]) & (row < nrow)
    m = ndimage.gaussian_filter(inside.astype(np.float32), 1.2)
    edge = np.clip(m * (1 - m) * 4, 0, 1)
    # binnen: roder/schoner (minder vuil) met vlekken per ~10 cm; rand: lichte nieuwe voeg
    # v1 was te licht en roze (blok): nu iets roder en donkerder, vlekkerig, zodat het als ander metselwerk leest
    # v4: lichter/roder viel in het spel weg tegen de bonte baksteen -> donkerder en roder (x1,0/0,76/0,68)
    tint = (np.array([0.50, 0.38, 0.34]) + np.array([0.04, 0.03, 0.03]) * noise(9)[..., None]
            + np.array([0.03, 0.005, -0.01]) * noise(30)[..., None])
    rim = np.array([0.66, 0.63, 0.58])
    rgb = tint * (1 - edge[..., None]) + rim * edge[..., None]
    a = np.clip(m * (0.75 + 0.15 * noise(8)), 0, 0.9)
    return np.dstack([np.clip(rgb, 0, 1), a])


def modder_cell(seed):
    """Vertrapte modder voor een deur (set dressing, 2026-11-19): grondvlak 1 x 1 m (512 x 512), +y = langs de gevel.
    Een onregelmatige vlek die naar de randen uitloopt, donkerder (natter) in het midden en in een paar plasjes,
    met sleepsporen van voeten naar de straat (+x). Modulate: alleen donkerder."""
    S = 512
    rng = np.random.default_rng(seed)

    def noise(sigma):
        n = ndimage.gaussian_filter(rng.standard_normal((S, S)), sigma, mode="reflect")
        return n / (np.abs(n).max() + 1e-6)

    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    u, v = xx / S - 0.5, yy / S - 0.5
    r = np.sqrt((u / 0.46) ** 2 + (v / 0.42) ** 2)
    shape = smoothstep(1.0, 0.45, r + 0.25 * noise(30) + 0.1 * noise(8))
    wet = smoothstep(0.75, 0.1, r + 0.3 * noise(22))
    puddle = np.zeros((S, S), np.float32)
    for _ in range(rng.integers(1, 4)):
        cx, cy, rr = rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), rng.uniform(0.04, 0.1)
        d = np.sqrt((u - cx) ** 2 + ((v - cy) * 1.4) ** 2) / rr + 0.35 * noise(10)
        puddle = np.maximum(puddle, smoothstep(1.0, 0.6, d))
    tracks = np.zeros((S, S), np.float32)
    for _ in range(rng.integers(3, 6)):                     # sleepsporen dwars op de gevel (langs u)
        v0 = rng.uniform(-0.3, 0.3)
        w = rng.uniform(0.02, 0.05)
        vc = v0 + 0.04 * noise(60)[:, :1].T
        tracks = np.maximum(tracks, np.exp(-((v - vc) / w) ** 2) * smoothstep(0.5, -0.2, u) * rng.uniform(0.4, 0.8))
    breakup = np.clip(0.75 + 0.25 * noise(4) + 0.25 * noise(16), 0, 1)
    # v2 (spel 2026-11-20: nauwelijks te zien): dekking en donkerte omhoog
    a = np.clip(np.maximum(shape * (0.65 + 0.3 * wet), tracks * shape) * breakup + puddle * 0.25, 0, 0.92)
    dry = np.array([0.24, 0.20, 0.15])              # vermenigvuldiger 0,48/0,4/0,3: bruiner, donkerder
    wetc = np.array([0.13, 0.11, 0.08])
    k = np.clip(wet * 0.7 + puddle, 0, 1)[..., None]
    rgb = dry * (1 - k) + wetc * k
    rgb = rgb * (0.85 + 0.3 * (0.5 + 0.5 * noise(6)))[..., None]
    return np.dstack([np.clip(rgb, 0, 1), a])


# ---- straatvuil (roadmap visuele review c2, 2026-11-24; Tools/Terrain/build_hattem_straatvuil.py) --------------------
def _noise(rng, sigma, S=512):
    n = ndimage.gaussian_filter(rng.standard_normal((S, S)), sigma, mode="wrap")
    return n / (np.abs(n).max() + 1e-6)


def mest_cell(seed):
    """Paardenvijgen en een uitgetrapte vlek (1 x 1 m, 512 px). Modulate (M_EW_MeshDecal): alleen donkerder. Vijgen 2,5-4 cm,
    in 1-2 hoopjes, randen donkerder (geen echte bolling: dat is een verfijnpunt), daaromheen een natte bruine veeg."""
    S = 512
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    u, v = xx / S - 0.5, yy / S - 0.5
    a = np.zeros((S, S), np.float32)
    shade = np.ones((S, S), np.float32)
    # veeg
    r = np.sqrt((u / rng.uniform(0.25, 0.4)) ** 2 + (v / rng.uniform(0.15, 0.3)) ** 2) + 0.35 * _noise(rng, 18)
    smear = smoothstep(1.0, 0.3, r) * (0.55 + 0.3 * _noise(rng, 5))
    a = np.maximum(a, np.clip(smear, 0, 0.75))
    for _ in range(rng.integers(1, 3)):
        cx, cy = rng.uniform(-0.18, 0.18), rng.uniform(-0.18, 0.18)
        for _ in range(rng.integers(4, 10)):
            bx, by = cx + rng.normal(0, 0.05), cy + rng.normal(0, 0.05)
            br = rng.uniform(0.025, 0.04)
            d = np.sqrt((u - bx) ** 2 + (v - by) ** 2) / br + 0.15 * _noise(rng, 3)
            ball = smoothstep(1.0, 0.75, d)
            a = np.maximum(a, ball * 0.97)
            shade = np.minimum(shade, np.where(d < 1.0, 0.55 + 0.45 * smoothstep(1.0, 0.2, d), 1.0))
    base = np.array([0.09, 0.075, 0.045])                     # vermenigvuldiger x2: ~0,18/0,15/0,09 (0,15 was te zwak)
    rgb = base * shade[..., None] * (0.85 + 0.3 * (0.5 + 0.5 * _noise(rng, 6)))[..., None]
    return np.dstack([np.clip(rgb, 0, 1), np.clip(a, 0, 1)])


def stro_cell(seed):
    """Losse strohalmen (1 x 1 m, 512 px) voor een belicht, uitgesneden materiaal (M_EW_GrondLaag): halmen van 5-25 cm, 2-4 px
    breed, in 2-4 plukken met losse halmen ertussen; vers goudgeel, oud grijsbruin, een deel vertrapt/donker."""
    S, K = 512, 2                                             # tekenen op 2x en verkleinen (gladde randen)
    rng = np.random.default_rng(seed)
    col = Image.new("RGB", (S * K, S * K), (0, 0, 0))
    alp = Image.new("L", (S * K, S * K), 0)
    dc, da = ImageDraw.Draw(col), ImageDraw.Draw(alp)
    centers = [(rng.uniform(0.25, 0.75), rng.uniform(0.25, 0.75)) for _ in range(rng.integers(2, 5))]
    for i in range(int(rng.integers(90, 170))):
        if rng.random() < 0.75:
            cx, cy = centers[rng.integers(len(centers))]
            x, y = cx + rng.normal(0, 0.09), cy + rng.normal(0, 0.09)
        else:
            x, y = rng.uniform(0.1, 0.9), rng.uniform(0.1, 0.9)
        ln, ang = rng.uniform(0.05, 0.25), rng.uniform(0, math.pi)
        dx, dy = math.cos(ang) * ln / 2, math.sin(ang) * ln / 2
        bend = rng.normal(0, 0.01)
        pts = [((x - dx + t * 2 * dx + bend * math.sin(t * math.pi) * -math.sin(ang)) * S * K,
                (y - dy + t * 2 * dy + bend * math.sin(t * math.pi) * math.cos(ang)) * S * K) for t in np.linspace(0, 1, 6)]
        if any(not (2 < px < S * K - 2 and 2 < py < S * K - 2) for px, py in pts):
            continue
        age = rng.random()
        if age < 0.55:
            c = np.array([0.62, 0.47, 0.16]) * rng.uniform(0.8, 1.15)       # vers (lineair)
        elif age < 0.85:
            c = np.array([0.36, 0.29, 0.14]) * rng.uniform(0.8, 1.1)        # oud
        else:
            c = np.array([0.16, 0.13, 0.08]) * rng.uniform(0.8, 1.2)        # vertrapt, nat
        w = int(rng.integers(2, 5)) * K // 2 + 1
        # kleur in sRGB-bytes (save_atlas rekent alles naar sRGB: hier lineair opslaan in een float-buffer is lastig met
        # PIL, dus de kleur gaat als lineaire waarde * 255 en wordt hieronder als lineair gelezen)
        dc.line(pts, fill=tuple(int(min(1.0, q) * 255) for q in c), width=w, joint="curve")
        da.line(pts, fill=255, width=w, joint="curve")
    rgb = np.asarray(col.resize((S, S), Image.LANCZOS)).astype(np.float32) / 255.0
    a = np.asarray(alp.resize((S, S), Image.LANCZOS)).astype(np.float32) / 255.0
    rgb = rgb / np.maximum(a, 1e-3)[..., None]                # ontmengen met zwart aan de randen
    return np.dstack([np.clip(rgb, 0, 1), a])


def plas_cell(seed):
    """Plas (1 x 1 m, 512 px): A = diepte (0 rand .. 1 midden), onregelmatig, soms in twee delen; het materiaal laat de plas
    groeien met de natheid (drempel op A). RGB = troebel bruin water (lineair)."""
    S = 512
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    u, v = xx / S - 0.5, yy / S - 0.5
    depth = np.zeros((S, S), np.float32)
    for _ in range(rng.integers(1, 3)):
        cx, cy = rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12)
        rx, ry = rng.uniform(0.22, 0.4), rng.uniform(0.18, 0.32)
        d = np.sqrt(((u - cx) / rx) ** 2 + ((v - cy) / ry) ** 2) + 0.28 * _noise(rng, 26) + 0.08 * _noise(rng, 7)
        depth = np.maximum(depth, np.clip(1.0 - d, 0, 1))
    depth = np.clip(depth / max(depth.max(), 1e-3), 0, 1) * smoothstep(0.5, 0.42, np.maximum(np.abs(u), np.abs(v)))
    rgb = np.array([0.025, 0.02, 0.014]) * (0.8 + 0.4 * (0.5 + 0.5 * _noise(rng, 20)))[..., None]
    return np.dstack([np.clip(rgb, 0, 1), depth])


def save_atlas(atlas, name):
    lin = atlas[..., :3]
    srgb = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - 0.055)
    img = np.dstack([srgb, atlas[..., 3]])
    Image.fromarray((img * 255 + 0.5).astype(np.uint8), "RGBA").save(OUT / name)
    print(f"[EW] decals -> {OUT / name} ({atlas.shape[1]}x{atlas.shape[0]}, {CELLS} varianten)")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    save_atlas(np.concatenate([cell(1535 + 17 * i, k) for i, k in enumerate(REGEN_KINDS)], axis=1), "regen_atlas.png")
    # decals v2 (2026-11-19): A/B licht (gewone huizen), C/D zwaar (herberg, smidse)
    save_atlas(np.concatenate([roet_cell(2535 + 17 * i, i >= 2) for i in range(CELLS)], axis=1), "roet_atlas.png")
    save_atlas(np.concatenate([herstel_cell(3535 + 17 * i) for i in range(CELLS)], axis=1), "herstel_atlas.png")
    save_atlas(np.concatenate([modder_cell(4535 + 17 * i) for i in range(CELLS)], axis=1), "modder_atlas.png")
    # straatvuil (2026-11-24): mest (Modulate), stro en plas (belicht, M_EW_GrondLaag)
    save_atlas(np.concatenate([mest_cell(5535 + 17 * i) for i in range(CELLS)], axis=1), "mest_atlas.png")
    save_atlas(np.concatenate([stro_cell(6535 + 17 * i) for i in range(CELLS)], axis=1), "stro_atlas.png")
    save_atlas(np.concatenate([plas_cell(7535 + 17 * i) for i in range(CELLS)], axis=1), "plas_atlas.png")


if __name__ == "__main__":
    main()
