"""Controle lichtlek per huis (2026-11-26, afspraak "automatische controles" na de speelronde van de gebruiker: zon schijnt
door muren naar binnen (44), lichtinval klopt niet (17/18), door de muur kijken bij de deur (16)).

Per huis (blockout.json "houses": midden, lengte, breedte, draaiing, goothoogte) een raster van punten binnen op 1,2 en
2,0 m boven het maaiveld; vanaf elk punt lijnen in "zonrichtingen" (hoogte 8..65 graden, rondom om de 15 graden).
Een lijn die niets raakt binnen 30 m is ontsnapt; waar hij de voetafdruk verlaat bepaalt de soort:
  - boven de goot (of door het dak): dak-lek (altijd fout)
  - door een gevel: muur-lek, met de hoogte boven het maaiveld (deur 0..2,1 m en ramen zijn normaal -> apart geteld
    als "opening?" als een raam of deur uit huizen_kit.json binnen 0,8 m van het uittreepunt ligt)
Punten tellen alleen als een lijn recht omhoog het eigen huis raakt (anders buiten of in een balk).
Rapport: docs/audit/licht_<datum>.md, gesorteerd op lekken.

Gebruik (editor dicht):  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/audit_light.py --quit"
"""
import datetime
import json
import math
import struct
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Hattem_1535"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
ORIGIN_RD = (201330.0, 498760.0)
ELEV = (8, 20, 35, 50, 65)
AZ_STEP = 15
REACH = 30.0
HEIGHTS = (1.2, 2.0)
GRID = (-0.3, 0.0, 0.3)
# --only 006502,006127: alleen deze huizen, elk lek in het log met plek in huis-assen (u langs de lengte, v dwars)
ONLY = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else set()          # fractie van lengte/breedte

meta = json.loads((TERRAIN / "heightmap.json").read_text(encoding="utf-8"))
raw = (TERRAIN / f"heightmap_{meta['width_px']}x{meta['height_px']}.r16").read_bytes()


def ground(x, y):
    col = min(max(int(round(x - meta["rd_top_left"][0])), 0), meta["width_px"] - 1)
    row = min(max(int(round(meta["rd_top_left"][1] - y)), 0), meta["height_px"] - 1)
    v = struct.unpack_from("<H", raw, (row * meta["width_px"] + col) * 2)[0]
    return (v - 32768) / 128.0 * meta["zscale_cm"] / 100.0


def world(x, y, z):
    return unreal.Vector((x - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - y) * 100.0, z * 100.0)


def hit_of(w, a, b):
    hit = unreal.SystemLibrary.line_trace_single(w, a, b, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                 unreal.DrawDebugTrace.NONE, True)
    if isinstance(hit, tuple):
        hit = next((h for h in hit if isinstance(h, unreal.HitResult)), None)
    return hit if hit and hit.to_tuple()[0] else None


def load():
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    wpl = getattr(unreal, "WorldPartitionBlueprintLibrary", None)
    if wpl:
        wpl.load_actors([d.guid for d in wpl.get_actor_descs()])


def openings(actors):
    """Ramen/deuren per huis-id in wereld-cm: midden (Vector) en halve breedte/hoogte (cm)."""
    kit = json.loads((TERRAIN / "huizen_kit.json").read_text(encoding="utf-8"))
    out = {}
    for name, parts in kit.items():
        if not name.startswith("SM_Huis_"):
            continue
        hid = name[8:]
        a = actors.get(hid)
        if a is None:
            continue
        tf = a.get_actor_transform()
        lst = []
        for p in parts:
            m = p["m"]
            if "Kozijn" not in m and "Deur" not in m:
                continue
            try:
                wcm, hcm = (int(v) for v in m.rsplit("_", 2)[-2 if m.endswith(("_L", "_R")) else -1].split("x"))
            except ValueError:
                wcm, hcm = 100, 150
            t = p["t"]
            # Blender (m, Y naar voren) -> Unreal-lokaal (cm, Y gespiegeld bij FBX-import)
            c = tf.transform_location(unreal.Vector(t[0] * 100.0, -t[1] * 100.0, t[2] * 100.0))
            zc = c.z + hcm / 2                       # kozijn en deur: ankerpunt onderaan (v1 telde dat alleen bij deuren)
            # deur: de dagmaat is hoger dan het deurblad en de deur staat binnen open -> ruimer (+0,4 m)
            lst.append((unreal.Vector(c.x, c.y, zc), wcm / 2 + (40 if "Deur" in m else 0), hcm / 2 + (40 if "Deur" in m else 0)))
        out[hid] = lst
    return out


def main():
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    data = json.loads((TERRAIN / "blockout.json").read_text(encoding="utf-8"))
    actors = {}
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith("Huis_") and lab.count("_") == 1:
            actors[lab[5:]] = a
    opens = openings(actors)
    rows, total_rays = [], 0
    for h in data["houses"]:
        hid = str(h["id"])[-6:]
        if hid not in actors or (ONLY and hid not in ONLY):
            continue
        cx, cy = h["center"]
        ang = math.radians(h["yaw_deg"])
        ux, uy = math.cos(ang), math.sin(ang)          # langs de lengte
        vx, vy = -uy, ux
        hl, hw = h["length"] / 2, h["width"] / 2
        g0 = ground(cx, cy)
        eave = g0 + h.get("eave", 5.0)
        roof, wall, opening, pts, skipped = 0, 0, 0, 0, 0
        if ONLY:
            for o, hw_, hh in opens.get(hid, []):
                ox, oy = o.x / 100.0 + ORIGIN_RD[0], ORIGIN_RD[1] - o.y / 100.0
                unreal.log_warning(f"[EW] opening {hid}: u={(ox - cx) * ux + (oy - cy) * uy:+.2f} "
                                   f"v={(ox - cx) * vx + (oy - cy) * vy:+.2f} z={o.z / 100.0 - g0:.2f} b/2={hw_:.0f} h/2={hh:.0f}")
        wall_h = []
        worst = None
        for fu in GRID:
            for fv in GRID:
                px, py = cx + ux * fu * 2 * hl + vx * fv * 2 * hw, cy + uy * fu * 2 * hl + vy * fv * 2 * hw
                for zh in HEIGHTS:
                    p = world(px, py, g0 + zh)
                    # binnen = recht omhoog raak je het eigen huis (dak/zoldervloer), niet binnen 0,3 m (dan zit het punt in
                    # een balk of meubel). v1 telde punten in de tuin mee (voetafdruk groter dan het bijgesneden huis)
                    up = hit_of(w, p, unreal.Vector(p.x, p.y, p.z + 1500.0))
                    if up is None or not up.to_tuple()[9] or up.to_tuple()[9].get_actor_label() != f"Huis_{hid}" or up.to_tuple()[3] < 30.0:
                        skipped += 1
                        continue
                    # en horizontaal rondom ingesloten door het eigen huis (v2: punten op straat onder een overkragende
                    # gevel telden als binnen); een open deur of raam mag 1 van de 8 richtingen zijn
                    span = 100.0 * (hl + hw) * 2
                    own = 0
                    for k8 in range(8):
                        a8 = math.radians(k8 * 45)
                        hh = hit_of(w, p, unreal.Vector(p.x + math.cos(a8) * span, p.y + math.sin(a8) * span, p.z))
                        if hh is not None and hh.to_tuple()[9] and hh.to_tuple()[9].get_actor_label() == f"Huis_{hid}":
                            own += 1
                    if own < 7:
                        skipped += 1
                        continue
                    pts += 1
                    for el in ELEV:
                        for az in range(0, 360, AZ_STEP):
                            total_rays += 1
                            ce, se = math.cos(math.radians(el)), math.sin(math.radians(el))
                            dx, dy, dz = ce * math.cos(math.radians(az)), ce * math.sin(math.radians(az)), se
                            e = world(px + dx * REACH, py + dy * REACH, g0 + zh + dz * REACH)
                            if hit_of(w, p, e) is not None:
                                continue
                            # uittreepunt op de voetafdruk (rechthoek in huis-assen)
                            du, dv = dx * ux + dy * uy, dx * vx + dy * vy
                            pu, pv = fu * 2 * hl, fv * 2 * hw
                            ts = [t for t in ((hl - pu) / du if du > 1e-6 else None, (-hl - pu) / du if du < -1e-6 else None,
                                              (hw - pv) / dv if dv > 1e-6 else None, (-hw - pv) / dv if dv < -1e-6 else None)
                                  if t is not None]
                            t = min(ts)
                            zx = zh + dz * t                            # m boven maaiveld bij het uittreepunt
                            if g0 + zx > eave - 0.2:
                                roof += 1
                                continue
                            ex, ey = px + dx * t, py + dy * t
                            ew = world(ex, ey, g0 + zx)
                            near = any(abs(ew.z - o.z) < hh + 40 and math.hypot(ew.x - o.x, ew.y - o.y) < hw_ + 80
                                       for o, hw_, hh in opens.get(hid, []))
                            if near:
                                opening += 1
                            else:
                                wall += 1
                                wall_h.append(zx)
                                if ONLY:
                                    pu_, pv_ = pu + du * t, pv + dv * t
                                    side = ("voor/achter (u=%+.2f)" % pu_) if abs(abs(pu_) - hl) < 0.01 else ("zij (v=%+.2f)" % pv_)
                                    unreal.log_warning(f"[EW] lek {hid}: {side} langs u={pu_:+.2f} v={pv_:+.2f} z={zx:.2f} m "
                                                       f"(huis {2*hl:.1f} x {2*hw:.1f}, punt u={pu:+.2f} v={pv:+.2f} h={zh}, el {el} az {az})")
                                if worst is None:
                                    worst = (p, el, az)
        if pts == 0:
            continue
        rows.append({"id": hid, "roof": roof, "wall": wall, "opening": opening, "pts": pts, "skipped": skipped,
                     "wall_h": wall_h, "worst": worst, "facade": h.get("facade", "?"),
                     "pos": world(cx, cy, g0 + 1.6)})
    rows.sort(key=lambda r: -(r["roof"] + r["wall"]))
    day = datetime.date.today().isoformat()
    out = REPO / "docs" / "audit" / f"licht_{day}.md"
    bad = [r for r in rows if r["roof"] + r["wall"] > 0]
    lines = [f"# Controle lichtlek per huis {day}", "",
             f"{len(rows)} huizen, {total_rays} lijnen (punten binnen op {HEIGHTS} m, zonhoogte {ELEV} graden, rondom per "
             f"{AZ_STEP} graden). **{len(bad)} huizen met lekken** (dak = boven de goot naar buiten; muur = door een gevel "
             "zonder raam/deur binnen 0,8 m).", "",
             "| huis | gevel | dak | muur | muur-hoogtes (m) | via raam/deur | punten | ew.Cam (binnen, kijk langs het eerste lek) |",
             "|---|---|---|---|---|---|---|---|"]
    for r in bad:
        hs = sorted(r["wall_h"])
        hs_txt = f"{hs[0]:.1f}..{hs[-1]:.1f}" if hs else "-"
        cam = ""
        if r["worst"]:
            p, el, az = r["worst"]
            cam = f"`ew.Cam {p.x:.0f} {p.y:.0f} {p.z:.0f} {el} {-az}`"
        lines.append(f"| {r['id']} | {r['facade']} | {r['roof']} | {r['wall']} | {hs_txt} | {r['opening']} | {r['pts']} | {cam} |")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    unreal.log_warning(f"[EW] audit-licht: {len(rows)} huizen, {total_rays} lijnen, {len(bad)} met lekken -> {out}")


_state = {"n": 0, "h": None}


def _tick(_dt):
    _state["n"] += 1
    if _state["n"] == 120:
        unreal.unregister_slate_post_tick_callback(_state["h"])
        main()
        if "--quit" in sys.argv:
            unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


load()
_state["h"] = unreal.register_slate_post_tick_callback(_tick)
