"""Controle stadsmuur (2026-11-26, afspraak "automatische controles" na de speelronde van de gebruiker: kieren in de muur,
licht erdoor, door de borstwering lopen).

Loopt langs de muurring (blockout.json "ring") in stappen van STEP m en trekt op elk punt een lijn dwars door de muur
(van binnen naar buiten) op 1 m en 3 m boven de grond. Raakt die lijn niets, dan is daar een kier of een doorloopbare
plek. Poortopeningen (gates, half_width + 1 m) worden overgeslagen. Aaneengesloten treffers worden samengevoegd.
Rapport: docs/audit/muur_<datum>.md (+ log [EW] audit-muur).

Gebruik (editor dicht):  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/audit_wall.py --quit"
"""
import datetime
import json
import math
import struct
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Hattem_1535"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
ORIGIN_RD = (201330.0, 498760.0)
STEP = 0.2            # m langs de muur
HALF = 3.0            # m: lijn van 3 m binnen tot 3 m buiten de hartlijn; met 12 m raakte de lijn achter een smalle
                      # spleet een huis en leek de muur dicht (2026-11-26)
LONG = 20.0           # m: langer = de ring ligt hier niet op de muur (huizen, water): apart in het rapport, geen kier
HEIGHTS = (1.0, 3.0)  # m boven de grond

meta = json.loads((TERRAIN / "heightmap.json").read_text(encoding="utf-8"))
raw = (TERRAIN / f"heightmap_{meta['width_px']}x{meta['height_px']}.r16").read_bytes()


def ground(x, y):
    col = min(max(int(round(x - meta["rd_top_left"][0])), 0), meta["width_px"] - 1)
    row = min(max(int(round(meta["rd_top_left"][1] - y)), 0), meta["height_px"] - 1)
    v = struct.unpack_from("<H", raw, (row * meta["width_px"] + col) * 2)[0]
    return (v - 32768) / 128.0 * meta["zscale_cm"] / 100.0


def world(x, y, z):
    return unreal.Vector((x - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - y) * 100.0, z * 100.0)


def blocked(w, a, b):
    hit = unreal.SystemLibrary.line_trace_single(w, a, b, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                 unreal.DrawDebugTrace.NONE, True)
    if isinstance(hit, tuple):
        hit = next((h for h in hit if isinstance(h, unreal.HitResult)), None)
    return bool(hit and hit.to_tuple()[0])


def load():
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    levels.load_level(MAP_PATH)
    wpl = getattr(unreal, "WorldPartitionBlueprintLibrary", None)
    if wpl:
        wpl.load_actors([d.guid for d in wpl.get_actor_descs()])


def main():
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

    data = json.loads((TERRAIN / "blockout.json").read_text(encoding="utf-8"))
    ring = data["ring"]
    gates = [(g["pos"], g.get("half_width", 3.0) + 1.0, g["name"]) for g in data["gates"]]
    # holle torens (de ring loopt er dwars doorheen): binnenkant overslaan, de naad toren-muur (~4 m) wel meten
    # posities uit walls.json (blockout.json "towers" ligt tot 6 m ernaast: v1 telde de holle torens als kier)
    walls = json.loads((TERRAIN / "walls.json").read_text(encoding="utf-8"))
    gates += [(t["rd"], 3.0, t["name"]) for t in walls["towers"]]
    # kasteel: tussen de tinnen is de kasteelmuur zelf de verdediging; de lijn loopt daar over het binnenplein -> overslaan
    castle = data.get("castle")
    if castle:
        gates.append((castle["center"], math.hypot(*castle["size"]) / 2 + 2.0, "Kasteel"))
        # de twee dikke tinnen (straal 7) aan de veldkant: de muur stopt tegen hun rand, de lijn loopt er langs
        ca = math.radians(castle["yaw_deg"])
        hx, hy = castle["size"][0] / 2, castle["size"][1] / 2
        for u, v in ((-hx, -hy), (-hx, hy)):
            gates.append(([castle["center"][0] + u * math.cos(ca) - v * math.sin(ca),
                           castle["center"][1] + u * math.sin(ca) + v * math.cos(ca)], 8.5, "Tinne"))
    cx = sum(p[0] for p in ring) / len(ring)
    cy = sum(p[1] for p in ring) / len(ring)

    gaps, samples = [], 0
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        L = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / L, (by - ay) / L
        nx, ny = -uy, ux
        if (ax - cx) * nx + (ay - cy) * ny < 0:   # normaal naar buiten
            nx, ny = -nx, -ny
        for k in range(int(L / STEP) + 1):
            x, y = ax + ux * k * STEP, ay + uy * k * STEP
            if any(math.hypot(x - gp[0], y - gp[1]) < r for gp, r, _ in gates):
                continue
            samples += 1
            gz = ground(x, y)
            for h in HEIGHTS:
                a = world(x - nx * HALF, y - ny * HALF, gz + h)
                b = world(x + nx * HALF, y + ny * HALF, gz + h)
                if not blocked(w, a, b):
                    gaps.append((x, y, h))

    # samenvoegen: treffers binnen 1 m van elkaar (zelfde hoogte) = één kier
    gaps.sort()
    clusters = []
    for x, y, h in gaps:
        for c in clusters:
            if c["h"] == h and math.hypot(x - c["x1"], y - c["y1"]) < 1.0:
                c["x1"], c["y1"], c["n"] = x, y, c["n"] + 1
                break
        else:
            clusters.append({"x0": x, "y0": y, "x1": x, "y1": y, "h": h, "n": 1})
    day = datetime.date.today().isoformat()
    out = REPO / "docs" / "audit" / f"muur_{day}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    long_ = [c for c in clusters if c["n"] * STEP > LONG]
    clusters = [c for c in clusters if c["n"] * STEP <= LONG]
    lines = [f"# Controle stadsmuur {day}", "",
             f"{samples} punten langs de muurring (stap {STEP} m), lijnen dwars door de muur op {HEIGHTS} m.",
             f"**{len(clusters)} kieren/doorloopbare plekken**", "",
             "| # | hoogte | lengte | Unreal x, y (midden) | ew.Cam (kijk naar de plek) |", "|---|---|---|---|---|"]
    for i, c in enumerate(sorted(clusters, key=lambda c: -c["n"]), 1):
        mx, my = (c["x0"] + c["x1"]) / 2, (c["y0"] + c["y1"]) / 2
        p = world(mx, my, ground(mx, my) + 1.6)
        lines.append(f"| {i} | {c['h']:.0f} m | {c['n'] * STEP:.1f} m | {p.x:.0f}, {p.y:.0f} | "
                     f"`ew.Cam {p.x + 400:.0f} {p.y:.0f} {p.z:.0f} -5 180` |")
    lines += ["", f"**{len(long_)} lange stukken zonder muur binnen {HALF:.0f} m van de ring (> {LONG:.0f} m): water, muurhuizen of de ring "
              "ligt ernaast** (geen kier, wel nakijken of daar een muur hoort)", "",
              "| hoogte | lengte | Unreal x, y (midden) |", "|---|---|---|"]
    for c in sorted(long_, key=lambda c: -c["n"]):
        mx, my = (c["x0"] + c["x1"]) / 2, (c["y0"] + c["y1"]) / 2
        p = world(mx, my, 0)
        lines.append(f"| {c['h']:.0f} m | {c['n'] * STEP:.0f} m | {p.x:.0f}, {p.y:.0f} |")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    unreal.log_warning(f"[EW] audit-muur: {samples} punten, {len(clusters)} kieren, {len(long_)} lange stukken zonder muur -> {out}")



# Na het laden van World Partition-actors hebben ze pas na een paar beelden botsing (2026-11-26: lijnen door een huis
# raakten niets -> 20 schijnkieren); daarom eerst laden, dan ~120 beelden wachten, dan meten.
_state = {"n": 0, "h": None}


def _tick(_dt):
    _state["n"] += 1
    if _state["n"] == 120:
        unreal.unregister_slate_post_tick_callback(_state["h"])
        main()
        if "--quit" in __import__("sys").argv:
            unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


load()
_state["h"] = unreal.register_slate_post_tick_callback(_tick)
