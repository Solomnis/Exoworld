"""Leest de muziek uit Config/EWMuziek.json ("bronnen": naam -> wav-pad vanaf de repo) in als SoundWave in
/Game/Exoworld/Shared/Audio/Muziek (2026-12-02, UEWMusicSubsystem). Bestaat een asset al, dan wordt hij vervangen.
De wav-bestanden staan niet in git (Saved/Muziek/). Logregels: [EW] muziek-import: ...

  py "<repo>/Tools/Unreal/setup_music.py"
"""
import json
from pathlib import Path

import unreal

REPO = Path(__file__).resolve().parents[2]
DEST = "/Game/Exoworld/Shared/Audio/Muziek"


def log(m):
    unreal.log_warning(f"[EW] muziek-import: {m}")


cfg = json.loads((REPO / "Config" / "EWMuziek.json").read_text(encoding="utf-8"))
tasks = []
for name, rel in cfg.get("bronnen", {}).items():
    src = REPO / rel
    if not src.exists():
        log(f"FOUT: {src} ontbreekt")
        continue
    t = unreal.AssetImportTask()
    t.filename = str(src)
    t.destination_path = DEST
    t.destination_name = name
    t.automated = True
    t.replace_existing = True
    t.save = True
    tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for t in tasks:
    path = f"{DEST}/{t.destination_name}"
    a = unreal.load_asset(path)
    log(f"{path}: {'ok, ' + format(a.get_editor_property('duration'), '.0f') + ' s' if a else 'MISLUKT'}")
log("klaar")
