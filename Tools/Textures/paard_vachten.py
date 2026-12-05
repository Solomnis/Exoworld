"""Vachten voor het paard (roadmap 2.8, wens gebruiker "meerdere soorten paarden met verschillende huiden", 2026-12-03).

Leest Art/Textures/Era1500/Animals/Paard/T_Paard_Huid.png (de bronvacht: valk/bruin met donkere benen) en maakt per vacht
een nieuwe huidtextuur. Per pixel: helderheid t.o.v. de romp blijft (schaduw, spieren, ruis), de kleur wordt die van de
nieuwe vacht; donkere delen (benen, snuit) krijgen de "aftekening"-kleur; hoeven (grijs, weinig verzadigd) blijven.

  python Tools/Textures/paard_vachten.py        -> T_Paard_Huid_<Vacht>.png (+ VACHTEN-tabel voor import_paard.py)
"""
import colorsys
import random
from pathlib import Path

DIR = Path(__file__).resolve().parents[2] / "Art/Textures/Era1500/Animals/Paard"
# naam: (romp sRGB, aftekening sRGB, haar lineair (manen/staart), vlekken) ❓ kleuren naar foto's nakijken
VACHTEN = {
    # v13 (oordeel v12 "vos te fel oranje"): vos en bruin minder verzadigd (was 132,66,38 en 112,60,34); donkere
    # punten, lichtere buik en donkerdere rug komen uit het materiaal (vacht_v13, zones in rustpositie)
    "Vos":      ((102, 60, 44), (88, 50, 36), (0.10, 0.04, 0.017), False),     # vos: roodbruin, ook de benen
    "Bruin":    ((98, 60, 42), (28, 22, 19), (0.018, 0.013, 0.011), False),     # bruin: zwarte benen, manen en staart
    "Zwart":    ((34, 28, 26), (22, 19, 18), (0.010, 0.009, 0.009), False),
    "Schimmel": ((196, 192, 184), (120, 116, 110), (0.45, 0.43, 0.40), True),  # schimmel: lichtgrijs met appels
    # v14 (v13_ezel "te licht, roze-wit"): donkerder en minder rood, grijsbruin (grey dun, refs #5, #6); was 118,106,96
    "Ezel":     ((92, 85, 74), (60, 54, 47), (0.016, 0.014, 0.012), False),     # ezel (ezel_spel.py): grijsbruin
}
L_ROMP, L_PUNT = 105.0, 40.0


def lum(r, g, b):
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


# v14: het eiland met het stompje van de staartwortel (UV ~0,84/0,565; SK_Paard/SK_Ezel) heeft in de bronvacht een
# donkere vlek (bij het paard onder de staart verborgen). Bij de ezel zag je die als zwarte stip op de staartwortel.
STOMP_UV, STOMP_R = (0.8405, 0.5615), 0.0185


def _stomp(x, y, w, h, romp):
    dx, dy = x / w - STOMP_UV[0], (1.0 - y / h) - STOMP_UV[1]
    if dx * dx + dy * dy >= STOMP_R * STOMP_R:
        return None
    ruis = 0.9 + 0.12 * ((x * 7919 + y * 104729) % 97) / 97.0
    return tuple(int(c * 0.92 * ruis) for c in romp)


def maak(naam, romp, punt, vlekken):
    from PIL import Image, ImageFilter                              # hier: Unreal-Python leest alleen VACHTEN (geen PIL)
    src = Image.open(DIR / "T_Paard_Huid.png").convert("RGB")
    w, h = src.size
    px = src.load()
    out = Image.new("RGB", (w, h))
    op = out.load()
    dapple = None
    if vlekken:                                                     # appelschimmel: ronde lichte vlekken met donkere randen
        rnd = random.Random(3)
        dapple = Image.new("L", (w // 8, h // 8), 128)
        dp = dapple.load()
        for _ in range(int(w * h / 2500)):
            cx, cy, r = rnd.randrange(w // 8), rnd.randrange(h // 8), rnd.uniform(1.5, 3.5)
            for y in range(int(cy - r - 1), int(cy + r + 2)):
                for x in range(int(cx - r - 1), int(cx + r + 2)):
                    if 0 <= x < w // 8 and 0 <= y < h // 8:
                        d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5 / r
                        if d < 1.3:
                            dp[x, y] = max(0, min(255, dp[x, y] + int(40 if d < 0.8 else -35)))
        dapple = dapple.resize((w, h), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2))
        dap = dapple.load()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if naam == "Ezel":                                      # v14: donkere vlek op het staartstompje weg
                c2 = _stomp(x, y, w, h, romp)
                if c2:
                    op[x, y] = c2
                    continue
            L = lum(r, g, b)
            if L < 1:
                op[x, y] = (0, 0, 0)
                continue
            _, s, _ = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if s < 0.22 and L > 25:                                 # hoef / oogwit: houden
                op[x, y] = (r, g, b)
                continue
            d = min(1.0, max(0.0, (L_ROMP * 0.8 - L) / (L_ROMP * 0.8 - L_PUNT)))
            ref = L_ROMP + (L_PUNT - L_ROMP) * d
            shade = L / ref
            if dapple is not None:
                shade *= 0.85 + 0.3 * dap[x, y] / 255.0 * (1.0 - d)
            col = [(romp[i] + (punt[i] - romp[i]) * d) * shade for i in range(3)]
            op[x, y] = tuple(max(0, min(255, int(c))) for c in col)
    out.save(DIR / f"T_Paard_Huid_{naam}.png")
    print(f"[EW] vacht {naam}: klaar")


if __name__ == "__main__":
    import sys
    for naam, (romp, punt, _, vlek) in VACHTEN.items():
        if len(sys.argv) == 1 or naam in sys.argv[1:]:
            maak(naam, romp, punt, vlek)
