"""Freesound: geluiden zoeken en downloaden als BASIS voor eigen geluid (2026-12-08).

  python Tools/Scripts/freesound.py zoek church bell [--alle] [--max 15] [--kort 10]   (--kort: max seconden)
  python Tools/Scripts/freesound.py info <id>
  python Tools/Scripts/freesound.py haal <id>

Sleutel: freesound.org -> inloggen -> https://freesound.org/apiv2/apply -> "Client secret/Api key" kopiëren naar
C:/Users/<naam>/Exoworld_geheim/freesound_token.txt (alleen de sleutel; buiten OneDrive en de repo), of omgevingsvariabele
FREESOUND_TOKEN. Nooit in de repo.

Download: met alleen een API-sleutel geeft Freesound de 'preview' in hoge kwaliteit (ogg ~192 kbps), niet het
originele wav-bestand (dat vraagt een extra OAuth-login; later toevoegen als het nodig is). Komt in
Art/Reference/Geluid/Freesound/<id>_<naam>/ (niet in git) met bron.json, en in het register in docs/ASSETS.md.

Licentie (zelfde regels als docs/werkwijze/MODELLEN_ALS_BASIS.md):
  - goed: CC0, CC BY (naam van de maker in de aftiteling)
  - nee:  CC BY-NC (niet commercieel), Sampling+ (oude licentie, niet voor een spel)
Zoeken zonder --alle toont alleen 'goed'; 'haal' weigert de rest.
"""
import json
import os
import re
import ssl
import sys
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Art/Reference/Geluid/Freesound"
REGISTER = ROOT / "docs/ASSETS.md"
API = "https://freesound.org/apiv2"
TOKEN_FILE = Path.home() / "Exoworld_geheim" / "freesound_token.txt"
VELDEN = "id,name,username,license,duration,samplerate,channels,previews,url,tags,avg_rating,num_downloads"
sys.stdout.reconfigure(encoding="utf-8")
try:  # Windows-certificatenlijst gaf "certificate has expired" (oude Let's Encrypt-keten, 2026-12-08)
    import certifi
    CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    CTX = ssl.create_default_context()


def token():
    t = os.environ.get("FREESOUND_TOKEN") or (TOKEN_FILE.read_text(encoding="utf-8").strip() if TOKEN_FILE.exists() else "")
    if not t:
        sys.exit(f"geen Freesound-sleutel: zet hem in {TOKEN_FILE} (zie de uitleg bovenin dit script)")
    return t


def get(path, **params):
    params["token"] = token()
    req = urllib.request.Request(f"{API}{path}?{urllib.parse.urlencode(params)}", headers={"User-Agent": "exoworld-tools"})
    with urllib.request.urlopen(req, timeout=60, context=CTX) as r:
        return json.load(r)


def licentie(url):
    u = (url or "").lower()
    if "publicdomain/zero" in u:
        return "CC0", "goed"
    if "sampling" in u:
        return "Sampling+", "nee"
    if "by-nc" in u:
        return "CC BY-NC", "nee"
    if "/licenses/by/" in u:
        return "CC BY", "goed"
    return url or "?", "nee"


def zoek(woorden, alle, maxn, kort):
    filt = f"duration:[0 TO {kort}]" if kort else ""
    if not alle:
        filt = (filt + " " if filt else "") + 'license:("Creative Commons 0" OR "Attribution")'
    d = get("/search/text/", query=" ".join(woorden), fields=VELDEN, page_size=min(maxn, 150), filter=filt,
            sort="score")
    n = 0
    for s in d.get("results", []):
        lic, ok = licentie(s["license"])
        if not alle and ok != "goed":
            continue
        n += 1
        print(f"{s['id']}  [{ok}: {lic}]  {s['name']}  — {s['username']}, {s['duration']:.1f} s, "
              f"{s.get('num_downloads', '?')} downloads\n      {s['url']}")
    if not n:
        print("niets gevonden (probeer --alle of andere woorden)")


def info(sid):
    s = get(f"/sounds/{sid}/", fields=VELDEN)
    lic, ok = licentie(s["license"])
    print(json.dumps({"naam": s["name"], "maker": s["username"], "licentie": lic, "oordeel": ok,
                      "duur_s": s["duration"], "samplerate": s.get("samplerate"), "kanalen": s.get("channels"),
                      "tags": s.get("tags", [])[:10], "url": s["url"]}, ensure_ascii=False, indent=1))
    return s


def haal(sid):
    s = info(sid)
    lic, ok = licentie(s["license"])
    if ok != "goed":
        sys.exit(f"licentie '{lic}' mag niet in een spel dat misschien verkocht wordt: niet gedownload")
    naam = re.sub(r"[^A-Za-z0-9]+", "_", s["name"]).strip("_")[:40]
    doel = OUT / f"{sid}_{naam}"
    doel.mkdir(parents=True, exist_ok=True)
    url = s["previews"]["preview-hq-ogg"]
    bestand = doel / "geluid.ogg"
    req = urllib.request.Request(url, headers={"User-Agent": "exoworld-tools"})
    with urllib.request.urlopen(req, timeout=120, context=CTX) as r:
        bestand.write_bytes(r.read())
    bron = {"bron": "Freesound", "id": sid, "naam": s["name"], "maker": s["username"], "licentie": lic,
            "licentie_url": s["license"], "url": s["url"], "kwaliteit": "preview-hq-ogg", "duur_s": s["duration"],
            "gedownload": date.today().isoformat()}
    (doel / "bron.json").write_text(json.dumps(bron, ensure_ascii=False, indent=1), encoding="utf-8")
    registreer(bron, doel)
    print(f"gedownload: {bestand} ({bestand.stat().st_size // 1024} kB)")


def registreer(b, doel):
    s = REGISTER.read_text(encoding="utf-8")
    kop = "## Geluiden (Freesound)"
    if kop not in s:
        s = s.rstrip("\n") + f"""

{kop}

Gedownload als basis voor eigen geluid (bewerken, mengen, inkorten). Bestanden staan niet in git
(`Art/Reference/Geluid/`). Naamsvermelding (CC BY) komt in de aftiteling.

| Geluid | Maker | Licentie | Bron | Map | Gebruikt voor |
|---|---|---|---|---|---|
"""
    if b["url"] not in s:
        s = s.rstrip("\n") + (f"\n| {b['naam']} | {b['maker']} | {b['licentie']} | {b['url']} | "
                              f"`{doel.relative_to(ROOT).as_posix()}` | (invullen) |\n")
    REGISTER.write_text(s, encoding="utf-8")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("zoek", "info", "haal"):
        sys.exit(__doc__)
    if a[0] == "zoek":
        opt = lambda k, d: float(a[a.index(k) + 1]) if k in a else d  # noqa: E731
        skip = {a.index(k) + 1 for k in ("--max", "--kort") if k in a}
        woorden = [w for i, w in enumerate(a[1:], 1) if not w.startswith("--") and i not in skip]
        zoek(woorden, "--alle" in a, int(opt("--max", 15)), opt("--kort", None))
    elif a[0] == "info":
        info(a[1])
    else:
        haal(a[1])
