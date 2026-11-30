"""Telt de uitvoer van 'rhi.DumpResourceMemory <n> all' uit een Unreal-log op per groep (videogeheugen).

    python Tools/Scripts/analyze_rhi_memory.py <log> [--top 12]
Opnemen: start het spel met -abslog=<log> en "ew.After 78 rhi.DumpResourceMemory 70 all" in -ExecCmds. Alleen de eerste
dump in het log telt mee. Dit zijn de onderdelen die Unreal zelf bijhoudt; tijdelijk geheugen van de renderer en het
stuurprogramma zit er (grotendeels) niet in, dus het totaal is lager dan wat nvidia-smi voor de hele pc laat zien.
Een bron kan 'Reserved' zijn: dan is de grootte wat er echt is vastgelegd.
"""
import re
import sys
from collections import defaultdict

top = int(sys.argv[sys.argv.index("--top") + 1]) if "--top" in sys.argv else 12
LINE = re.compile(r"Name: (.*?) - Type: (\w+) - Size: ([\d.]+) (MB|KB|B) - Flags: (.*?) - Owner: (.*)")
RULES = [
    ("Nanite", r"^Nanite"), ("Schaduwen (VSM)", r"^Shadow\."), ("Afstandsvelden", r"DistanceField|^DistanceFields"),
    ("Lumen", r"^Lumen|StochasticLighting"), ("Haar (grooms)", r"^Hair\.|Groom|/Hair|_Cards|Hair_"),
    ("Beeld/TSR/buffers", r"^TSR|BackBuffer|SceneColor|GBuffer|SceneDepth|VolumetricFog|SLW\."),
    ("Virtuele texturen", r"^VirtualTexture"), ("GPU-scene/skinning", r"^GPUScene|^Skinning"),
]
OWNERS = [
    ("MetaHumans (texturen/meshes)", r"MetaHuman"), ("Landschap (texturen)", r"/Era1500/Textures/land|/Textures/Landscape"),
    ("Gebouwen (texturen)", r"/Era1500/Textures"), ("Planten", r"/Vegetation"), ("Andere speldelen", r"^/Game"), ("Unreal zelf", r"^/Engine"),
]
groups, items, total = defaultdict(float), defaultdict(list), 0.0
started = False
for raw in open(sys.argv[1], encoding="utf-8", errors="replace"):
    if "RHIResources: Shown" in raw and started:
        break
    m = LINE.search(raw)
    if not m:
        continue
    started = True
    name, kind, size, unit, _flags, owner = m.groups()
    mb = float(size) / {"MB": 1, "KB": 1024, "B": 1024 * 1024}[unit]
    group = next((g for g, r in RULES if re.search(r, name)), None)
    if not group:
        group = next((g for g, r in OWNERS if re.search(r, owner)), f"Overig ({kind})")
    groups[group] += mb
    items[group].append((mb, name.rsplit("/", 1)[-1][:60]))
    total += mb
print(f"totaal {total:.0f} MB")
for g, mb in sorted(groups.items(), key=lambda t: -t[1])[:top]:
    big = ", ".join(f"{n} {s:.0f}" for s, n in sorted(items[g], reverse=True)[:3])
    print(f"{mb:7.0f} MB  {g} ({len(items[g])}x): {big}")
