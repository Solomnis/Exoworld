import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level("/Game/Exoworld/Maps/Era1500/L_Hattem_1535")
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label().startswith("EWWater_IJssel"):
        c = a.static_mesh_component
        bs = c.static_mesh.get_editor_property("body_setup")
        unreal.log_warning(f"[EW] check: {a.get_actor_label()} tags={list(a.tags)} enabled={c.get_collision_enabled()} "
                           f"profile={c.get_collision_profile_name()} type={c.get_collision_object_type()} "
                           f"pawn={c.get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN)} "
                           f"flag={bs.get_editor_property('collision_trace_flag') if bs else None}")
        w = a.get_world()
        loc = a.get_actor_location()
        start, end = unreal.Vector(27500 - 2500, 4000, 500), unreal.Vector(27500 - 2500, 4000, -300)
        hits = unreal.SystemLibrary.line_trace_multi_for_objects(w, start, end, [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1], True, [], unreal.DrawDebugTrace.NONE, True)
        unreal.log_warning(f"[EW] check: trace hits = {[(h.to_tuple()[9].get_name() if h.to_tuple()[9] else None) for h in (hits or [])]}")
unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
