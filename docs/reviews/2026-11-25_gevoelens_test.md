# Gevoelens NPC's — test stap 5 (2026-11-25)

Roadmap fase 3 "Gevoelens voor NPC's", stap 5: smid, marktvrouw en koster (en de rest van Hattem) over een paar speldagen.
Ontwerp: `docs/research/GEVOELENS_NPC.md`. Code: `UEWFeelingsComponent`, `UEWDailyRoutineComponent::ChooseStop`.

## Hoe getest
- `ew.NPCFeelSim 168` (alle 35 NPC's een week, met keuzes) en `ew.NPCFeelSim 168 * 0 vast` (zelfde week, vast dagritme),
  start maandag 5.00; verloop per NPC met `ew.NPCFeelSim 72 EWNPC_Koster 3`.
- De sim loopt niet: aankomst meteen, afstand telt niet (de geplande stop krijgt een klein voordeel), openingstijden wel,
  de beste keuze i.p.v. gewogen uit de top 3. In het spel zelf: `ew.NPCWhy`, `ew.NPCFeel`, `ew.NPCBark`.
- Eerder vandaag in het spel: 35 NPC's met gevoelens, save/load gelijk, keuzes om 18.30 uur (6 van 27 anders dan gepland),
  zinnen als ondertitel (`docs/lookdev/gevoel_zin.jpg`).

## Uitkomst (week, gemiddelde mood)

| | met keuzes | vast dagritme |
|---|---|---|
| alle 35 (min-max) | 0,50-0,74 | 0,48-0,72 |
| mediaan | 0,63 | 0,60 |

| NPC (basisstemming / Über-Ich) | mood gem. (min-max) | anders dan gepland in een week |
|---|---|---|
| Marktvrouw (+0,5 / 0,6) | 0,73 (0,59-0,87) | 5: 's avonds wandelen of praten i.p.v. thuis |
| Smid (0 / 0,5) | 0,63 (0,52-0,69) | 14: thuis eten (6), wandelen (4), praten (3), 1x herberg |
| Koster (-0,5 / 0,9) | 0,57 (0,42-0,69) | 4: praatje, wandeling, kijken; **nooit de herberg** |
| Pastoor (0 / 0,95) | 0,71 | 5: eten, praten, kijken; nooit de herberg |
| Waard (+0,3 / 0,3) | 0,59 | 12: 7x in de herberg (zijn eigen zaak), kerk 2x |

## Wat onderweg is bijgesteld
1. Honger: maar 13 van 35 dagritmes hebben een eetstop -> thuis = ontbijt/avondeten, en tussendoor eten in eetvakken.
2. Nieuwsgierigheid zakte 24x te snel (per uur i.p.v. per dag gelezen).
3. Openbare plekken waren op dag 1 allemaal "origineel" (2x dopamine) -> startgeheugen.
4. Afstand telde absoluut (tempo 30: 150 m = 1 speluur) -> relatief t.o.v. de geplande stop.
5. Koster/pastoor gingen 5-7x per week naar de herberg -> straf 1,2 x (Über-Ich - 0,5); plicht (kerk) telt alleen als
   het gepland is; basisstemming weegt 0,2 i.p.v. 0,1.
6. Persoonlijkheden die `setup_npcs.py` op de NPC-actors zette, bleven niet bewaard (wel de naam) -> nu op naam uit
   `Config/EWGevoelensZinnen.json` ("persoonlijkheid").

## Open
- Houding/animatie per stemming: bij "Animaties herzien".
- Speeltest door de gebruiker: zinnen bij het langslopen (vaak genoeg? toon?), en of de keuzes in het spel opvallen.
- Zie "Verfijnen — doorlopend" (gevoelens), nu in `docs/VERFIJNEN.md`.
