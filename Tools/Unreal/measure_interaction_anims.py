"""Meet de zit-, oppak- en bukanimaties: lengte, root-verplaatsing, bekkenhoogte begin/midden/eind en de laagste
handhoogte (voor oppakken). Nodig om het personage goed voor een bank/stoel te zetten.
Headless: UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script="<pad>"
"""
import unreal

ANIMS = [
    "/Game/FreeAnimationLibrary/Animations/Update_2/Chair/AS_Sit_01",
    "/Game/FreeAnimationLibrary/Animations/Update_2/Chair/AS_Sit_02",
    "/Game/FreeAnimationLibrary/Animations/Update_2/Chair/AS_Sit_03",
    "/Game/FreeAnimationLibrary/Animations/Update_2/Chair/AS_Sit_04",
    "/Game/FreeAnimationsPack2/Animations/AS_AS_BenchConversation3",
    "/Game/FreeAnimationLibrary/Animations/Interaction/anim_Touch_R",
    "/Game/FreeAnimationsPack2/Animations/AS_GraspLying",
    "/Game/Characters/UEFN_Mannequin/Animations/Crouch/M_Neutral_Transition_Stand_to_Crouch",
    "/Game/Characters/UEFN_Mannequin/Animations/Crouch/M_Neutral_Transition_Crouch_to_Stand",
]
CHAIN = ["root", "pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05", "clavicle_{s}",
         "upperarm_{s}", "lowerarm_{s}", "hand_{s}"]
lib = unreal.AnimationLibrary


def cs(anim, bones, t):
    out = unreal.Transform()
    for bone in bones:
        out = lib.get_bone_pose_for_time(anim, bone, t, False).multiply(out)
    return out.translation


for path in ANIMS:
    anim = unreal.load_asset(path)
    if not anim:
        unreal.log_warning(f"[EW] ontbreekt: {path}")
        continue
    length = anim.get_editor_property("sequence_length")
    rm = anim.get_editor_property("enable_root_motion")
    r0 = lib.get_bone_pose_for_time(anim, "root", 0.0, False).translation
    r1 = lib.get_bone_pose_for_time(anim, "root", length, False).translation
    samples = []
    steps = 20
    for i in range(steps + 1):
        t = length * i / steps
        p = cs(anim, ["root", "pelvis"], t)
        hl = cs(anim, [b.format(s="l") for b in CHAIN], t)
        hr = cs(anim, [b.format(s="r") for b in CHAIN], t)
        samples.append((t, p, hl, hr))
    feet = [(s[0], cs(anim, ["root", "pelvis", "thigh_l", "calf_l", "foot_l"], s[0]), cs(anim, ["root", "pelvis", "thigh_r", "calf_r", "foot_r"], s[0])) for s in samples]
    unreal.log_warning("[EW]   voeten t:l(y,z)/r(y,z) " + " ".join(f"{t:.2f}:({l.y:.0f},{l.z:.0f})/({r.y:.0f},{r.z:.0f})" for t, l, r in feet))
    curve = " ".join(f"{s[0]:.1f}:{s[1].z:.0f}/{s[1].y:.0f}" for s in samples)
    low = min(samples, key=lambda s: min(s[2].z, s[3].z))
    unreal.log_warning(f"[EW] {path.split('/')[-1]}: {length:.2f}s rootmotion={rm} root d=({r1.x-r0.x:.0f},{r1.y-r0.y:.0f},{r1.z-r0.z:.0f})")
    unreal.log_warning(f"[EW]   pelvis t:z/y {curve}")
    unreal.log_warning(f"[EW]   laagste hand t={low[0]:.2f} l=({low[2].x:.0f},{low[2].y:.0f},{low[2].z:.0f}) r=({low[3].x:.0f},{low[3].y:.0f},{low[3].z:.0f})")
