"""Vaste rondgang op spelerhoogte (2026-11-27, afspraak "hoe voorkomen we gemiste fouten" punt 2).

~35 vaste punten (poorten binnen/buiten, muur, markt, kerk, kasteel, kerkhof, huizen van binnen, herberg, smidse,
boerderijen, IJssel, veld), camera op ooghoogte (1,65 m boven de grond), screenshots op volle resolutie met
ew.ShotLoaded (wacht op World Partition). Voor/na vergelijken: de punten liggen vast (afgeleid uit de kaartdata).

Gebruik (repo-map, editor dicht):
  python Tools/Unreal/tour.py make  [--time 11]       -> Saved/Tour/tour_cmds.txt + tour_points.json
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/pie_test.py --map /Game/Exoworld/Maps/Era1500/L_Hattem_1535
      --seconds <zie make> --atfile <repo>/Saved/Tour/tour_cmds.txt" (absoluut pad: de editor draait in een andere map)
  python Tools/Unreal/tour.py collect [label]       -> Saved/Tour/<datum>_<label>/NN_naam.png + docs/tour/<datum>_<label>.jpg
"""
import datetime
import glob
import json
import math
import os
import shutil
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
T = REPO / "Art/Terrain/Hattem_1535"
OUT = REPO / "Saved/Tour"
SHOTS = REPO / "Saved/Screenshots/WindowsEditor"
ORIGIN_RD = (201330.0, 498760.0)
EYE = 1.65
STEP_S = 17          # seconden per punt (ew.ShotLoaded wacht zelf op het laden; ruim genoeg)
HOUSES = ["005824", "006127", "006209", "006441", "006502", "006590", "006257", "008655"]


def heights():
    meta = json.loads((T / "heightmap.json").read_text(encoding="utf-8"))
    raw = (T / f"heightmap_{meta['width_px']}x{meta['height_px']}.r16").read_bytes()

    def ground(x, y):
        col = min(max(int(round(x - meta["rd_top_left"][0])), 0), meta["width_px"] - 1)
        row = min(max(int(round(meta["rd_top_left"][1] - y)), 0), meta["height_px"] - 1)
        v = struct.unpack_from("<H", raw, (row * meta["width_px"] + col) * 2)[0]
        return (v - 32768) / 128.0 * meta["zscale_cm"] / 100.0
    return ground


def ue(x, y, z):
    return (x - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - y) * 100.0, z * 100.0


def yaw_rd(dx, dy):
    """RD-richting -> Unreal-yaw (Y wijst naar het zuiden)."""
    return math.degrees(math.atan2(-dy, dx))


def points():
    ground = heights()
    b = json.loads((T / "blockout.json").read_text(encoding="utf-8"))
    v2 = json.loads((T / "huizen_v2.json").read_text(encoding="utf-8"))["panden"]
    pts = []

    def add(name, x, y, lx, ly, pitch=-3.0, fov=80.0, z=None, free=True):
        g = ground(x, y) if z is None else z
        pts.append({"name": name, "rd": [round(x, 2), round(y, 2)], "z": round(g + EYE, 2),
                    "yaw": round(yaw_rd(lx - x, ly - y), 1), "pitch": pitch, "fov": fov, "free": free})

    cx = sum(p[0] for p in b["ring"]) / len(b["ring"])
    cy = sum(p[1] for p in b["ring"]) / len(b["ring"])
    for g in b["gates"]:
        gx, gy = g["pos"]
        ox, oy = gx - cx, gy - cy
        n = math.hypot(ox, oy)
        ox, oy = ox / n, oy / n
        add(f"poort_{g['name']}_binnen", gx - ox * 25, gy - oy * 25, gx, gy, pitch=4)
        add(f"poort_{g['name']}_buiten", gx + ox * 35, gy + oy * 35, gx, gy, pitch=4)
    ring = b["ring"]
    for k in (2, 8, 13, 16):                                  # (18 viel in de kasteelhal: 'zwarte plaat' = raam van binnen)                                   # muur van binnen, langs de muur kijkend
        (ax, ay), (bx, by) = ring[k], ring[(k + 1) % len(ring)]
        mx, my = (ax + bx) / 2, (ay + by) / 2
        ix, iy = cx - mx, cy - my
        n = math.hypot(ix, iy)
        tx, ty = bx - ax, by - ay                              # langs de muur kijken (v1 keek tegen de bocht aan)
        tn = math.hypot(tx, ty)
        ex, ey = mx + ix / n * 8, my + iy / n * 8
        add(f"muur_{k:02d}", ex, ey, ex + tx / tn * 40 - ix / n * 4, ey + ty / tn * 40 - iy / n * 4, pitch=4)
    ch = b["church"]["rect"]
    add("kerk", ch[0] + 30, ch[1] - 18, ch[0], ch[1], pitch=8)
    add("markt", 201373.8, 498779.9, 201371.9, 498757.2)        # plek van de speelronde 2026-11-26 (kramers in beeld)
    c = b["castle"]["center"]
    add("kasteel", c[0] + 40, c[1] + 8, c[0], c[1], pitch=6)
    kp = b["kerkhof"]["poly"]
    kx, ky = sum(p[0] for p in kp) / len(kp), sum(p[1] for p in kp) / len(kp)
    add("kerkhof", kx + 8, ky - 8, kx, ky)
    for s in b["open_spaces"][:4]:
        sx = sum(p[0] for p in s["poly"]) / len(s["poly"])
        sy = sum(p[1] for p in s["poly"]) / len(s["poly"])
        add(f"open_{s['name']}", sx - 6, sy - 6, sx, sy)
    houses = {str(h["id"])[-6:]: h for h in b["houses"]}
    roles = {str(h["id"])[-6:]: h.get("role") for h in b["houses"] if h.get("role")}
    for hid in HOUSES + sorted(roles):
        h, fp = houses.get(hid), v2.get(hid)
        if not h or not fp or fp.get("drop"):
            continue
        x0, x1, y0, y1 = fp["box"]
        front = -1 if fp.get("flip") else 1
        a = math.radians(h["yaw_deg"])
        ux, uy, vx, vy = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
        u_eye = x0 + 0.25 * (x1 - x0) if front > 0 else x1 - 0.25 * (x1 - x0)
        u_look = x1 if front > 0 else x0
        # brede percelen (> 9,5 m, geen rol) bouwt hattem_houses.py als 2-3 panden naast elkaar: midden in het eerste pand,
        # niet op de helft (daar staan de twee scheidingsmuren; 2026-11-27 stond het punt van 006590 in die muur)
        n_units = 1 if (y1 - y0) <= 9.5 or h.get("role") else math.ceil((y1 - y0) / 8.5)
        v = y0 + (y1 - y0) / n_units * 0.5
        hx, hy = h["center"]
        ex, ey = hx + ux * u_eye + vx * v, hy + uy * u_eye + vy * v
        lx, ly = hx + ux * u_look + vx * v, hy + uy * u_look + vy * v
        add(f"huis_{hid}{'_' + roles[hid] if hid in roles else ''}_binnen", ex, ey, lx, ly, pitch=-2, fov=90,
            z=ground(hx, hy) + 0.1, free=False)            # binnen niet schuiven (v2 schoof door de muur naar buiten)
    for i in (0, 9, 18):
        f = b["farms"][i]
        fx, fy = f["pos"]
        add(f"boerderij_{i:02d}", fx + 18, fy + 10, fx, fy, pitch=3)
    add("ijssel_oever", 201430, 499470, 201600, 499650, pitch=0)
    add("veld_oost", 201950, 498800, 202300, 498800, pitch=0)
    add("veld_west", 200600, 498700, 200200, 498700, pitch=0)
    return pts


def make(argv):
    hour = float(argv[argv.index("--time") + 1]) if "--time" in argv else 11.0
    pts = points()
    OUT.mkdir(parents=True, exist_ok=True)
    # loze eerste opname: de eerste HighResShot van een PIE-run is vaak het beeld van de editorcamera (2026-11-27);
    # collect neemt de laatste N opnames, dus deze valt weg
    lines = [f"4:ew.Time {hour} 0", "5:ew.ShotLoaded 2"]
    t = 9
    for p in pts:
        x, y, z = ue(p["rd"][0], p["rd"][1], p["z"])
        cam = f"ew.Cam {x:.0f} {y:.0f} {z:.0f} {p['pitch']} {p['yaw']} {p['fov']}"
        lines.append(f"{t}:{cam}")                       # eerst erheen (laden) ...
        lines.append(f"{t + 8}:{cam}{' vrij' if p.get('free', True) else ''}")   # ... dan uit muren/bomen schuiven
        lines.append(f"{t + 9}:ew.ShotLoaded 6")
        t += STEP_S
    (OUT / "tour_cmds.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # pie_test.py splitst zijn argumenten op spaties en de repo-map heeft er een ("oefenen games"): kopie zonder spaties
    flat = Path(os.environ.get("TEMP", "C:/Temp")) / "ew_tour_cmds.txt"
    if " " not in str(flat):
        flat.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"[EW] tour: --atfile {flat.as_posix()}")
    (OUT / "tour_points.json").write_text(json.dumps(pts, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"[EW] tour: {len(pts)} punten, PIE --seconds {t + 4} -> {OUT / 'tour_cmds.txt'}")


def collect(argv):
    from PIL import Image, ImageDraw
    label = argv[2] if len(argv) > 2 else "tour"
    pts = json.loads((OUT / "tour_points.json").read_text(encoding="utf-8"))
    shots = sorted(glob.glob(str(SHOTS / "HighresScreenshot*[0-9].png")), key=os.path.getmtime)[-len(pts):]
    if len(shots) != len(pts):
        print(f"[EW] tour: {len(shots)} screenshots voor {len(pts)} punten - volgorde onzeker")
    day = datetime.date.today().isoformat()
    dst = OUT / f"{day}_{label}"
    dst.mkdir(parents=True, exist_ok=True)
    W, H, cols = 400, 225, 6
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (W * cols, H * rows))
    for i, (p, s) in enumerate(zip(pts, shots)):
        name = f"{i + 1:02d}_{p['name']}.png"
        shutil.copy(s, dst / name)
        im = Image.open(s).convert("RGB")
        im.thumbnail((W, H))
        sheet.paste(im, ((i % cols) * W, (i // cols) * H))
        ImageDraw.Draw(sheet).text(((i % cols) * W + 6, (i // cols) * H + 4), f"{i + 1} {p['name']}", fill=(255, 255, 0))
    out = REPO / "docs" / "tour" / f"{day}_{label}.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=82)
    print(f"[EW] tour: {len(shots)} opnames -> {dst}, overzicht {out}")


if __name__ == "__main__":
    {"make": make, "collect": collect}[sys.argv[1]](sys.argv)
