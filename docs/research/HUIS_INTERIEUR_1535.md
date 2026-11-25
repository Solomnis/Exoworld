# Huizen van binnen (Hattem 1535): indeling, inboedel en hoe we het bouwen (2026-11-25)

Roadmap fase 3 "Huizen toewijzen en inrichten", stap 2. Wens gebruiker: NPC's slapen echt thuis, "hiervoor moeten alle
huizen wel ingericht zijn". ❓ = aanname zonder bron.

## Wat er nu is (vastgesteld 2026-11-25)
- `hattem_houses.py` maakt 257 huizen als **dichte blokken**: de collision is één convexe romp + dak (`collision()`),
  deuren en vensters zitten alleen op de gevel. Binnen is er niets; een NPC kan niet naar binnen (thuiskomsttest:
  3 van 35 bleven 8-111 m voor hun huis staan; het doel was het midden van het huis).
- Uitzonderingen: de smidse heeft een open werkplaats op de begane grond (haard, kap, plafond); de herberg heeft
  set dressing voor de gevel (banken, tafel).

## Hoe een huis er van binnen uitzag (IJsselsteden, 16e eeuw)
- **Drieledig**: aan de straat het **voorhuis** (bij eenvoudige huizen de werkplaats/winkel), in het midden de
  **woonkamer met schouw** (binnenhaard: koken, warmte, eten), achter het **achterhuis** of een plaatsje met privaat
  [1][2]. Het laatmiddeleeuwse type is het voorhuis met binnenhaard [1].
- **Slapen**: in een **bedstee** (kast-bed in de wand) in de woonkamer/keuken; slaapplaatsen verdwenen pas eind 17e eeuw
  uit het keukendomein [1]. Sporen van een bedstee ook in een **opkamer** [2]. Een eenvoudig huis (1563): woonkeuken
  met achterkeukentje en gang, daarboven een voorkamer [1].
- **Inboedel** ❓ (uit boedelinventarissen [3] nog na te lezen): schouw met haal en ketel, tafel (schragen of vast) met
  bank en krukken, kist(en) voor kleding en linnen, kast/spinde, bedstee met stromatras en dekens, wieg, spinnewiel,
  emmers, tobbe, aardewerk (grapen, kannen), tinnen borden bij de rijkeren, heiligenbeeldje/kruis.
- **Per stand** ❓: arm = één woonvertrek (haard + bedstee + tafel), lemen vloer, weinig spullen; middel = voorhuis als
  werkplaats + woonkamer, plavuizen; rijk = voorhuis, woonkamer, opkamer/voorkamer boven, kasten, tin, beschilderde
  wanden, glas in lood.

## Technische aanpak (voorstel)
1. **Begane grond hol** in elk huis: binnenmuren (dikte 0,25 m), vloer (leem/plavuis/planken naar stand), plafond
   (balklaag), **deuropening** waar de voordeur zit (`c.doors_g`). Verdiepingen blijven dicht (nog geen trappen);
   later per huis een trap/ladder naar de opkamer.
2. **Collision** van de romp in stukken: vier muren met een gat bij de deur + plafond + dak (convexe stukken), zodat
   speler en navmesh naar binnen kunnen. De deur zelf: open deuropening of `AEWDoor` (open/dicht).
3. **Inrichting** als losse rekwisieten (props_1535.py + nieuwe meubels: bedstee, schouw, kist, spinde, krukken,
   wieg) geplaatst door een script uit een **kamerplan per huis** (indeling naar stand en beroep: smid/werkplaats,
   kramer/opslag, koster/eenvoudig), gegenereerd net als `huizen_deco.json`. In World Partition-cellen: alleen
   geladen dicht bij de speler.
4. **Licht binnen**: haardvuur (EWFireLight) per bewoond huis, alleen 's avonds en binnen ~40 m van de speler aan
   (prestaties); overdag Lumen door ramen en deur.
5. **NPC's**: slaap-stop = de bedstee (liggen-animatie, zie animatiebronnen), eten = aan tafel (zitten), thuis = bij de
   haard. Bewoners uit `bewoners.json`.
6. **Prestaties**: 257 holle huizen + inrichting = veel meer meshes; Nanite helpt, maar de inrichting moet gestreamd en
   per huis samengevoegd (instanced/HISM) worden. Meten op de Markt en in een straat (ondergrens 30 fps).

## Volgorde
a. Prototype: één arm, één middel en één rijk huis (bewoond: bv. weduwe, kramer, koopman): hol, deur, inrichting,
   haard; opnames binnen; NPC loopt naar binnen en gaat in de bedstee. b. Meten (fps, geheugen). c. Alle bewoonde huizen.
d. Alle huizen (leegstaande eenvoudig: alleen leeg, of opslag).

## Bronnen
1. DBNL, De Zeventiende Eeuw jrg. 6 (drieledige indeling IJsselsteden, voorhuis met binnenhaard, slaapplaatsen in de
   keuken, Rotterdamse inventarissen 1563-1597): https://dbnl.org/tekst/_zev001199001_01/_zev001199001_01_0002.php
2. Meertens/Volkskundig Bulletin 19.3 (Leiden, Kloksteeg 2: voorhuis als werkplaats, bedstee in de opkamer):
   https://meertenspublicaties.meertens.knaw.nl/pdf/vb/216_VB_1993_19.3.pdf
3. G. van Tussenbroek, Functie en indeling van het Amsterdamse woonhuis aan de hand van 16e-eeuwse boedelinventarissen:
   https://dare.uva.nl/id/24506940-93db-45b8-adbb-4a9064b281e4
4. Epic, World Partition: https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine
