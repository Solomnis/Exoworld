"""Controle: start Play in de editor (PIE) op een kaart en log een paar cvars (bijv. of er gras is).

Gebruik (editor dicht):
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/check_pie_settings.py [kaart] --quit"
Logt: [EW] PIE-controle: grass.DensityScale=..., sg.FoliageQuality=..., r.ScreenPercentage=...
Achtergrond: de editor-scalability zette grass.DensityScale op 0, waardoor er bij Play geen gras was (2026-11-04).
"""
import sys

import unreal

MAP = next((a for a in sys.argv[1:] if a.startswith("/Game/")), "/Game/Exoworld/Maps/Era1500/L_Hattem_1535")
QUIT = "--quit" in sys.argv
CVARS = ("grass.DensityScale", "foliage.DensityScale", "sg.FoliageQuality", "r.ScreenPercentage")

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
state = {"t": 0.0, "fase": "laden", "handle": None}


def log_cvars(label):
    vals = ", ".join(f"{c}={unreal.SystemLibrary.get_console_variable_float_value(c):g}" for c in CVARS)
    unreal.log_warning(f"[EW] PIE-controle ({label}): {vals}")


def tick(dt):
    state["t"] += dt
    if state["fase"] == "laden" and state["t"] > 5:
        log_cvars("editor, voor Play")
        les.editor_request_begin_play()
        state["fase"], state["t"] = "spelen", 0.0
    elif state["fase"] == "spelen" and state["t"] > 15:
        log_cvars("tijdens Play")
        les.editor_request_end_play()
        state["fase"], state["t"] = "klaar", 0.0
    elif state["fase"] == "klaar" and state["t"] > 3:
        unreal.unregister_slate_post_tick_callback(state["handle"])
        unreal.log_warning("[EW] PIE-controle klaar")
        if QUIT:
            unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


unreal.EditorLoadingAndSavingUtils.load_map(MAP)
state["handle"] = unreal.register_slate_post_tick_callback(tick)
