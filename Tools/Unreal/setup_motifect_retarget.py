"""Zet de Motifect-animaties (Fab: Daily Life / Emotes & Social) om naar het UEFN-skelet van speler en NPC's.

Elke Motifect-animatie heeft een eigen skeletmesh en skelet (zelfde botten: Hips, Spine1, Spine2, Chest, LeftArm ...),
dus 'compatibele skeletten' werkt niet. Dit script maakt één IK-rig voor dat skelet (IK_EW_Motifect), een retargeter
naar IK_EW_UEFN (setup_player_metahuman_link.py) en zet de gevraagde animaties om naar
/Game/Exoworld/Shared/Animations/Motifect/AS_MF_<naam>. Daarna meet het de houding (Saved/anim_houding_motifect.txt).

Gebruik:  py @Tools/Unreal/setup_motifect_retarget.py [--only naam1,naam2] [--all]
"""
import sys

import unreal

PACKS = ["/Game/Fab/Motifect_Daily_Life_Motion_Pack", "/Game/Fab/Motifect_Emotes___Social_Motion_Pack"]
RIG_DIR = "/Game/Exoworld/Shared/Characters/MetaHumans/Retarget"
OUT_DIR = "/Game/Exoworld/Shared/Animations/Motifect"
UEFN_MESH = "/Game/Characters/UEFN_Mannequin/Meshes/SKM_UEFN_Mannequin"
# wat de NPC's in 1535 kunnen gebruiken (geen telefoon, koelkast, winkelwagen)
WANT = ["sweep_floor", "eat_with_fork", "drink_from_cup", "sit_idle_upright", "sit_idle_slouched", "carry_box_two_hands",
        "knock_on_door", "push_open_door", "pick_up_object_floor", "pick_up_object_table", "put_down_object_table",
        "bow_greeting", "nod_yes", "shake_head_no", "shake_hands", "stretch_morning",
        "talk_animate_hands", "explain_wide_gesture", "laugh_body", "arms_crossed_defiant", "shrug_i_dont_know",
        "bow_deep_respect", "clap_enthusiastic", "cheer_arms_raised", "point_at_opponent", "hold_up_wait"]
# ketens met de hand, als de automatische herkenning het skelet niet kent: naam -> (begin, eind)
CHAINS = {
    "Spine": ("Spine1", "Chest"), "Neck": ("Neck1", "Neck2"), "Head": ("Head", "Head"),
    "LeftClavicle": ("LeftShoulder", "LeftShoulder"), "LeftArm": ("LeftArm", "LeftHand"),
    "RightClavicle": ("RightShoulder", "RightShoulder"), "RightArm": ("RightArm", "RightHand"),
    "LeftLeg": ("LeftLeg", "LeftToeBase"), "RightLeg": ("RightLeg", "RightToeBase"),
}
for side in ("Left", "Right"):
    for f in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
        CHAINS[f"{side}{f}"] = (f"{side}Hand{f}1", f"{side}Hand{f}3")

eal = unreal.EditorAssetLibrary
ST = unreal.RetargetSourceOrTarget


def log(msg):
    unreal.log_warning(f"[EW] motifect: {msg}")


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv and sys.argv.index(name) + 1 < len(sys.argv) else default


def fresh(path):
    if eal.does_asset_exist(path):
        eal.delete_asset(path)


def chain_names(c):
    return [str(ch.get_editor_property("chain_name")) for ch in c.get_retarget_chains()]


def find(name):
    for pack in PACKS:
        if eal.does_asset_exist(f"{pack}/{name}_Anim"):
            return eal.load_asset(f"{pack}/{name}"), eal.load_asset(f"{pack}/{name}_Anim")
    return None, None


def make_source_rig(mesh, target_chains):
    fresh(f"{RIG_DIR}/IK_EW_Motifect")
    rig = unreal.IKRigDefinitionFactory.create_new_ik_rig_asset(RIG_DIR, "IK_EW_Motifect")
    c = unreal.IKRigController.get_controller(rig)
    c.set_skeletal_mesh(mesh)
    ok = c.apply_auto_generated_retarget_definition()
    names = chain_names(c)
    log(f"automatisch: {ok}, ketens {names}, wortel {c.get_retarget_root()}")
    body = {"Spine", "LeftArm", "RightArm", "LeftLeg", "RightLeg"}
    if not body.issubset(names) or str(c.get_retarget_root()) != "Hips":
        for n in names:
            c.remove_retarget_chain(n)
        c.set_retarget_root("Hips")
        for n, (a, b) in CHAINS.items():
            if n in target_chains:
                c.add_retarget_chain(n, a, b, "")
        log(f"met de hand: ketens {chain_names(c)}")
    eal.save_loaded_asset(rig)
    return rig


def make_retargeter(src_rig, tgt_rig, src_mesh, tgt_mesh):
    fresh(f"{RIG_DIR}/RTG_EW_Motifect_naar_UEFN")
    rtg = unreal.AssetToolsHelpers.get_asset_tools().create_asset("RTG_EW_Motifect_naar_UEFN", RIG_DIR, unreal.IKRetargeter,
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
    # rusthouding gelijk trekken (Motifect staat in T-houding, UEFN in A-houding)
    try:
        c.auto_align_all_bones(ST.TARGET)
        log("rusthouding van het doel automatisch uitgelijnd")
    except Exception as exc:  # noqa: BLE001
        log(f"auto_align_all_bones mislukt ({exc}); beschikbaar: {[m for m in dir(c) if 'align' in m or 'pose' in m]}")
    eal.save_loaded_asset(rtg)
    return rtg


def fix_root_op(rtg):
    """Het Motifect-skelet heeft geen wortelbot (Hips is de wortel). De standaard-op 'root motion' zette daardoor ons
    wortelbot op heuphoogte (z 96); in het spel trok de voet-IK de NPC dan op de knieën (gezien 2026-11-12). Zonder die
    op blijft de wortel op de grond en zet de bekken-op de heup op de goede plek."""
    c = unreal.IKRetargeterController.get_controller(rtg)
    names = [str(c.get_op_name(i)) for i in range(c.get_num_retarget_ops())]
    log(f"ops in de retargeter: {names}")
    for i in reversed(range(len(names))):
        if "root" in names[i].lower():
            c.remove_retarget_op(i)
            log(f"op verwijderd: {names[i]}")
            eal.save_loaded_asset(rtg)


def clean_ik_bones(seq):
    """Hulpbotten (ik_foot_*, ik_hand_*) terug naar de rusthouding, zoals in de andere pakketten."""
    for bone in ("ik_foot_root", "ik_hand_root"):
        unreal.AnimationLibrary.remove_bone_animation(seq, bone, True, False)
    unreal.AnimationLibrary.finalize_bone_animation(seq)


def measure(paths):
    opt = unreal.AnimPoseEvaluationOptions()
    lines = ["animatie\tlengte\theup_z min..max\theup_xy max\thand_r_z min..max\thand_l_z min..max\tvoet_l_z min..max\twortel_z\tik_voet_l_z"]
    for p in paths:
        seq = eal.load_asset(p)
        if not seq:
            continue
        length = seq.get_play_length()
        acc = {b: [] for b in ("pelvis", "hand_r", "hand_l", "foot_l", "root", "ik_foot_l")}
        xy = []
        for i in range(13):
            pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(seq, length * i / 12, opt)
            for b in acc:
                t = unreal.AnimPoseExtensions.get_bone_pose(pose, b, unreal.AnimPoseSpaces.WORLD).translation
                acc[b].append(t.z)
                if b == "pelvis":
                    xy.append((t.x ** 2 + t.y ** 2) ** 0.5)
        r = lambda b: f"{min(acc[b]):.0f}..{max(acc[b]):.0f}"
        lines.append(f"{p.rsplit('/', 1)[1]}\t{length:.1f}\t{r('pelvis')}\t{max(xy):.0f}\t{r('hand_r')}\t{r('hand_l')}\t{r('foot_l')}\t{r('root')}\t{r('ik_foot_l')}")
    out = unreal.Paths.project_saved_dir() + "anim_houding_motifect.txt"
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    log(f"houdingsoverzicht -> {out}")


def main():
    names = arg("--only").split(",") if arg("--only") else WANT
    if "--all" in sys.argv:
        reg = unreal.AssetRegistryHelpers.get_asset_registry()
        names = sorted(str(a.asset_name)[:-5] for p in PACKS for a in reg.get_assets_by_path(p)
                       if str(a.asset_name).endswith("_Anim"))
    tgt_mesh = eal.load_asset(UEFN_MESH)
    tgt_rig = eal.load_asset(f"{RIG_DIR}/IK_EW_UEFN")
    if not tgt_rig:
        log("IK_EW_UEFN ontbreekt (setup_player_metahuman_link.py)")
        return
    target_chains = chain_names(unreal.IKRigController.get_controller(tgt_rig))
    log(f"ketens van het doel: {target_chains}")
    first_mesh, _ = find(names[0])
    if not first_mesh:
        log(f"{names[0]} niet gevonden")
        return
    # Rig en retargeter hergebruiken als ze er al zijn: een rig weggooien waar de retargeter naar verwijst lukt niet
    # (er kwam een IK_EW_Motifect1 naast) en het weggooien van de retargeter liet de editor hangen (2026-11-12).
    rebuild = "--rebuild" in sys.argv
    src_rig = None if rebuild else eal.load_asset(f"{RIG_DIR}/IK_EW_Motifect")
    rtg = None if rebuild else eal.load_asset(f"{RIG_DIR}/RTG_EW_Motifect_naar_UEFN")
    if not src_rig or not rtg:
        src_rig = make_source_rig(first_mesh, target_chains)
        rtg = make_retargeter(src_rig, tgt_rig, first_mesh, tgt_mesh)
    fix_root_op(rtg)

    done = []
    for name in names:
        mesh, anim = find(name)
        if not anim:
            log(f"{name}: niet gevonden")
            continue
        # "_Anim" uit de naam halen gaat met zoek-en-vervang zonder hoofdlettergevoeligheid: bij talk_animate_hands
        # verdween daardoor ook "_anim" middenin. Zulke namen houden hun _Anim.
        strip = "anim" not in name.lower()
        dest = f"{OUT_DIR}/AS_MF_{name}" + ("" if strip else "_Anim")
        if eal.does_asset_exist(dest) and "--force" not in sys.argv:
            done.append(dest)
            continue
        # niet weggooien maar overschrijven: de kaarten verwijzen naar deze animaties (weggooien = dialoog = hangen)
        try:
            res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(
                [unreal.AssetRegistryHelpers.create_asset_data(anim)], mesh, tgt_mesh, rtg, "_Anim" if strip else "", "", "AS_MF_", "",
                OUT_DIR, False, False, True)
        except Exception as exc:  # noqa: BLE001
            log(f"{name}: omzetten mislukt ({exc})")
            continue
        if not res:
            log(f"{name}: geen uitvoer")
            continue
        new_path = str(res[0].package_name)
        if new_path != dest:
            log(f"{name}: staat in {new_path} (verwacht {dest})")
            dest = new_path
        clean_ik_bones(eal.load_asset(dest))
        eal.save_asset(dest, only_if_is_dirty=False)
        done.append(dest)
    log(f"{len(done)} van {len(names)} omgezet -> {OUT_DIR}")
    measure(done)


main()
