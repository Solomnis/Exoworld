"""Gezichtspunten in portretten zoeken (TrackFaceLandmarksFromImage van de MetaHuman-editor) en als JSON bewaren.

Unreal's Python kan geen PNG lezen: zet een beeld eerst om naar ruwe RGB met Tools/Scripts/face_fit.py (dat doet alles).
  py "<pad>/face_landmarks.py" --jobs <lijst.json>     lijst: [{"raw": pad, "w": n, "h": n, "out": pad.json}, ...]
Alleen lokaal (NNE-model in de plugin), er gaat niets naar een server. Logregels: [EW] punten: ...
"""
import json
import sys

import unreal

ARGS = list(sys.argv)
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
jobs = json.load(open(ARGS[ARGS.index("--jobs") + 1], encoding="utf-8"))
for job in jobs:
    try:
        raw = open(job["raw"], "rb").read()
        w, h = job["w"], job["h"]
        if len(raw) != w * h * 3:
            raise ValueError(f"{len(raw)} bytes, verwacht {w * h * 3}")
        pixels = [unreal.Color(r=raw[i], g=raw[i + 1], b=raw[i + 2], a=255) for i in range(0, len(raw), 3)]
        res = sub.track_face_landmarks_from_image(pixels, w, h)
        curves = res[-1] if isinstance(res, tuple) else res
        out = {}
        for name, pts in (curves.items() if curves else []):
            points = pts.get_editor_property("tracking_points")
            out[str(name)] = [[p.x, p.y] for p in points]
        json.dump({"w": w, "h": h, "curves": out}, open(job["out"], "w", encoding="utf-8"))
        unreal.log_warning(f"[EW] punten: {job['out']}: {len(out)} lijnen, {sum(len(v) for v in out.values())} punten")
    except Exception as e:  # noqa: BLE001
        unreal.log_warning(f"[EW] punten: FOUT {job.get('raw')}: {type(e).__name__} {e}")
unreal.log_warning("[EW] punten: klaar")
