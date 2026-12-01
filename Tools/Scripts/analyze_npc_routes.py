"""Telt per NPC de routeproblemen in een of meer spellogs (voor/na-vergelijking, bv. van de navmesh-hoogte).

    python Tools/Scripts/analyze_npc_routes.py <log> [<log> ...] [--start 30]
Opnemen: start het spel met -abslog=<log>, normaal tempo (ew.Time <uur> 1) en aan het eind "ew.NPCInfo" (geeft de
namen bij de nummers en de eindstand). Gebruik voor en na dezelfde dag, tijd, duur, spelerplek en camera: NPC's buiten
beeld (detail 3) bewegen anders. Eén run per situatie kan toeval zijn.

--start  seconden na de eerste NPC-regel die apart worden geteld: dan is de navmesh nog niet klaar ("geen pad").
Telt logregels, geen unieke gevallen: wie blijft vastzitten, geeft elke ~9 s een regel. Kijk daarom ook naar het
aantal NPC's en naar wie er aan het eind onderweg is met snelheid 0 (kan ook even wachten zijn).
"""
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime

args = sys.argv[1:]
start_s = 30.0
if "--start" in args:
    i = args.index("--start")
    start_s = float(args[i + 1])
    del args[i:i + 2]
if not args:
    sys.exit(__doc__)

STAMP = re.compile(r"^\[(\d{4}\.\d\d\.\d\d-\d\d\.\d\d\.\d\d):(\d{3})\]")
NPC = re.compile(r"\[EW\] npc (\S+?)(?: \(([^)]*)\))?: (.*)")
KINDS = [("vast", "staat stil tijdens het lopen"), ("geen pad", "geen pad naar"), ("omweg", "zoekt een omweg")]

for path in args:
    counts, early = defaultdict(Counter), Counter()
    names, last, first = {}, {}, None
    for line in open(path, encoding="utf-8", errors="replace"):
        s, m = STAMP.match(line), NPC.search(line)
        if not s or not m or "ExecCmds" in line:
            continue
        t = datetime.strptime(s.group(1), "%Y.%m.%d-%H.%M.%S").timestamp() + int(s.group(2)) / 1000.0
        first = t if first is None else first
        npc, name, text = m.groups()
        if name:
            names[npc] = name
        if text.startswith("op V("):
            last[npc] = text
        for kind, key in KINDS:
            if key in text:
                if t - first < start_s:
                    early[kind] += 1
                else:
                    counts[npc][kind] += 1
    total = Counter()
    for c in counts.values():
        total.update(c)
    print(f"== {path.replace(chr(92), '/').rsplit('/', 1)[-1]}: {len(names)} NPC's met naam")
    print(f"   na {start_s:.0f} s: " + ", ".join(
        f"{k} {total[k]} regels bij {sum(1 for c in counts.values() if c[k])} NPC('s)" for k, _ in KINDS))
    print(f"   eerste {start_s:.0f} s (apart): " + ", ".join(f"{k} {early[k]}" for k, _ in KINDS))
    for npc, c in sorted(counts.items(), key=lambda x: -sum(x[1].values()))[:15]:
        print(f"   {names.get(npc, npc[-10:]):26s} " + ", ".join(f"{k} {n}" for k, n in c.items()))
    still = [n for n, text in last.items() if "onderweg" in text and re.search(r"snelheid 0\b", text)]
    print("   aan het eind onderweg met snelheid 0: " + (", ".join(
        f"{names.get(n, n)} ({last[n].split(',')[0][3:]}...)" for n in still) or "niemand"))
