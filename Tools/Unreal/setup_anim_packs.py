"""Nieuwe animatiepakketten (UE5-mannequinskelet) bruikbaar maken op het UEFN-skelet van speler en NPC's (idempotent).

Voegt de skeletten uit EXTRA toe aan de lijst compatibele skeletten (bestaande blijven staan) en schrijft per
animatie een houdingsoverzicht naar Saved/anim_houding.txt: heuphoogte (staan ~95 cm, zitten ~50 cm), hoe ver de
heup van de oorsprong af komt, en de hoogte van de handen. Zo is zonder kijken te zien wat een animatie doet.

Gebruik: py @Tools/Unreal/setup_anim_packs.py
"""
import unreal

EXTRA = [
    "/Game/TavernAnims/Demo/Mannequins/Meshes/SK_Mannequin",
]
REPORT = ["/Game/TavernAnims/Animations"]

skeleton = unreal.load_asset("/Game/Characters/UEFN_Mannequin/Meshes/SK_UEFN_Mannequin")
compatible = list(skeleton.get_editor_property("compatible_skeletons"))
have = {c.get_path_name() for c in compatible if c}
added = 0
for p in EXTRA:
    sk = unreal.load_asset(p)
    if sk and sk.get_path_name() not in have:
        compatible.append(sk)
        added += 1
if added:
    skeleton.set_editor_property("compatible_skeletons", compatible)
    unreal.EditorAssetLibrary.save_loaded_asset(skeleton, only_if_is_dirty=False)
unreal.log(f"[EW] compatibele skeletten: {len(compatible)} ({added} nieuw)")

reg = unreal.AssetRegistryHelpers.get_asset_registry()
opt = unreal.AnimPoseEvaluationOptions()
lines = ["animatie\tlengte\theup_z min..max\theup_xy max\thand_r_z min..max\thand_l_z min..max"]
for root in REPORT:
    for ad in reg.get_assets_by_path(root, recursive=True):
        if str(ad.asset_class_path.asset_name) != "AnimSequence":
            continue
        seq = ad.get_asset()
        n = 12
        length = seq.get_play_length()
        pz, pxy, hr, hl = [], [], [], []
        for i in range(n + 1):
            pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(seq, length * i / n, opt)
            def loc(bone):
                return unreal.AnimPoseExtensions.get_bone_pose(pose, bone, unreal.AnimPoseSpaces.WORLD).translation
            p = loc("pelvis")
            pz.append(p.z)
            pxy.append((p.x ** 2 + p.y ** 2) ** 0.5)
            hr.append(loc("hand_r").z)
            hl.append(loc("hand_l").z)
        lines.append(f"{ad.asset_name}\t{length:.1f}\t{min(pz):.0f}..{max(pz):.0f}\t{max(pxy):.0f}\t"
                     f"{min(hr):.0f}..{max(hr):.0f}\t{min(hl):.0f}..{max(hl):.0f}")
out = unreal.Paths.project_saved_dir() + "anim_houding.txt"
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
unreal.log(f"[EW] houdingsoverzicht -> {out}")
