# Werkwijze: moodboard, rubric en regisseur (vanaf 2026-12-04, bijgewerkt 2026-12-08)

Wens van de gebruiker (vragen/IDEEEN.md, 2026-12-04): vóór een onderwerp eerst een moodboard met echte plaatjes en een
rubric; als ik denk dat het af is, kijkt een extreem kritische creatief directeur (agent `ew-regisseur`) eerst naar het
moodboard en dan naar het werk. **Sinds 2026-12-08 hoort dit bij de studio** (`studio/`): VOORBEREIDING maakt moodboard
en rubric, BOUW de versies, TEST controleert, REGISSEUR keurt. De munten en de winkel zijn op 2026-12-08 vervallen (klant; archief:
`docs/archief/winkel/`, oude tekst: `docs/archief/WERKWIJZE_tot_2026-12-08.md`).

## 1. Moodboard (vóór het eerste werk)
- Map: `docs/moodboards/<onderwerp>/MOODBOARD.md` (in git) met per beeld: wat het laat zien, waarom het telt, en de
  bron (link). De beelden zelf alleen lokaal in `Saved/Moodboards/<onderwerp>/` (niet in git: auteursrecht).
- 8-15 echte referenties: foto's, museumstukken, historische afbeeldingen en bronnen. Geen beelden uit games, films of
  van bekende kunstenaars om na te maken; geen beveiligingen van websites omzeilen; alleen openbare pagina's.
- Erbij: een korte lijst "zo ziet het er echt uit" (vorm, maat, materiaal, kleur, slijtage, details, licht).

## 2. Rubric (vóór het eerste werk)
- 8-12 punten, elk **meetbaar op een foto** ("de plooien lopen vanaf de schouder naar beneden", niet "ziet er mooi uit").
- Groepen: vorm en maat, materiaal en textuur, details, slijtage en gebruik, licht en kleur, beweging (als het beweegt),
  plek in de wereld (past het in 1535 en in het klimaat).
- Score per punt: 0 niet, 1 deels, 2 zoals op de referentie.

## 3. Werken in versies (aangescherpt 2026-12-08, studio)
- Vaste camera's, één overzichtsbeeld per versie. **Eén punt helemaal af tegelijk** (het laagste eerst); eerdere punten
  telkens opnieuw controleren: ze mogen niet dalen.
- **Geen maximum aantal versies.** Elke 5 versies vergelijken met 5 versies terug. Niet beter: terug naar de beste
  versie en een **andere aanpak** kiezen.
- **Een punt wordt nooit overgeslagen of versoepeld.** Na 2 andere aanpakken zonder vooruitgang: order op GEBLOKKEERD,
  vraag in `vragen/VRAGEN.md`, VOORBEREIDING maakt de volgende order actief.
- Zelf scoren mag in de versie-README, maar de regisseur krijgt die README niet te zien.

## 4. Regisseur (als ik denk dat het af is) — aangescherpt 2026-12-08
Reden (klant): één LLM-keurder geeft bij hetzelfde werk wisselende scores. Daarom per keuring meer keurders en een
vergelijking met de vorige versie.
- Agent `ew-regisseur` beoordeelt eerst het moodboard, dan het werk per rubricpunt (zie `.claude/agents/ew-regisseur.md`).
  Elke keurder is een **verse subagent** (sterk model) met alleen rubric, moodboard, foto's, video's en metingen; nooit
  de versie-README of eigen scores van de maker.
- **Per keuring twee verse regisseurs**, onafhankelijk, met precies dezelfde input. Per punt gelijk = die score.
  **Verschillen ze op een punt**, dan beslist een **derde verse regisseur alleen over die punten** (meerderheid van drie;
  krijgt dezelfde input, niet de oordelen van de eerste twee).
- **Vergelijking met de vorige gekeurde versie:** naast de score per punt zegt elke regisseur per punt **beter / gelijk /
  slechter** dan de vorige gekeurde versie, met de foto's naast elkaar (zelfde camera's). Zo is echte vooruitgang
  zichtbaar los van ruis. Bij twee regisseurs geldt hetzelfde: gelijk = dat oordeel, anders beslist de derde.
- **Af = elk rubricpunt een 2.** Niveau A/B/C bepaalt vooraf hoe zwaar de rubric is (aantal punten), niet hoe streng er
  gekeurd wordt. Niet af: verder aan de verbeteringen, opnieuw voorleggen.
- **Stopregel:** na **3 keurrondes op dezelfde order zonder "af"** beslist de hoofdsessie (Claude) zelf, zonder vraag aan
  de klant:
  - laten de **laatste 2 vergelijkingen op de open punten geen "beter"** zien, dan is de order **af**; de open punten gaan
    met prioriteit naar `docs/VERFIJNEN.md`;
  - is er **wel vooruitgang**, dan nog **hooguit 2 keurrondes**, daarna af op dezelfde manier.
  De rubric veranderen blijft een vraag aan de klant. Elk stopbesluit gaat in `docs/DECISIONS.md` met de reden en wordt
  genoemd in de oplevering (`studio/OPLEVERING.md`).
- Het oordeel komt in `docs/moodboards/<onderwerp>/OORDEEL_vNN.md`: de scores en vergelijkingen van elke regisseur, de
  uitslag per punt en het tellertje "keurronde n van deze order".
