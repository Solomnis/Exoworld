"""Moestuinen voller (2026-11-27, feedback 51 "de gewassen van de boeren zien er minimaal uit").

Voegt aan de BESTAANDE erven in blockout.json "props" toe, zonder build_hattem_gehuchten.py opnieuw te draaien (die
plaatst de erven opnieuw zodra hoogtekaart/wegen veranderen; op 2026-11-27 verschoof daardoor een boerderij):
  - per groep bedden (SM_Erf_Bed_A/B binnen 6 m van elkaar) een tweede rij, 4,6 m verder langs de lengte van het bed;
  - per groep een rek stokbonen (SM_Erf_Bonenstokken) naast de bedden.
Alleen op vrije plekken (> 2 m van andere rekwisieten, boerderijen en huizen). Idempotent: eerder toegevoegde stukken
(veld "moestuin": true) worden eerst weggehaald.
Daarna in de editor: setup_hattem_blockout.py --props-only; setup_hattem_market.py --no-import.
"""
import json
import math
from pathlib import Path

T = Path(__file__).resolve().parents[2] / "Art/Terrain/Hattem_1535"
p = T / "blockout.json"
b = json.loads(p.read_text(encoding="utf-8"))
props = [q for q in b["props"] if not q.get("moestuin")]
beds = [q for q in props if q["model"] in ("SM_Erf_Bed_A", "SM_Erf_Bed_B")]
blocked = [(q["pos"], 1.5) for q in props] + [(f["pos"], 9.0) for f in b.get("farms", [])] + \
          [(h["center"], max(h["length"], h["width"]) / 2 + 1.0) for h in b["houses"]]

groups = []
for q in beds:
    for g in groups:
        if any(math.dist(q["pos"], o["pos"]) < 6.0 for o in g):
            g.append(q)
            break
    else:
        groups.append([q])


def free(pt, r):
    return all(math.dist(pt, c) > rr + r for c, rr in blocked)


added = []
for g in groups:
    yaw = math.radians(g[0].get("yaw_deg", 0.0))
    ux, uy = math.cos(yaw), math.sin(yaw)          # langs het bed (4 m)
    vx, vy = -uy, ux
    cx = sum(q["pos"][0] for q in g) / len(g)
    cy = sum(q["pos"][1] for q in g) / len(g)
    for sgn in (1, -1):                             # tweede rij aan de vrije kant
        row = [[q["pos"][0] + sgn * ux * 4.6, q["pos"][1] + sgn * uy * 4.6] for q in g]
        if all(free(pt, 1.0) for pt in row):
            for q, pt in zip(g, row):
                nq = dict(q, pos=[round(pt[0], 3), round(pt[1], 3)], model="SM_Erf_Bed_B" if q["model"] == "SM_Erf_Bed_A" else "SM_Erf_Bed_A",
                          moestuin=True)
                added.append(nq)
                blocked.append((pt, 1.5))
            break
    spread = max(abs((q["pos"][0] - cx) * vx + (q["pos"][1] - cy) * vy) for q in g)
    cands = [[cx + sgn * vx * (spread + 1.6), cy + sgn * vy * (spread + 1.6)] for sgn in (1, -1)]
    cands += [[cx + sgn * ux * d, cy + sgn * uy * d] for d in (9.2, 4.6) for sgn in (1, -1)]
    for pt in cands:                                # bonenrek naast of achter de bedden
        if free(pt, 1.2):
            added.append({"model": "SM_Erf_Bonenstokken", "pos": [round(pt[0], 3), round(pt[1], 3)],
                          "yaw_deg": g[0].get("yaw_deg", 0.0), "z": 0.0, "moestuin": True})
            blocked.append((pt, 2.0))
            break

b["props"] = props + added
p.write_text(json.dumps(b, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"[EW] moestuin: {len(groups)} tuinen, {sum(1 for a in added if 'Bed' in a['model'])} bedden + "
      f"{sum(1 for a in added if 'Bonen' in a['model'])} bonenrekken toegevoegd -> {p}")
