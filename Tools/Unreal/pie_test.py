"""Start een kaart in de editor met Play (PIE), laat hem een aantal seconden lopen en sluit daarna de editor.

Waarom: `-game` en Play in de editor starten niet hetzelfde op (in PIE was de vloer van de testkaart een tel later
geladen dan de NPC's, 2026-11-12). Fouten die de gebruiker met Play ziet, zijn zo zonder hem na te spelen.
Het resultaat staat in Saved/Logs/ExoWorld.log (regels met [EW]).

Gebruik:  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/pie_test.py --map /Game/.../L_Proving_Flat --seconds 25 --cmd \"ew.Time 8\""
"""
import sys
import time

import unreal


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv and sys.argv.index(name) + 1 < len(sys.argv) else default


MAP = arg("--map", "/Game/Exoworld/Maps/Debug/L_Proving_Flat")
SECONDS = float(arg("--seconds", "25"))
CMD = arg("--cmd")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
state = {"t0": None, "cmd": False, "ended": None, "handle": None}


def pie_world():
    worlds = unreal.EditorLevelLibrary.get_pie_worlds(False)
    return worlds[0] if worlds else None


def tick(_dt):
    now = time.time()
    if state["t0"] is None:
        if pie_world():
            state["t0"] = now
            unreal.log_warning("[EW] pie-test: spel loopt")
        return
    if CMD and not state["cmd"] and now - state["t0"] > 4:
        state["cmd"] = True
        unreal.SystemLibrary.execute_console_command(pie_world(), CMD)
    if state["ended"] is None and now - state["t0"] > SECONDS:
        unreal.SystemLibrary.execute_console_command(pie_world(), "ew.NPCInfo")
        les.editor_request_end_play()
        state["ended"] = now
        return
    if state["ended"] is not None and now - state["ended"] > 3:
        unreal.unregister_slate_post_tick_callback(state["handle"])
        unreal.log_warning("[EW] pie-test: klaar")
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


les.load_level(MAP)
les.editor_request_begin_play()
state["handle"] = unreal.register_slate_post_tick_callback(tick)
