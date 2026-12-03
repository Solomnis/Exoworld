"""Mahrokh in tien versies (2026-12-03): eigen uiterlijk als kopie van BP_Ada en het lichaam naar FBX voor de kleding
in Blender (Tools/Blender/kleding/). Opnieuw draaien: kopie blijft (niet overschreven), FBX wordt opnieuw geschreven.

  py "<repo>/Tools/Unreal/mahrokh_basis.py"

Uitvoer: /Game/MetaHumans/Mahrokh/BP_Mahrokh en Art/Export/Kleding/f_med_nrw_{body,shirt,slacks}.fbx (niet in git).
Logregels: [EW] mahrokh: ...
"""
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
eal = unreal.EditorAssetLibrary
SRC, DST = "/Game/MetaHumans/Ada/BP_Ada", "/Game/MetaHumans/Mahrokh/BP_Mahrokh"
# het lichaam van Ada is bijgesneden (alleen handen, onderarmen, onderbenen, voeten); de vorm van romp en benen komt
# uit haar blouse en broek (lange mouwen, tot de enkel)
C = "/Game/MetaHumans/Common/Female/Medium/NormalWeight"
EXPORT = {"f_med_nrw_body": "/Game/MetaHumans/Ada/Body/f_med_nrw_body",
          "f_med_nrw_shirt": f"{C}/Tops/Shirt/f_med_nrw_top_shirt_nrm_Cinematic",
          "f_med_nrw_slacks": f"{C}/Bottoms/Slacks/f_med_nrw_btm_slacks_nrm_Cinematic",
          "ada_face": "/Game/MetaHumans/Ada/Face/Ada_FaceMesh"}      # vorm van het hoofd voor de hoofddoek (v03)


def log(m):
    unreal.log_warning(f"[EW] mahrokh: {m}")


def main():
    if not eal.does_asset_exist(DST):
        eal.duplicate_asset(SRC, DST)
        eal.save_asset(DST)
        log(f"kopie gemaakt: {DST}")
    else:
        log("kopie bestond al")
    out = REPO / "Art" / "Export" / "Kleding"
    out.mkdir(parents=True, exist_ok=True)
    for naam, path in EXPORT.items():
        t = unreal.AssetExportTask()
        t.object = unreal.load_asset(path)
        t.filename = str(out / f"{naam}.fbx")
        t.automated = True
        t.replace_identical = True
        t.prompt = False
        o = unreal.FbxExportOption()
        o.set_editor_property("ascii", False)
        o.set_editor_property("export_morph_targets", False)
        o.set_editor_property("level_of_detail", False)
        t.options = o
        ok = unreal.Exporter.run_asset_export_task(t)
        log(f"geexporteerd {ok}: {t.filename}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
