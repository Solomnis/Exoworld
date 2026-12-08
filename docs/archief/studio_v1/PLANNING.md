# PLANNING — kiest één order en bewaakt het verbruik

**Begin hier.** Actieve order: **[002 HQ01 speelbaar](orders/002_HQ01.md)**. Gepauzeerd: [001 Muren v19](orders/001_muren_v19.md)
(klant 2026-12-08: eerst speelbaar). Wachtrij: [orders/WACHTRIJ.md](orders/WACHTRIJ.md).

## Doel
Er is altijd precies één actieve order. PLANNING kiest de volgende en let op het abonnement.

## Binnen
`OPDRACHT.md`, de wachtrij, `docs/VERFIJNEN.md`, `KOSTEN.md`, het weekpercentage (statusregel-log of `/usage` van de klant), vragen/.

## Statussen van een bon
ACTIEF (precies één) · WACHT (nog niet aan de beurt) · **GEPAUZEERD** (de klant kiest voorrang voor een andere order;
niets is geblokkeerd; de bon zegt precies waar hij staat en wat bij hervatten eerst komt; **alleen de klant pauzeert of
hervat**) · GEBLOKKEERD (2 andere aanpakken zonder vooruitgang, vraag in vragen/) · AF.

## Stappen
1. Is de actieve order af (alle punten 2 of AF door de stopregel in `werkwijze/WERKWIJZE.md` §4, OPLEVERING gedaan)
   of GEBLOKKEERD? Dan pas een nieuwe kiezen. Een GEPAUZEERDE order komt pas terug als de klant hem hervat.
2. Na 002: kies uit de wachtrij wat de speler **in de eerste 10 minuten het meest merkt**. Geen onderwerp heeft vaste
   voorrang; voorbeelden uit oude gesprekken zijn geen opdracht.
3. Maak de bon uit `orders/SJABLOON.md` (nummer, wens, niveau A/B/C, welke afdelingen overgeslagen worden).
4. Stuur de bon naar SPELREGIE.
5. Verbruik: bij 80 % van de weeklimiet alleen de actieve order; bij 95 % opslaan, committen, stoppen. Weeklimiet
   onbekend = aannemen dat het mag, maar elke sessie het percentage proberen te lezen.

## Uit
Eén bon met status ACTIEF, de regel "Actieve order" hierboven bijgewerkt, `docs/STATUS.md` bijgewerkt.

## Mag NIET
Twee orders tegelijk actief; een punt uit de wachtrij weggooien; de OPDRACHT veranderen; eisen versoepelen.

## Volgende
SPELREGIE. Volgorde: PLANNING > SPELREGIE > ONTWERP > BOUW > CONTROLE > SPEELTEST > REGISSEUR > OPLEVERING.
Afgekeurd = terug naar BOUW.

## Bij tegenspraak wint
OPDRACHT > SPELREGIE > REGISSEUR > CONTROLE > SPEELTEST > PLANNING > ONTWERP > BOUW. Niemand versoepelt de eisen
van een hoger bestand.
