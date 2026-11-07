# De Markt van Hattem rond 1535 — onderzoek voor de marktopstelling

Doel: roadmap fase 2 "Markt mooier: meer kramen, waren, mensen, details". Dit document legt vast wat we weten,
wat we aannemen (❓) en wat dat betekent voor de modellen (`Tools/Blender/generators/market_1535.py`) en de
plaatsing (`Tools/Unreal/setup_hattem_market.py`). Legenda zoals in het referentieboek: ✅ bron, ⚠️ afgeleid, ❓ aanname.

## 1. Wat zeggen de bronnen over Hattem zelf
| Onderwerp | Wat we weten | Status |
|---|---|---|
| Ligging | De Markt ligt aan de westkant van de Grote Kerk (Sint-Andries); de kerk staat er sinds ~1176 op een kleine natuurlijke hoogte [1][2]. Het stadhuis zit pas sinds 1570 in het oude gasthuis aan de Markt, het Heilige Geest-gasthuis ligt aan de Gasthuissteeg bij de Markt (referentieboek §2.1) | ✅ |
| Waag | Het waaggebouw (later hoofdwacht, nu Nutsschool) is pas in **1621** gebouwd [2][3]. In 1535 dus geen waaggebouw: er werd gewogen met een **stadsbalans/waagbalk** in de open lucht of onder een afdak, beheerd door de stad | ✅ / ⚠️ |
| Stadspomp | De hardstenen stadspompen zijn **18e-eeuws** (Kerkstraat 1733, Markt 1776) [3][4]. Een stenen pomp hoort dus niet in 1535 | ✅ |
| Water op de Markt | Geen bron voor een put op de Markt van Hattem. Elders hadden steden in de 13e-15e eeuw een openbare **stadsput** met een puthuis of windas (Den Bosch, Amersfoort; Veere 1541/1551) [5]. Putten dieper dan 5-6 m werden met een **windas met zwengel** bediend [6] | ⚠️ / ❓ |
| Schandpaal/kaak | Elke stad met eigen rechtspraak had een kaak of schandpaal, meestal op de markt; in 1535 (wederdopers, zie referentieboek) actueel. Voor Hattem geen bron | ❓ (later, niet in deze ronde) |

Keuze: een **openbare waterput** van baksteen (staand verband, rode rivierklei, zoals de stadsmuur) met een eiken
windas, zwengel en een klein plankendak, en een **waagbalk** (gelijkarmige balans aan een eiken galg) met
gewichten. Beide zijn plausibel voor een kleine Hanze/IJsselstad zonder de anachronismen van 1621/1776.

## 2. Hoe zag een stadsmarkt in de Nederlanden eruit (1530-1570)
Belangrijkste beeldbron: de markt- en keukenstukken van **Pieter Aertsen** (Amsterdam, uitvinder van het genre) en
zijn leerling **Joachim Beuckelaer** (bijv. *Marktvrouwen bij een groentekraam*, *De goed voorziene keuken* 1566),
en **Bruegel**, *De strijd tussen Vasten en Vastenavond* (1559, Wenen): een dorpsplein met vis die wordt
schoongemaakt, wafelbaksters, manden, tonnen, kramen [7][8][9].

Wat daar telkens terugkomt (⚠️, afgeleid uit de schilderijen):
- **Kramen** zijn tijdelijk: losse **schragen** (bokken) met een blad van planken, soms een achterbord en een
  plank eronder voor voorraad. Een **luifel van linnen of zeildoek** hangt op vier palen of steekt uit vanaf een
  achterframe; de stof is ongebleekt (gebroken wit tot grijsbeige), soms okergeel getaand. Geen strepen.
- Veel handel gebeurt **zonder kraam**: waren op de grond op een kleed of in **manden**, of op een kale schragentafel.
- **Waren**: kool, rapen, uien, peen (in 1535 **geel of paars**, oranje peen komt pas in de 17e eeuw ❓), kaas in
  ronde wielen, roggebrood en ronde broden, vis (haring in tonnen, riviervis van de IJssel), roodbakkend
  aardewerk (kommen, kruiken, grapen), laken en linnen in rollen, ijzerwaren.
- **Verpakking**: wilgentenen manden met en zonder hengsel, haringtonnen, kisten, zakken.
- **Ruimte**: kramen staan in een rij of tegen gevels, met de klant aan de straatkant; door de markt lopen vrije
  paden (karren!).

## 3. Maten (❓ tenzij bron)
| Onderdeel | Maat |
|---|---|
| Schragentafel | blad 2,0-3,0 × 0,8-1,0 m, hoogte 0,85-0,9 m |
| Luifelpalen | 2,0-2,5 m; voorrand van de luifel ≥ 2,0 m (vrije doorloop) |
| Waterput | buitendiameter ~1,6 m, rand 0,8-0,9 m hoog; windas op ~1,3 m; dak tot ~2,8 m |
| Waagbalk | galg ~2,6 m hoog, balk ~1,2 m, schalen Ø 0,45 m op ~0,6 m |
| Mand | Ø 0,45-0,55 m, 0,25-0,35 m hoog (+ hengsel) |
| Haringvat | Ø ~0,42 m, ~0,6 m hoog |
| Kaas | wiel Ø 0,3-0,4 m, 0,08-0,12 m dik |

## 4. Opstelling in het spel
De vrije ruimte tussen de huizenrij aan de westkant (deuren op het oosten, x ≈ RD 201 366) en de kerk is ~35 × 45 m
(RD x 201 368-201 402, y 498 748-498 795; zie `build_hattem_blockout.py`, `MARKET`). Kramen in twee rijen met een
middenpad van ≥ 4 m, een vrije strook van ≥ 3 m langs de gevels (deuren) en vrij zicht op de kerktoren; de put in
het midden van het plein, de waagbalk aan de kerkkant.

## Bronnen
1. Rijksdienst voor het Cultureel Erfgoed, *Toelichting aanwijzing beschermd stadsgezicht Hattem* (BG1392):
   https://archisarchief.cultureelerfgoed.nl/Beschermde_Gezichten/BG1392/TOELICHTING_aanwijzing_1392.pdf
2. *Voorloopige lijst der Nederlandsche monumenten van geschiedenis en kunst, deel IV Gelderland* (DBNL):
   https://dbnl.org/tekst/_voo016voor02_01/_voo016voor02_01_0053.php
3. Rijksmonumentenregister, Hattem (stadspomp Markt 1776): https://monumentenregister.cultureelerfgoed.nl/monumenten/pdf/20970
   en https://monumentenregister.cultureelerfgoed.nl/monumenten/pdf/20943
4. Voicemap, *Hattem town hall and market square*: https://voicemap.me/tour/hattem/windmills-bakeries-and-possibly-ghosts/sites/hattem-town-hall-stadhuis-hattem-and-market-square-marktplein
5. Janssen, *Bossche Bladen* 2002-3 (stadswaterputten en puthuizen; Den Bosch, Amersfoort, Veere):
   https://www.bossche-encyclopedie.nl/publicaties/bossche%20bladen/pdf/2002-3Janssen.pdf
6. MOT, *De putwip, geniaal in zijn eenvoud* (putwip, windas met zwengel):
   https://www.mot.be/webhdfs/v1/website/opzoeken/lectuur/artikels/handleiding-de-putwip-geniaal-in-zijn-eenvoud.pdf
7. Joachim Beuckelaer, *Market women at a vegetable stand* (Google Arts & Culture):
   https://artsandculture.google.com/asset/market-women-at-a-vegetable-stand-0097/yAF8T0rEzlJRBg
8. National Gallery, Joachim Beuckelaer: https://www.nationalgallery.org.uk/artists/joachim-beuckelaer
9. Bruegel, *The Fight Between Carnival and Lent* (1559): https://en.wikipedia.org/wiki/The_Fight_Between_Carnival_and_Lent
