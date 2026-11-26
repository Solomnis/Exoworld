"""Kimodo-bewegingen (Tools/Animation: kimodo_make.py -> bvh_to_fbx.py) importeren en omzetten naar het UEFN-skelet.

Het SOMA-skelet van Kimodo heeft dezelfde botnamen als Motifect (Hips, Spine1, Spine2, Chest, LeftArm, LeftHandThumb1 ...),
plus een wortelbot 'Root' op de grond. Daarom dezelfde ketens als setup_motifect_retarget.py, met een eigen IK-rig
(IK_EW_Kimodo) en retargeter (RTG_EW_Kimodo_naar_UEFN, doel IK_EW_UEFN uit setup_player_metahuman_link.py).

Per FBX in Saved/Kimodo (of --only naam,naam): import naar /Game/Exoworld/Shared/Animations/Kimodo/Bron/<naam>/
(skeletmesh met blokjeslichaam + skelet + animatie), omzetten naar .../Kimodo/AS_KM_<naam>, meting in
Saved/anim_houding_kimodo.txt (heup, handen, voeten, wortel per 1/12 van de lengte).

Gebruik (editor):  py @Tools/Unreal/setup_kimodo_retarget.py [--only a,b] [--force] [--rebuild]
"""
import sys
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
SRC_DIR = REPO / "Saved" / "Kimodo"
BASE = "/Game/Exoworld/Shared/Animations/Kimodo"
RIG_DIR = "/Game/Exoworld/Shared/Characters/MetaHumans/Retarget"
UEFN_MESH = "/Game/Characters/UEFN_Mannequin/Meshes/SKM_UEFN_Mannequin"
CHAINS = {
    "Spine": ("Spine1", "Chest"), "Neck": ("Neck1", "Neck2"), "Head": ("Head", "Head"),
    "LeftClavicle": ("LeftShoulder", "LeftShoulder"), "LeftArm": ("LeftArm", "LeftHand"),
    "RightClavicle": ("RightShoulder", "RightShoulder"), "RightArm": ("RightArm", "RightHand"),
    "LeftLeg": ("LeftLeg", "LeftToeBase"), "RightLeg": ("RightLeg", "RightToeBase"),
}
for _side in ("Left", "Right"):
    for _f in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
        CHAINS[f"{_side}{_f}"] = (f"{_side}Hand{_f}1", f"{_side}Hand{_f}3")

eal = unreal.EditorAssetLibrary
ST = unreal.RetargetSourceOrTarget


def log(msg):
    unreal.log_warning(f"[EW] kimodo: {msg}")


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv and sys.argv.index(name) + 1 < len(sys.argv) else default


def chain_names(c):
    return [str(ch.get_editor_property("chain_name")) for ch in c.get_retarget_chains()]


def import_fbx(fbx, name):
    """FBX -> Bron/<naam>/: geeft (skeletmesh, animatie)."""
    dest = f"{BASE}/Bron/{name}"
    if "--force" in sys.argv and eal.does_directory_exist(dest):
        eal.delete_directory(dest)
    if not eal.does_directory_exist(dest) or not eal.list_assets(dest):
        task = unreal.AssetImportTask()
        task.filename = str(fbx)
        task.destination_path = dest
        task.automated = True
        task.replace_existing = True
        task.save = True
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh = anim = None
    for p in eal.list_assets(dest, recursive=False):
        a = eal.load_asset(p)
        if isinstance(a, unreal.SkeletalMesh):
            mesh = a
        elif isinstance(a, unreal.AnimSequence):
            anim = a
    return mesh, anim


def make_source_rig(mesh, target_chains):
    rig = unreal.IKRigDefinitionFactory.create_new_ik_rig_asset(RIG_DIR, "IK_EW_Kimodo")
    c = unreal.IKRigController.get_controller(rig)
    c.set_skeletal_mesh(mesh)
    c.set_retarget_root("Hips")
    for n, (a, b) in CHAINS.items():
        if n in target_chains:
            c.add_retarget_chain(n, a, b, "")
    log(f"IK_EW_Kimodo: ketens {chain_names(c)}")
    eal.save_loaded_asset(rig)
    return rig


def make_retargeter(src_rig, tgt_rig, src_mesh, tgt_mesh):
    rtg = unreal.AssetToolsHelpers.get_asset_tools().create_asset("RTG_EW_Kimodo_naar_UEFN", RIG_DIR, unreal.IKRetargeter,
                                                                 unreal.IKRetargetFactory())
    c = unreal.IKRetargeterController.get_controller(rtg)
    c.set_ik_rig(ST.SOURCE, src_rig)
    c.set_ik_rig(ST.TARGET, tgt_rig)
    c.set_preview_mesh(ST.SOURCE, src_mesh)
    c.set_preview_mesh(ST.TARGET, tgt_mesh)
    c.add_default_ops()
    c.assign_ik_rig_to_all_ops(ST.SOURCE, src_rig)
    c.assign_ik_rig_to_all_ops(ST.TARGET, tgt_rig)
    c.auto_map_chains(unreal.AutoMapChainType.EXACT, True)
    try:
        c.auto_align_all_bones(ST.TARGET)      # Kimodo staat in T-houding, UEFN in A-houding
    except Exception as exc:  # noqa: BLE001
        log(f"auto_align_all_bones mislukt ({exc})")
    names = [str(c.get_op_name(i)) for i in range(c.get_num_retarget_ops())]
    log(f"RTG_EW_Kimodo_naar_UEFN: ops {names}")
    eal.save_loaded_asset(rtg)
    return rtg


def fix_pelvis_op(rtg):
    """Bekkenbotten in de Pelvis Motion-op expliciet zetten (2026-11-26): de slaaplus kwam rechtop uit de retarget (bron
    heup 49 cm / hoofd 42 cm -> doel bekken 95 / hoofd 154), de op deed niets. Logt wat er stond."""
    c = unreal.IKRetargeterController.get_controller(rtg)
    for i in range(c.get_num_retarget_ops()):
        op = c.get_op_controller(i)
        if isinstance(op, unreal.IKRetargetPelvisMotionController):
            log(f"pelvis-op {c.get_op_name(i)}: bron '{op.get_source_pelvis_bone()}', doel '{op.get_target_pelvis_bone()}', "
                f"aan {c.get_retarget_op_enabled(i)}")
            op.set_source_pelvis_bone("Hips")
            op.set_target_pelvis_bone("pelvis")
            c.set_retarget_op_enabled(i, True)
            log(f"pelvis-op nu: bron '{op.get_source_pelvis_bone()}', doel '{op.get_target_pelvis_bone()}'")
    eal.save_loaded_asset(rtg)


def drop_tpose_frame(seq, fbx):
    """Eerste beeld (T-pose van bvh_to_fbx.py, alleen voor de referentiehouding) weghalen als <naam>.tpose bestaat.
    ResizeNumberOfFrames past alleen de lengte aan; daarom alle botsporen vanaf beeld 1 opnieuw schrijven."""
    if not fbx.with_suffix(".tpose").exists():
        return
    lib = unreal.AnimationLibrary
    ctrl = seq.get_editor_property("controller")
    n = lib.get_num_frames(seq)                     # beelden; sleutels = n + 1
    names = list(lib.get_animation_track_names(seq))
    keys = {b: ([], [], []) for b in names}
    for f in range(1, n + 1):
        poses = lib.get_bone_poses_for_frame(seq, names, f, False)
        for b, t in zip(names, poses):
            keys[b][0].append(t.translation)
            keys[b][1].append(t.rotation)
            keys[b][2].append(t.scale3d)
    ctrl.open_bracket(unreal.Text("T-pose weg"), False)
    ctrl.resize_number_of_frames(unreal.FrameNumber(n - 1), unreal.FrameNumber(0), unreal.FrameNumber(1), False)
    for b, (pos, rot, scl) in keys.items():
        ctrl.set_bone_track_keys(b, pos, rot, scl, False)
    ctrl.close_bracket(False)
    # opnieuw "afmaken" (compressie): zonder dit speelde het spel de referentiehouding af (gebaren 2026-11-26), terwijl de
    # editor-meting (ruwe data) wel klopte
    unreal.AnimationLibrary.finalize_bone_animation(seq)
    log(f"{seq.get_name()}: T-pose-beeld weg ({n} -> {lib.get_num_frames(seq)} beelden, {len(names)} sporen)")


def clean_ik_bones(seq):
    for bone in ("ik_foot_root", "ik_hand_root"):
        unreal.AnimationLibrary.remove_bone_animation(seq, bone, True, False)
    unreal.AnimationLibrary.finalize_bone_animation(seq)


def measure(paths):
    opt = unreal.AnimPoseEvaluationOptions()
    lines = ["animatie\tlengte\theup_z min..max\theup_xy max\thand_r_z\thand_l_z\tvoet_l_z\tvoet_r_z\twortel_z"]
    for p in paths:
        seq = eal.load_asset(p)
        length = seq.get_play_length()
        acc = {b: [] for b in ("pelvis", "hand_r", "hand_l", "foot_l", "foot_r", "root")}
        xy = []
        for i in range(13):
            pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(seq, length * i / 12, opt)
            for b in acc:
                t = unreal.AnimPoseExtensions.get_bone_pose(pose, b, unreal.AnimPoseSpaces.WORLD).translation
                acc[b].append(t.z)
                if b == "pelvis":
                    xy.append((t.x ** 2 + t.y ** 2) ** 0.5)
        r = lambda b: f"{min(acc[b]):.0f}..{max(acc[b]):.0f}"
        lines.append(f"{p.rsplit('/', 1)[1]}\t{length:.1f}\t{r('pelvis')}\t{max(xy):.0f}\t{r('hand_r')}\t{r('hand_l')}"
                     f"\t{r('foot_l')}\t{r('foot_r')}\t{r('root')}")
    out = unreal.Paths.project_saved_dir() + "anim_houding_kimodo.txt"
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    log("houding:\n" + "\n".join(lines))


def main():
    only = set(arg("--only").split(",")) if arg("--only") else None
    fbxs = [f for f in sorted(SRC_DIR.rglob("*.fbx")) if not only or f.stem in only or f.parent.name in only]
    if not fbxs:
        log(f"geen FBX in {SRC_DIR}")
        return
    tgt_mesh = eal.load_asset(UEFN_MESH)
    tgt_rig = eal.load_asset(f"{RIG_DIR}/IK_EW_UEFN")
    target_chains = chain_names(unreal.IKRigController.get_controller(tgt_rig))
    sources = []
    for f in fbxs:
        mesh, anim = import_fbx(f, f.stem)
        if not mesh or not anim:
            log(f"{f.stem}: import gaf geen skeletmesh/animatie")
            continue
        sources.append((f.stem, mesh, anim, f))
    if not sources:
        return
    # rig en retargeter hergebruiken (weggooien van een gebruikte rig/retargeter liet de editor hangen, zie motifect)
    rebuild = "--rebuild" in sys.argv
    src_rig = None if rebuild else eal.load_asset(f"{RIG_DIR}/IK_EW_Kimodo")
    rtg = None if rebuild else eal.load_asset(f"{RIG_DIR}/RTG_EW_Kimodo_naar_UEFN")
    if not src_rig or not rtg:
        src_rig = make_source_rig(sources[0][1], target_chains)
        rtg = make_retargeter(src_rig, tgt_rig, sources[0][1], tgt_mesh)
    fix_pelvis_op(rtg)
    done = []
    for name, mesh, anim, fbx in sources:
        dest = f"{BASE}/AS_KM_{name}"
        if eal.does_asset_exist(dest) and "--force" not in sys.argv:
            done.append(dest)
            continue
        res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(
            [unreal.AssetRegistryHelpers.create_asset_data(anim)], mesh, tgt_mesh, rtg, "", "", "", "", BASE,
            False, False, True)
        if not res:
            log(f"{name}: geen uitvoer")
            continue
        made = str(res[0].package_name)
        if made != dest:
            if eal.does_asset_exist(dest):
                eal.delete_asset(dest)
            eal.rename_asset(made, dest)
        clean_ik_bones(eal.load_asset(dest))
        drop_tpose_frame(eal.load_asset(dest), fbx)
        eal.save_asset(dest, only_if_is_dirty=False)
        done.append(dest)
    log(f"{len(done)} van {len(sources)} omgezet -> {BASE}")
    measure(done)


try:
    main()
finally:
    if "--quit" in sys.argv:
        unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")
