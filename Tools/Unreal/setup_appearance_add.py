"""Voegt uiterlijken toe aan de speler (UEWAppearanceComponent) ZONDER de bestaande rigs, retargeters, AnimBP's,
uiterlijken of het standaarduiterlijk te veranderen (anders dan setup_player_metahuman_link.py).

  py "<pad>/setup_appearance_add.py" --rig Talora --add Talora=/Game/.../BP_A,TaloraHoog=/Game/.../BP_B [--brow 0.016] [--hair 0.03]
  --rig <naam>  naam van de nieuwe IK-rig/retargeter/AnimBP (IK_EW_MH_<naam> enz.); bestaan ze al, dan worden ze hergebruikt
--brow <cm>   dikte van de wenkbrauwhaartjes van de toegevoegde uiterlijken (0 of weglaten = standaard van de build)
--hair <cm>   dikte van het hoofdhaar (0 of weglaten = standaard van de build)
Een tweede skelet krijgt <naam>2, <naam>3. Een uiterlijk met dezelfde naam wordt vervangen. Handen: PER_RTG in
setup_metahuman_hands.py. Maak eerst een kopie van BP_ThirdPersonCharacter (staat niet in git).
Logregels: [EW] uiterlijk+: ...
"""
import runpy
import sys
import traceback
from pathlib import Path

import unreal

ARGS = list(sys.argv)


def arg(name):
    return ARGS[ARGS.index(name) + 1]


def log(msg):
    unreal.log_warning(f"[EW] uiterlijk+: {msg}")


def main():
    link = runpy.run_path(str(Path(__file__).with_name("setup_player_metahuman_link.py")), run_name="ew_link")
    eal, rig_dir = link["eal"], link["RIG_DIR"]
    uefn = eal.load_asset(link["UEFN_MESH"])
    src_rig = eal.load_asset(f"{rig_dir}/IK_EW_UEFN")
    if not uefn or not src_rig:
        raise RuntimeError("UEFN-mesh of IK_EW_UEFN ontbreekt; eerst setup_player_metahuman_link.py")

    new, per_skeleton = [], {}
    for name, path in (p.split("=") for p in arg("--add").split(",")):
        bp = eal.load_asset(path)
        body = link["body_mesh_of"](bp) if bp else None
        if not body:
            raise RuntimeError(f"{name}: {path} bestaat niet of heeft geen Body")
        skel = body.get_editor_property("skeleton")
        key = skel.get_path_name()
        if key not in per_skeleton:
            rig = arg("--rig") + (str(len(per_skeleton) + 1) if per_skeleton else "")
            abp_path = f"{rig_dir}/ABP_EW_Retarget_{rig}"
            if eal.does_asset_exist(abp_path):
                abp = eal.load_asset(abp_path)
            else:
                tgt = link["make_ik_rig"](f"IK_EW_MH_{rig}", body)
                rtg = link["make_retargeter"](f"RTG_EW_UEFN_naar_{rig}", src_rig, tgt, uefn, body)
                abp = unreal.EWEditorBlueprintLibrary.create_retarget_anim_blueprint(
                    rig_dir, f"ABP_EW_Retarget_{rig}", skel, rtg)
                for asset in (tgt, rtg, abp):
                    eal.save_loaded_asset(asset, only_if_is_dirty=False)
            per_skeleton[key] = abp.generated_class()
        a = unreal.EWAppearance()
        a.set_editor_property("name", name)
        a.set_editor_property("actor_class", bp.generated_class())
        a.set_editor_property("body_anim_class", per_skeleton[key])
        if "--brow" in ARGS:
            a.set_editor_property("eyebrow_width", float(arg("--brow")))
        if "--hair" in ARGS:
            a.set_editor_property("hair_width", float(arg("--hair")))
        new.append(a)
        log(f"{name}: lichaam {body.get_name()}, skelet {key}")

    cbp = eal.load_asset(link["CHARACTER_BP"])
    comp = unreal.get_default_object(cbp.generated_class()).get_editor_property("appearance")
    before = list(comp.get_editor_property("appearances"))
    default = comp.get_editor_property("default_appearance")
    result = list(before)
    for a in new:   # op dezelfde plek vervangen, anders achteraan: de bestaande nummers blijven gelijk
        names = [str(x.get_editor_property("name")) for x in result]
        n = str(a.get_editor_property("name"))
        if n in names:
            result[names.index(n)] = a
        else:
            result.append(a)
    comp.set_editor_property("appearances", result)
    cbp.modify()
    eal.save_loaded_asset(cbp, only_if_is_dirty=False)
    log(f"klaar; voor {[str(x.get_editor_property('name')) for x in before]}, "
        f"na {[str(x.get_editor_property('name')) for x in result]}, "
        f"standaard {default} -> {comp.get_editor_property('default_appearance')}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        log(f"fout: {e}\n{traceback.format_exc()}")
