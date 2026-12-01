"""Vergelijkt twee versies van het verhaalscript (2026-12-01), zodat bij het herschrijven geen scène, keuze of questfeit
ongemerkt verdwijnt. Kijkt alleen naar de bouw, niet naar de kwaliteit.

  python Tools/Scripts/check_story_script.py <oud.md> <nieuw.md> [--alleen HQ01-HQ05]

FOUT (exitcode 1): andere quests of scènes (ook de volgorde), andere effecten (`Feit = waarde`, `Feit` +1), verwijzingen naar feiten,
GV-/CH-/R-codes, [..BLIJFT]-markeringen of minder keuzeblokken per scène; onbekend feit (niet in QUESTS.md); een
gedachte van Talora buiten S-HQ18-2. LET OP: andere sprekers, opties of lengte; dat kan bewust zijn, dus nakijken.
Met --alleen worden alleen die hoofdquests vergeleken (handig per akte).
"""
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

FACT = r"[A-Z][A-Za-z0-9]*[._][A-Z][A-Za-z0-9]*"


def read(path):
    return Path(path).read_text(encoding="utf-8").replace("\r\n", "\n")


def blocks(text):
    """Koppen -> tekst. Sleutel: scènecode, questcode, of de kop zelf."""
    out, key = OrderedDict(), "(begin)"
    out[key] = []
    quest = ""
    for line in text.split("\n"):
        m = re.match(r"(#{1,3}) (.+)", line)
        if m:
            q = re.match(r"((?:HQ|ZQ)\d\d)\b", m[2])
            s = re.match(r"(S-(?:HQ|ZQ)\d\d-\w+)", m[2])
            if m[1] in ("#", "##"):
                quest = q[1] if q else ""
            key = s[1] if s else q[1] if q else (quest + ": " if quest and m[1] == "###" else "") + m[2].strip()
            if key in out:
                print(f"FOUT  dubbele kop: {key}")
                out[key + " (dubbel)"] = out.pop(key)
            out[key] = [line]
        else:
            out[key].append(line)
    return OrderedDict((k, "\n".join(v)) for k, v in out.items())


def features(t):
    flat = re.sub(r"\n>?\s*", " ", t)
    return {
        "effecten": Counter(re.sub(r"\s+", "", a + b) for a, b in
                            re.findall(rf"→[^→]*?`({FACT})`?( ?= ?\d+|`? ?[+-]\d)", flat)),
        "feiten": Counter(re.sub(r"\s+", "", x) for x in re.findall(rf"`({FACT}(?: ?= ?\d+)?)`", flat)),
        "codes": Counter(set(re.findall(r"\b(?:GV\d\d|CH\d\d|R[1-6])\b", flat))),
        "blijft": Counter(re.findall(r"\[[^\]]*(?:DIT BLIJFT|GEVOLG VAN)[^\]]*\]", flat)),
    }


def choices(t):
    return len(re.findall(r"\bKEUZE\b", t)), len(re.findall(r"^>?\s*- \*\*", t, re.M))


def speakers(t):
    return set(x.strip() for x in re.findall(r"\*\*([A-Z][A-ZÀ-Ý .'-]{2,})(?: ?\([^)]*\))?[^*]*:\*\*", t))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = None
    if "--alleen" in sys.argv:
        rng = sys.argv[sys.argv.index("--alleen") + 1]
        args.remove(rng)
        a, b = (int(x) for x in re.findall(r"\d+", rng))
        only = {f"HQ{n:02d}" for n in range(a, b + 1)}
    if len(args) != 2:
        print(__doc__)
        return 2
    old, new = blocks(read(args[0])), blocks(read(args[1]))
    if only:
        def keep(d):
            return OrderedDict((k, v) for k, v in d.items() if any(q in k for q in only))
        old, new = keep(old), keep(new)
    errors, notes = [], []
    if list(old) != list(new):
        for k in old:
            if k not in new:
                errors.append(f"weg: {k}")
        for k in new:
            if k not in old:
                errors.append(f"nieuw: {k}")
        if set(old) == set(new):
            errors.append("de volgorde van koppen of scènes is veranderd")
    quests = Path(__file__).resolve().parents[2] / "docs/design/verhaal/QUESTS.md"
    qtext = read(quests)
    known = set(re.findall(rf"`({FACT})`", qtext))
    if re.search(r"`ZQ\w*\.Uitkomst`", qtext):      # als groep vastgelegd: elke zijquest heeft er een
        known |= {f"ZQ{n:02d}.Uitkomst" for n in range(1, 21)}
    for k in new:
        if k not in old:
            continue
        fo, fn = features(old[k]), features(new[k])
        for name in fo:
            if fo[name] != fn[name]:
                errors.append(f"{k}: {name} anders; weg {dict(fo[name] - fn[name]) or '-'}, erbij {dict(fn[name] - fo[name]) or '-'}")
        for x in fn["feiten"]:
            if x.split("=")[0] not in known:
                (notes if x in fo["feiten"] else errors).append(f"{k}: feit {x} staat niet in QUESTS.md")
        co, cn = choices(old[k]), choices(new[k])
        if cn[0] < co[0]:
            errors.append(f"{k}: {co[0]} -> {cn[0]} keuzeblokken")
        elif co != cn:
            notes.append(f"{k}: keuzeblokken/opties {co} -> {cn}")
        so, sn = speakers(old[k]), speakers(new[k])
        if so != sn:
            notes.append(f"{k}: sprekers weg {sorted(so - sn) or '-'}, erbij {sorted(sn - so) or '-'}")
        if "TALORA (GEDACHTE" in new[k] and k != "S-HQ18-2":
            errors.append(f"{k}: Talora heeft een gedachteregel")
        wo, wn = len(old[k].split()), len(new[k].split())
        if wo > 40 and not 0.6 <= wn / wo <= 1.35:
            notes.append(f"{k}: lengte {wo} -> {wn} woorden")
    same = sum(old[k] == new[k] for k in old if k in new)
    print(f"{len(old)} blokken, {sum(k.startswith('S-') for k in old)} scènes; ongewijzigd {same}; woorden "
          f"{sum(len(v.split()) for v in old.values())} -> {sum(len(v.split()) for v in new.values())}")
    for e in errors:
        print("FOUT  ", e)
    for n in notes:
        print("LET OP", n)
    print(f"{len(errors)} fouten, {len(notes)} aandachtspunten")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
