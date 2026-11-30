"""Verplaatst de 3D-gezichtspunten van een MetaHuman stap voor stap naar de punten in een portret van voren.

  py "<pad>/face_sculpt.py" --char /Game/.../MHC_X --map "<koppeling.json>" --targets "<punten.json>"
     [--steps 12] [--strength 0.5] [--max 0.8] [--dry]
--char     NIET-gerigd character dat wordt aangepast (gebruik een kopie)
--map      {"<nummer bij het vaste model>": <nummer bij --char>} uit Tools/Scripts/face_map.py (bekijk de tekening eerst)
--targets  {"<nummer bij het vaste model>": [x, y, gewicht]} in pixels (y omlaag), zoals voor face_fit.py
--max      grootste totale verplaatsing per punt in cm; --dry = alleen rekenen en loggen, niets bewaren

De nummers verschillen per character, en hoofden ook in grootte: daarom een aparte, gecontroleerde koppeling. Met minder
dan 10 gekoppelde doelpunten stopt het script. Alleen links/rechts en omhoog/omlaag (een portret heeft geen diepte).
Bewaart alleen als de afwijking kleiner is geworden. Logregels: [EW] vormen: ...
"""
import json
import math
import sys

import unreal

ARGS = list(sys.argv)


def arg(name, default=None):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else default


def log(msg):
    unreal.log_warning(f"[EW] vormen: {msg}")


sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)


def points(char):
    return [(p.x, p.y, p.z) for p in sub.get_face_landmarks(char)]


def fit_target(cur, tgt, w):
    """Legt het portret (tgt) op het gezicht (cur): schaal, draaiing en verschuiving; geeft de doelen in cm."""
    s = sum(w)
    mc = [sum(k * p[i] for k, p in zip(w, cur)) / s for i in (0, 1)]
    mt = [sum(k * p[i] for k, p in zip(w, tgt)) / s for i in (0, 1)]
    a = b = n = 0.0
    for k, c, t in zip(w, cur, tgt):
        cx, cz, tx, tz = c[0] - mc[0], c[1] - mc[1], t[0] - mt[0], t[1] - mt[1]
        a += k * (tx * cx + tz * cz)
        b += k * (tx * cz - tz * cx)
        n += k * (tx * tx + tz * tz)
    a, b = a / n, b / n
    return [(a * (t[0] - mt[0]) - b * (t[1] - mt[1]) + mc[0], b * (t[0] - mt[0]) + a * (t[1] - mt[1]) + mc[1]) for t in tgt]


def main():
    target = {int(k): v for k, v in json.load(open(arg("--targets"), encoding="utf-8")).items()}
    steps, strength, limit = int(arg("--steps", "12")), float(arg("--strength", "0.5")), float(arg("--max", "0.8"))
    char = unreal.load_asset(arg("--char"))
    mapping = {int(k): v for k, v in json.load(open(arg("--map"), encoding="utf-8")).items()}
    if not char:
        raise RuntimeError("--char ontbreekt")
    err = first = 0.0
    if not sub.try_add_object_to_edit(char):
        raise RuntimeError("--char is niet te bewerken")
    try:
        if sub.can_build_meta_human(char):
            raise RuntimeError("--char is al gerigd; maak eerst een ongerigde kopie")
        coeffs = list(sub.get_face_model_coefficients(char))
        own = points(char)
        pairs = [(k, mapping[k]) for k in target if k in mapping]
        log(f"{len(pairs)} van {len(target)} doelpunten gekoppeld (zonder: {sorted(set(target) - set(mapping))})")
        if len(pairs) < 10:
            raise RuntimeError("te weinig doelpunten gekoppeld")

        ids = [j for _, j in pairs]
        tgt = [(target[k][0], -target[k][1]) for k, _ in pairs]
        w = [target[k][2] for k, _ in pairs]
        lookup = {k: j for k, j in pairs}

        def measure():
            p = points(char)
            cur = [(p[j][0], p[j][2]) for j in ids]
            goal = fit_target(cur, tgt, w)
            eye = math.dist(p[lookup[22]][::2], p[lookup[18]][::2])
            err = math.sqrt(sum(k * math.dist(c, g) ** 2 for k, c, g in zip(w, cur, goal)) / sum(w)) / eye
            return p, cur, goal, err

        start = [own[j] for j in ids]
        p, cur, goal, err = measure()
        first, keep = err, list(coeffs)
        log(f"begin: afwijking {100 * err:.2f}% van de oogafstand")
        for n in range(steps):
            deltas = []
            for (c, g, s) in zip(cur, goal, start):
                dx, dz = strength * (g[0] - c[0]), strength * (g[1] - c[1])
                tx, tz = c[0] + dx - s[0], c[1] + dz - s[2]
                total = math.hypot(tx, tz)
                if total > limit:
                    dx, dz = s[0] + tx * limit / total - c[0], s[2] + tz * limit / total - c[1]
                deltas.append(unreal.Vector(dx, 0.0, dz))
            sub.translate_face_landmarks(char, ids, deltas)
            p, cur, goal, new = measure()
            log(f"stap {n + 1}: {100 * new:.2f}%")
            if new >= err - 1e-5:
                sub.set_face_model_coefficients(char, keep)   # terug naar de beste stap
                break
            err, keep = new, list(sub.get_face_model_coefficients(char))
        p, cur, goal, err = measure()
        far = max(math.dist(a, p[j]) for a, j in zip(start, ids))
        log(f"einde: {100 * first:.2f}% -> {100 * err:.2f}%, grootste verplaatsing {10 * far:.1f} mm; per punt (%): " + ", ".join(
            f"{k}: {100 * math.dist(c, g) / math.dist(p[lookup[22]][::2], p[lookup[18]][::2]):.1f}" for (k, _), c, g in zip(pairs, cur, goal)))
        if "--dry" in ARGS:
            log("proef: niets bewaard")
        elif err < first:
            sub.commit_face_state(char)
        else:
            log("niet beter: niets bewaard")
    finally:
        sub.remove_object_to_edit(char)
    if "--dry" not in ARGS and err < first:
        unreal.EditorAssetLibrary.save_asset(arg("--char"), False)
        log("bewaard")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FOUT: {type(e).__name__} {e}")
log("klaar")
