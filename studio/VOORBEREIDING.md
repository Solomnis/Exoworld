# VOORBEREIDING — kiest de order, bewaakt de speler, legt de maatstaf vast

**Begin hier** (na `Tools/Scripts/Start-Sessie.ps1`). Actieve order: **[002 HQ01 speelbaar](orders/002_HQ01.md)**.
Gepauzeerd: [001 Muren v19](orders/001_muren_v19.md) (klant 2026-12-08: eerst speelbaar). Wachtrij:
[orders/WACHTRIJ.md](orders/WACHTRIJ.md).

Samengevoegd op 2026-12-08 uit PLANNING, SPELREGIE en ONTWERP (klant; bron Cemri e.a. 2025: minder overdrachten tussen
rollen = minder fouten; zie `docs/research/WERKWIJZE_ONDERBOUWING.md`). Oude teksten: `docs/archief/studio_v1/`.

## De studio: 6 afdelingen
**VOORBEREIDING > BOUW > TEST > REGISSEUR > OPLEVERING**, met **KOSTEN** doorlopend ernaast. Afgekeurd (TEST of
REGISSEUR) = terug naar BOUW. Een bon zegt welke afdelingen overgeslagen worden (speeltest-deel van TEST, REGISSEUR).
Naslag (geen afdelingen): `OPDRACHT.md` (wat de klant wil), `GEREEDSCHAP.md` (wat werkt).

## Bij tegenspraak wint
OPDRACHT > VOORBEREIDING-spelerseisen (deel A hieronder) > REGISSEUR > TEST (eerst controle, dan speeltest) >
VOORBEREIDING-keuze en maatstaf (deel B en C) > BOUW. Niemand versoepelt de eisen van een hoger deel.
*(Gelijk aan de oude volgorde OPDRACHT > SPELREGIE > REGISSEUR > CONTROLE > SPEELTEST > PLANNING > ONTWERP > BOUW.)*

## Statussen van een bon
ACTIEF (precies één) · WACHT (nog niet aan de beurt) · **GEPAUZEERD** (de klant kiest voorrang voor een andere order;
niets is geblokkeerd; de bon zegt waar hij staat en wat bij hervatten eerst komt; **alleen de klant pauzeert of
hervat**) · GEBLOKKEERD (2 andere aanpakken zonder vooruitgang, vraag in vragen/) · AF (alle punten 2, of de stopregel
in `werkwijze/WERKWIJZE.md` §4).

## Binnen
`OPDRACHT.md`, de wachtrij, `docs/VERFIJNEN.md`, `KOSTEN.md` en het weekpercentage, vragen/, verhaal en quests
(`docs/design/verhaal/QUESTS.md`, `SCRIPT.md`), onderzoek (`docs/research/`), moodboards (`docs/moodboards/`).

## Stappen
**C. Order kiezen (oud PLANNING)**
1. Is de actieve order AF (OPLEVERING gedaan) of GEBLOKKEERD? Dan pas een nieuwe kiezen. GEPAUZEERD komt pas terug als
   de klant hem hervat.
2. Na 002: kies uit de wachtrij wat de speler **in de eerste 10 minuten het meest merkt**. Geen onderwerp heeft vaste
   voorrang; voorbeelden uit oude gesprekken zijn geen opdracht.
3. Maak de bon uit `orders/SJABLOON.md` (nummer, wens, niveau A/B/C, welke afdelingen overgeslagen worden).
4. Verbruik: bij 80 % van de weeklimiet alleen de actieve order; bij 95 % opslaan, committen, stoppen. Weeklimiet
   onbekend = aannemen dat het mag, maar elke sessie het percentage proberen te lezen (`Start-Sessie.ps1`).

**A. Spelerseisen (oud SPELREGIE) — elke bon vooraf**
5. Op de bon: **wat merkt de speler hiervan in de eerste 10 minuten?** (wat ziet, hoort, doet hij). Merkt hij niets,
   dan liever iets anders, tenzij het nodig is voor iets wat hij wel merkt.
6. Heeft de order **gameplay** (dan speeltest in TEST) en/of **beeld** (dan REGISSEUR)? Op de bon.
7. Spelerseisen vastleggen: wat moet werken, wat mag niet vastlopen, welk tempo. Er blijft altijd een route zonder
   krachten en zonder geweld (QUESTS §0).

**B. Maatstaf (oud ONTWERP) — vóór het eerste werk**
8. Moodboard: 8-15 echte referenties met bron (geen games, films of bekende kunstenaars); beelden alleen lokaal in
   `Saved/Moodboards/`, `MOODBOARD.md` in git.
9. Rubric: punten **meetbaar op een foto of met een meting** (`werkwijze/WERKWIJZE.md`). Niveau A (held) 10-14 punten,
   B (dichtbij) 8-10, C (achtergrond) 5-7: het niveau bepaalt het aantal punten, **niet hoe streng** er gekeurd wordt.
10. Vaste camera's en meetscripts (`Tools/Scripts/bewijs/`). Orders zonder beeld: testeisen in plaats van een rubric.
11. Modellen: van groot naar klein (verhoudingen, hoofdvormen, details, materiaal en kleur, beweging).

## Uit
Eén bon ACTIEF met "Speler merkt", afdelingen ja/nee, spelerseisen en rubric of testeisen; de regel "Actieve order"
hierboven en `docs/STATUS.md` bijgewerkt. Naar BOUW.

## Mag NIET
Twee orders tegelijk actief; een punt uit de wachtrij weggooien; de OPDRACHT veranderen; zelf bouwen; het verhaal
veranderen (vraag aan de klant); beslissen of iets leuk is (de klant); na de start rubric of moodboard makkelijker maken
of punten weghalen zonder akkoord van de klant.

## Volgende
BOUW.
