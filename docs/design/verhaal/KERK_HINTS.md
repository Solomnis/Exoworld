# Hints in de kerk van Hadem

**Status:** de gebruiker wil subtiele hints over tijd terugdraaien en de verhaallijn in de kerk (2026-12-01). De invulling
hieronder is een **voorstel** ❓; er is nog niets gebouwd. Bevat spoilers voor het hele verhaal.
Hoort bij "Kerk van binnen" (roadmap), `VERHAALLIJN.md` §3 en ZQ12 in `QUESTS.md`.

## Doel
Wie rustig rondkijkt, denkt: *"Vreemd..."* Later, bij het astrolabium of in het Veerhuis, valt het kwartje. Wie alles
mist, mist niets wat nodig is. De hints gaan over **vasthouden en loslaten, kleine afwijkingen en tellen**.

## Regels
1. **Gewone dingen.** De hint zit in een touw, lekwater, zonlicht of een schrift. Nooit in het altaar, de doopvont, de
   hostie, wijwater, beelden, gebeden of de mis. Geloof is geen puzzel, vloek of bron van magie.
2. **Geen voorspelling.** Niemand heeft Hamani uitgekozen. Dus geen profetie, oude afbeelding van hem of geheim genootschap.
3. **Breukeffecten pas vanaf 12 maart 1535.** Wat ouder is, heeft een gewone oorzaak en lijkt alleen op iets uit het verhaal.
4. **Niemand anders onthoudt een terugdraai.** NPC's zeggen dus nooit "dit heb ik al eens meegemaakt".
5. **Het astrolabium en de splinter zijn er niet.** De kerk is geen anker en je kunt hier niet oversteken.
6. **Niet verklappen:** geen namen van Laleh, Ruben of Behruz, geen 1451, 491 jaar, machine of astrolabium en niet de zin
   van het astrolabium. Losse woorden als "afwijking" mogen wel.
7. **Klein en zeldzaam:** hooguit **één breukeffect per bezoek**, ongeveer 1 seconde, zonder muziek, icoon, questmelding
   of beloning. Nooit tijdens de mis. Geen flitsen of schrikeffecten.
8. **Terugdraaien staat uit tijdens de mis** ❓. De mis gaat gewoon door; de speler krijgt een korte, neutrale uitleg.

## De hints
*Gebouwd: hint 1 (2026-12-08: touw `SM_Kerk_Klokkentouw` in het schip, zin bij de koster, nog zonder HQ02-voorwaarde)
en hint 2 (schrift, 2026-12-02), hint 4 (2026-12-08: lichte kraslijn `SM_Kerk_Zonnestreep` op de plavuizen bij de
derde pijler; om 12:00 valt het zonlicht ~30 cm ernaast, gemeten in het spel, `kerk_hints/streep_e.jpg`; zin bij de koster).*

| # | Wat je ziet of hoort | Vanaf | Wat het later betekent |
|---|---|---|---|
| **1. Het klokkentouw** | Versleten touw. Koster: *"Rustig meegeven. Laat je te vroeg los, dan slaat het touw door."* Geen magie | HQ02 | Hamani hield het meertouw vast; het uiteinde dat doorschoot; aan het einde moet hij loslaten |
| **2. Eenenveertig** | In het schrift van de koster, bij de voorraad: *"Kaarseindjes voor de lantaarn: 41."* Hij zegt er niets over | HQ02 | Lalehs 41 tellen. Het is toeval; niemand in de kerk weet ervan |
| **3. De druppel** | Regenwater lekt in een gewone emmer onder de toren. Heel soms gaat één druppel een handbreedte **omhoog** en valt dan opnieuw. Niemand anders ziet het | HQ05 | Eerste beeld van terugdraaien; het lijkt op de waterkom die soms "dubbel" vol liep |
| **4. De zonnestreep** | De koster trok vroeger een streep naast een pijler waar de zon 's middags op viel. Nu valt het licht er net naast. *"Het raam is hersteld. De streep klopte. Het raam niet meer."* Gewone oorzaak | HQ02 | Een oude maat naast het licht van nu: oefent het kijken voor Behruz' oude strepen bij de sterren (HQ13). De oorzaak is daar anders |
| **5. De kleine afwijking** | Koster: *"Wat niet klopt, schrijf ik op. Anders zoekt de volgende zich suf."* | ZQ12 | Verwijst zacht naar het thema van de zin op het astrolabium, zonder hem te gebruiken. In 2026 kan Noor zijn notitie vinden (sluit aan op de oude notitie van ZQ12) |
| **6. Het stof** | Stof in een zonnestraal hangt heel even stil en zweeft dan verder | na HQ15, terug in Hadem | Het breukeffect is nog klein, maar de speler herkent het nu. Geen gevolg van de vorige druk op de knop |

**Opbouw:** eerst alleen gewone, dubbelzinnige dingen (1, 2 en 4). Na HQ05 één zichtbaar breukeffect (3), daarna de
koster die ernaar leert kijken (5), en pas laat in het verhaal het stof (6).

## Kerk in 2026 (later, als de kerk van toen wordt gebouwd ❓)
- De streep (4) is bijna weg en zit achter een latere laag verf. Een gewoon bordje zegt alleen *"Merkstreep, ouderdom onbekend"*.
- Het schrift van de koster (5) ligt bij Noor in het archief, niet als schat in de kerk. Wat ze vindt, past bij
  `ZQ12.Uitkomst`; is ZQ12 niet gespeeld, dan is er alleen een gewone bladzijde over de streep.
- Het schrift, de streep en het bordje zijn **verzonnen** en geen echte vondsten uit de kerk van Hadem.

## Hamani's reactie
Hooguit één korte gedachte per hint, alleen de eerste keer en alleen als de speler er echt naar kijkt:
- Druppel: *"...Viel die nou omhoog?"*
- Zonnestreep: *"Net ernaast."*
- Stof: *"Alweer."*

Bij 1, 2 en 5 zegt hij niets; daar mag de speler het zelf ontdekken. Er komen geen nieuwe wereldfeiten die het verhaal
of een einde veranderen. Wel mag het spel onthouden welke gedachte al is gezegd.

## Techniek (grof)
- **Druppel en stof:** een klein los effect dat alleen draait als de speler dichtbij is en kijkt. Geen echte terugdraaicode
  nodig. Kans en pauze zijn speelwaarden ❓. Een instelling voor minder beweging zet 3 en 6 uit ❓.
- **Zonnestreep:** eerst de echte baan van de zon in het spel bekijken (dagen en weer verschillen). Alleen bouwen als het
  licht op een vast tijdstip echt net naast de streep valt; anders gebruikt de koster alleen woorden.
- **Schrift en koster:** gewone tekst en gesprekken (`Config/EWGesprekken.json`), met voorwaarden op `Verhaal.HQ` en ZQ12.
- Meten: geen merkbare fps-daling in de kerk.

## Nog controleren
- Leesronde door kenners: klok luiden, taken van een koster, kaarsen en het schrift rond 1535 (*aannames*).
- Past hint 1 bij het klokkentouw van de echte toren? Plek en aantal klokken in 1535 zijn nog niet nagekeken.
- ZQ12 noemt koster **Jasper**. De koster op de kaart heeft nu alleen een rolnaam en het uiterlijk van Ada; dat moet
  kloppen voordat de gesprekken worden gemaakt.
- Speltest: vinden sommige mensen minstens één hint zonder hulp, en raadt niemand door de kerk het einde?
