"""Bewonersregister van Hattem 1535: wie woont in welk huis, naar beroep en stand (roadmap fase 3 "Huizen toewijzen en
inrichten", stap 1, 2026-11-25; wens gebruiker: "huizen moeten toegewezen worden aan npc's op basis van hun beroep").

Schrijft Art/Terrain/Hattem_1535/bewoners.json: {"bewoners": {naam: {beroep, stand, huis, huis_center, reden}},
"huizen": {huis-id: [namen]}}. Tools/Unreal/setup_npcs.py zet daarna de thuis-stops (Slapen/Thuis/Eten thuis) van die
NPC's op het toegewezen huis. Boeren en gehucht-bewoners wonen op hun erf (niet in dit register).

Regels (1535; ❓ = aanname zonder bron):
- Ambacht aan huis: de smid woont boven/achter de smidse, de waard in de herberg; knecht en meid wonen bij hun baas in.
- De pastoor in de pastorie (het dichtstbijzijnde middelgrote/rijke huis bij de kerk), de koster vlak bij de kerk.
- Kooplieden in een rijk huis (trapgevel, groot) aan of bij de Markt; kramers in een gewoon huis dicht bij de Markt.
- Wachters en de tolgaarder bij hun poort; de molenaar bij de Molentoren; werf- en hofvolk bij de werf/stadshof.
- Weduwe, huisvrouw en losse knechten in een klein houten huis ❓.
Stand uit het huis: rijk = trapgevel en >= 110 m2, arm = hout en < 75 m2, anders middel.

Gebruik: python Tools/Terrain/build_hattem_bewoners.py
"""
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TERRAIN = REPO / "Art/Terrain/Hattem_1535"
sys.path.insert(0, str(REPO / "Tools/Unreal"))
import market_layout as ml  # noqa: E402  (geen unreal-import)

MARKT = (201383.5, 498764.0)     # zelfde punt als setup_npcs.py


def centroid(poly):
    return (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))


def stand(h):
    if h.get("facade") == "trapgevel" and h.get("area", 0) >= 110:
        return "rijk"
    if h.get("facade") == "hout" and h.get("area", 0) < 75:
        return "arm"
    return "middel"


def main():
    b = json.loads((TERRAIN / "blockout.json").read_text(encoding="utf-8"))
    houses = b["houses"]
    role = {h["role"]: h for h in houses if h.get("role")}
    free = [h for h in houses if not h.get("role")]
    rect = b["church"]["rect"]
    kerk = (rect[0], rect[1])
    gates = {g["name"]: g["pos"] for g in b["gates"]}
    towers = {t["name"]: t["pos"] for t in b["towers"]}
    spaces = {o["name"]: centroid(o["poly"]) for o in b.get("open_spaces", []) if o.get("poly")}
    werf = spaces.get("Werf_Waterpoort", MARKT)
    hof = spaces.get("Varkenshof", spaces.get("Moestuin", MARKT))

    used = set()
    out = {}

    def take(name, beroep, near, want=None, reden=""):
        """Het dichtstbijzijnde vrije huis bij `near` (met de gevraagde stand als dat kan)."""
        pool = [h for h in free if h["id"] not in used]
        pref = [h for h in pool if want is None or stand(h) in want] or pool
        h = min(pref, key=lambda h: math.dist(h["center"], near))
        used.add(h["id"])
        out[name] = {"beroep": beroep, "stand": stand(h), "huis": h["id"], "huis_center": h["center"], "reden": reden}

    def inwoon(name, beroep, h, reden):
        out[name] = {"beroep": beroep, "stand": stand(h), "huis": h["id"], "huis_center": h["center"], "reden": reden}

    # ambacht aan huis en inwonend personeel
    inwoon("Smid", "smid", role["smidse"], "woont boven/achter zijn smidse")
    inwoon("Smidsknecht", "smidsknecht", role["smidse"], "knecht woont in bij zijn baas")
    inwoon("Waard", "waard", role["herberg"], "woont in de herberg")
    inwoon("Dienstmeid", "dienstmeid", role["herberg"], "meid woont in bij de waard")
    # kerk
    take("Pastoor", "pastoor", kerk, want={"rijk", "middel"}, reden="pastorie: het dichtstbijzijnde behoorlijke huis bij de kerk")
    take("Koster", "koster", kerk, reden="vlak bij de kerk")
    # handel
    take("Koopman", "koopman", MARKT, want={"rijk"}, reden="rijk huis (trapgevel) bij de Markt")
    for name, _look, _stall, _off in ml.VENDORS:
        take(name, "kramer", MARKT, want={"middel", "rijk"}, reden="kramer: gewoon huis dicht bij de Markt")
    # poorten en wal
    take("Poortwachter_Dijkpoort", "poortwachter", gates["Dijkpoort"], reden="bij zijn poort")
    take("Tolgaarder", "tolgaarder", gates["Dijkpoort"], reden="bij de tol aan de Dijkpoort")
    take("Poortwachter_Hoenwaard", "poortwachter", gates["Hoenwaardsche poort"], reden="bij zijn poort")
    take("Poortwachter_Waterpoort", "poortwachter", gates["Waterpoort"], reden="bij zijn poort")
    take("Molenaar", "molenaar", towers.get("Molentoren", MARKT), reden="bij de perdemolen aan de Molentoren")
    # werf en stadshof
    take("Metselaar", "metselaar", werf, want={"middel", "arm"}, reden="bij de stadswerf")
    take("Timmerman", "timmerman", werf, want={"middel", "arm"}, reden="bij de stadswerf")
    take("Tuinvrouw", "tuinvrouw", hof, want={"arm", "middel"}, reden="bij de stadshof")
    take("Varkenshoeder", "varkenshoeder", hof, want={"arm"}, reden="bij het varkenshof")
    # overige stedelingen
    take("Buurvrouw", "huisvrouw", hof, want={"middel", "arm"}, reden="buurvrouw bij de putwip achter het varkenshof")
    take("Huisvrouw", "huisvrouw", MARKT, want={"middel"}, reden="gewoon huis bij de Markt")
    take("Weduwe", "weduwe", MARKT, want={"arm"}, reden="klein houten huis")
    take("Knecht", "knecht", gates["Waterpoort"], want={"arm"}, reden="klein huis bij het water (werkt aan de Waterpoort)")

    per_huis = {}
    for name, info in out.items():
        per_huis.setdefault(info["huis"], []).append(name)
    data = {"_uitleg": __doc__.split("\n\n")[0], "bewoners": out, "huizen": per_huis}
    path = TERRAIN / "bewoners.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    standen = {}
    for info in out.values():
        standen[info["stand"]] = standen.get(info["stand"], 0) + 1
    print(f"[EW] bewoners: {len(out)} NPC's in {len(per_huis)} huizen -> {path.name}; stand {standen}; "
          f"{len(free) - len(used)} huizen nog leeg")


if __name__ == "__main__":
    main()
