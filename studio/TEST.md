# TEST — klopt het technisch, en speelt het?

Samengevoegd op 2026-12-08 uit CONTROLE en SPEELTEST (klant; zie `VOORBEREIDING.md`). Oude teksten:
`docs/archief/studio_v1/`. Volgorde binnen TEST: **eerst controle, dan speeltest**.

## Doel
Objectief nagaan dat het werk technisch klopt (zoveel mogelijk met scripts), en bij gameplay spelen zoals een speler en
eerlijk opschrijven wat er gebeurt. **Of het leuk is, beslist de klant** na zelf spelen.

## Binnen
Nieuwe versie van BOUW met bewijs; testeisen en spelerseisen van de bon.

## Stappen — controle (altijd)
1. **Bewijs aanwezig?** Geen foto's, metingen of log = afgekeurd, terug naar BOUW.
2. Build: C++ gebouwd zonder fouten (Build.bat of Live Coding via MCP).
3. Tests: `Tools/Scripts/Run-Tests.ps1` (alles groen; draait ook in de pre-push-hook); bij een quest de missietest.
   `Tools/Scripts/Check-Werkwijze.ps1` groen.
4. Fps en geheugen: `Tools/Scripts/Run-PerfBaseline.ps1` waar de order fps kan raken; budget uit `CLAUDE.md`
   (60 fps 1440p doel, minimaal 30; VRAM <= ~6,5 GB).
5. Fouten: log op `Error`, `Ensure`, crashes (`Saved/Crashes/`); eigen `[EW] ... FOUT`-regels.
6. Visueel technisch: niets zwevend of wegzakkend, botsing klopt, geen z-fighting (meetscript of trace).
7. Eerdere punten van de bon opnieuw controleren (niet gedaald). Analyse: agent `ew-qa`; scripts draait de hoofdsessie.

## Stappen — speeltest (alleen orders met gameplay, staat op de bon)
8. Start zoals een speler (nieuw spel of het juiste opslagpunt), geen debugcommando's behalve voor opnames.
9. Speel de order van begin tot eind, ook een keer "fout" (verkeerde volgorde, weglopen, terugkomen).
10. Per run: **vastlopen**, **verveling** (wachten/zoeken), **besturing**, **geluid**, **tempo** (minuten per stap).
11. Bewijs: korte video of fotoreeks (`Tools/Scripts/bewijs/`) plus de tijden. Twee runs zonder vastlopen = ondergrens.

## Uit
"TEST goed" met getallen en speeltestverslag op de bon, of afkeuring met reden. Goed: naar REGISSEUR (of OPLEVERING
als de bon REGISSEUR overslaat). Vastlopen of rood = terug naar BOUW.

## Mag NIET
Goedkeuren zonder bewijs; schoonheid beoordelen (REGISSEUR); een test aanpassen om een fout te verbergen; zeggen dat
iets leuk is; eisen versoepelen; problemen weglaten omdat ze klein lijken.

## Volgende
REGISSEUR of OPLEVERING (volgens de bon). Afgekeurd = BOUW.
