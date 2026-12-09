"""Vat een Unreal CSV-profiel + VRAM-log samen als Markdown-rapport.

Gebruik: python analyze_perf_csv.py <profiel.csv> <vram.csv> <uit.md> [--warmup N] [--profile P] [--map M] [--res WxH]
"""
import argparse
import csv
import statistics
import sys
from datetime import date

# Kolommen uit de CSV-profiler (zelfde als 'stat unit'), in ms
STATS = [
    ("FrameTime", "Frame"),
    ("GPUTime", "GPU"),
    ("GameThreadTime", "Game thread (CPU)"),
    ("RenderThreadTime", "Render thread (CPU)"),
    ("RHIThreadTime", "RHI thread (CPU)"),
]
BUDGET_MS = 1000.0 / 60.0


def read_profile(path):
    csv.field_size_limit(sys.maxsize // 2)  # de metadata-rij (o.a. commandline) kan erg lang zijn
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        rows = list(csv.reader(f))
    header = rows[0]
    frames, metadata = [], {}
    for row in rows[1:]:
        if not row:
            continue
        if row[0].startswith("["):
            # metadata-rij: [Sleutel],waarde,[Sleutel],waarde,...
            for key, value in zip(row[0::2], row[1::2]):
                metadata[key.strip("[]")] = value
            continue
        if row == header:
            continue
        frames.append(row)
    return header, frames, metadata


def percentile(values, p):
    values = sorted(values)
    k = (len(values) - 1) * p / 100.0
    lo, hi = int(k), min(int(k) + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (k - lo)


def column(header, frames, name):
    if name not in header:
        return None
    i = header.index(name)
    out = []
    for row in frames:
        try:
            out.append(float(row[i]))
        except (ValueError, IndexError):
            pass
    return out


def read_vram(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [float(r["vram_mib"]) for r in csv.DictReader(f) if r["vram_mib"].strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("profile_csv")
    ap.add_argument("vram_csv")
    ap.add_argument("out_md")
    ap.add_argument("--warmup", type=int, default=900)
    ap.add_argument("--profile", default="?")
    ap.add_argument("--map", default="?")
    ap.add_argument("--res", default="?")
    ap.add_argument("--build", default="editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller")
    a = ap.parse_args()

    header, frames, meta = read_profile(a.profile_csv)
    measured = frames[a.warmup:]
    if len(measured) < 100:
        raise SystemExit(f"Te weinig frames na warm-up: {len(measured)} van {len(frames)}")

    lines = [
        f"# Prestatiemeting {date.today().isoformat()} — {a.map.split('/')[-1]} · {a.profile}",
        "",
        f"- Kaart: `{a.map}` · profiel **{a.profile}** · {a.res} volledig scherm · VSync uit",
        f"- Build: {a.build}",
        f"- Frames: {len(measured)} gemeten (eerste {a.warmup} overgeslagen als warm-up)",
        f"- Hardware: {meta.get('gpu', '?')} (driver {meta.get('gpudriver', '?')}) · {meta.get('cpu', '?').split('|')[-1]}",
        "",
        "| ms | gemiddeld | mediaan | p95 | p99 | max |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, label in STATS:
        values = column(header, measured, name)
        if not values:
            continue
        lines.append(f"| {label} | {statistics.mean(values):.2f} | {statistics.median(values):.2f} | "
                     f"{percentile(values, 95):.2f} | {percentile(values, 99):.2f} | {max(values):.2f} |")

    frame = column(header, measured, "FrameTime")
    gpu = column(header, measured, "GPUTime") or []
    lines += [
        "",
        f"- Gemiddelde fps: **{1000.0 / statistics.mean(frame):.0f}** "
        f"(1% low: {1000.0 / percentile(frame, 99):.0f} fps)",
        f"- Frames boven het budget van 16,7 ms (60 fps): {sum(v > BUDGET_MS for v in frame) / len(frame):.1%}",
    ]
    if gpu:
        bound = "GPU" if statistics.median(gpu) >= statistics.median(frame) * 0.9 else "CPU"
        lines.append(f"- Begrensd door: **{bound}** (op basis van mediaan GPU-tijd t.o.v. frametijd)")

    vram = read_vram(a.vram_csv)
    if vram:
        lines.append(f"- VRAM (hele GPU, nvidia-smi): piek **{max(vram):.0f} MiB**, "
                     f"mediaan {statistics.median(vram):.0f} MiB")

    with open(a.out_md, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
