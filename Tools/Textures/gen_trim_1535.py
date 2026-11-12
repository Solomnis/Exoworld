"""Maakt met ImageMagick de v3-texturen voor de huizen (roadmap fase 2, "Alle modellen v3", werkwijze stap 4):

  Eikenbalk  uit de fotoscan old_planks_02 (rol Eiken): de plankennaden eruit. De scan heeft 7 staande planken van
             ~29 cm; een balk van 20 cm kreeg daardoor naden dwars door het hout. Hier worden 4 naadvrije plankstroken
             uitgesneden en elk met zijn spiegelbeeld naast elkaar gezet (4 paren van 512 px = 0,5 m bij tegel 2 m).
             De generator (hattem_houses.py, Part.timber) legt de UV van een balk binnen één paar, met V langs de balk:
             nerf in de lengterichting, geen naad. Gespiegelde stroken van de normal map krijgen een omgedraaid rood kanaal.
  Kalk       witgekalkt leem voor de vakken van vakwerk: fotoscan white_rough_plaster, warm gebroken wit, met zachte
             vochtvlekken en verticale regenstrepen (ruis, naadloos door -virtual-pixel tile) en, sinds v3 ronde 3,
             krimpscheuren: een naadloos netwerk (Voronoi-randen met numpy/scipy, vervormd met ruis), alleen in vlekken
             zichtbaar; ImageMagick legt het donker over de kleur en als groef in de hoogte- en AO-kaart.

Uitvoer: Art/Textures/Shared/Bouw/eikenbalk/eikenbalk_<diff|nor_dx|arm|disp>_2k.jpg, .../kalk/kalk_<...>_2k.jpg en de
rollen 'Eikenbalk' en 'Kalk' in Art/Textures/Shared/Bouw/sources.json (setup_building_materials.py en
Tools/Blender/lookdev_houses.py lezen die).

Gebruik:  python Tools/Textures/gen_trim_1535.py        (vereist `magick` in PATH; eerst download_building_textures.py)
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BOUW = REPO / "Art/Textures/Shared/Bouw"
MAPS = ("diff", "nor_dx", "arm", "disp")
# naadvrije stroken in old_planks_02 (2048 px): x-begin van 4 stroken van 240 px, gemeten tussen de plankennaden
# (naden op x = 20, 320, 627, 927, 1216, 1510, 1792)
PLANK_ID = "old_planks_02"
STRIPS = (355, 655, 952, 1243)
STRIP_W = 240
PAIR_UV = 0.25                      # breedte van één paar (strook + spiegelbeeld) in UV; hattem_houses.py gebruikt dit


def magick(*args):
    r = subprocess.run(["magick", *[str(a) for a in args]], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"magick mislukt: {' '.join(str(a) for a in args)}\n{r.stderr}")
    return r.stdout


def eikenbalk():
    src = BOUW / PLANK_ID
    out = BOUW / "eikenbalk"
    out.mkdir(exist_ok=True)
    for m in MAPS:
        args = []
        for x in STRIPS:
            crop = ["(", src / f"{PLANK_ID}_{m}_2k.jpg", "-crop", f"{STRIP_W}x2048+{x}+0", "+repage", "-resize", "256x2048!"]
            args += crop + [")"]
            args += crop + ["-flop"] + (["-channel", "R", "-negate", "+channel"] if m == "nor_dx" else []) + [")"]
        magick(*args, "+append", "-quality", "94", out / f"eikenbalk_{m}_2k.jpg")
    return {"id": "eikenbalk", "name": "Eiken balk (naadvrij, uit Old Planks 02)", "size_m": 2.0, "resolution": "2k",
            "authors": ["Rob Tuytel"], "license": "CC0 (Poly Haven), bewerkt met Tools/Textures/gen_trim_1535.py",
            "url": "https://polyhaven.com/a/old_planks_02", "pair_uv": PAIR_UV,
            "use": "MI_Eikenbalk: balken, stijlen, regels (nerf in de lengte, V langs de balk)"}


def crack_mask(path, size=2048, cells=34, seed=1535):
    """Naadloos scheurenmasker (wit = scheur): randen van Voronoi-cellen van ~35 cm, grillig door ruis, in vlekken."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed)

    def noise(sigma):
        n = ndimage.gaussian_filter(rng.standard_normal((size, size)), sigma, mode="wrap")
        return n / np.abs(n).max()
    pts = rng.random((cells, 2)) * size
    tiles = np.concatenate([pts + np.array((dx, dy)) * size for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    xx = xx + 26 * noise(24) + 5 * noise(3)                       # grillige lijnen: coördinaten vervormen
    yy = yy + 26 * noise(24) + 5 * noise(3)
    d, _ = cKDTree(tiles).query(np.stack([xx.ravel(), yy.ravel()], 1), k=2)
    edge = (d[:, 1] - d[:, 0]).reshape(size, size)               # 0 op een celrand
    width = 1.6 + 1.6 * (0.5 + 0.5 * noise(40))                  # 2-3 px = 2-3 mm bij een tegel van 2 m
    line = np.clip(1.0 - edge / width, 0.0, 1.0)
    patch = np.clip((noise(110) + 0.15) * 3.0, 0.0, 1.0)         # scheuren alleen in vlekken (~55% van het vlak)
    Image.fromarray((line * patch * 255).astype(np.uint8)).save(path)


def kalk():
    pid = "white_rough_plaster"
    src = BOUW / pid
    out = BOUW / "kalk"
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        # zachte vochtvlekken (naadloos): ruis -> sterk vervaagd met tegel-randen
        magick("-size", "256x256", "xc:gray50", "-seed", "1535", "+noise", "Random", "-colorspace", "Gray",
               "-virtual-pixel", "tile", "-blur", "0x14", "-auto-level", "-resize", "2048x2048", tmp / "vlek.png")
        # regenstrepen: smalle ruisband, verticaal uitgerekt
        magick("-size", "2048x24", "xc:gray50", "-seed", "77", "+noise", "Random", "-colorspace", "Gray",
               "-virtual-pixel", "tile", "-blur", "3x6", "-auto-level", "-resize", "2048x2048!",
               "-virtual-pixel", "tile", "-blur", "0x30", "-level", "35%,95%", tmp / "streep.png")
        # masker 0..1: waar de kalk vuil/dun is
        magick(tmp / "vlek.png", tmp / "streep.png", "-compose", "Multiply", "-composite", "-auto-level",
               "-level", "20%,100%", tmp / "vuil.png")
        # kleur: scan -> gebroken wit (iets warm), daarna op de vuile plekken naar grijsbruin leem
        magick(src / f"{pid}_diff_2k.jpg", "-modulate", "100,55,100", "-fill", "#e9e2cf", "-colorize", "38",
               "(", "+clone", "-fill", "#8d7a5e", "-colorize", "45", ")", "(", tmp / "vuil.png", "-negate", "-level", "55%,100%", ")",
               "-compose", "Over", "-composite", tmp / "kleur.png")
        # krimpscheuren: donkere leemkleur in de scheur, groef in hoogte en AO (rood kanaal van ARM)
        crack_mask(tmp / "scheur.png")
        magick(tmp / "kleur.png", "(", "+clone", "-fill", "#4b3d2c", "-colorize", "100", ")", tmp / "scheur.png",
               "-compose", "Over", "-composite", "-quality", "94", out / "kalk_diff_2k.jpg")
        magick(src / f"{pid}_nor_dx_2k.jpg", "-quality", "94", out / "kalk_nor_dx_2k.jpg")
        magick(src / f"{pid}_arm_2k.jpg", "(", tmp / "scheur.png", "-negate", "-level", "0%,100%,0.6", ")", "-channel", "R",
               "-compose", "Multiply", "-composite", "+channel", "-quality", "94", out / "kalk_arm_2k.jpg")
        magick(src / f"{pid}_disp_2k.jpg", "(", tmp / "scheur.png", "-negate", ")", "-compose", "Multiply", "-composite",
               "-quality", "94", out / "kalk_disp_2k.jpg")
    return {"id": "kalk", "name": "Witgekalkt leem (uit White Rough Plaster)", "size_m": 2.0, "resolution": "2k",
            "authors": ["Poly Haven"], "license": "CC0 (Poly Haven), bewerkt met Tools/Textures/gen_trim_1535.py",
            "url": f"https://polyhaven.com/a/{pid}", "use": "MI_Kalk: gekalkte lemen vakken in vakwerk"}


def main():
    src_file = BOUW / "sources.json"
    sources = json.loads(src_file.read_text(encoding="utf-8")) if src_file.exists() else {}
    if sources.get("Eiken", {}).get("id") != PLANK_ID:
        sys.exit(f"rol Eiken is niet {PLANK_ID}: de strookposities (STRIPS) kloppen dan niet; opnieuw meten")
    sources["Eikenbalk"] = eikenbalk()
    sources["Kalk"] = kalk()
    src_file.write_text(json.dumps(sources, indent=2, ensure_ascii=False), encoding="utf-8")
    for role in ("Eikenbalk", "Kalk"):
        d = BOUW / sources[role]["id"]
        print(role, magick("identify", "-format", "%f %wx%h %z-bit %[colorspace]\\n", *sorted(d.glob("*.jpg"))).strip().replace("\n", " | "))


if __name__ == "__main__":
    main()
