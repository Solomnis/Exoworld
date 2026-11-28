"""Traptreden in de weergang waar een hoekstuk hoger/lager ligt dan zijn buur (2026-11-28, roadmap feedback 2026-11-26
"Weergang: treden van ~0,6 m bij twee hoeken aan de steile kant bij de Molentoren (s 49 en 97)").

build_hattem_walls.py legt elk hoekstuk plat op het gemiddelde van zijn buren; waar de muur steil is (Molentoren) reikt
de helling van de rechte stukken niet tot daar en blijft een trede van 0,5-0,7 m over (te hoog: stapgrens 45 cm). Hier
komen op het lagere vlak, vlak voor de naad, zandstenen treden van hooguit 22 cm over de hele breedte van de weergang.
Geen nieuw model: engine-kubussen met MI_Zandsteen (botsen gewoon). Label MuurTrede_*, map Blockout/Muur/Treden.

Gebruik (editor dicht):  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_wall_steps.py --quit"
"""
import json
import math
import sys
from pathlib import Path

import unreal

ARGS = list(sys.argv)
REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Hattem_1535"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
ORIGIN_RD = (201330.0, 498760.0)
Z_WALK = 5.2                  # weergang boven de oorsprong van een muurstuk (hattem_walls.py)
Y0, Y1 = -0.70, 1.20          # weergang dwars: muurbogen .. borstwering
MIN_STEP = 0.30               # kleinere treden laat de speler gewoon staan (stapgrens 45 cm)
RISE, TREAD = 0.22, 0.30
LABEL = "MuurTrede_"
actors_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(msg):
    unreal.log_warning(f"[EW] muurtreden: {msg}")


def world(x, y, z):
    return unreal.Vector((x - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - y) * 100.0, z * 100.0)


def piece_end(p, which):
    """(rd-punt, weergang-z, richting-eenheid langs het stuk) van het begin (0) of eind (1) van een recht stuk."""
    s0, s1 = p["s"]
    L = s1 - s0
    a = math.radians(p["yaw_rd"])
    d = (math.cos(a), math.sin(a))
    h = math.tan(math.radians(p["pitch"])) * L / 2
    sgn = 1 if which else -1
    return ((p["rd"][0] + sgn * d[0] * L / 2, p["rd"][1] + sgn * d[1] * L / 2), p["z"] + sgn * h + Z_WALK, d)


def main():
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    levels.load_level(MAP_PATH)
    for a in actors_ss.get_all_level_actors():
        if a.get_actor_label().startswith(LABEL):
            actors_ss.destroy_actor(a)
    cube = unreal.load_asset("/Engine/BasicShapes/Cube")
    mat = unreal.load_asset("/Game/Exoworld/Era1500/Materials/MI_Zandsteen")
    data = json.loads((TERRAIN / "walls.json").read_text(encoding="utf-8"))
    P = data["pieces"]
    straight = [p for p in P if "Recht" in p["asset"]]
    corners = [p for p in P if "Hoek" in p["asset"]]
    n = 0
    for c in corners:
        zc = c["z"] + Z_WALK
        cs0, cs1 = c["s"]
        for p in straight:
            ps0, ps1 = p["s"]
            for which, s_end in ((1, ps1), (0, ps0)):
                if abs(s_end - (cs0 if which else cs1)) > 3.0:
                    continue
                pt, zp, d = piece_end(p, which)
                step = zc - zp
                if abs(step) < MIN_STEP:
                    continue
                # treden op het lagere vlak; 'out' = richting van de naad weg, het lagere vlak in
                k = max(2, math.ceil(abs(step) / RISE))
                rise = abs(step) / k
                lower_z = min(zc, zp)
                out = (-d[0], -d[1]) if which else d                          # het rechte stuk in
                if step < 0:                                                  # hoek lager: treden op de hoek
                    out = (-out[0], -out[1])
                # dwars op de weergang: links van de looprichting (yaw_rd + 90) = +Y lokaal van het stuk
                a = math.radians(p["yaw_rd"])
                side = (-math.sin(a), math.cos(a))
                ymid, yw = (Y0 + Y1) / 2, (Y1 - Y0)
                for i in range(k - 1):                                        # bovenste trede = het hogere vlak zelf
                    top = lower_z + rise * (k - 1 - i)
                    dist = TREAD * (i + 0.5)
                    cx = pt[0] + out[0] * dist + side[0] * ymid
                    cy = pt[1] + out[1] * dist + side[1] * ymid
                    loc = world(cx, cy, (lower_z - 0.05 + top) / 2)
                    blk = actors_ss.spawn_actor_from_class(unreal.StaticMeshActor, loc,
                                                           unreal.Rotator(0.0, 0.0, -math.degrees(math.atan2(out[1], out[0]))))
                    sm = blk.static_mesh_component
                    sm.set_static_mesh(cube)
                    if mat:
                        sm.set_material(0, mat)
                    blk.set_actor_scale3d(unreal.Vector(TREAD, yw, top - lower_z + 0.05))
                    blk.set_actor_label(f"{LABEL}{n:02d}_{i}")
                    blk.set_folder_path("Blockout/Muur/Treden")
                log(f"hoek {c['asset']} s {cs0:.1f}: trede {step:+.2f} m -> {k - 1} blokken bij ({pt[0]:.1f}, {pt[1]:.1f})")
                n += 1
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"{n} naden met treden")


try:
    main()
finally:
    if "--quit" in ARGS:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
