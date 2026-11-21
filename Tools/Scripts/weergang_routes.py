"""Testroutes over de weergang van de stadsmuur van Hattem (roadmap "Weergang rond lopen", 2026-11-21).

Per muurdeel tussen twee poorten: van buiten de deur van de eerste toren naar binnen, de torentrap op
(hattem_walls.py: ST_*), door de westelijke weergangdeur naar het begin van het deel (3 m voor de poort), dan terug
over de weergang en door alle torens van dat deel naar het eind. Uitvoer: per deel een `ew.TestRoute ...`-regel
(Unreal-cm) en een lijst met de verwachte voethoogte per punt, om met het log te vergelijken.

Gebruik:  python Tools/Scripts/weergang_routes.py [--exec <start_s> <tussenruimte_s>]
          --exec: één -ExecCmds-string met ew.After-tijden (start + per deel lengte / 3 m/s + tussenruimte)
          python Tools/Scripts/weergang_routes.py --check <log>   vergelijkt de hoogtes in een spellog
Lokaal stelsel (walls.json): RD, +X langs de ring (s neemt toe), +Y naar buiten; weergang-hart op lokaal y = 0,25.
"""
import json
import math
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
T = REPO / "Art/Terrain/Hattem_1535"
ORIGIN_RD = (201330.0, 498760.0)
Z_WALK, WALK_Y = 5.2, 0.25
STEP = 5.0                     # m tussen de punten op de weergang
END_MARGIN = 3.0               # m voor de poort stoppen (Dijkpoort: muur stopt 0,8 m eerder + eindpijler)

walls = json.loads((T / "walls.json").read_text(encoding="utf-8"))
blk = json.loads((T / "blockout.json").read_text(encoding="utf-8"))
RING = [tuple(map(float, p)) for p in blk["ring"]]
SEGS, acc = [], 0.0
for i in range(len(RING)):
    a, b = RING[i], RING[(i + 1) % len(RING)]
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    SEGS.append((a, b, L, acc))
    acc += L
PERIM = acc


def at(s):
    """Punt op het weergang-hart bij booglengte s (ring + 0,25 m naar buiten = links van de looprichting)."""
    s %= PERIM
    for a, b, L, s0 in SEGS:
        if s0 <= s <= s0 + L + 1e-9:
            t = (s - s0) / L
            dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            return a[0] + (b[0] - a[0]) * t - dy * WALK_Y, a[1] + (b[1] - a[1]) * t + dx * WALK_Y
    return RING[0]


def walk_z(s):
    """Verwachte hoogte van de weergang (m NAP) uit de muurstukken; None in een poort."""
    s %= PERIM
    for p in walls["pieces"]:
        sa, sb = p["s"]
        for k in (-PERIM, 0.0, PERIM):
            if sa + k <= s <= sb + k:
                return p["z"] + math.tan(math.radians(p["pitch"])) * (s - k - (sa + sb) / 2) + Z_WALK
    for t in walls["towers"]:
        if abs((s - t["s"] + PERIM / 2) % PERIM - PERIM / 2) < 4.0:
            return t["z"] + Z_WALK
    return None


def ue(x, y):
    return round((x - ORIGIN_RD[0]) * 100), round((ORIGIN_RD[1] - y) * 100)


def tower_local(t, lx, ly):
    th = math.radians(t["yaw_rd"])
    return (t["rd"][0] + lx * math.cos(th) - ly * math.sin(th), t["rd"][1] + lx * math.sin(th) + ly * math.cos(th))


def polar(r, a):
    return r * math.cos(math.radians(a)), r * math.sin(math.radians(a))


def sections():
    gates = sorted(walls["gates"] + walls.get("castle_cuts", []), key=lambda g: g["s"])   # kasteeltoren = eind
    out = []
    for i, g in enumerate(gates):
        g2 = gates[(i + 1) % len(gates)]
        s0 = g["s"] + g["half_width"] + END_MARGIN
        s1 = g2["s"] - g2["half_width"] - END_MARGIN
        if s1 < s0:
            s1 += PERIM
        towers = sorted(((t["s"] if t["s"] >= s0 - 1e-6 else t["s"] + PERIM), t) for t in walls["towers"]
                        if s0 <= t["s"] <= s1 or s0 <= t["s"] + PERIM <= s1)
        out.append((f"{g['name']} -> {g2['name']}", s0, s1, towers))
    return out


def route(s0, s1, towers):
    """Lijst van (rd_x, rd_y, verwachte voethoogte of None, label)."""
    pts = []
    ts, t = towers[0]
    door = [(0, -6.0), (0, -3.4), (0, -1.4), (0.3, 1.0), polar(2.33, 80)]
    for lx, ly in door:
        pts.append((*tower_local(t, lx, ly), None, "deur"))
    stair = [polar(2.33, a) for a in range(62, -136, -15)] + [polar(2.33, -135), polar(2.2, -150)]
    for k, (lx, ly) in enumerate(stair):
        pts.append((*tower_local(t, lx, ly), None, "trap"))
    pts.append((*tower_local(t, -2.2, -0.75), t["z"] + Z_WALK, "torenvloer"))
    # weergang naar het begin (s neemt af), dan terug naar het eind
    s = ts - 4.5
    while s > s0:
        pts.append((*at(s), walk_z(s), f"s={s % PERIM:.0f}"))
        s -= STEP
    pts.append((*at(s0), walk_z(s0), f"begin s={s0 % PERIM:.0f}"))
    s = s0 + STEP
    tower_at = {round(tt, 1): tw for tt, tw in towers}
    pending = sorted(tower_at)
    while s < s1:
        if pending and s > pending[0] - 4.5:
            tt = pending.pop(0)
            tw = tower_at[tt]
            for lx in (-3.3, -2.2, 2.2, 3.3):
                pts.append((*tower_local(tw, lx, -0.75), tw["z"] + Z_WALK, f"toren {tw['name']}"))
            s = tt + 4.5
            continue
        pts.append((*at(s), walk_z(s), f"s={s % PERIM:.0f}"))
        s += STEP
    pts.append((*at(s1), walk_z(s1), f"eind s={s1 % PERIM:.0f}"))
    return pts


def main():
    args = sys.argv[1:]
    if "--check" in args:
        check(Path(args[args.index("--check") + 1]))
        return
    cmds, t_at = [], None
    if "--exec" in args:
        i = args.index("--exec")
        t_at, gap = float(args[i + 1]), float(args[i + 2])
    for name, s0, s1, towers in sections():
        if not towers:
            print(f"# {name}: geen toren, overgeslagen")
            continue
        pts = route(s0, s1, towers)
        line = "ew.TestRoute " + " ".join(f"{x} {y}" for x, y in (ue(px, py) for px, py, _, _ in pts))
        length = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
        print(f"# {name}: s {s0 % PERIM:.0f}..{s1 % PERIM:.0f}, {len(pts)} punten, {length:.0f} m, "
              f"torens {', '.join(t['name'] for _, t in towers)}")
        if t_at is None:
            print(line)
        else:
            cmds.append(f"ew.After {t_at:.0f} {line}")
            t_at += length / 3.0 + gap
    if cmds:
        cmds.append(f"ew.After {t_at:.0f} quit")
        (REPO / "Saved/ew_weergang_exec.txt").write_text(",".join(cmds), encoding="utf-8")
        print(f"-> Saved/ew_weergang_exec.txt ({len(cmds) - 1} routes, klaar na {t_at:.0f} s)")


def check(log):
    """Vergelijk per route de voethoogte per punt met de verwachte weergang-hoogte."""
    text = log.read_text(encoding="utf-8", errors="replace")
    runs = re.split(r"ew\.TestRoute start: voeten op ", text)[1:]
    secs = [(n, s0, s1, tw) for n, s0, s1, tw in sections() if tw]
    for (name, s0, s1, towers), run in zip(secs, runs):
        start = float(run.split(" cm", 1)[0]) / 100.0
        pts = route(s0, s1, towers)
        bad, n_ok = [], 0
        for m in re.finditer(r"punt (\d+) bereikt: voeten (-?\d+) cm", run):
            k, rel = int(m.group(1)), float(m.group(2)) / 100.0
            exp = pts[k][2]
            if exp is None:
                continue
            dz = start + rel - exp
            if abs(dz) > 0.25:
                bad.append(f"{pts[k][3]} {dz:+.2f} m")
            else:
                n_ok += 1
        end = re.search(r"ew\.TestRoute (klaar|VAST): punt (\d+) van (\d+), speler op (\S+)", run)
        print(f"{name}: {end.group(1) if end else '??'} (punt {end.group(2) if end else '?'}/{len(pts) - 1}), "
              f"{n_ok} punten op hoogte, afwijkend: {bad[:8] if bad else 'geen'}")


if __name__ == "__main__":
    main()
