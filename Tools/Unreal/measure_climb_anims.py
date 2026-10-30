"""Meet de klim-/hang-/ladderanimaties: verplaatsing van de root (begin -> eind) en de handhoogte/-afstand
t.o.v. de root (componentruimte; mannequin kijkt langs +Y). Nodig om het personage goed onder een richel of
aan een ladder te hangen. Headless: UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script="<pad>"
"""
import unreal

F = "/Game/FreeAnimationLibrary/Animations/"
ANIMS = [
    "LedgeClimb/anim_LedgeClimb_Idle", "LedgeClimb/anim_LedgeClimbing_Left", "LedgeClimb/anim_LedgeClimbing_Right",
    "LedgeClimb/anim_LedgeClimb_ClimbUp", "LedgeClimb/anim_LedgeClimbing_Up", "LedgeClimb/anim_LedgeClimbing_Down",
    "Ladder/anim_Ladder_Idle", "Ladder/anim_Ladder_Up", "Ladder/anim_Ladder_Down",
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
    anim = unreal.load_asset(F + path)
    length = anim.get_editor_property("sequence_length")
    r0 = lib.get_bone_pose_for_time(anim, "root", 0.0, False).translation
    r1 = lib.get_bone_pose_for_time(anim, "root", length, False).translation
    p0 = cs(anim, ["root", "pelvis"], 0.0)
    p1 = cs(anim, ["root", "pelvis"], length)
    hands = [cs(anim, [b.format(s=s) for b in CHAIN], 0.0) for s in ("l", "r")]
    unreal.log(f"[EW] {path.split('/')[-1]}: {length:.2f}s root d=({r1.x-r0.x:.0f},{r1.y-r0.y:.0f},{r1.z-r0.z:.0f}) "
               f"pelvis d=({p1.x-p0.x:.0f},{p1.y-p0.y:.0f},{p1.z-p0.z:.0f}) pelvis0 z={p0.z:.0f} "
               f"hand_l=({hands[0].x:.0f},{hands[0].y:.0f},{hands[0].z:.0f}) hand_r=({hands[1].x:.0f},{hands[1].y:.0f},{hands[1].z:.0f})")
