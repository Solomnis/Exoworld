"""Naadloze lus uit een Kimodo-BVH (verfijnronde 2026-11-23: de werkanimaties van 8 s sprongen aan het eind terug).

Zoekt twee momenten i < j waar de houding (alle gewrichten) en de beweging (houding 2 beelden ervoor/erna) het best
overeenkomen, knipt de beweging tot i..j-1 en laat de laatste K beelden overvloeien naar de beelden vlak vóór i (rotaties
met slerp, posities lineair). Het laatste beeld gaat dan naadloos over in het eerste. Langere lussen hebben de voorkeur
(meer afwisseling), met een minimum van --min seconden.

Gebruik:  python Tools/Animation/make_loop.py <in.bvh> [<uit.bvh>] [--min 2.5] [--blend 0.35]
Zonder uit: <naam>L.bvh naast de invoer (daarna bvh_to_fbx.py -> setup_kimodo_retarget.py --only <naam>L -> kimodo_grip.py).
Logt: gekozen i, j, lengte, houdingsverschil (graden, gemiddeld over de gewrichten) vóór en na het overvloeien.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp


def parse(path):
    lines = Path(path).read_text().splitlines()
    m = next(i for i, l in enumerate(lines) if l.strip() == "MOTION")
    chans = []                                      # per gewricht: (naam, [kanalen])
    name = None
    for l in lines[:m]:
        t = l.split()
        if t and t[0] in ("ROOT", "JOINT"):
            name = t[1]
        elif t and t[0] == "CHANNELS":
            chans.append((name, t[2:2 + int(t[1])]))
    ft = float(lines[m + 2].split(":")[1])
    data = np.array([[float(v) for v in l.split()] for l in lines[m + 3:] if l.strip()])
    return lines[:m], chans, ft, data


def layout(chans):
    """Kolommen per gewricht: (positie-kolommen of None, rotatie-kolommen, eulervolgorde in hoofdletters)."""
    out, c = [], 0
    for name, ch in chans:
        pos = [c + k for k, n in enumerate(ch) if n.endswith("position")]
        rot = [c + k for k, n in enumerate(ch) if n.endswith("rotation")]
        order = "".join(ch[k - c][0] for k in rot)
        out.append((name, pos or None, rot, order))
        c += len(ch)
    return out


def main():
    a = sys.argv[1:]
    src = Path(a[0])
    dst = Path(a[1]) if len(a) > 1 and not a[1].startswith("--") else src.with_name(src.stem + "L.bvh")
    min_s = float(a[a.index("--min") + 1]) if "--min" in a else 2.5
    blend_s = float(a[a.index("--blend") + 1]) if "--blend" in a else 0.35
    head, chans, ft, data = parse(src)
    lay = layout(chans)
    n = len(data)
    K = max(2, int(round(blend_s / ft)))
    quats = []                                       # per gewricht: (n,) Rotation
    for name, pos, rot, order in lay:
        quats.append(R.from_euler(order, data[:, rot], degrees=True))
    # houdingsverschil D[i, j] = gemiddelde hoek (graden) tussen alle gewrichten (zonder de wortel)
    D = np.zeros((n, n))
    for q in quats[1:]:
        qa = q.as_quat()
        dot = np.abs(qa @ qa.T).clip(0, 1)
        D += np.degrees(2 * np.arccos(dot))
    D /= len(quats) - 1
    best = None
    lo, hi = K + 2, n - 3
    min_len = int(round(min_s / ft))
    for i in range(lo, n // 2):
        for j in range(i + min_len, hi):
            d = (D[i - 2, j - 2] + D[i, j] + D[i + 2, j + 2]) / 3.0
            score = d + 1.5 * (1.0 - (j - i) / n)          # langere lus licht voorkeur
            if best is None or score < best[0]:
                best = (score, i, j, d)
    _, i, j, d = best
    out = data[i:j].copy()
    # overvloeien: laatste K beelden (j-K..j-1) naar (i-K..i-1)
    for k in range(K):
        w = (k + 1) / (K + 1)
        w = w * w * (3 - 2 * w)
        f_src, f_dst = j - K + k, i - K + k
        row = out[f_src - i]
        for (name, pos, rot, order), q in zip(lay, quats):
            pair = R.from_quat(np.stack([q[f_src].as_quat(), q[f_dst].as_quat()]))
            row[rot] = Slerp([0, 1], pair)([w]).as_euler(order, degrees=True)[0]
            if pos:
                row[pos] = (1 - w) * data[f_src, pos] + w * data[f_dst, pos]
    # na de overvloeiing: verschil tussen het laatste en (het beeld vóór) het eerste
    q_end = [R.from_euler(o, out[-1, r], degrees=True) for _, _, r, o in lay]
    seam = np.mean([np.degrees((qe.inv() * q[i - 1]).magnitude()) for qe, q in zip(q_end[1:], quats[1:])])
    lines = list(head) + ["MOTION", f"Frames: {len(out)}", f"Frame Time: {ft}"]
    lines += [" ".join(f"{v:.6f}" for v in r) for r in out]
    dst.write_text("\n".join(lines) + "\n")
    print(f"[EW] lus {src.name}: beelden {i}..{j - 1} ({(j - i) * ft:.2f} s van {n * ft:.2f} s), houdingsverschil "
          f"{d:.1f} graden, overvloeien {K} beelden, naad na overvloeien {seam:.2f} graden -> {dst.name}")


if __name__ == "__main__":
    main()
