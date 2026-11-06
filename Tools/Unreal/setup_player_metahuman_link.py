"""Hangt de geassembleerde MetaHuman (setup_player_metahuman.py) aan de speler, zodat alle bestaande animaties hem aandrijven.

Werking: de UEFN-mannequin (Mesh, met de GASP-AnimBP) blijft het skelet van het spel maar wordt onzichtbaar.
Het MetaHuman-lichaam hangt eronder met ABP_EW_MetaHuman_Retarget ("Retarget Pose From Mesh" via
RTG_EW_UEFN_naar_MetaHuman), zodat de animaties overgaan met de eigen lichaamsverhoudingen. Het gezicht krijgt de
instellingen van het gezicht in BP_<character> (de geassembleerde blueprint) en hangt aan het lichaam.

Gebruik (editor dicht):
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_player_metahuman_link.py [--remove] --quit"
  --remove   MetaHuman-componenten weghalen en de mannequin weer zichtbaar maken
Logregels: [EW] mhlink: ...
"""
import sys

import unreal

ARGS = list(sys.argv)
MH_DIR = "/Game/Exoworld/Shared/Characters/MetaHumans"
BUILD = f"{MH_DIR}/Speler/MHC_Speler"
RIG_DIR = f"{MH_DIR}/Retarget"
CHARACTER_BP = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
UEFN_MESH = "/Game/Characters/UEFN_Mannequin/Meshes/SKM_UEFN_Mannequin"
BODY_NAME, FACE_NAME = "MH_Lichaam", "MH_Gezicht"
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary


def log(msg):
    unreal.log_warning(f"[EW] mhlink: {msg}")


def find_asset(folder, cls_name, contains=""):
    for p in eal.list_assets(folder, recursive=True):
        d = eal.find_asset_data(p)
        if str(d.asset_class_path.asset_name) == cls_name and contains in str(d.asset_name):
            return d.get_asset()
    return None


def make_ik_rig(name, mesh):
    path = f"{RIG_DIR}/{name}"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    rig = unreal.IKRigDefinitionFactory.create_new_ik_rig_asset(RIG_DIR, name)
    c = unreal.IKRigController.get_controller(rig)
    c.set_skeletal_mesh(mesh)
    ok1 = c.apply_auto_generated_retarget_definition()
    ok2 = c.apply_auto_fbik()
    log(f"{name}: retargetdefinitie {ok1}, FBIK {ok2}, ketens {[str(x.chain_name) for x in c.get_retarget_chains()]}")
    return rig


def make_retargeter(src_rig, tgt_rig, src_mesh, tgt_mesh):
    name = "RTG_EW_UEFN_naar_MetaHuman"
    path = f"{RIG_DIR}/{name}"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    rtg = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, RIG_DIR, unreal.IKRetargeter, unreal.IKRetargetFactory())
    c = unreal.IKRetargeterController.get_controller(rtg)
    c.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE, src_rig)
    c.set_ik_rig(unreal.RetargetSourceOrTarget.TARGET, tgt_rig)
    c.set_preview_mesh(unreal.RetargetSourceOrTarget.SOURCE, src_mesh)
    c.set_preview_mesh(unreal.RetargetSourceOrTarget.TARGET, tgt_mesh)
    c.add_default_ops()
    c.assign_ik_rig_to_all_ops(unreal.RetargetSourceOrTarget.SOURCE, src_rig)
    c.assign_ik_rig_to_all_ops(unreal.RetargetSourceOrTarget.TARGET, tgt_rig)
    c.auto_map_chains(unreal.AutoMapChainType.EXACT, True)
    log(f"{name}: {c.get_num_retarget_ops()} ops")
    return rtg


def handles(bp):
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sdl.get_data(h)
        out[str(sdl.get_variable_name(d))] = (h, sdl.get_object(d))
    return out


def face_template():
    """Instellingen van het gezicht in de geassembleerde blueprint (BP_MHC_Speler)."""
    bp = find_asset(BUILD, "Blueprint", "BP_")
    if not bp:
        return None, None
    for name, (_h, obj) in handles(bp).items():
        log(f"  BP_MHC component {name}: {obj.get_class().get_name() if obj else None}")
        if obj and "face" in name.lower() and isinstance(obj, unreal.SkeletalMeshComponent):
            return obj.get_editor_property("skeletal_mesh_asset"), obj.get_editor_property("anim_class")
    return None, None


def main():
    bp = eal.load_asset(CHARACTER_BP)
    hs = handles(bp)
    log(f"componenten speler: {list(hs)}")
    mesh_name = next((n for n in hs if n in ("CharacterMesh0", "Mesh")), None)
    mesh_handle, mesh_comp = hs[mesh_name]

    for n in (FACE_NAME, BODY_NAME):
        if n in hs:
            sds.k2_remove_subobject(bp, hs[n][0]) if hasattr(sds, "k2_remove_subobject") else \
                sds.delete_subobject(hs[mesh_name][0], hs[n][0], bp)
    hs = handles(bp)
    mesh_handle, mesh_comp = hs[mesh_name]

    if "--remove" in ARGS:
        mesh_comp.set_editor_property("visible", True)
    else:
        body_mesh = find_asset(BUILD, "SkeletalMesh", "BodyMesh")
        uefn = eal.load_asset(UEFN_MESH)
        if not body_mesh:
            log("geen geassembleerd lichaam gevonden; eerst setup_player_metahuman.py --build")
            return
        src = make_ik_rig("IK_EW_UEFN", uefn)
        tgt = make_ik_rig("IK_EW_MetaHuman", body_mesh)
        rtg = make_retargeter(src, tgt, uefn, body_mesh)
        abp = unreal.EWEditorBlueprintLibrary.create_retarget_anim_blueprint(
            RIG_DIR, "ABP_EW_MetaHuman_Retarget", body_mesh.get_editor_property("skeleton"), rtg)
        face_mesh, face_anim = face_template()
        log(f"gezicht: {face_mesh.get_name() if face_mesh else None}, anim {face_anim.get_name() if face_anim else None}")

        def add(parent, name, mesh, anim):
            p = unreal.AddNewSubobjectParams(parent_handle=parent, new_class=unreal.SkeletalMeshComponent,
                                             blueprint_context=bp)
            h, fail = sds.add_new_subobject(p)
            if not fail.is_empty():
                log(f"toevoegen {name} mislukt: {fail}")
            sds.rename_subobject(h, unreal.Text(name))
            comp = sdl.get_object(sdl.get_data(h))
            comp.set_editor_property("skeletal_mesh_asset", mesh)
            if anim:
                comp.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_BLUEPRINT)
                comp.set_editor_property("anim_class", anim)
            return h

        body_h = add(mesh_handle, BODY_NAME, body_mesh, abp.generated_class() if abp else None)
        if face_mesh:
            add(body_h, FACE_NAME, face_mesh, face_anim)
        # Mannequin onzichtbaar, maar de pose blijft altijd berekend (bron voor de retarget en voor het spel).
        mesh_comp.set_editor_property("visible", False)
        mesh_comp.set_editor_property("visibility_based_anim_tick_option",
                                      unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)

    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"klaar; componenten: {list(handles(bp))}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"fout: {e}")
    raise
finally:
    if "--quit" in ARGS:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
