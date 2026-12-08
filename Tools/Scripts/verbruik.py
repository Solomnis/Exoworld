"""Verbruik van het Claude-abonnement uit de lokale Claude Code-logs (studio/KOSTEN.md).

    python Tools/Scripts/verbruik.py                  # per dag: sessies, berichten, tokens
    python Tools/Scripts/verbruik.py --van 2026-12-08 # vanaf een datum
    python Tools/Scripts/verbruik.py --week           # laatste weekpercentages uit de statusregel-log

Bron: ~/.claude/projects/*/*.jsonl (elk antwoord van het model heeft message.usage). Telt alleen wat er staat; dubbele
regels (zelfde message.id) één keer. Subagents staan in dezelfde map (subagents/) en tellen mee.
Weekpercentage: alleen als de statusregel het logt (Tools/Scripts/statusregel.py -> ~/.claude/ew_verbruik_log.csv,
staat NIET in git; zie KOSTEN.md). Anders: onbekend.
"""
import argparse
import collections
import csv
import glob
import json
import os

HOME = os.path.expanduser("~")
LOGS = os.path.join(HOME, ".claude", "projects")
WEEKLOG = os.path.join(HOME, ".claude", "ew_verbruik_log.csv")
VELDEN = ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")


def tel(van):
    dagen = collections.defaultdict(lambda: {"sessies": set(), "berichten": 0, **{v: 0 for v in VELDEN}})
    gezien = set()
    for f in glob.glob(os.path.join(LOGS, "**", "*.jsonl"), recursive=True):
        try:
            fh = open(f, encoding="utf-8")
        except OSError:
            continue
        with fh:
            for regel in fh:
                try:
                    r = json.loads(regel)
                except ValueError:
                    continue
                m = r.get("message") if isinstance(r, dict) else None
                if not isinstance(m, dict) or "usage" not in m:
                    continue
                mid = m.get("id") or r.get("uuid")
                if mid in gezien:
                    continue
                gezien.add(mid)
                dag = (r.get("timestamp") or "")[:10]
                if not dag or (van and dag < van):
                    continue
                d = dagen[dag]
                d["sessies"].add(r.get("sessionId"))
                d["berichten"] += 1
                for v in VELDEN:
                    d[v] += int(m["usage"].get(v) or 0)
    return dagen


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--van", default="")
    p.add_argument("--week", action="store_true")
    a = p.parse_args()
    if a.week:
        if not os.path.exists(WEEKLOG):
            print("weekpercentage: onbekend (geen statusregel-log)")
            return
        rijen = list(csv.reader(open(WEEKLOG, encoding="utf-8")))
        for r in rijen[-5:]:
            print(", ".join(r))
        return
    print("dag         sessies berichten   invoer   uitvoer  cache-schrijf  cache-lees")
    for dag, d in sorted(tel(a.van).items()):
        print(f"{dag}  {len(d['sessies']):7d} {d['berichten']:9d} {d['input_tokens']:8d} {d['output_tokens']:9d}"
              f" {d['cache_creation_input_tokens']:14d} {d['cache_read_input_tokens']:11d}")


if __name__ == "__main__":
    main()
