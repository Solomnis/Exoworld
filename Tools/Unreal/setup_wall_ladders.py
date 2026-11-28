"""Ladders tegen de binnenkant van de stadsmuur waar een muurdeel geen torentrap heeft (2026-11-28, roadmap "Trap/ladder
naar de weergang" -> "het muurdeel Slotpoort -> kasteel (s 791-834) heeft geen toren en is dus niet bereikbaar").

AEWLadder: oorsprong op de grond onder de onderste sport, klimmen vanaf +X (gezicht naar -X); bovenaan grijpt de speler
de rand en trekt zich op. Hier: +X wijst de stad in (lokaal -Y van het muurstuk), de ladder staat LADDER_GAP m voor de
binnenkant van de pijlers (Y_IN -0,75), de hoogte = weergang (z stuk + Z_WALK) - maaiveld.
Label EWLadder_Muur_<stuk>, map Blockout/Muur/Ladders. Bij opnieuw draaien eerst de oude weg.

Gebruik (editor dicht):  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_wall_ladders.py --quit"
"""
import json
import math
import struct
import sys
from pathlib import Path

import unreal

ARGS = list(sys.argv)
REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Hattem_1535"
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
ORIGIN_RD = (201330.0, 498760.0)
Z_WALK = 5.2
Y_IN = -0.75
LADDER_GAP = 0.10            # capsule hangt 42 cm achter de ladder; het grijpen zoekt de muur binnen 70 cm (gevel weergang
#                              op Y_ARCH -0,70, 5 cm achter de pijler): 0,25 gaf 72 cm = net te ver, 0,10 -> 57 cm
# muurdelen zonder torentrap: (stuk-index in walls.json, positie langs het stuk 0..1)
LADDERS = [(92, 0.75)]         # s 805-815: tussen de Slotpoort en het kasteel; 0,75 = voor de pijler op +2,5 m (in de
#                                   nis ertussen ligt de muur 1,2 m dieper: een ladder daar leunt tegen niets)
LABEL = "EWLadder_Muur_"
actors_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
meta = json.loads((TERRAIN / "heightmap.json").read_text(encoding="utf-8"))
raw = (TERRAIN / f"heightmap_{meta['width_px']}x{meta['height_px']}.r16").read_bytes()


def log(msg):
    unreal.log_warning(f"[EW] muurladders: {msg}")


def ground(x, y):
    col = min(max(int(round(x - meta["rd_top_left"][0])), 0), meta["width_px"] - 1)
    row = min(max(int(round(meta["rd_top_left"][1] - y)), 0), meta["height_px"] - 1)
    v = struct.unpack_from("<H", raw, (row * meta["width_px"] + col) * 2)[0]
    return (v - 32768) / 128.0 * meta["zscale_cm"] / 100.0


def main():
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    for a in actors_ss.get_all_level_actors():
        if a.get_actor_label().startswith(LABEL):
            actors_ss.destroy_actor(a)
    pieces = json.loads((TERRAIN / "walls.json").read_text(encoding="utf-8"))["pieces"]
    for idx, t in LADDERS:
        p = pieces[idx]
        s0, s1 = p["s"]
        L = s1 - s0
        a = math.radians(p["yaw_rd"])
        along = (math.cos(a), math.sin(a))
        inner = (math.sin(a), -math.cos(a))                     # lokaal -Y = de stad in
        u = (t - 0.5) * L
        off = -Y_IN + LADDER_GAP
        x = p["rd"][0] + along[0] * u + inner[0] * off
        y = p["rd"][1] + along[1] * u + inner[1] * off
        z_walk = p["z"] + math.tan(math.radians(p["pitch"])) * u + Z_WALK
        g = ground(x, y)
        loc = unreal.Vector((x - ORIGIN_RD[0]) * 100.0, (ORIGIN_RD[1] - y) * 100.0, g * 100.0)
        yaw_ue = -math.degrees(math.atan2(inner[1], inner[0]))
        lad = actors_ss.spawn_actor_from_class(unreal.EWLadder, loc, unreal.Rotator(0.0, 0.0, yaw_ue))
        lad.set_editor_property("height", (z_walk - g) * 100.0)
        lad.set_actor_label(f"{LABEL}{idx:03d}")
        lad.set_folder_path("Blockout/Muur/Ladders")
        log(f"stuk {idx} (s {s0 + t * L:.1f}): ({loc.x:.0f}, {loc.y:.0f}, {loc.z:.0f}) yaw {yaw_ue:.1f}, hoogte {z_walk - g:.2f} m")
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)


try:
    main()
finally:
    if "--quit" in ARGS:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
