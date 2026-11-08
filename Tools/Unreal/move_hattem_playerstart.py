"""PlayerStart van L_Hattem_1535 op een vaste RD-plek op de grond zetten (2026-11-07: de oude stond op de waterlijn van de
buitengracht na de nieuwe grachtoevers). Gebruik: -EWExec="py @Tools/Unreal/move_hattem_playerstart.py;QUIT_EDITOR"
"""
import unreal

RD = (201300.0, 498923.0)          # op de wal ten noorden van de stad (muren-agent, grond ~2,7 m NAP)
ORIGIN_RD = (201330.0, 498760.0)
MAP = "/Game/Exoworld/Maps/Era1500/L_Hattem_1535"

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level(MAP)
x = (RD[0] - ORIGIN_RD[0]) * 100.0
y = (ORIGIN_RD[1] - RD[1]) * 100.0
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 20000), unreal.Vector(x, y, -20000),
                                             unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [],
                                             unreal.DrawDebugTrace.NONE, True)
z = hit.to_tuple()[4].z if hit and hit.to_tuple()[0] else 390.0
actors = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
          if isinstance(a, unreal.PlayerStart)]
for a in actors:
    a.set_actor_location(unreal.Vector(x, y, z + 120.0), False, False)
    unreal.log_warning(f"[EW] PlayerStart {a.get_actor_label()} -> ({x:.0f}, {y:.0f}, {z + 120:.0f}), grond {z:.0f}")
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_all_dirty_levels()
