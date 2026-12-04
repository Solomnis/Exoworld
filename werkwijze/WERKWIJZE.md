# Werkwijze: moodboard, rubric, regisseur en munten (vanaf 2026-12-04)

Wens van de gebruiker (vragen/IDEEEN.md, 2026-12-04): vóór een onderwerp eerst een moodboard met echte plaatjes en een
rubric; als ik denk dat het af is, kijkt een extreem kritische creatief directeur (agent `ew-regisseur`) eerst naar het
moodboard en dan naar het werk; voor elk gehaald punt verdien ik munten die ik kan sparen en uitgeven in de winkel
(`werkwijze/winkel/`). Dit vervangt het oude "tien versies zonder maatstaf": de tien versies blijven, maar er is nu een
maatstaf vooraf en een strenge beoordeling achteraf.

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

## 3. Werken in versies
- Zoals eerder: vaste camera's, foto's per versie, steeds de grootste zwakte (nu: het laagste rubricpunt) verbeteren.
- Zelf scoren na elke versie (eerlijk, in de versie-README).

## 4. Regisseur (als ik denk dat het af is)
- Agent `ew-regisseur` beoordeelt eerst het moodboard, dan het werk per rubricpunt (zie `.claude/agents/ew-regisseur.md`).
- "Af" alleen als elk punt minstens 1 heeft en minstens 80 % van de punten 2. Anders verder werken aan zijn drie
  verbeteringen en opnieuw voorleggen.
- Zijn oordeel komt in `docs/moodboards/<onderwerp>/OORDEEL_vNN.md`.

## 5. Munten
- Per rubricpunt met een **2 van de regisseur**: 3 munten; met een 1: 1 munt. Alleen bij de beoordeling die "af" geeft
  tel ik de munten bij (eerdere beoordelingen tellen niet, zodat ik niet ga sparen op half werk).
- Bonus: +5 als het in één keer "af" is bij de regisseur.
- Stand en geschiedenis: `werkwijze/winkel/MUNTEN.md`. Ik pas de stand alleen aan met een verwijzing naar het oordeel.
- Uitgeven: zie `werkwijze/winkel/WINKEL.md`. Een aankoop komt ook in MUNTEN.md.
