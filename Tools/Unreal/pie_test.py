"""Start een kaart in de editor met Play (PIE), laat hem een aantal seconden lopen en sluit daarna de editor.

Waarom: `-game` en Play in de editor starten niet hetzelfde op (in PIE was de vloer van de testkaart een tel later
geladen dan de NPC's, 2026-11-12). Fouten die de gebruiker met Play ziet, zijn zo zonder hem na te spelen.
Het resultaat staat in Saved/Logs/ExoWorld.log (regels met [EW]).

Gebruik:  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/pie_test.py --map /Game/.../L_Proving_Flat --seconds 25 --cmd \"ew.Time 8\""
          --at "t:commando|t:commando|..."  commando's op t seconden na de start van Play (bijv. prestatiemeting:
          "4:ew.Time 10|6:BugItGo 5000 -3600 850 -4 90 0|25:csvprofile start|55:csvprofile stop"); de CSV komt in
          Saved/Profiling/CSV (analyseren met Tools/Scripts/analyze_perf_csv.py). Met spaties: --atfile <bestand>
          (per regel t:commando)
"""
import sys
import time

import unreal


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv and sys.argv.index(name) + 1 < len(sys.argv) else default


MAP = arg("--map", "/Game/Exoworld/Maps/Debug/L_Proving_Flat")
SECONDS = float(arg("--seconds", "25"))
CMD = arg("--cmd")
# commando's met spaties gaan niet goed als argument (py splitst op spaties, ook binnen quotes): dan --atfile <pad>,
# een tekstbestand met per regel "t:commando"
_at = arg("--at", "").split("|")
if arg("--atfile"):
    _at = open(arg("--atfile"), encoding="utf-8").read().splitlines()
AT = sorted(((float(t), c.strip()) for t, c in (x.split(":", 1) for x in _at if ":" in x)), key=lambda q: q[0])
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
state = {"t0": None, "cmd": False, "ended": None, "handle": None, "at": 0}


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
    while state["at"] < len(AT) and now - state["t0"] >= AT[state["at"]][0]:
        unreal.log_warning(f"[EW] pie-test: {AT[state['at']][1]}")
        unreal.SystemLibrary.execute_console_command(pie_world(), AT[state["at"]][1])
        state["at"] += 1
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
