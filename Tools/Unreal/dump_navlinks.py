"""Logt de NavLink- en ligplek-posities van huizen (diagnose, 2026-11-25).
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/dump_navlinks.py 006220,006275;QUIT_EDITOR"
"""
import sys
import unreal

ids = sys.argv[1].split(",") if len(sys.argv) > 1 else []
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level("/Game/Exoworld/Maps/Era1500/L_Hattem_1535")
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    lab = a.get_actor_label()
    if not lab.startswith("HuisDeco_") or (ids and lab.split("_")[1] not in ids):
        continue
    if isinstance(a, unreal.NavLinkProxy):
        l = a.get_editor_property("point_links")[0]
        loc = a.get_actor_location()
        o, i = loc + l.get_editor_property("left"), loc + l.get_editor_property("right")
        unreal.log_warning(f"[EW] dump {lab}: buiten {o.x:.0f} {o.y:.0f} {o.z:.0f} binnen {i.x:.0f} {i.y:.0f} {i.z:.0f}")
    elif lab.endswith("_Lig"):
        p = a.get_actor_location()
        unreal.log_warning(f"[EW] dump {lab}: {p.x:.0f} {p.y:.0f} {p.z:.0f} yaw {a.get_actor_rotation().yaw:.0f}")

# stops van NPC's waarvan het label een van de argumenten bevat (bv. Koster)
names = sys.argv[2].split(",") if len(sys.argv) > 2 else []
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    lab = a.get_actor_label()
    if names and any(n in lab for n in names):
        for comp in a.get_components_by_class(unreal.EWDailyRoutineComponent):
            for k, st in enumerate(comp.get_editor_property("stops")):
                l = st.get_editor_property("location")
                unreal.log_warning(f"[EW] dump {lab} stop {k}: {st.get_editor_property('start_hour'):.1f} "
                                   f"{st.get_editor_property('activity')} {l.x:.0f} {l.y:.0f} {l.z:.0f} "
                                   f"seat {st.get_editor_property('use_seat')} tag {st.get_editor_property('seat_tag')}")
