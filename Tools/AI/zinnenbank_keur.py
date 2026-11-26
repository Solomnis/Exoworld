"""Nagekeken keuze uit Saved/NPCZinnen/bank_kandidaten.json -> Config/EWZinnenBank.json (Claude, met de hand).

Gebruik: python Tools/AI/zinnenbank_keur.py <keuze.json> [--extra <eerdere kandidaten.json>]   met {"<rol>": {"<sleutel>": ["zin", ...]}}
Alleen zinnen die letterlijk in de kandidaten staan worden overgenomen (geen eigen tekst erbij).
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
KAND = REPO / "Saved" / "NPCZinnen" / "bank_kandidaten.json"
BANK = REPO / "Config" / "EWZinnenBank.json"

kand = json.loads(KAND.read_text(encoding="utf-8"))["zinnen"]
# extra kandidatenbestanden (eerdere rondes): --extra pad
if "--extra" in sys.argv:
    for sl, per in json.loads(Path(sys.argv[sys.argv.index("--extra") + 1]).read_text(encoding="utf-8"))["zinnen"].items():
        for rol, zinnen in per.items():
            kand.setdefault(sl, {}).setdefault(rol, [])
            kand[sl][rol] = kand[sl][rol] + [z for z in zinnen if z not in kand[sl][rol]]
keuze = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
bank = json.loads(BANK.read_text(encoding="utf-8")) if BANK.exists() else {
    "_opmerking": "Zinnenbank: gemaakt door Qwen3 4B (Tools/AI/npc_zinnenbank.py), met de hand gekozen "
                  "(Tools/AI/zinnenbank_keur.py). Sleutel (GetLineKey) -> beroep (heel woord uit de naam) of _algemeen "
                  "-> zinnen. Na wijzigen: ew.ReloadGevoelensZinnen.", "zinnen": {}}
n = 0
for rol, per in keuze.items():
    for sleutel, zinnen in per.items():
        bron = kand.get(sleutel, {}).get(rol, [])
        for z in zinnen:
            if z not in bron:
                sys.exit(f"niet in de kandidaten: {rol}/{sleutel}: {z}")
        bank["zinnen"].setdefault(sleutel, {})[rol] = zinnen
        n += len(zinnen)
BANK.write_text(json.dumps(bank, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"[EW] zinnenbank: {n} zinnen gezet, totaal {sum(len(v) for s in bank['zinnen'].values() for v in s.values())}")
