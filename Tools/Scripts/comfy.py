"""Beelden maken met ComfyUI (lokaal, SDXL) voor iconen, conceptschetsen en texturen (2026-12-08).

  python Tools/Scripts/comfy.py start                                  (server starten, wacht tot hij klaar is)
  python Tools/Scripts/comfy.py maak "worn persian kilim, top view" [--n 4] [--b 1024 --h 1024] [--tegel]
                                     [--neg "..."] [--stappen 30] [--seed 123] [--naam kelim]
  python Tools/Scripts/comfy.py stop

Installatie: E:/ComfyUI_windows_portable (ComfyUI v0.47, portable NVIDIA), model SDXL base 1.0 (licentie
CreativeML Open RAIL++-M: commercieel gebruik mag). Uitvoer: Art/Reference/AI/<naam>_<nr>.png (niet in git) met een
.json ernaast (prompt, seed, model) zodat elk beeld opnieuw te maken is.

--tegel maakt het beeld naadloos herhaalbaar (randen in elkaar overvloeien), voor texturen.

Regels (docs/werkwijze/AI_BEELDEN.md): AI-beelden zijn hulpmiddel (schets, icoon, textuurbasis), nooit een historische
bron of moodboardreferentie; de regisseur meet tegen echte foto's. Unreal en ComfyUI delen 8 GB videogeheugen: liefst
niet tegelijk zwaar gebruiken.
"""
import json
import random
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMFY = Path("E:/ComfyUI_windows_portable")
URL = "http://127.0.0.1:8188"
OUT = ROOT / "Art/Reference/AI"
MODEL = "sd_xl_base_1.0.safetensors"
NEG = "text, watermark, signature, logo, blurry, lowres, deformed, modern objects, plastic"
sys.stdout.reconfigure(encoding="utf-8")


def call(path, data=None):
    req = urllib.request.Request(URL + path, data=json.dumps(data).encode() if data is not None else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def draait():
    try:
        call("/system_stats")
        return True
    except Exception:  # noqa: BLE001
        return False


def start():
    if draait():
        print("ComfyUI draait al op", URL)
        return
    py = COMFY / "python_embeded/python.exe"
    log = open(COMFY / "exoworld_server.log", "w", encoding="utf-8")
    subprocess.Popen([str(py), "-s", "ComfyUI/main.py", "--windows-standalone-build", "--listen", "127.0.0.1",
                      "--port", "8188", "--disable-auto-launch"], cwd=COMFY, stdout=log, stderr=subprocess.STDOUT,
                     creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS)
    for _ in range(120):
        time.sleep(2)
        if draait():
            print("ComfyUI klaar op", URL)
            return
    sys.exit(f"ComfyUI start niet; zie {COMFY / 'exoworld_server.log'}")


def stop():
    if not draait():
        print("ComfyUI draait niet")
        return
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
                    "? { $_.CommandLine -like '*ComfyUI*main.py*' } | % { Stop-Process -Id $_.ProcessId }"])
    print("ComfyUI gestopt")


def workflow(prompt, neg, w, h, n, stappen, seed):
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": MODEL}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["1", 1]}},
        "4": {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": n}},
        "5": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0],
                                                   "latent_image": ["4", 0], "seed": seed, "steps": stappen, "cfg": 6.5,
                                                   "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": 1.0}},
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage", "inputs": {"images": ["6", 0], "filename_prefix": "exoworld"}},
    }


def tegel(pad):
    """Naadloos maken. Elke rondom-verschoven versie van het beeld sluit aan de buitenrand naadloos aan; alleen de
    oude randen worden naden in het midden. A = half verschoven (naden op 1/2), B = kwart verschoven (naden op 1/4):
    rond de naden van A wordt B getoond. Alleen waar de naden kruisen (2 kleine plekken) kan nog iets te zien zijn."""
    from PIL import Image, ImageChops, ImageFilter
    im = Image.open(pad).convert("RGB")
    w, h = im.size
    a = ImageChops.offset(im, w // 2, h // 2)
    b = ImageChops.offset(im, w // 4, h // 4)
    masker = Image.new("L", (w, h), 0)
    px = masker.load()
    breed = 0.12 * w
    for y in range(h):
        for x in range(w):
            d = min(abs(x - w / 2), abs(y - h / 2))
            px[x, y] = int(255 * max(0.0, 1.0 - d / breed))
    masker = masker.filter(ImageFilter.GaussianBlur(w * 0.01))
    Image.composite(b, a, masker).save(pad)


def maak(prompt, n=4, w=1024, h=1024, neg=NEG, stappen=30, seed=None, naam=None, naadloos=False):
    if not draait():
        start()
    seed = random.randrange(2**31) if seed is None else seed
    pid = json.loads(call("/prompt", {"prompt": workflow(prompt, neg, w, h, n, stappen, seed)}))["prompt_id"]
    t0 = time.time()
    while True:
        time.sleep(2)
        hist = json.loads(call(f"/history/{pid}"))
        if pid in hist:
            break
        if time.time() - t0 > 1800:
            sys.exit("na 30 minuten nog niet klaar")
    imgs = [i for o in hist[pid]["outputs"].values() for i in o.get("images", [])]
    OUT.mkdir(parents=True, exist_ok=True)
    naam = naam or "".join(c if c.isalnum() else "_" for c in prompt[:30]).strip("_")
    gemaakt = []
    for k, i in enumerate(imgs):
        q = urllib.parse.urlencode({"filename": i["filename"], "subfolder": i["subfolder"], "type": i["type"]})
        nr = 1
        while (OUT / f"{naam}_{nr:02d}.png").exists():
            nr += 1
        doel = OUT / f"{naam}_{nr:02d}.png"
        doel.write_bytes(call(f"/view?{q}"))
        if naadloos:
            tegel(doel)
        meta = {"prompt": prompt, "neg": neg, "seed": seed, "batch_index": k, "stappen": stappen, "maat": [w, h],
                "model": MODEL, "naadloos": naadloos, "gemaakt": time.strftime("%Y-%m-%d %H:%M")}
        doel.with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
        gemaakt.append(doel)
    print(f"{len(gemaakt)} beelden in {time.time() - t0:.0f} s (seed {seed}):")
    for d in gemaakt:
        print("  ", d)
    return gemaakt


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("start", "stop", "maak"):
        sys.exit(__doc__)
    if a[0] == "start":
        start()
    elif a[0] == "stop":
        stop()
    else:
        opt = lambda k, d, f=str: f(a[a.index(k) + 1]) if k in a else d  # noqa: E731
        maak(a[1], n=opt("--n", 4, int), w=opt("--b", 1024, int), h=opt("--h", 1024, int), neg=opt("--neg", NEG),
             stappen=opt("--stappen", 30, int), seed=opt("--seed", None, int), naam=opt("--naam", None),
             naadloos="--tegel" in a)
