"""Meet de ladder-animaties nauwkeurig: per 0,1 s de hoogte (en afstand naar voren) van bekken, handen en voeten
t.o.v. de root. Nodig om een herhaalbaar stuk (één klimcyclus) te vinden en de capsule mee te laten stijgen.
Headless: UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script="<pad>"
"""
import unreal

F = "/Game/FreeAnimationLibrary/Animations/Ladder/"
lib = unreal.AnimationLibrary
SPINE = ["root", "pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05"]


def cs(anim, bones, t):
    out = unreal.Transform()
    for bone in bones:
        out = lib.get_bone_pose_for_time(anim, bone, t, False).multiply(out)
    return out.translation


for name in ["anim_Ladder_Idle", "anim_Ladder_Up", "anim_Ladder_Down"]:
    anim = unreal.load_asset(F + name)
    length = anim.get_editor_property("sequence_length")
    unreal.log_warning(f"[EW] {name}: {length:.2f}s rootmotion={anim.get_editor_property('enable_root_motion')}")
    t = 0.0
    while t <= length + 1e-4:
        p = cs(anim, ["root", "pelvis"], t)
        hl = cs(anim, SPINE + ["clavicle_l", "upperarm_l", "lowerarm_l", "hand_l"], t)
        hr = cs(anim, SPINE + ["clavicle_r", "upperarm_r", "lowerarm_r", "hand_r"], t)
        fl = cs(anim, ["root", "pelvis", "thigh_l", "calf_l", "foot_l"], t)
        fr = cs(anim, ["root", "pelvis", "thigh_r", "calf_r", "foot_r"], t)
        unreal.log_warning(f"[EW]   t={t:.1f} bekken z={p.z:.0f} y={p.y:.0f} | hand l z={hl.z:.0f} y={hl.y:.0f} r z={hr.z:.0f} y={hr.y:.0f} "
                           f"| voet l z={fl.z:.0f} y={fl.y:.0f} r z={fr.z:.0f} y={fr.y:.0f}")
        t += 0.1
