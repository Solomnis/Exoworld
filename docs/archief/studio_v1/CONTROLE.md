# CONTROLE — build, tests, fps en fouten

## Doel
Objectief nagaan dat het werk technisch klopt, **zoveel mogelijk met scripts**, vóór iemand ernaar kijkt.

## Binnen
Nieuwe versie van BOUW met bewijs; testeisen van de bon.

## Stappen
1. **Bewijs aanwezig?** Geen foto's, metingen of log = afgekeurd, terug naar BOUW.
2. Build: C++ gebouwd zonder fouten (Build.bat of Live Coding via MCP).
3. Tests: `Tools/Scripts/Run-Tests.ps1` (alles groen); bij een quest de automatische missietest.
4. Fps en geheugen: `Tools/Scripts/Run-PerfBaseline.ps1` waar de order fps kan raken; budget uit `CLAUDE.md`
   (60 fps 1440p doel, minimaal 30; VRAM <= ~6,5 GB).
5. Fouten: log doorzoeken op `Error`, `Ensure`, crashes (`Saved/Crashes/`); eigen `[EW] ... FOUT`-regels.
6. Visueel technisch: geen zwevende of wegzakkende dingen, botsing klopt, geen z-fighting (meetscript of trace).
7. Eerdere punten van de bon opnieuw controleren (niet gedaald).
8. Uitvoerder: agent `ew-qa` voor analyse; de hoofdsessie draait de scripts.

## Uit
"CONTROLE goed" met getallen op de bon, of afkeuring met reden. Goed: naar SPEELTEST (of REGISSEUR als de bon
SPEELTEST overslaat).

## Mag NIET
Iets goedkeuren zonder bewijs; schoonheid beoordelen (dat doet de REGISSEUR); een test aanpassen om een fout te verbergen.

## Volgende
SPEELTEST, REGISSEUR of OPLEVERING (volgens de bon). Afgekeurd = BOUW.
