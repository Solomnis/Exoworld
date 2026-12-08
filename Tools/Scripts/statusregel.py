"""Statusregel voor Claude Code die ook het verbruik van het abonnement bewaart (studio/KOSTEN.md).

Claude Code geeft de statusregel JSON met o.a. rate_limits.five_hour / seven_day (used_percentage, resets_at), alleen
voor Pro/Max-abonnees en pas na het eerste antwoord in een sessie (docs: code.claude.com/docs/en/statusline).
Dit script toont "Exoworld | 5u 23% | week 41%" en schrijft bij elke verandering een regel naar
~/.claude/ew_verbruik_log.csv (tijd, sessie, 5u %, week %, week-reset). Niet in git.

Aangezet 2026-12-08 in .claude/settings.local.json (niet in git):
  "statusLine": {"type": "command", "command": "python Tools/Scripts/statusregel.py"}
"""
import csv
import datetime
import json
import os
import sys

LOG = os.path.join(os.path.expanduser("~"), ".claude", "ew_verbruik_log.csv")


def main():
    try:
        d = json.load(sys.stdin)
    except ValueError:
        d = {}
    rl = d.get("rate_limits") or {}
    u5 = (rl.get("five_hour") or {}).get("used_percentage")
    uw = (rl.get("seven_day") or {}).get("used_percentage")
    reset = (rl.get("seven_day") or {}).get("resets_at")
    delen = ["Exoworld"]
    delen.append(f"5u {u5:.0f}%" if u5 is not None else "5u ?")
    delen.append(f"week {uw:.0f}%" if uw is not None else "week ?")
    if uw is not None and uw >= 80:
        delen.append("ALLEEN ACTIEVE ORDER" if uw < 95 else "STOPPEN: opslaan + committen")
    print(" | ".join(delen))
    if uw is None:
        return
    laatste = None
    if os.path.exists(LOG):
        with open(LOG, encoding="utf-8") as fh:
            rijen = list(csv.reader(fh))
            laatste = rijen[-1] if rijen else None
    nieuw = [datetime.datetime.now().isoformat(timespec="minutes"), d.get("session_id", ""),
             f"{u5:.1f}" if u5 is not None else "", f"{uw:.1f}", str(reset or "")]
    if not laatste or laatste[2:4] != nieuw[2:4]:
        with open(LOG, "a", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerow(nieuw)


if __name__ == "__main__":
    main()
