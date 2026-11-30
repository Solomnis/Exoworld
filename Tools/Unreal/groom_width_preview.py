"""Maakt haartjes van zichtbare grooms in het open level tijdelijk dikker of dunner (voor portretten); bewaart niets.

  py "<pad>/groom_width_preview.py" [--groom Eyebrows] [--width 0.02]
--groom  begin van de naam van de groom (bv. Eyebrows, Beard, Hair_S); --width = dikte in cm (Eyebrows_L_Shaded: 0.01)
Eerst metahuman_portraits.py draaien. Reden (2026-11-30): te lichte wenkbrauwen kwamen door te dunne haartjes (veel huid
zichtbaar), niet door de kleur: melanine kwam goed in het materiaal, een donkere verfkleur deed bijna niets.
Werkt alleen op losse haartjes (strands), niet op kaarten (cards). Logregels: [EW] haardikte: ...
"""
import sys

import unreal

ARGS = list(sys.argv)


def arg(name, default):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else default


def log(msg):
    unreal.log_warning(f"[EW] haardikte: {msg}")


prefix, width = arg("--groom", "Eyebrows"), float(arg("--width", "0.02"))
try:
    for comp in list(unreal.ObjectIterator(unreal.GroomComponent)):
        groom = comp.get_editor_property("groom_asset")
        if not groom or not groom.get_name().startswith(prefix) or not comp.is_visible():
            continue
        groups = list(comp.get_editor_property("groom_groups_desc"))
        for g in groups:
            g.set_editor_property("hair_width", width)
            g.set_editor_property("hair_width_override", True)
        comp.set_editor_property("groom_groups_desc", groups)
        log(f"{groom.get_name()}: {len(groups)} groep(en) op {width}")
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
