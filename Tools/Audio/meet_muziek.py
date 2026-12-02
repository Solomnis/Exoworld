"""Meet muziekbestanden (Claude kan niet luisteren, dus meten): lengte, luidheid (LUFS, ITU-R BS.1770 via pyloudnorm),
piek, clipping, stiltes, luidheid per 10 s (opbouw) en hoeveel energie boven 8 kHz zit (helderheid/scherpte).

Gebruik: C:/Users/<naam>/.ew-tools/midi-venv/Scripts/python.exe Tools/Audio/meet_muziek.py <map of wav> [...]
Schrijft een tabel naar stdout (markdown) en meting.json naast de bestanden.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pyloudnorm as pyln
import soundfile as sf


def measure(path):
    x, sr = sf.read(str(path), always_2d=True, dtype="float64")
    mono = x.mean(1)
    dur = len(x) / sr
    lufs = pyln.Meter(sr).integrated_loudness(x) if dur > 0.5 else float("nan")
    peak = np.abs(x).max()
    clip = int((np.abs(x) >= 0.999).sum())
    win = int(0.5 * sr)
    frames = mono[: len(mono) // win * win].reshape(-1, win)
    rms_db = 20 * np.log10(np.sqrt((frames ** 2).mean(1)) + 1e-12)
    silent = rms_db < -50
    runs, cur = [], 0
    for s in silent:
        cur = cur + 1 if s else 0
        if cur == 2:
            runs.append(1)  # a silence of >= 1 s starts
    sil_s = silent.sum() * 0.5
    seg = int(10 * sr)
    per10 = [round(20 * np.log10(np.sqrt((mono[i:i + seg] ** 2).mean()) + 1e-12), 1) for i in range(0, len(mono) - sr, seg)]
    spec = np.abs(np.fft.rfft(mono * np.hanning(len(mono)))) ** 2
    f = np.fft.rfftfreq(len(mono), 1 / sr)
    hf = 100 * spec[f > 8000].sum() / spec.sum()
    centroid = (f * spec).sum() / spec.sum()
    return dict(bestand=path.name, duur_s=round(dur, 1), sr=sr, lufs=round(lufs, 1), piek_dbfs=round(20 * np.log10(peak + 1e-12), 1),
                clip_samples=clip, stilte_s=sil_s, stiltes_1s=len(runs), rms_per_10s_db=per10,
                energie_boven_8k_pct=round(hf, 2), zwaartepunt_hz=int(centroid))


def main():
    files = []
    for a in sys.argv[1:]:
        p = Path(a)
        files += sorted(p.glob("*.wav")) if p.is_dir() else [p]
    rows = [measure(f) for f in files]
    print("| bestand | duur s | LUFS | piek dBFS | clip | stilte s | dB per 10 s | >8 kHz % | zwaartepunt Hz |")
    print("|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['bestand']} | {r['duur_s']} | {r['lufs']} | {r['piek_dbfs']} | {r['clip_samples']} | {r['stilte_s']} | "
              f"{' / '.join(str(v) for v in r['rms_per_10s_db'])} | {r['energie_boven_8k_pct']} | {r['zwaartepunt_hz']} |")
    by_dir = {}
    for f, r in zip(files, rows):
        by_dir.setdefault(f.parent, []).append(r)
    for d, rs in by_dir.items():
        (d / "meting.json").write_text(json.dumps(rs, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
