"""Zet Berend (EWHQ01_Berend) naast de looplijn oever -> stoep -> schuit, zonder de rest van de veerstoep opnieuw te
bouwen (order 002, BOUW v1.0 punt 2, 2026-12-09: hij stond midden op de stoep en spelers liepen tegen hem aan).
Zelfde plek als setup_hq01_veer.py (BEREND). Headless:
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/move_hq01_berend.py;QUIT_EDITOR"
"""
import unreal

MAP = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"
OEVER = (42700.0, -57600.0)
BEREND = (OEVER[0] - 270, OEVER[1] + 450)

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not world.get_path_name().startswith(MAP):
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(BEREND[0], BEREND[1], 30000), unreal.Vector(BEREND[0], BEREND[1], -30000),
                                             unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
t = hit.to_tuple() if hit else None
z = t[4].z if t and t[0] else None
found = [a for a in actors.get_all_level_actors() if a.get_actor_label() == "EWHQ01_Berend"]
if not found:
    unreal.log_error("[EW] move_hq01_berend: EWHQ01_Berend niet gevonden")
else:
    b = found[0]
    old = b.get_actor_location()
    new = unreal.Vector(BEREND[0], BEREND[1], (z if z is not None else old.z - 100) + 100)
    b.modify()   # zonder modify() blijft het externe actor-pakket "schoon" en wordt niets opgeslagen (2026-12-09)
    b.set_actor_location(new, False, False)
    unreal.log_warning(f"[EW] move_hq01_berend: van ({old.x:.0f}, {old.y:.0f}, {old.z:.0f}) naar ({new.x:.0f}, {new.y:.0f}, {new.z:.0f}), grond {z}")
    pkg = b.get_outermost()
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([pkg], False)
    unreal.log_warning(f"[EW] move_hq01_berend: pakket {pkg.get_name()} opgeslagen: {ok}")
