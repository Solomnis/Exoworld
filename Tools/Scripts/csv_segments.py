"""A/B-varianten binnen één CSV-profiel vergelijken (prestatie stap 3, 2026-11-20).

Werkwijze in het spel (Tools/Scripts/Run-ABTest.ps1): per variant `t.MaxFPS 20`, de instellingen, `t.MaxFPS 0`, dan
N seconden meten. De CSV-profiler zet elk console-commando als gebeurtenis in de kolom EVENTS ("Cmd: t.MaxFPS 0");
een stuk loopt van `t.MaxFPS 0` tot de volgende `t.MaxFPS 20` (of `csvprofile stop`). Per stuk worden de eerste en
laatste `--trim` beelden overgeslagen (instellingen die inwerken, de HighResShot aan het eind).

Let op: bij `csvprofile start` midden in het spel komen er tijdens de opname kolommen bij; de volledige kopregel staat
dan ONDERAAN het bestand ([HasHeaderRowAtEnd]). Dit script gebruikt die.

Gebruik:  python Tools/Scripts/csv_segments.py <profiel.csv> [--names A,B,C,...] [--trim 60] [--top 8]
"""
import csv
import statistics as st
import sys


def main():
    args = sys.argv[1:]
    path = args[0]
    names = args[args.index("--names") + 1].split(",") if "--names" in args else []
    trim = int(args[args.index("--trim") + 1]) if "--trim" in args else 60
    top = int(args[args.index("--top") + 1]) if "--top" in args else 8
    gtn = int(args[args.index("--gt") + 1]) if "--gt" in args else 0     # grootste game-thread-posten per stuk
    csv.field_size_limit(10 ** 9)
    rows = list(csv.reader(open(path, encoding="utf-8", errors="ignore")))
    h = rows[0]
    data = rows[1:]
    tail = [i for i, r in enumerate(data) if r and r[0] == "[HasHeaderRowAtEnd]"]
    if tail:
        k = tail[0]
        h = data[k - 1]                     # de volledige kopregel staat net boven de metadata
        data = data[:k - 1]
    col = {k: i for i, k in enumerate(h)}
    ev_i = col.get("EVENTS", 0)

    def f(r, k):
        i = col.get(k)
        if i is None or i >= len(r):
            return None
        try:
            return float(r[i])
        except ValueError:
            return None
    segs, start = [], None
    for i, r in enumerate(data):
        ev = r[ev_i] if ev_i < len(r) else ""
        if "Cmd: t.MaxFPS 20" in ev or "csvprofile stop" in ev:
            if start is not None:
                segs.append(list(range(start, i)))
                start = None
        if "Cmd: t.MaxFPS 0" in ev:
            start = i + 1
    if start is not None:
        segs.append(list(range(start, len(data))))
    segs = [s[trim:-trim] for s in segs if len(s) > 2 * trim + 30]
    gpu_cols = [k for k in h if k.startswith("GPU/")]
    print(f"{len(segs)} stukken")
    base = None
    gbase = None
    for n, s in enumerate(segs):
        name = names[n] if n < len(names) else f"stuk {n}"
        g = st.median(v for v in (f(data[i], "GPUTime") for i in s) if v is not None)
        fr = st.median(v for v in (f(data[i], "FrameTime") for i in s) if v is not None)
        gtv = [v for v in (f(data[i], "GameThreadTime") for i in s) if v is not None]
        rtv = [v for v in (f(data[i], "RenderThreadTime") for i in s) if v is not None]
        gt, rt = (st.median(gtv) if gtv else 0.0), (st.median(rtv) if rtv else 0.0)
        gbase = gbase if gbase is not None else gt
        base = base if base is not None else g
        costs = []
        for k in gpu_cols:
            vals = [v for v in (f(data[i], k) for i in s) if v is not None]
            if vals:
                costs.append((st.median(vals), k))
        costs = sorted(costs, reverse=True)[:top]
        print(f"{name:<12} {len(s):5d} b  GPU {g:6.2f} ms ({g - base:+.2f})  frame {fr:6.2f}  GT {gt:5.2f} ({gt - gbase:+.2f})"
              f"  RT {rt:5.2f}  "
              + "  ".join(f"{k[4:]} {v:.2f}" for v, k in costs))
        if gtn:
            gts = []
            for k in h:
                if k.startswith("Exclusive/GameThread/"):
                    vals = [v for v in (f(data[i], k) for i in s) if v is not None]
                    if vals:
                        gts.append((st.mean(vals), k[21:]))
            print("             GT: " + "  ".join(f"{k} {v:.2f}" for v, k in sorted(gts, reverse=True)[:gtn]))


if __name__ == "__main__":
    main()
