"""Meet hoe ver lichaamsdelen naar voren (richting de muur, +Y in componentruimte) komen in de hang- en
schuifanimaties, en de root motion. Zo zie je of schuiven het lichaam dichter naar de muur brengt dan stil hangen.
Headless: UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script="<pad>"
"""
import unreal

F = "/Game/FreeAnimationLibrary/Animations/LedgeClimb/"
lib = unreal.AnimationLibrary
CHAINS = {
    "hoofd": ["root", "pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05", "neck_01", "neck_02", "head"],
    "borst": ["root", "pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05"],
    "bekken": ["root", "pelvis"],
    "knie_l": ["root", "pelvis", "thigh_l", "calf_l"],
    "knie_r": ["root", "pelvis", "thigh_r", "calf_r"],
    "voet_l": ["root", "pelvis", "thigh_l", "calf_l", "foot_l", "ball_l"],
    "voet_r": ["root", "pelvis", "thigh_r", "calf_r", "foot_r", "ball_r"],
    "hand_l": ["root", "pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05", "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l"],
    "vinger_l": ["root", "pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05", "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l", "middle_metacarpal_l", "middle_01_l", "middle_02_l"],
}


def cs(anim, bones, t):
    out = unreal.Transform()
    for bone in bones:
        out = lib.get_bone_pose_for_time(anim, bone, t, False).multiply(out)
    return out.translation


for name in ["anim_LedgeClimb_Idle", "anim_LedgeClimbing_Left", "anim_LedgeClimbing_Right"]:
    anim = unreal.load_asset(F + name)
    length = anim.get_editor_property("sequence_length")
    steps = 30
    worst = {}
    for i in range(steps + 1):
        t = length * i / steps
        root = lib.get_bone_pose_for_time(anim, "root", t, False).translation
        for part, chain in CHAINS.items():
            p = cs(anim, chain, t)
            # t.o.v. de root op dit moment (root motion zit in de root)
            fwd = p.y - root.y
            if part not in worst or fwd > worst[part][0]:
                worst[part] = (fwd, t)
    r0 = lib.get_bone_pose_for_time(anim, "root", 0.0, False).translation
    r1 = lib.get_bone_pose_for_time(anim, "root", length, False).translation
    parts = " ".join(f"{k}={v[0]:.0f}@{v[1]:.2f}" for k, v in worst.items())
    unreal.log_warning(f"[EW] {name}: {length:.2f}s root d=({r1.x-r0.x:.0f},{r1.y-r0.y:.0f},{r1.z-r0.z:.0f}) verst naar voren: {parts}")
