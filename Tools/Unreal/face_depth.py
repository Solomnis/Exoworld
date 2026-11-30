"""Verplaatst 3D-gezichtspunten van een NIET-gerigde MetaHuman naar voren/achteren (profiel), op een nieuwe kopie.

  py "<pad>/face_depth.py" --src /Game/.../MHC_X --dst /Game/.../MHC_Y --moves "<verschuivingen.json>" [--steps 8] [--max 0.4]
--moves  {"<puntnummer van --src zelf>": cm} (+ = naar voren, y). Alleen diepte: het vooraanzicht is al apart gepast
         (face_sculpt.py). De nummers verschillen per character, dus eerst tekenen met face_points3d.py (--base = --src).
--max    grootste verschuiving per punt in cm (grotere waarden worden afgekapt).
Stopt als --dst al bestaat. Logt per punt gevraagd/gehaald en hoeveel x en z van de andere punten zijn meebewogen.
Logregels: [EW] diepte: ...
"""
import json
import sys

import unreal

ARGS = list(sys.argv)


def arg(name, default=None):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else default


def log(msg):
    unreal.log_warning(f"[EW] diepte: {msg}")


sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)


def points(char):
    return [(p.x, p.y, p.z) for p in sub.get_face_landmarks(char)]


def main():
    src, dst = arg("--src"), arg("--dst")
    steps, limit = int(arg("--steps", "8")), float(arg("--max", "0.4"))
    moves = {int(k): max(-limit, min(limit, v)) for k, v in json.load(open(arg("--moves"), encoding="utf-8")).items()}
    if unreal.EditorAssetLibrary.does_asset_exist(dst):
        raise RuntimeError(f"{dst} bestaat al")
    char = unreal.EditorAssetLibrary.duplicate_asset(src, dst)
    if not char or not sub.try_add_object_to_edit(char):
        raise RuntimeError("kopie niet te bewerken")
    try:
        if sub.can_build_meta_human(char):
            raise RuntimeError("al gerigd; kies een ongerigd character")
        begin = points(char)
        ids = sorted(moves)
        goal = {i: begin[i][1] + moves[i] for i in ids}
        for _ in range(steps):
            p = points(char)
            sub.translate_face_landmarks(char, ids, [unreal.Vector(0.0, 0.6 * (goal[i] - p[i][1]), 0.0) for i in ids])
        end = points(char)
        for i in ids:
            log(f"punt {i}: gevraagd {10 * moves[i]:+.1f} mm, gehaald {10 * (end[i][1] - begin[i][1]):+.1f} mm "
                f"(x {10 * (end[i][0] - begin[i][0]):+.1f}, z {10 * (end[i][2] - begin[i][2]):+.1f})")
        rest = sorted(((max(abs(e[0] - b[0]), abs(e[2] - b[2])), i) for i, (b, e) in enumerate(zip(begin, end))), reverse=True)
        log("vooraanzicht meebewogen (x/z, mm): " + ", ".join(f"{i}: {10 * d:.1f}" for d, i in rest[:8]))
        sub.commit_face_state(char)
    finally:
        sub.remove_object_to_edit(char)
    log(f"bewaard: {unreal.EditorAssetLibrary.save_asset(dst, False)} ({dst})")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
