"""Overzicht van animaties in een Content-map: skelet, lengte, root motion. Schrijft Saved/anim_overzicht.txt.

Gebruik: py @Tools/Unreal/inspect_anims.py /Game/TavernAnims /Game/Fab/Motifect_Daily_Life_Motion_Pack
"""
import sys
import unreal

paths = [a for a in sys.argv[1:] if a.startswith("/Game")] or ["/Game/TavernAnims"]
reg = unreal.AssetRegistryHelpers.get_asset_registry()
lines = []
skels = {}
for root in paths:
    for ad in reg.get_assets_by_path(root, recursive=True):
        cls = str(ad.asset_class_path.asset_name)
        if cls != "AnimSequence":
            continue
        a = ad.get_asset()
        sk = a.get_editor_property("skeleton")
        skp = sk.get_path_name() if sk else "-"
        skels.setdefault(skp, sk)
        lines.append(f"{ad.package_name}\t{a.get_play_length():.1f}s\troot={a.get_editor_property('enable_root_motion')}\t{skp}")
lines.append("")
for skp, sk in skels.items():
    if not sk:
        continue
    n = unreal.AnimationLibrary.get_animation_track_names  # placeholder zodat de module geladen is
    try:
        ref = sk.get_reference_pose()
        names = [str(b) for b in ref.get_bone_names()]
    except Exception as e:  # noqa
        names = [f"(botnamen niet op te vragen: {e})"]
    lines.append(f"SKELET {skp}: {len(names)} botten: {', '.join(names[:80])}")
out = unreal.Paths.project_saved_dir() + "anim_overzicht.txt"
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
unreal.log(f"[EW] {len(lines)} regels -> {out}")
