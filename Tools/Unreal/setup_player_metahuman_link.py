"""Zet de MetaHuman-uiterlijken op de speler (UEWAppearanceComponent 'Appearance' van AEWCharacter).

Werking: de UEFN-mannequin (Mesh, met de GASP-AnimBP) blijft het skelet van het spel. In het spel spawnt het
component de gekozen MetaHuman-blueprint, hangt zijn lichaam onder Mesh en zet er een AnimBP op met alleen
"Retarget Pose From Mesh" (UEFN -> MetaHuman), zodat alle animaties overgaan met de eigen lichaamsverhoudingen.
Per lichaamsskelet maakt dit script: IK-rig, retargeter en AnimBP in /Game/Exoworld/Shared/Characters/MetaHumans/Retarget.

Uiterlijken (in deze volgorde; ontbrekende worden overgeslagen):
  Taro, Ada  -> /Game/MetaHumans/<naam>/BP_<naam> (Epic MetaHumans-sample, gekopieerd van E:/System weer/MetaHumans)
  Speler     -> /Game/Exoworld/Shared/Characters/MetaHumans/Speler/MHC_Speler/BP_MHC_Speler (setup_player_metahuman.py)

Gebruik (editor dicht):
  UnrealEditor.exe <uproject> -EWExec="py @Tools/Unreal/setup_player_metahuman_link.py [--default <naam>] --quit"
  --default <naam>  uiterlijk bij het starten (standaard het eerste); --default -1 = mannequin
Let op: dit maakt ALLE rigs/retargeters/AnimBP's opnieuw. Eén uiterlijk erbij: setup_appearance_add.py.
In het spel: ew.Appearance [index|naam|-1] wisselt (zonder argument: het volgende).
Logregels: [EW] mhlink: ...
"""
import sys

import unreal

ARGS = list(sys.argv)
MH_DIR = "/Game/Exoworld/Shared/Characters/MetaHumans"
RIG_DIR = f"{MH_DIR}/Retarget"
CHARACTER_BP = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
UEFN_MESH = "/Game/Characters/UEFN_Mannequin/Meshes/SKM_UEFN_Mannequin"
CANDIDATES = [
    ("Taro", "/Game/MetaHumans/Taro/BP_Taro"),
    ("Ada", "/Game/MetaHumans/Ada/BP_Ada"),
    ("Speler", f"{MH_DIR}/Speler/MHC_Speler/BP_MHC_Speler"),
    ("Talora", f"{MH_DIR}/Talora/Build/MHC_Talora_B5/BP_MHC_Talora_B5"),
    ("TaloraHoog", f"{MH_DIR}/Talora/Build_High/MHC_Talora_B5/BP_MHC_Talora_B5"),
]
OLD_COMPONENTS = ("MH_Gezicht", "MH_Lichaam")  # eerdere versie: vaste componenten in de blueprint
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary


def log(msg):
    unreal.log_warning(f"[EW] mhlink: {msg}")


def arg(name, default=None):
    if name in ARGS:
        i = ARGS.index(name)
        return ARGS[i + 1] if i + 1 < len(ARGS) else default
    return default


def handles(bp):
    out = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sdl.get_data(h)
        out[str(sdl.get_variable_name(d))] = (h, sdl.get_object(d))
    return out


def body_mesh_of(bp):
    for name, (_h, obj) in handles(bp).items():
        if name == "Body" and isinstance(obj, unreal.SkeletalMeshComponent):
            return obj.get_editor_property("skeletal_mesh_asset")
    return None


def fresh(path):
    if eal.does_asset_exist(path):
        eal.delete_asset(path)


def make_ik_rig(name, mesh):
    fresh(f"{RIG_DIR}/{name}")
    rig = unreal.IKRigDefinitionFactory.create_new_ik_rig_asset(RIG_DIR, name)
    c = unreal.IKRigController.get_controller(rig)
    c.set_skeletal_mesh(mesh)
    ok = c.apply_auto_generated_retarget_definition() and c.apply_auto_fbik()
    log(f"{name}: automatisch ingericht {ok}, {len(c.get_retarget_chains())} ketens")
    return rig


def make_retargeter(name, src_rig, tgt_rig, src_mesh, tgt_mesh):
    fresh(f"{RIG_DIR}/{name}")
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
    # handen op de plek van de mannequin-handen (anders 15-20 cm ernaast door andere armlengtes; 2026-11-13)
    import runpy
    from pathlib import Path
    hands = runpy.run_path(str(Path(__file__).with_name("setup_metahuman_hands.py")), run_name="ew_handen")
    hands["hands_to_source"](rtg, *hands["PER_RTG"].get(name, (1.0, 1.0)))   # per lichaam (vrouwen: FK)
    return rtg


def main():
    uefn = eal.load_asset(UEFN_MESH)
    src_rig = make_ik_rig("IK_EW_UEFN", uefn)

    appearances = []
    per_skeleton = {}  # skeletpad -> AnimBP-klasse (zelfde skelet = zelfde AnimBP)
    for name, path in CANDIDATES:
        if not eal.does_asset_exist(path):
            log(f"{name}: {path} bestaat niet, overgeslagen")
            continue
        bp = eal.load_asset(path)
        body = body_mesh_of(bp)
        if not body:
            log(f"{name}: geen Body-component, overgeslagen")
            continue
        skel = body.get_editor_property("skeleton")
        key = skel.get_path_name()
        if key not in per_skeleton:
            tgt_rig = make_ik_rig(f"IK_EW_MH_{name}", body)
            rtg = make_retargeter(f"RTG_EW_UEFN_naar_{name}", src_rig, tgt_rig, uefn, body)
            abp = unreal.EWEditorBlueprintLibrary.create_retarget_anim_blueprint(RIG_DIR, f"ABP_EW_Retarget_{name}", skel, rtg)
            per_skeleton[key] = abp.generated_class()
        a = unreal.EWAppearance()
        a.set_editor_property("name", name)
        a.set_editor_property("actor_class", bp.generated_class())
        a.set_editor_property("body_anim_class", per_skeleton[key])
        appearances.append(a)
        log(f"{name}: lichaam {body.get_name()}, skelet {key}")

    bp = eal.load_asset(CHARACTER_BP)
    hs = handles(bp)
    mesh_name = next(n for n in hs if n in ("CharacterMesh0", "Mesh"))
    for n in OLD_COMPONENTS:
        if n in hs:
            sds.delete_subobject(hs[mesh_name][0], hs[n][0], bp)
            log(f"oud component {n} weggehaald")
    hs = handles(bp)
    hs[mesh_name][1].set_editor_property("visible", True)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)  # eerst compileren, dan pas de CDO vullen

    cdo = unreal.get_default_object(bp.generated_class())
    comp = cdo.get_editor_property("appearance")
    # 2026-12-01: later toegevoegde uiterlijken (setup_appearance_add.py: TaloraTest, JeremyTest) en het standaarduiterlijk
    # (setup_default_appearance.py) niet ongemerkt overschrijven; ook Talora wijst daar naar B11 en hier nog naar B5
    lost = {str(a.get_editor_property("name")) for a in comp.get_editor_property("appearances")} - \
        {str(a.get_editor_property("name")) for a in appearances}
    if lost and "--force" not in ARGS:
        raise RuntimeError(f"deze uiterlijken zouden verdwijnen: {sorted(lost)}; niets opgeslagen (alleen bewust met "
                           "--force, daarna setup_appearance_add.py en setup_default_appearance.py opnieuw)")
    comp.set_editor_property("appearances", appearances)
    names = [str(a.get_editor_property("name")) for a in appearances]
    want = arg("--default")
    default = -1 if want == "-1" else (names.index(want) if want in names else 0 if names else -1)
    comp.set_editor_property("default_appearance", default)
    bp.modify()
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log(f"klaar; uiterlijken {names}, standaard {default}")


if __name__ == "__main__":   # setup_appearance_add.py gebruikt alleen de functies
    try:
        main()
    except Exception as e:  # noqa: BLE001
        log(f"fout: {e}")
        raise
    finally:
        if "--quit" in ARGS:
            unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
