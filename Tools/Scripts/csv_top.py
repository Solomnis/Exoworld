"""Toont de duurste kolommen uit een CSV-prestatieprofiel (Unreal CSV-profiler), gemiddeld per beeld.

Gebruik:  python Tools/Scripts/csv_top.py [profiel.csv] [--prefix GPU/] [--skip 300] [--n 25]
          zonder profiel: het nieuwste in %LOCALAPPDATA%/UnrealEngine/5.8/Saved/Profiling/CSV of Saved/Profiling/CSV.
Voorbeelden: --prefix GPU/ (per GPU-stap, met r.GPUCsvStatsEnabled 1), --prefix Exclusive/GameThread/,
             --prefix Exclusive/RenderThread/, --prefix SceneCulling/
"""
import argparse
import csv
import glob
import os
import statistics
from pathlib import Path

csv.field_size_limit(10 ** 9)
REPO = Path(__file__).resolve().parents[2]


def newest():
    files = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%/UnrealEngine/5.8/Saved/Profiling/CSV/*.csv"))
    files += glob.glob(str(REPO / "Saved/Profiling/CSV/*.csv"))
    return max(files, key=os.path.getmtime)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--prefix", default="GPU/")
    ap.add_argument("--skip", type=int, default=300)
    ap.add_argument("--n", type=int, default=25)
    a = ap.parse_args()
    path = a.csv or newest()
    rows = list(csv.reader(open(path, encoding="utf-8", errors="ignore")))
    h = rows[0]
    data = [r for r in rows[1:] if len(r) >= len(h) - 1][a.skip:]
    print(f"{path}: {len(data)} beelden")

    def mean(c):
        i = h.index(c)
        v = []
        for r in data:
            try:
                v.append(float(r[i]))
            except ValueError:
                pass
        return statistics.mean(v) if v else 0.0
    top = sorted(((mean(c), c) for c in h if c.startswith(a.prefix)), reverse=True)[:a.n]
    for v, c in top:
        print(f"{v:9.2f}  {c}")


if __name__ == "__main__":
    main()
