"""Handen van het MetaHuman-lichaam op de plek van de mannequin-handen (2026-11-13).

Waarom: de retargeter UEFN -> MetaHuman (setup_player_metahuman_link.py, standaardstappen van UE 5.8: Pelvis Motion,
FK Chains, Run IK Rig, Root Motion, Curve Remap) zet de armen alleen over als FK. Met de eigen armlengtes van het
MetaHuman-lichaam komen de handen dan 15-20 cm anders uit (gemeten met de smid: hamer boven het aambeeld, linkerhand
ernaast; op de mannequin klopt het). Al het handwerk (hamer, bezem, kroes, tapkraan, rekwisiet in de hand) heeft de
handen nodig op de plek waar de animatie ze zet.

Wat dit script doet: per retargeter RTG_EW_UEFN_naar_* een stap "Blend To Source" onder "Run IK Rig" met de armketens
op BlendToSource 1 (plek) en RotationAlpha 1 (stand van de hand), zodat het IK-doel van elke hand op de hand van de
mannequin ligt. Benen en rug blijven FK. Bestaat de stap al, dan worden alleen de instellingen opnieuw gezet.

Gebruik (editor):  py "<repo>/Tools/Unreal/setup_metahuman_hands.py" [--off] [--only RTG_..] [--ada w] [--ada-rot r]
                   (--off: armketens terug op 0; Ada standaard 0/0, zie PER_RTG)
Ook aangeroepen door setup_player_metahuman_link.py bij het maken van een nieuwe retargeter.
"""
import sys

import unreal

RIG_DIR = "/Game/Exoworld/Shared/Characters/MetaHumans/Retarget"
OP_TYPE = "/Script/IKRig.IKRetargetBlendToSourceOp"
RUN_IK_TYPE = "IKRetargetRunIKRigOp"
OP_NAME = "EW Handen naar bron"
eal = unreal.EditorAssetLibrary


def log(msg):
    unreal.log_warning(f"[EW] mhhanden: {msg}")


def is_arm(chain_name):
    n = chain_name.lower()
    return "arm" in n and "fore" not in n and "upper" not in n


def hands_to_source(rtg, weight=1.0, rot=None):
    c = unreal.IKRetargeterController.get_controller(rtg)
    ops = [(i, str(c.get_op_name(i))) for i in range(c.get_num_retarget_ops())]
    run_ik = None
    mine = None
    for i, name in ops:
        oc = c.get_op_controller(i)
        tname = type(oc).__name__ if oc else ""
        if name == OP_NAME:
            mine = i
        if run_ik is None and ("RunIK" in tname or "Run IK" in name or "RunIK" in name.replace(" ", "")):
            run_ik = name
    log(f"{rtg.get_name()}: stappen {[n for _, n in ops]}; Run IK Rig = {run_ik}")
    if run_ik is None:
        log(f"{rtg.get_name()}: geen 'Run IK Rig'-stap gevonden, niets gedaan")
        return False
    if mine is None:
        mine = c.add_retarget_op(OP_TYPE)
        if mine < 0:
            log(f"{rtg.get_name()}: stap {OP_TYPE} toevoegen mislukt")
            return False
        new_name = str(c.set_op_name(OP_NAME, mine))
        if not c.set_parent_op_by_name(new_name, run_ik):
            log(f"{rtg.get_name()}: '{new_name}' onder '{run_ik}' hangen mislukt")
        c.run_op_initial_setup(mine)
    oc = c.get_op_controller(mine)
    settings = oc.get_settings()
    chains = list(settings.get_editor_property("chains"))
    names = []
    for ch in chains:
        name = str(ch.get_editor_property("target_chain_name"))
        w = weight if is_arm(name) else 0.0
        ch.set_editor_property("blend_to_source", w)
        ch.set_editor_property("translation_alpha", 1.0)
        ch.set_editor_property("rotation_alpha", (1.0 if rot is None else rot) if w > 0 else 0.0)
        if w > 0:
            names.append(name)
    settings.set_editor_property("chains", chains)
    settings.set_editor_property("alpha", 1.0)
    oc.set_settings(settings)
    eal.save_loaded_asset(rtg, only_if_is_dirty=False)
    log(f"{rtg.get_name()}: handen naar bron ({weight}, stand {rot}) op ketens {names} (van {len(chains)})")
    return bool(names)


def arg(flag, default=None):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv else default


# Per lichaam (2026-11-27, feedback 14 "de hand animatie van de vrouwen modellen klopt nog steeds niet"): Ada (vrouwelijk
# MetaHuman, RTG_EW_UEFN_naar_MetaHuman) is smaller dan de mannequin; met de handen 1:1 op de mannequin-plek werden haar
# armen wijd van het lijf getrokken en kreeg de pols de stand van de mannequin (slap afhangende hand, gespreide vingers).
# (plek, stand) per retargeter; niet genoemd = (1, 1).
PER_RTG = {"RTG_EW_UEFN_naar_MetaHuman": (float(arg("--ada", 0.0)), float(arg("--ada-rot", 0.0))),
           "RTG_EW_UEFN_naar_Talora": (0.0, 0.0),
           "RTG_EW_UEFN_naar_TaloraTest": (0.0, 0.0)}   # ook een vrouwelijk lichaam (2026-11-30; nog in het spel nakijken)


def main():
    off = "--off" in sys.argv
    only = arg("--only")
    n = 0
    for path in eal.list_assets(RIG_DIR, recursive=False):
        name = path.split("/")[-1].split(".")[0]
        if name.startswith("RTG_EW_UEFN_naar_") and (not only or name == only):
            rtg = eal.load_asset(path)
            weight, rot = (0.0, 0.0) if off else PER_RTG.get(name, (1.0, 1.0))
            if rtg and hands_to_source(rtg, weight, rot):
                n += 1
    log(f"klaar: {n} retargeter(s) met handcorrectie aan (0/0 is ook opgeslagen, maar telt hier niet mee)")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        import traceback
        unreal.log_error(f"[EW] mhhanden mislukt: {e}\n{traceback.format_exc()}")
