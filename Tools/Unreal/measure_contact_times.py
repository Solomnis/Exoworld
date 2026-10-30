"""Meet per interactie-animatie wanneer de hand het verst naar voren reikt (= het contactmoment).

Volgt de botketen root -> hand in componentruimte (mannequin kijkt langs +Y) en logt het moment met de
grootste Y-waarde van de hand. Headless: UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script="<pad>"
"""
import unreal

FAL = "/Game/FreeAnimationLibrary/Animations/"
ANIMS = {
    FAL + "Update_2/Door/AS_OpenDoor": "l",
    FAL + "Interaction/anim_PushButton_R": "r",
    FAL + "Interaction/anim_PressButton_L": "l",
    FAL + "Interaction/anim_Touch_R": "r",
}
CHAIN = ["root", "pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05", "clavicle_{s}",
         "upperarm_{s}", "lowerarm_{s}", "hand_{s}"]
SAMPLES = 90

lib = unreal.AnimationLibrary
for path, side in ANIMS.items():
    anim = unreal.load_asset(path)
    if not anim:
        unreal.log_warning(f"[EW] ontbreekt: {path}")
        continue
    length = anim.get_editor_property("sequence_length")
    bones = [b.format(s=side) for b in CHAIN]
    best_t, best_y, best_z = 0.0, -1e9, 0.0
    for i in range(SAMPLES + 1):
        t = length * i / SAMPLES
        cs = unreal.Transform()
        for bone in bones:
            local = lib.get_bone_pose_for_time(anim, bone, t, False)
            cs = local.multiply(cs)
        loc = cs.translation
        if loc.y > best_y:
            best_t, best_y, best_z = t, loc.y, loc.z
    unreal.log(f"[EW] {path.split('/')[-1]}: lengte {length:.2f}s, verste reik op {best_t:.2f}s (y={best_y:.0f}, z={best_z:.0f})")
