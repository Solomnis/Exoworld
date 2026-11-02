"""Neemt de (private) exportcode van de Procedural Vegetation Editor over in onze eigen plugin
Plugins/EWVegetationTools, zodat bomen met een commando geexporteerd kunnen worden (ew.PVExport).

Epic heeft PV::Export::ExportCollectionAsMesh niet geexporteerd uit de editor-DLL; daarom een kopie
met kleine aanpassingen (geen UPVExportEntry, eigen logcategorie). Opnieuw draaien na een engine-update:
    python Tools/Unreal/vendor_pv_export.py
"""
import pathlib, re, sys

ENGINE = pathlib.Path(r"C:\Program Files (x86)\UE_5.8\Engine")
SRC = ENGINE / "Plugins/Experimental/ProceduralVegetationEditor/Source/ProceduralVegetationEditor/Private/Helpers"
DST = pathlib.Path(__file__).resolve().parents[2] / "Plugins/EWVegetationTools/Source/EWVegetationTools/Private"

HEADER_NOTE = "// Overgenomen uit de Procedural Vegetation Editor (UE 5.8) door Tools/Unreal/vendor_pv_export.py. Niet met de hand wijzigen.\n"


def must_sub(text, old, new, count=1):
    if old not in text:
        sys.exit(f"Niet gevonden (engine gewijzigd?): {old[:80]!r}")
    return text.replace(old, new, count)


def main():
    h = (SRC / "PVExportHelper.h").read_text(encoding="utf-8-sig")
    c = (SRC / "PVExportHelper.cpp").read_text(encoding="utf-8-sig")

    # --- header
    h = must_sub(h, '#include "Exporter/PVExporter.h"', '#include "Params/PVExportParams.h"')
    h = must_sub(h, "class UPVExportEntry;\n", "")
    h = re.sub(r"const TObjectPtr<UPVExportEntry>& ExportEntry,",
               "const FPVExportParams& ExportParams,\n\t\tbool bInExportFoliage,", h)
    if "UPVExportEntry" in h:
        sys.exit("UPVExportEntry nog in header")

    # --- cpp
    c = must_sub(c, '#include "Helpers/PVExportHelper.h"', '#include "EWPVExportHelper.h"')
    c = must_sub(c, '#include "ProceduralVegetationEditorModule.h"\n', '#include "EWVegetationTools.h"\n')
    c = must_sub(c, '#include "Exporter/PVExporter.h"\n', "")
    c = c.replace("LogProceduralVegetationEditor", "LogEWVegetation")
    c = must_sub(c, "const TObjectPtr<UPVExportEntry>& ExportEntry,",
                 "const FPVExportParams& ExportParams,\n\t\tbool bInExportFoliage,")
    c = must_sub(c, "const FPVExportParams& ExportParams = ExportEntry->Settings->ExportSettings;", "")
    c = must_sub(c, "ExportEntry->bExportFoliage", "bInExportFoliage")
    if "ExportEntry" in c:
        sys.exit("ExportEntry nog in cpp: " + str([m.start() for m in re.finditer("ExportEntry", c)]))

    DST.mkdir(parents=True, exist_ok=True)
    (DST / "EWPVExportHelper.h").write_text(HEADER_NOTE + h, encoding="utf-8")
    (DST / "EWPVExportHelper.cpp").write_text(HEADER_NOTE + c, encoding="utf-8")
    print("[EW] exportcode overgenomen naar", DST)


if __name__ == "__main__":
    main()
