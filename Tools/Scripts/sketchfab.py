"""Sketchfab: zoeken en downloaden van modellen als BASIS voor eigen assets (2026-12-08).

  python Tools/Scripts/sketchfab.py zoek kerk klokkentouw [--alle] [--max 15]
  python Tools/Scripts/sketchfab.py info <uid>
  python Tools/Scripts/sketchfab.py haal <uid>                  (token nodig, zie onder)

Werkwijze: docs/werkwijze/MODELLEN_ALS_BASIS.md. Een model is nooit het eindresultaat: het gaat naar Blender
(Tools/Blender/basis_import.py) en wordt daar omgebouwd tot een eigen asset met een generator in Tools/Blender.

Licentie: alleen modellen waarvan je een AFGELEIDE mag maken voor een spel dat misschien verkocht wordt.
  - goed:     cc0 (geen naam nodig), by (naam van de maker vermelden)
  - let op:   by-sa (onze aangepaste versie van dat model moet dezelfde licentie houden) -> alleen met --alle zichtbaar
  - nooit:    by-nd / by-nc-nd (niet aanpassen), by-nc / by-nc-sa (niet commercieel), ed (alleen redactioneel)
Zoeken zonder --alle toont alleen 'goed'. 'haal' weigert alles behalve goed en by-sa.

Token (alleen voor 'haal'): sketchfab.com -> Settings -> Password & API -> API token. Zet hem in
C:/Users/<naam>/Exoworld_geheim/sketchfab_token.txt (alleen het token; buiten OneDrive en de repo) of in de
omgevingsvariabele SKETCHFAB_TOKEN. Nooit in een bestand in de repo.

Downloads: Art/Reference/Basis/Sketchfab/<naam>_<uid>/ (staat niet in git) met bron.json; elke download komt ook in
het register in docs/ASSETS.md (sectie "Basismodellen").
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Art/Reference/Basis/Sketchfab"
REGISTER = ROOT / "docs/ASSETS.md"
API = "https://api.sketchfab.com/v3"
TOKEN_FILE = Path.home() / "Exoworld_geheim" / "sketchfab_token.txt"     # buiten OneDrive en git
GOED, LET_OP = {"cc0", "by"}, {"by-sa"}
sys.stdout.reconfigure(encoding="utf-8")


def get(url, token=None):
    req = urllib.request.Request(url, headers={"User-Agent": "exoworld-tools"})
    if token:
        req.add_header("Authorization", f"Token {token}")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


_SLUGS = {}


def lic(m):
    """(slug, label); zoekresultaten geven alleen uid + label, dus de slug via /licenses (één keer opgehaald)."""
    l = m.get("license") or {}
    slug = l.get("slug")
    if not slug and l.get("uid"):
        if not _SLUGS:
            _SLUGS.update({x["uri"].rstrip("/").split("/")[-1]: x["slug"] for x in get(f"{API}/licenses")["results"]})
        slug = _SLUGS.get(l["uid"])
    return (slug or "?"), (l.get("label") or "?")


def oordeel(slug):
    return "goed" if slug in GOED else "let op" if slug in LET_OP else "nee"


def zoek(woorden, alle, maxn):
    q = urllib.parse.urlencode({"type": "models", "q": " ".join(woorden), "downloadable": "true", "count": 24})
    url, n = f"{API}/search?{q}", 0
    while url and n < maxn:
        d = get(url)
        for m in d.get("results", []):
            slug, label = lic(m)
            if not alle and oordeel(slug) != "goed":
                continue
            n += 1
            print(f"{m['uid']}  [{oordeel(slug)}: {label}]  {m['name']}  — {m['user']['username']}, "
                  f"{m.get('faceCount') or '?'} vlakken\n      {m['viewerUrl']}")
            if n >= maxn:
                break
        url = d.get("next")
    if not n:
        print("niets gevonden (probeer --alle of andere woorden)")


def info(uid):
    m = get(f"{API}/models/{uid}")
    slug, label = lic(m)
    print(json.dumps({"naam": m["name"], "maker": m["user"]["username"], "licentie": label, "oordeel": oordeel(slug),
                      "vlakken": m.get("faceCount"), "url": m["viewerUrl"], "downloadbaar": m.get("isDownloadable")},
                     ensure_ascii=False, indent=1))
    return m


def haal(uid):
    token = os.environ.get("SKETCHFAB_TOKEN")
    if not token and TOKEN_FILE.exists():
        token = TOKEN_FILE.read_text(encoding="utf-8").strip()
    if not token:
        sys.exit("SKETCHFAB_TOKEN ontbreekt (zie de uitleg bovenin dit script)")
    m = info(uid)
    slug, label = lic(m)
    if oordeel(slug) == "nee":
        sys.exit(f"licentie '{label}' staat aanpassen of verkopen niet toe: niet gedownload")
    links = get(f"{API}/models/{uid}/download", token)
    kies = links.get("glb") or links.get("gltf")
    if not kies:
        sys.exit(f"geen glb/gltf beschikbaar: {list(links)}")
    naam = re.sub(r"[^A-Za-z0-9]+", "_", m["name"]).strip("_")[:40]
    doel = OUT / f"{naam}_{uid[:8]}"
    doel.mkdir(parents=True, exist_ok=True)
    bestand = doel / ("model.glb" if "glb" in links else "model.zip")
    urllib.request.urlretrieve(kies["url"], bestand)
    if bestand.suffix == ".zip":
        with zipfile.ZipFile(bestand) as z:
            z.extractall(doel)
    bron = {"bron": "Sketchfab", "uid": uid, "naam": m["name"], "maker": m["user"]["username"],
            "maker_url": m["user"].get("profileUrl"), "licentie": label, "licentie_slug": slug, "url": m["viewerUrl"],
            "gedownload": date.today().isoformat()}
    (doel / "bron.json").write_text(json.dumps(bron, ensure_ascii=False, indent=1), encoding="utf-8")
    registreer(bron, doel)
    print(f"gedownload: {doel} ({bestand.stat().st_size // 1024} kB)")


def registreer(b, doel):
    s = REGISTER.read_text(encoding="utf-8")
    kop = "## Basismodellen (Sketchfab / Fab)"
    if kop not in s:
        s = s.rstrip("\n") + f"""

{kop}

Gedownload als basis om om te bouwen tot eigen assets (`docs/werkwijze/MODELLEN_ALS_BASIS.md`). Bestanden staan niet
in git (`Art/Reference/Basis/`). Naamsvermelding (CC BY) komt in de aftiteling.

| Model | Maker | Licentie | Bron | Map | Gebruikt voor |
|---|---|---|---|---|---|
"""
    rij = (f"| {b['naam']} | {b['maker']} | {b['licentie']} | {b['url']} | `{doel.relative_to(ROOT).as_posix()}` | "
           f"(invullen) |\n")
    if b["url"] not in s:
        s = s.rstrip("\n") + "\n" + rij
    REGISTER.write_text(s, encoding="utf-8")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("zoek", "info", "haal"):
        sys.exit(__doc__)
    if a[0] == "zoek":
        mx = int(a[a.index("--max") + 1]) if "--max" in a else 15
        woorden = [w for i, w in enumerate(a[1:], 1) if not w.startswith("--") and a[i - 1] != "--max"]
        zoek(woorden, "--alle" in a, mx)
    elif a[0] == "info":
        info(a[1])
    else:
        haal(a[1])
