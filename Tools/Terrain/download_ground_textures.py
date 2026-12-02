"""
Downloadt de bodemtexturen voor het landschap van Poly Haven (CC0, https://polyhaven.com/license).

Per texture: kleur (diff), normal in DirectX-vorm (nor_dx), ARM (AO/ruwheid/metaal) en hoogte (disp), 2K JPG.
Uitvoer: Art/Textures/Shared/Landscape/<id>/  +  sources.json (maat in m, auteurs, licentie).

Gebruik:  python download_ground_textures.py [--bouw | --schors | --karavaan]
--karavaan (2026-12-02, roadmap 2.3): rots, droge grond en duinzand voor karavaanland -> Art/Textures/Shared/Landscape_Karavaan/
"""
import json
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Art/Textures/Shared/Landscape"
API = "https://api.polyhaven.com"
HEADERS = {"User-Agent": "Exoworld-terrain/1.0"}

# laag -> Poly Haven-id
LAYERS = {
    "Gras": "leafy_grass",
    "Modder": "mud_forest",          # was brown_mud_02: moderne schoenafdrukken (gebruiker 2026-11-06)
    "Zand": "sand_01",
    "Bosgrond": "forrest_ground_01",
    "Pad": "brown_mud_dry",
    "Akker": "forest_ground_06",     # losse donkere aarde: de enk (plaggenbodem), biodiversiteit 2026-11-07
}
# karavaanland, gebied 1 (roadmap 2.3): kloofwanden en steile hellingen, droge stenige grond, duinzand ❓ (eerst bekijken)
KARAVAAN = {
    "Rots": "marble_cliff_01",       # 2026-12-02: cliff_side was oranjerood; onderzoek: grijs-crème kalksteen
    "DrogeGrond": "dry_ground_rocks",
    "Duinzand": "gravelly_sand",      # aerial_sand had bandensporen (modern), forrest_sand_01 dennennaalden
}
# bouwmaterialen v1 (oud; --bouw roept nu Tools/Textures/download_building_textures.py aan)
BUILD = {
    "Eiken": "weathered_brown_planks",
    "Leem": "white_rough_plaster",
}
# schors voor de PVE-bomen (gebruik: --schors); berk wordt in Tools/Vegetation/make_leaves.py van sakura afgeleid
BARK = {
    "Eik": "jolcham_oak_bark_01",
    "Beuk": "japanese_hackberry_bark",
    "Hazelaar": "sakura_bark",
    "Meidoorn": "trident_maple_bark",
}
MAPS = {"Diffuse": "diff", "nor_dx": "nor_dx", "arm": "arm", "Displacement": "disp"}


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=60) as r:
        return json.load(r)


def average_linear(path):
    """Gemiddelde lineaire kleur (voor de overgang naar een egale kleur op afstand in het materiaal)."""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(path).convert("RGB").resize((256, 256))) / 255.0
    return [round(float(x), 4) for x in (a ** 2.2).reshape(-1, 3).mean(0)]


def main():
    import sys
    global OUT
    layers = LAYERS
    if "--bouw" in sys.argv:
        # sinds 2026-11-07 (gebouwen v2) doet Tools/Textures/download_building_textures.py dit, met meer rollen; hier niet
        # meer zelf schrijven, anders overschrijft deze kortere lijst Art/Textures/Shared/Bouw/sources.json
        import runpy
        runpy.run_path(str(REPO / "Tools/Textures/download_building_textures.py"), run_name="__main__")
        return
    if "--schors" in sys.argv:
        OUT, layers = REPO / "Art/Textures/Shared/Schors", BARK
    if "--karavaan" in sys.argv:
        OUT, layers = REPO / "Art/Textures/Shared/Landscape_Karavaan", KARAVAAN
    OUT.mkdir(parents=True, exist_ok=True)
    sources = {}
    for layer, asset in layers.items():
        files = get_json(f"{API}/files/{asset}")
        info = get_json(f"{API}/info/{asset}")
        folder = OUT / asset
        folder.mkdir(exist_ok=True)
        for key, short in MAPS.items():
            url = files[key]["2k"]["jpg"]["url"]
            target = folder / f"{asset}_{short}_2k.jpg"
            if not target.exists():
                with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=120) as r:
                    target.write_bytes(r.read())
                print(f"  {target.name}")
        dims_mm = info.get("dimensions") or [2000, 2000]
        sources[layer] = {"id": asset, "name": info.get("name"), "size_m": round(dims_mm[0] / 1000.0, 2),
                          "authors": list((info.get("authors") or {}).keys()), "license": "CC0 (Poly Haven)",
                          "url": f"https://polyhaven.com/a/{asset}",
                          "avg_lin": average_linear(folder / f"{asset}_diff_2k.jpg")}
        print(f"{layer}: {asset} ({sources[layer]['size_m']} m)")
    (OUT / "sources.json").write_text(json.dumps(sources, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
