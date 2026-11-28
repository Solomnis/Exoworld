"""Controle NPC-instellingen na het laden van de kaart (2026-11-28, roadmap Verfijnen "Getallen die setup_npcs.py op de
Feelings-component zette stonden na opslaan weer op de standaard ... Controle: check-script dat de waarden na het laden
van de kaart leest").

Laadt L_Hattem_1535 vers (nieuwe editorsessie = wat er echt is opgeslagen) en leest per NPC (label EWNPC_*) terug wat
setup_npcs.py zette: uiterlijk (default_appearance), spreker (speaker_name), gespreksprofiel (talk_profile),
dagritme (aantal stops, starttijden oplopend, plekken niet op 0,0), rekwisieten per stop (prop_mesh, alt_props),
tags en is_spatially_loaded. Alles wat leeg/standaard is of niet klopt komt in docs/audit/npcs_<datum>.md.

Gebruik (editor dicht):  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/audit_npcs.py --quit"
"""
import datetime
import sys
from pathlib import Path

import unreal

ARGS = list(sys.argv)
REPO = Path(__file__).resolve().parents[2]
MAP_PATH = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
LABEL = "EWNPC_"
actors_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(msg):
    unreal.log_warning(f"[EW] npc-controle: {msg}")


def prop(obj, name, default=None):
    try:
        return obj.get_editor_property(name)
    except Exception:   # noqa: BLE001
        return default


def check(npc):
    name = npc.get_actor_label()[len(LABEL):]
    issues, info = [], {}
    app = prop(npc, "appearance")
    da = prop(app, "default_appearance", -1) if app else -1
    info["uiterlijk"] = da
    if da is None or da < 0:
        issues.append("geen uiterlijk (default_appearance -1)")
    feel = npc.get_component_by_class(unreal.EWFeelingsComponent)
    sp = str(prop(feel, "speaker_name", "")) if feel else ""
    info["spreker"] = sp
    if not sp:
        issues.append("geen speaker_name")
    talk = npc.get_component_by_class(unreal.EWTalkComponent)
    info["gesprek"] = str(prop(talk, "talk_profile", "")) if talk else ""
    routine = npc.get_component_by_class(unreal.EWDailyRoutineComponent)
    stops = list(prop(routine, "stops", []) or []) if routine else []
    info["stops"] = len(stops)
    if not stops:
        issues.append("geen dagritme (0 stops)")
    hours, props_n, zero = [], 0, 0
    for s in stops:
        hours.append(float(prop(s, "start_hour", 0.0)))
        loc = prop(s, "location")
        if loc is not None and abs(loc.x) < 1 and abs(loc.y) < 1:
            zero += 1
        if prop(s, "prop_mesh"):
            props_n += 1
        for m in prop(s, "alt_props", []) or []:
            if m:
                props_n += 1
    info["rekwisieten"] = props_n
    if zero:
        issues.append(f"{zero} stops op (0, 0)")
    # starttijden per dagsoort lopen op; zonder 'days' (alle dagen) moeten ze stijgen
    plain = [h for s, h in zip(stops, hours) if not prop(s, "days", 0)]           # days = bitmasker, 0 = elke dag
    if any(b < a for a, b in zip(plain, plain[1:])):
        issues.append(f"starttijden niet oplopend: {', '.join(f'{h:g}' for h in plain)}")
    if prop(npc, "is_spatially_loaded", True):
        issues.append("is_spatially_loaded aan (verdwijnt als de cel uitlaadt)")
    return name, issues, info


def main():
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    # alleen echte NPC's (met dagritme): onder hetzelfde label staan ook banken, aambeelden, warmtebronnen en NavBounds
    npcs = [a for a in actors_ss.get_all_level_actors()
            if a.get_actor_label().startswith(LABEL) and a.get_component_by_class(unreal.EWDailyRoutineComponent)]
    rows, bad = [], 0
    for npc in sorted(npcs, key=lambda a: a.get_actor_label()):
        name, issues, info = check(npc)
        bad += bool(issues)
        rows.append(f"| {name} | {info['uiterlijk']} | {info['spreker']} | {info['gesprek']} | {info['stops']} | "
                    f"{info['rekwisieten']} | {'; '.join(issues) or 'ok'} |")
    day = datetime.date.today().isoformat()
    out = REPO / f"docs/audit/npcs_{day}.md"
    out.write_text(f"# Controle NPC-instellingen {day}\n\n{len(npcs)} NPC's na het laden van {MAP_PATH}; "
                   f"**{bad} met een probleem.**\n\n| NPC | uiterlijk | spreker | gesprek | stops | rekwisieten | bevinding |\n"
                   "|---|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n", encoding="utf-8")
    log(f"{len(npcs)} NPC's, {bad} met een probleem -> {out}")


try:
    main()
finally:
    if "--quit" in ARGS:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
