"""Haperingen in een CSV-prestatieprofiel: welke onderdelen kosten in de trage beelden meer dan in de normale?

Gebruik:  python Tools/Scripts/csv_hitches.py [profiel.csv] [--slow 25] [--normal 20] [--skip 300] [--n 20]
          zonder profiel: het nieuwste (zie csv_top.py). Toont het aantal trage beelden, waar ze zitten (beeldnummers,
          groepjes = één gebeurtenis zoals een cel die laadt) en de onderdelen met het grootste verschil.
"""
import argparse
import csv
import statistics

from csv_top import newest

csv.field_size_limit(10 ** 9)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--slow", type=float, default=25.0)
    ap.add_argument("--normal", type=float, default=20.0)
    ap.add_argument("--skip", type=int, default=300)
    ap.add_argument("--n", type=int, default=20)
    a = ap.parse_args()
    path = a.csv or newest()
    rows = list(csv.reader(open(path, encoding="utf-8", errors="ignore")))
    h = rows[0]
    col = {c: i for i, c in enumerate(h)}
    data = [r for r in rows[1:] if len(r) >= len(h) - 1][a.skip:]

    def val(r, c):
        try:
            return float(r[col[c]])
        except (ValueError, KeyError, IndexError):
            return 0.0
    slow = [r for r in data if val(r, "FrameTime") > a.slow]
    norm = [r for r in data if val(r, "FrameTime") < a.normal]
    idx = [i for i, r in enumerate(data) if val(r, "FrameTime") > a.slow]
    groups, start = [], None
    for k, i in enumerate(idx):
        if start is None:
            start = i
        if k == len(idx) - 1 or idx[k + 1] - i > 5:
            groups.append((start, i))
            start = None
    print(f"{path}\n{len(slow)} trage beelden (>{a.slow} ms) van {len(data)}, in {len(groups)} groepjes: "
          f"{', '.join(f'{s}-{e}' for s, e in groups[:25])}")
    if not slow or not norm:
        return
    cols = [c for c in h if c.startswith(("Exclusive/GameThread/", "Exclusive/RenderThread/", "GameThreadTime",
                                          "RenderThreadTime", "GPUTime", "RHIThreadTime"))]
    diff = []
    for c in cols:
        s = statistics.mean(val(r, c) for r in slow)
        n = statistics.mean(val(r, c) for r in norm)
        diff.append((s - n, s, n, c))
    diff.sort(reverse=True)
    for d, s, n, c in diff[:a.n]:
        print(f"{d:7.2f} ms extra  (traag {s:6.2f}, normaal {n:6.2f})  {c}")


if __name__ == "__main__":
    main()
