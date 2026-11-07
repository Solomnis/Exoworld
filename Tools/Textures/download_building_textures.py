"""
Downloadt de fotoscan-texturen voor de gebouwen (1535) van Poly Haven (CC0, https://polyhaven.com/license).

Gebouwen realistischer v2 (roadmap fase 2, 2026-11-07). Per texture: kleur (diff), normal in DirectX-vorm (nor_dx),
ARM (AO/ruwheid/metaal) en hoogte (disp), 2K JPG (VRAM-budget: zie docs; 2K is genoeg voor gevels op loopafstand).
Uitvoer: Art/Textures/Shared/Bouw/<id>/<id>_<map>_2k.jpg  +  Art/Textures/Shared/Bouw/sources.json
         (per rol: id, naam, maat van één tegel in m, auteurs, licentie, url, gemiddelde lineaire kleur, gebruik).

Rollen (sleutels in sources.json; setup_building_materials.py leest ze):
  Eiken          old_planks_02          verweerd, grijsbruin eiken (balken, planken, luiken, deuren)
  Leem           clay_plaster           lemen vakken in vakwerk / leemwand (los hoes, achtergevels)
  Riet           riet_01                oud, grijs verweerd riet (Rob Tuytel, NL); stengels van nok naar goot
  Pannen         roof_09                oude gebakken pannen in rijen (rood-bruin, verweerd)
  Leien          roof_slates_02         oude, ongelijke leien (kerk, rijkere huizen)
  Zandsteen      worn_rock_natural_01   egale geel-beige natuursteen zonder voegen (Bentheimer-achtig; dorpels, lijsten)
  BaksteenDetail medieval_red_brick     handgevormde oude baksteen met kalkvoeg: ALLEEN als donor van steenoppervlak
                                        (korrel, putjes, ruwheid). Het verband (staand verband!) en de maat komen uit
                                        Tools/Textures/gen_materials_1535.py; de fotoscan heeft zelf een ander verband.

Gebruik:  python Tools/Textures/download_building_textures.py [--force]
Daarna:   python Tools/Textures/gen_materials_1535.py Baksteen_Klein Baksteen_Groot   (fotoscan-detail in het verband)
          en in de editor setup_building_materials.py.
"""
import json
import sys
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Art/Textures/Shared/Bouw"
API = "https://api.polyhaven.com"
HEADERS = {"User-Agent": "Exoworld-bouw/1.0"}
RES = "2k"

# rol -> (Poly Haven-id, gebruik)
ROLES = {
    "Eiken": ("old_planks_02", "MI_Eiken: balken, planken, luiken, deuren (verweerd eiken)"),
    "Leem": ("clay_plaster", "MI_Leem: lemen vakken in vakwerk, leemwanden"),
    "Riet": ("riet_01", "MI_Riet: rieten daken (oud, grijs verweerd)"),
    "Pannen": ("roof_09", "MI_Pannen: gebakken pannen (oud, rood-bruin)"),
    "Leien": ("roof_slates_02", "MI_Leien: leien daken (kerk, rijke huizen)"),
    "Zandsteen": ("worn_rock_natural_01", "MI_Zandsteen: Bentheimer dorpels, lijsten, omlijstingen"),
    "BaksteenDetail": ("medieval_red_brick", "donor steenoppervlak voor MI_Baksteen_* (gen_materials_1535.py)"),
}
MAPS = {"Diffuse": "diff", "nor_dx": "nor_dx", "arm": "arm", "Displacement": "disp"}


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=60) as r:
        return json.load(r)


def average_linear(path):
    """Gemiddelde lineaire kleur (voor tinten/kleurcontrole)."""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(path).convert("RGB").resize((256, 256))) / 255.0
    return [round(float(x), 4) for x in (a ** 2.2).reshape(-1, 3).mean(0)]


def main():
    force = "--force" in sys.argv
    OUT.mkdir(parents=True, exist_ok=True)
    src_file = OUT / "sources.json"
    sources = json.loads(src_file.read_text(encoding="utf-8")) if src_file.exists() else {}
    for role, (asset, use) in ROLES.items():
        files = get_json(f"{API}/files/{asset}")
        info = get_json(f"{API}/info/{asset}")
        folder = OUT / asset
        folder.mkdir(exist_ok=True)
        for key, short in MAPS.items():
            url = files[key][RES]["jpg"]["url"]
            target = folder / f"{asset}_{short}_{RES}.jpg"
            if force or not target.exists():
                with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=180) as r:
                    target.write_bytes(r.read())
                print(f"  {target.name}")
        dims_mm = info.get("dimensions") or [2000, 2000]
        sources[role] = {"id": asset, "name": info.get("name"), "size_m": round(dims_mm[0] / 1000.0, 2),
                         "resolution": RES, "authors": list((info.get("authors") or {}).keys()),
                         "license": "CC0 (Poly Haven)", "url": f"https://polyhaven.com/a/{asset}", "use": use,
                         "avg_lin": average_linear(folder / f"{asset}_diff_{RES}.jpg")}
        print(f"{role}: {asset} ({sources[role]['size_m']} m)")
    src_file.write_text(json.dumps(sources, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"bronnen: {src_file}")


if __name__ == "__main__":
    main()
