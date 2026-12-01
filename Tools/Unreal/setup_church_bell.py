"""Kerkklok importeren (2026-12-01, blok 1.4 d): Art/Export/Audio/SW_Kerkklok.wav -> /Game/Exoworld/Shared/Audio/SW_Kerkklok.
Eerst: python Tools/Audio/gen_kerkklok.py. Het luiden zelf doet UEWChurchBellSubsystem (C++); niets op de kaart.

Gebruik (editor):  py "<repo>/Tools/Unreal/setup_church_bell.py"
"""
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
AUDIO_DIR = "/Game/Exoworld/Shared/Audio"


def log(m):
    unreal.log_warning(f"[EW] kerkklok: {m}")


wav = REPO / "Art/Export/Audio/SW_Kerkklok.wav"
if not wav.exists():
    log(f"geen {wav}; eerst python Tools/Audio/gen_kerkklok.py")
else:
    t = unreal.AssetImportTask()
    t.filename = str(wav)
    t.destination_path = AUDIO_DIR
    t.destination_name = "SW_Kerkklok"
    t.replace_existing = True
    t.automated = True
    t.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    log(f"geluid: {list(t.imported_object_paths)}")
log("klaar")
