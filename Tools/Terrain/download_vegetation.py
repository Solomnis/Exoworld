"""
Downloadt CC0-begroeiing van Poly Haven (https://polyhaven.com/license) als glTF met 2K-texturen.

Alleen soorten die op de Veluwerand/IJsselkant van 1535 passen (geen dennen: die zijn op de Veluwe grotendeels later
aangeplant, referentieboek §5). Bomen en hagen (eik, beuk, berk, meidoorn, hazelaar) zitten niet in Poly Haven: die komen
uit de Procedural Vegetation Editor of Megascans (zie roadmap).

Uitvoer: Art/Vegetation/PolyHaven/<id>/<id>.gltf (+ .bin + textures)  +  sources.json   (niet in git; opnieuw te maken)
Gebruik:  python download_vegetation.py [--res 2k]
"""
import json
import sys
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Art/Vegetation/PolyHaven"
API = "https://api.polyhaven.com"
HEADERS = {"User-Agent": "Exoworld-vegetation/1.0"}

# id -> (rol in de PCG-regels, Nederlandse naam)
ASSETS = {
    "grass_medium_01": ("gras", "gras (pol)"),
    "grass_medium_02": ("gras", "gras (hoog)"),
    "nettle_plant": ("rommel", "brandnetel (rond huizen, mesthopen)"),
    "weed_plant_02": ("rommel", "onkruid"),
    "dandelion_01": ("bloemen", "paardenbloem"),
    "celandine_01": ("bloemen", "speenkruid (bosrand, voorjaar)"),
    "fern_02": ("bosrand", "varen"),
    "moss_01": ("bosrand", "mos"),
    "shrub_02": ("haag", "struik"),
    "shrub_03": ("haag", "struik (klein)"),
    "shrub_04": ("haag", "struik (breed)"),
    "dead_tree_trunk": ("bosrand", "omgevallen stam"),
    "tree_stump_01": ("bosrand", "stronk"),
    "tree_stump_02": ("bosrand", "stronk"),
    "dry_branches_medium_01": ("bosrand", "dood hout"),
    "root_cluster_01": ("bosrand", "wortels"),
    "rock_moss_set_01": ("keien", "veldkeien met mos"),
    "stone_01": ("keien", "veldkei"),
}


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=60) as r:
        return json.load(r)


def download(url, dest):
    if dest.exists() and dest.stat().st_size > 0:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=300) as r:
        dest.write_bytes(r.read())


def make_arm(tex, aid, res):
    """Sommige sets hebben alleen een ruwheidskaart: maak dan zelf een ARM (AO = 1, ruwheid, metaal = 0)."""
    arm = tex / f"{aid}_arm_{res}.jpg"
    rough = tex / f"{aid}_rough_{res}.jpg"
    if arm.exists() or not rough.exists():
        return
    from PIL import Image
    r = Image.open(rough).convert("L")
    Image.merge("RGB", (Image.new("L", r.size, 255), r, Image.new("L", r.size, 0))).save(arm, quality=95)


def main():
    res = sys.argv[sys.argv.index("--res") + 1] if "--res" in sys.argv else "2k"
    sources = {}
    for aid, (role, name) in ASSETS.items():
        files = get_json(f"{API}/files/{aid}")
        g = files["gltf"].get(res) or files["gltf"][sorted(files["gltf"])[0]]
        entry = g["gltf"]
        folder = OUT / aid
        download(entry["url"], folder / f"{aid}.gltf")
        for rel, inc in entry.get("include", {}).items():
            download(inc["url"], folder / rel)
        make_arm(folder / "textures", aid, res)
        info = get_json(f"{API}/info/{aid}")
        sources[aid] = {"role": role, "name": name, "authors": list(info.get("authors", {})), "license": "CC0",
                        "polycount": info.get("polycount"), "url": f"https://polyhaven.com/a/{aid}"}
        print(f"{aid}: {role}, {info.get('polycount')} polygonen")
    (OUT / "sources.json").write_text(json.dumps(sources, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
