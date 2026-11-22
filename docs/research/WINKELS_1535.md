# Winkels, werkplaatsen en herbergen in Hattem rond 1535

Versie 1 · 2026-11-21 · rol ew-designer · roadmap fase 3, "Onderzoek winkels en werkplaatsen in Hattem rond 1500-1535".
Vraag van de gebruiker: *welke huizen dienden in 1500 al als winkel?*

Legenda (zoals in het referentieboek): ✅ in een bron gevonden · ⚠️ afgeleid uit vergelijkbare steden of uit
bouwhistorie · ❓ aanname/ontwerpkeuze. Bronnen staan onderaan tussen [haken].
**Alles in §3 is een voorstel**: niets is besloten en er is niets aan `blockout.json` of de generators veranderd.

---

## 0. Het korte antwoord
- **Voor geen enkel Hattems huis is met een bron aan te tonen dat het rond 1500 een winkel was.** De stadsrekeningen
  van 1460-1487 [1] noemen wel beroepen en "huizen waar de raad dronk", maar zonder adres. Het monumentenregister [3]
  beschrijft bouwgeschiedenis en geen gebruik rond 1500. De Hattemse geschiedschrijving die dit misschien wél weet
  (Stalknecht, *Tussen Hanze en Hertog* in de *Atlas van negen Hanzesteden* [9]; Sypkens Smit 1964) is niet online.
- **Wel bekend (✅):** welke panden een **laatmiddeleeuwse of 16e-eeuwse kern** hebben, waar de hoofdstraten liepen,
  welke beroepen en voorzieningen er in de 15e eeuw waren (vleeshuis, wijnhuis, waag, vischbank, kermis), en hoe een
  winkel er in de 16e eeuw uitzag.
- Het voorstel in §3 combineert die drie: **45 van de 257 huizen** krijgen een functie (39 winkel/werkplaats/horeca/pakhuis en
  6 openbaar of overig). Elke regel zegt hoe zeker hij is.

## 1. Handel en ambacht in Hattem rond 1535: wat we weten

### 1.1 Grootte van het stadje
| Onderwerp | Wat we weten | Status |
|---|---|---|
| Inwoners | Roessingh (1964) schat de Veluwse steden in **1526**: Hattem **~700** inwoners (Elburg 900, Harderwijk 2.600). Ramaer kwam voor ~1564 op **1.000**, maar Roessingh vindt dat te hoog [2]. In 1749 had Hattem binnen de muren ~800 inwoners en ~3,6 bewoners per huis [2] | ✅ (een schatting in een bron) |
| Huizen | Volgens Roessingh's tabel had Hattem **~187 huizen in 1650** en ~222 in 1749 (de tabel in de scan is slecht leesbaar) [2]. Voor 1535 nemen we **~150-200 huishoudens** aan | ⚠️ / ❓ |
| Bebouwing | De voorname **Kerkstraat** en de iets minder voorname **Achterstraat** kregen al vroeg gesloten gevelwanden. Aan de randen lagen grote open stukken en binnenplaatsen. Op de kaart van Van Deventer (~1560) zijn de noord- en zuidrand binnen de muur bijna onbebouwd [4] | ✅ |
| Stratenpatroon | Twee oost-westassen (Kerkstraat, Achterstraat) en noord-zuidverbindingen (Walstegen, Kruisstraat). De oude doorgaande weg liep over Dorpsweg-Kerkstraat-Adelaarshoek [4] | ✅ |
| Stadsboeren | Hattem had tot in de 20e eeuw stadsboerderijen [4] (vgl. de rijksmonumenten Achterstraat 30, Ridderstraat 14 en Molenbelt 2 [3]) | ✅ |

> **Correctie op de opdracht:** voor een stadje van ~1.000-1.500 inwoners zou je meer winkels verwachten. Hattem was in
> 1535 eerder **700-1.000 inwoners** groot. Dat pleit voor **minder** echte winkels en meer werk-woonhuizen.

### 1.2 Markt, waag en voorzieningen
| Onderwerp | Wat we weten | Status |
|---|---|---|
| Markt | "die marct" staat in de rekeningen; er was een **vischbank** die de stad bouwde en onderhield, en een ambt van **vischmeester** [1] | ✅ |
| Kermis/jaarmarkt | De rekeningen noemen de **Hattemer kermisdach** en een kermisweek, met schenkingen aan gasten [1]. De datum staat er niet bij | ✅ (datum ❓) |
| Weekmarkt en marktrecht | Geen bron gevonden voor een marktprivilege of een vaste marktdag. Het stadsrecht van 1299 is bekend, de marktbepalingen niet | ❓ |
| Waag | De stad had inkomsten "van der stat waghe" [1]: er werd dus stedelijk gewogen. Het waaggebouw zelf is pas van **1621/1625** [3][10] (zie `MARKT_1535.md`: een waagbalk in de open lucht) | ✅ |
| Vleeshuis | Een **overdekt vleeshuis** werd door de stad om de paar jaar verpacht [1]. Hoefer legt het waarschijnlijk **bij de Nieuwstadpoort** [1]. Vlees werd dus vooral daar verkocht, niet in de huizen van de slagers | ✅ (plek ⚠️) |
| Wijnhuis | Er was een **wijnhuys** waar het stadsbestuur bijeenkwam, en er werd wijnaccijns geheven [1]. De plek is onbekend | ✅ (plek ❓) |
| Stadhuis | Pas na 1570 aan de Markt (referentieboek §2.1). Het raadhuis Markt 1 is "in oorsprong 16e-eeuws" en in 1619 verbouwd [3] | ✅ |
| Gasthuis | Het **Heilige Geestgasthuis**, gebouwd 1350-1394 en rond 1447 verhoogd, staat aan **Kruisstraat 3**. Het was tot na 1658 gasthuis [3] | ✅ |
| Kasteel | Het hertogelijk **bouwhuis** (landbouwbedrijf van het kasteel) heeft rekeningen uit 1417-1421 [2]. Adelaarshoek 18 is waarschijnlijk een schuur van het kasteel [3] | ✅ |

### 1.3 Bier en wijn
- De **gruit** (bierbelasting) en de **binnen- en buitenaccijns** werden verpacht [1] ✅.
- De stad kocht veel **Hamburger en Bremer bier**, "Hoemburger", koyte, dickbier en hoppenbier, en wijn uit Zwolle [1] ✅.
  Er werd dus veel **ingevoerd** bier geschonken. Dat pleit voor meer **tapperijen** dan brouwerijen ⚠️.
- De rekeningen noemen ~10 particuliere huizen waar de raad at en dronk, waaronder **meister Johans huis ("in de herberge")**,
  Alyt Bussen, Reynkens, Lubbert en Fenne Frokels, Johan ter Born, Wijchman, Spijker, Symon, Rutger Janssen en
  Gerrit Schoemaker [1] ✅. **Voor een stadje van ~700 inwoners zijn 4-8 tap- en logeerhuizen dus realistisch.**
- Het referentieboek noemt deze namen al als herbergkandidaten (§2.1).

### 1.4 Beroepen in de stadsrekeningen 1460-1487 [1] ✅
| Groep | Genoemd |
|---|---|
| Voedsel | **bakkers** (Henrick becker, Herman becker), **brouwers** (Henric en Maes Brouwer; of dat beroep of achternaam is ❓), handel in kaas, laken, boter en spek (Gerijt Brouwer, Peter Tripmaker, Steven Claisz) |
| Metaal | **smeden** (meester Jan Smyt, Jacob Smit, een smidsknecht), gieter (Otte Sticker), bussemeester |
| Hout | **kuipers** (Johan, Gerijt en Wolter Cuper), timmerlieden, houtsnijder, **radmaker/wagenmaker**, kistenmaker (Egbert), stoeldraaier, pijlmakers |
| Leer en textiel | **schoenmaker** (Werner), **zadelmaker**; kleermaker niet zeker |
| Bouw | metselaars, leidekkers, glazenmaker (Willem), straatmakers, tichelmeester (stedelijk tichelwerk op de Hoenwaard) |
| Stad | poortwachters, wakers, veerman, koeherder, trommelslager, koster, organist |

**Gilden:** er waren **schuttersgilden** (Oude Schutten/Heilig Kruis; Jonge Schutten/Sint-Anna, sinds 1462) en
"gildemeesters" die kaarsen betaalden [1] ✅. Voor **ambachtsgilden** (bakkers, schoenmakers) in Hattem is geen bron
gevonden ❓. Een ambachtsgilde ontstond pas als er genoeg beoefenaars van een ambacht waren (algemeen beeld ❓; in Lochem
had de schoenmakersgilde Sint-Crispijn als patroon [11]). In een stadje van 700 inwoners waren er dus waarschijnlijk
weinig of geen aparte ambachtsgilden; ambachten deelden eerder een broederschap ❓.

### 1.5 Hoeveel winkels zijn realistisch? (⚠️/❓)
Uitgangspunt: ~150-200 huishoudens, een dagelijkse markt- en kermishandel, vlees in het vleeshuis en veel bier van buiten.
- **Echte winkels met uitstalling** (kramers, laken, bakkers): ~10-12.
- **Werkplaatsen aan huis** (smid, kuiper, schoenmaker, kleermaker, timmerman, wever, wagenmaker): ~12-15.
- **Brouwerijen** 2-3; **herbergen en tapperijen** 5-6; een **wijnhuis**.
- **Openbaar/overig**: gasthuis, pastorie, school, vleeshuis, kasteelschuur, waakhuis.
- De rest (~75-80 %) is woonhuis, waarvan veel met een **stadsboerderij** of moestuin erachter.

Dit past bij het algemene beeld: in de 16e eeuw waren werkplaats en winkel één ruimte, namelijk het voorhuis [5] ✅.
Een "winkel" was dus meestal een **werk-woonhuis dat aan de straat verkocht**, en geen apart winkelpand.

## 2. Methode: van huis-ID naar straat
- Voor alle 257 huizen in `blockout.json` is het adres opgezocht via de **BAG-WFS van PDOK** (verblijfsobjecten met
  `pandidentificatie` in de binnenstad) [12]. 221 huizen hebben een eigen adres. De 36 kleine bijgebouwen zonder adres
  kregen het dichtstbijzijnde adres ("bij ...").
- Daarna zijn de **73 rijksmonumenten** in het gebied opgehaald (PDOK `ps-ch` + monumentenregister [3]) en aan het
  dichtstbijzijnde huis gekoppeld. Zo is per huis te zien of de kern laatmiddeleeuws of 16e-eeuws is.
- Ligging (RD) ter controle: de Markt ligt tussen de huizen Markt 3-9 (x ≈ 201 350) en de kerk. De **Kruisstraat** loopt
  van de Markt naar het noorden, naar de **Dijkpoort**. De **Kerkstraat** loopt naar het westen, naar de **Dorppoort**.
  De **Ridderstraat** loopt ten noorden van de kerk naar het oosten, naar de **Hoenwaardsche poort**. De **Adelaarshoek**
  loopt naar het zuiden, naar de **Nieuwstadpoort**. De **Kerkhofstraat** loopt ten oosten van de kerk naar de Waterpoort
  en de Streng.
- **Let op:** het BAG-`bouwjaar` (veld `bouwjaar`) is vaak een schatting of het jaar van een verbouwing. Kruisstraat 3
  (gasthuis, kern 14e eeuw) staat in de BAG als 1900. Het monumentenregister is betrouwbaarder.

**Huizen met een bevestigde laatmiddeleeuwse of 16e-eeuwse kern [3] ✅:** Markt 3/4 (`007929`), Kerkstraat 2 (`006195`),
Kruisstraat 3 (`006260`, gasthuis), Kruisstraat 5 (`006275`), Kruisstraat 20 (`006379`), Kerkhofstraat 5 en 7 (`006493`,
`006548`), Kerkhofstraat 9/11 (`006572`, met een gotische trapgevel), Kerkhofstraat 13 (`006670`), Achterstraat 48 (`005833`,
voorhuis), Korte Kerkstraat 1 (`006447`), Knorrenburgerstraat 2 (`006474`, pakhuis), Adelaarshoek 18 (`006395`) en
Ridderstraat 13 (`006590`, laatmiddeleeuws karakter). Kerkplein 1 en 16 en Kerkstraat 38 zijn "waarschijnlijk 16e eeuws".

## 3. Voorstel per huis (45 huizen)
Kolom *rol* is een voorstel voor het veld `role` (nu alleen `smidse` en `herberg`). Kolom *soort* is het beroep of de waar.

### 3.1 Markt (het handelshart)
| id | straat (afgeleid) | rol | soort | zekerheid | reden / bron |
|---|---|---|---|---|---|
| 007929 | Markt 3/4 (zuidkant) | winkel | lakenkoper (wantsnijder) | ⚠️ | Laatmiddeleeuws "herenhuis" [3]: een rijk pand aan de markt. Laken wordt in de rekeningen verhandeld (Gerijt Brouwer) [1] |
| 007948 | Markt 5 | wijnhuis | stedelijk wijnhuis (raad, gasten) | ✅ bestaan / ❓ plek | Het wijnhuys bestond [1]; een groot pand aan de markt ligt voor de hand. Plek is een keuze |
| 006176 | Markt 7 / Koestraat | werkplaats | zadelmaker | ❓ | Het beroep staat in de rekeningen [1]; aan de markt is er klandizie van boeren met paarden |
| 014392 | Markt 8 | winkel | kramer in garen, band, naalden | ⚠️ | Smal pand; oorspronkelijke functie "werk-woonhuis" [3]. Kramers horen aan de markt [5][6] |
| 006209 | Markt 9 | herberg | tapperij aan de markt | ⚠️ | Groot pand aan de markt; de raad dronk in particuliere huizen [1] |
| 006195 | Kerkstraat 2 (hoek Markt) | winkel | kramer: komenij (kaas, boter, spek, zout) | ⚠️ | Laatmiddeleeuws hoekpand aan de Markt [3]; een hoek heeft twee gevels voor uitstalling [6] |
| 006202 | Kerkstraat 1 (aan de Markt) | winkel | pottenkramer (rood aardewerk, kruiken) | ❓ | Aan de markt; sluit aan bij de waren in `MARKT_1535.md` |

### 3.2 Kruisstraat (Markt -> Dijkpoort, de weg naar dijk en veer)
| id | straat (afgeleid) | rol | soort | zekerheid | reden / bron |
|---|---|---|---|---|---|
| 006260 | Kruisstraat 3 / Gasthuissteeg | gasthuis | Heilige Geestgasthuis | ✅ | Gebouwd 1350-1394, tot na 1658 gasthuis [3] |
| 006275 | Kruisstraat 5 (hoek Gasthuissteeg) | bakker | bakker met verkoopluik | ⚠️ | Laatmiddeleeuws hoekpand [3]; bakkers in de rekeningen [1]; vlak bij markt en gasthuis |
| 006252 | Kruisstraat 9 | werkplaats | kleermaker (snijder) | ❓ | Ambacht dat in elke stad voorkwam; aan een hoofdstraat |
| 006355 | Kruisstraat 12 / Ridderstraat 1 | winkel | ijzerkramer (spijkers, hengsels, messen) | ❓ | Hoek van twee hoofdstraten; ijzerwerk werd van buiten ingekocht [1] |
| 006266 | Kruisstraat 13 / Achterstraat 2 | werkplaats | schoenmaker | ⚠️ | Schoenmaker Werner in de rekeningen [1]; hoekpand |
| 006375 | Kruisstraat 18 | werkplaats | kuiper | ⚠️ | Drie kuipers in de rekeningen [1]; vlak bij de herberg en de Dijkpoort (tonnen voor bier en vis) |
| 006379 | Kruisstraat 20 | werkplaats | smid (smidse) | ✅ kern / ❓ functie | **Al `role: smidse`.** Kern "waarschijnlijk vroeg 16e eeuws", met getoogde (nu dichtgezette) luikopeningen in de tuitgevel [3]. Een smid bij de poort past [1] |
| 006383 | Kruisstraat 22 | herberg | herberg bij de Dijkpoort | ⚠️ | **Al `role: herberg`.** Reizigers van dijk en veer komen hier binnen |
| 006279 | Kruisstraat 23 / Noordwal | werkplaats | rad- en wagenmaker | ⚠️ | Radmaker in de rekeningen [1]; bij de poort, waar karren binnenkomen |

### 3.3 Kerkstraat (de voorname straat, Markt -> Dorppoort)
| id | straat (afgeleid) | rol | soort | zekerheid | reden / bron |
|---|---|---|---|---|---|
| 006186 | Kerkstraat 3 | bakker | bakker | ⚠️ | Tweede bakker (er staan er twee in de rekeningen [1]); vlak bij de Markt |
| 006089 | Kerkstraat 10 / Gasthuissteeg | slager | vleeshouwer (slacht achter, verkoopt in het vleeshuis) | ❓ | Slagers verkochten in het verpachte vleeshuis [1]; aan huis alleen slachten en roken ⚠️ |
| 006074 | Kerkstraat 12 | winkel | lakenkoper / linnenkoopman | ❓ | Rijke straat met gesloten gevelwand [4] |
| 006022 | Kerkstraat 20 | brouwerij | bierbrouwer met tapperij | ❓ | Breed, diep perceel (283 m²); gruit en accijns tonen dat er gebrouwen werd [1] |
| 005926 | Kerkstraat 30 | werkplaats | barbier-chirurgijn | ❓ | Kleine steden hadden meestal een barbier; levert variatie op (scheerbekken als uithangteken) |
| 005799 | Kerkstraat 59 (bij de Dorppoort) | herberg | herberg bij de Dorppoort | ⚠️ | Herbergen bij de poorten; de weg naar het oude dorp en de Veluwe [4] |

### 3.4 Achterstraat (minder voornaam: ambachten)
| id | straat (afgeleid) | rol | soort | zekerheid | reden / bron |
|---|---|---|---|---|---|
| 006164 | Achterstraat 10 | werkplaats | glazenmaker | ❓ | Glazenmaker Willem in de rekeningen [1] |
| 006097 | Achterstraat 16 | werkplaats | draaier / kistenmaker | ❓ | Kistenmaker en stoeldraaier in de rekeningen [1]; lang smal perceel |
| 005919 | Achterstraat 36 | werkplaats | linnenwever | ❓ | Weven aan huis was gewoon in Oost-Nederland ⚠️; de BAG geeft 1500 als bouwjaar |
| 005833 | Achterstraat 48 | werkplaats | timmerman | ⚠️ | Voorhuis "vermoedelijk nog 16e eeuws" met een achterhuis [3]: ruimte voor een werkplaats |
| 005790 | Molenbelt 2 (bij de Molentoren) | werkplaats | rosmolen (paardenmolen) | ⚠️ | De rekeningen noemen een **perdemolen** bij de latere Molentoren [1]; dit pand ligt ernaast |

### 3.5 Ridderstraat (kerk -> Hoenwaardsche poort)
| id | straat (afgeleid) | rol | soort | zekerheid | reden / bron |
|---|---|---|---|---|---|
| 006479 | Ridderstraat 5 | brouwerij | brouwerij | ❓ | Lang perceel (L 30 m); de BAG geeft 1450 als bouwjaar, het oudste van alle huizen (niet bevestigd door het register) |
| 006590 | Ridderstraat 13 | winkel | koopman in kaas, boter en zout (zolder als pakhuis) | ⚠️ | Monumentaal pand van laatmiddeleeuws karakter [3]; zout en kaas in de rekeningen [1] |
| 006693 | Ridderstraat 21 / Bevrijdingsweg | werkplaats | smid (hoefsmid) | ⚠️ | De rekeningen noemen **twee** smeden (Jan en Jacob Smit) [1]; bij de Hoenwaardsche poort (vee, karren) |
| 006761 | Ridderstraat 25 | herberg | herberg bij de Hoenwaardsche poort | ⚠️ | Bij de hoofdpoort naar de Hoenwaard; de BAG geeft 1550 als bouwjaar |
| 006858 | Bevrijdingsweg 1 (aan de poort) | waakhuis | waakhuis van de poortwachters | ✅ bestaan / ❓ plek | Waakhuis bij de Hoenwaardsche poort [1] |

### 3.6 Kerk, Kerkhofstraat en Streng (oost)
| id | straat (afgeleid) | rol | soort | zekerheid | reden / bron |
|---|---|---|---|---|---|
| 006553 | Korte Kerkstraat 7 | pastorie | De Oude Wehme | ✅ | Pastorie, al genoemd in het eerste kwart van de 15e eeuw [3] |
| 006491 | Kerkplein 12 | school | stadsschool | ✅ bestaan / ❓ plek | Hoefer noemt een school naast de kerk [1] |
| 006356 | Kerkplein 2 | werkplaats | kaarsenmaker | ❓ | Oorspronkelijke functie "werk-woonhuis" [3]; de gilden betaalden kaarsen voor de kerk [1] |
| 006719 | Kerkhofstraat 16 | brouwerij | brouwerij bij de Streng | ❓ | Water dichtbij (Streng/Waterpoort); groot perceel |
| 006698 | Kerkhofstraat 8 | werkplaats | leerlooier / huidenvetter | ❓ | Looiers hadden stromend water nodig en stonken: aan de rand, bij de Streng [7]. Mogelijk lag de looierij zelfs buiten de muur |
| 006688 | Kerkhofstraat 6 (bij de werf) | werkplaats | visser (fuiken, netten) | ⚠️ | Gepachte visserijen op de IJssel en de Hoenwaard [1]; vlak bij `Werf_Waterpoort` |

### 3.7 Adelaarshoek en het kasteel (zuid, naar de Nieuwstadpoort)
| id | straat (afgeleid) | rol | soort | zekerheid | reden / bron |
|---|---|---|---|---|---|
| 006354 | Adelaarshoek 3 | bakker | bakker | ❓ | Derde bakker, voor het zuidelijk stadsdeel |
| 006441 | Adelaarshoek 13 | slager | vleeshouwer | ❓ | Vlak bij het vleeshuis |
| 006371 | Adelaarshoek 16 | vleeshuis | overdekt vleeshuis (stedelijk) | ✅ bestaan / ⚠️ plek | Verpacht vleeshuis [1], "waarschijnlijk bij de Nieuwstadpoort" (Hoefer). Liefst een open hal i.p.v. een woonhuis |
| 006338 | Adelaarshoek 12 | herberg | herberg bij de Nieuwstadpoort | ⚠️ | Herberg bij een poort |
| 006395 | Adelaarshoek 18 | schuur | schuur van het kasteel (bouwhuis) | ✅ | Laatmiddeleeuwse stenen schuur, "vermoedelijk" van het kasteel [3]; bouwhuis-rekeningen 1417-1421 [2] |

### 3.8 Bij de Dijkpoort (pakhuizen)
| id | straat (afgeleid) | rol | soort | zekerheid | reden / bron |
|---|---|---|---|---|---|
| 006474 | Knorrenburgerstraat 2 | pakhuis | pakhuis (graan, zout, turf) | ✅ kern / ⚠️ functie | "In oorsprong 16e eeuws" pakhuis met hijsluiken; in de 17e eeuw verhoogd [3] |
| 011753 | 2e Steeg 2 | pakhuis | tweede pakhuis | ⚠️ | Het register noemt een "naastgelegen pakhuis" [3]; de BAG geeft 1550 als bouwjaar |

**Telling (45):** 7 winkels (kramers, laken, koopman) · 3 bakkers · 2 slagers · 3 brouwerijen · 5 herbergen/tapperijen ·
1 wijnhuis · 16 werkplaatsen (incl. 2 smidsen en de rosmolen) · 2 pakhuizen · 6 openbaar/overig (gasthuis, pastorie,
school, waakhuis, kasteelschuur, vleeshuis).

**Voorstel voor de rolnamen** (voor de generator, ❓): `winkel`, `bakker`, `slager`, `brouwerij`, `herberg`, `wijnhuis`,
`werkplaats` (+ veld `soort`), `smidse`, `pakhuis`, `gasthuis`, `pastorie`, `school`, `vleeshuis`, `waakhuis`, `schuur`.

```
# id -> rol/soort (voorstel, niet toegepast)
007929 winkel/lakenkoper      007948 wijnhuis              006176 werkplaats/zadelmaker
014392 winkel/kramer_garen    006209 herberg/tapperij      006195 winkel/kramer_komenij
006202 winkel/pottenkramer    006260 gasthuis              006275 bakker
006252 werkplaats/kleermaker  006355 winkel/ijzerkramer    006266 werkplaats/schoenmaker
006375 werkplaats/kuiper      006379 smidse                006383 herberg
006279 werkplaats/wagenmaker  006186 bakker                006089 slager
006074 winkel/lakenkoper      006022 brouwerij             005926 werkplaats/barbier
005799 herberg                006164 werkplaats/glazenmaker 006097 werkplaats/draaier
005919 werkplaats/wever       005833 werkplaats/timmerman  005790 werkplaats/rosmolen
006479 brouwerij              006590 winkel/koopman_kaas_zout 006693 smidse
006761 herberg                006858 waakhuis              006553 pastorie
006491 school                 006356 werkplaats/kaarsenmaker 006719 brouwerij
006698 werkplaats/leerlooier  006688 werkplaats/visser     006354 bakker
006441 slager                 006371 vleeshuis             006338 herberg
006395 schuur                 006474 pakhuis               011753 pakhuis
```

## 4. Wat zag je aan de straat? (ontwerpinput voor de generator)
De beste bron is Lesger (2015) over Amsterdam vanaf ~1550 [6]. Hij beschrijft een prent met **wederdopers die rond 1535
hun spullen verkopen aan een uitdrager**, dus precies ons jaar. Hattem was kleiner en armer: neem het principe over,
niet de Amsterdamse rijkdom ⚠️.

| Onderdeel | Hoe | Status |
|---|---|---|
| **Winkel = voorhuis** | Het hoge voorhuis aan de straat was werkplaats en winkel tegelijk [5]. Van buiten was een winkel nauwelijks van een woonhuis te onderscheiden; er werd verkocht onder een luifel en later in het voorhuis [8] | ✅ |
| **Houten onderpui** | Een hoge houten onderpui met veel en hoge vensters gaf licht in het voorhuis [6]. Past bij "houten voorgevel tussen stenen zijmuren" (referentieboek §4.1) | ✅ (Amsterdam) / ⚠️ Hattem |
| **Onderluik als uitstalbord** | Waren lagen in de vensters op **horizontaal neergelaten onderluiken** [6]. Voorstel: luik ~0,5 m diep, bovenkant op ~0,8 m, aan kettingen of op twee klampen | ✅ principe / ❓ maten |
| **Bovenluik / luifel** | Een **aflopende luifel** boven de onderpui, met koopwaar eraan gehangen (kleding, manden, emmers) [6]. Of het bovenluik zelf als luifel opengezet werd, is niet gevonden. Voorstel: plankenluifel 0,8-1,2 m uitstekend, onderkant ≥ 2,0 m | ✅ luifel / ❓ bovenluik |
| **Toonbank op de stoep** | De winkelier stond niet binnen maar **op de stoep** achter een zware houten tafel met dichte zijpanelen (`thoochbanck`), onder de luifel. Daarop werd getoond en onderhandeld, niet uitgestald [6] | ✅ (Amsterdam ~1535) |
| **Stoep** | ~3 voet (~85 cm) breed, vol **keldertrappen, keldervallen, pothuizen en stoepbanken** [6]. Pothuizen gaven toegang tot de kelder en dienden ook als uitstalruimte; ze werden soms apart verhuurd (schoenlappers!) [5][6] | ✅ |
| **Kelder** | Kelders voor bier, wijn en waren die koel of brandgevaarlijk waren [5]. Kelderingang met een luik in de stoep, naast de voordeur | ✅ / ❓ welke Hattemse huizen een kelder hebben (alleen Achterstraat 30 is "onderkelderd" [3], en die is 18e-eeuws) |
| **Kasjens** | Kleine beglaasde kastjes voor dure kleine waren, in het venster, op het onderluik of aan de gevel [6] | ✅ (eerder 17e eeuw ⚠️) |
| **Uithangbord/-teken** | Amsterdam telde in de Warmoesstraat meer uithangborden dan huizen; ook tekens op de luifel [6] (17e eeuw). Kerkstraat 11 in Hattem heeft nog een smeedijzeren arm voor een verdwenen uithangbord (19e eeuw) [3] | ✅ (later) / ⚠️ voor 1535 |
| **Tekens per beroep** (voorstel) | bakker: krakeling of broodkorf · smid: hoefijzer · schoenmaker: schoen/laars · kuiper: ton met hoepels · herberg/tapperij: **groene krans of tak** aan een stok + naambord met een dier (Zwaan, Hert, Sleutel) · barbier: scheerbekken · lakenkoper: lap laken of schaar · kramer: zijn waren aan de luifel · brouwer: ton boven de poort | ❓ (algemene iconografie; geen Hattemse bron) |
| **Werkplaats achter** | De werkplaats ligt achter het voorhuis of in een **achterhuis** (vgl. Achterstraat 48 [3]), bereikbaar via een gang of een **poortdeur** naar het erf. Smid: open deur of halve deur, een gloed binnen en rook uit de schoorsteen. Kuiper en wagenmaker: werk op straat voor de deur | ⚠️ / ❓ |
| **Zolder** | Zolders waren vaak opslag (korenzolders) [5]: een **hijsluik met hijsbalk** in de topgevel. Bij pakhuizen meerdere hijsluiken boven elkaar [3] | ✅ |
| **Halve deur** | Een onderdeur/bovendeur waardoor licht binnenkomt terwijl kinderen en dieren buiten blijven | ❓ (algemeen beeld) |
| **Brouwerij** | Breed perceel met een **poort** naar het erf, tonnen voor de deur, rook en damp, een waterput of de Streng dichtbij | ❓ |
| **Herberg** | Bank tegen de gevel, een krans of naambord, een stal of erf voor paarden (vooral bij de poorten) | ⚠️ |

**Vertaling naar parameters (❓, voorstel voor ew-techart):**
- `shopfront`: `none` | `luiken` (onderluik neer + luifel) | `werkplaats` (brede deur/poortdeur) | `herberg` (bank + krans).
- `sign`: arm van 1,0-1,4 m op 2,6-3,0 m hoogte, met een teken uit de lijst hierboven.
- `stoep`: 0,85 m, met kans op een keldervalluik (alleen bij winkel/herberg/brouwerij) en een stoepbank.
- Tijd van de dag: luiken **open overdag, dicht 's avonds** (en op zondag/heiligendagen): mooi voor de dag-nachtcyclus.

## 5. Open vragen voor de gebruiker
1. **Mag dit voorstel als basis dienen**, of wil je minder winkels (realistischer voor ~700 inwoners) of meer (levendiger
   spel)? Het voorstel zit met 45 van de 257 in het midden.
2. **Vleeshuis:** wordt het een eigen open hal (nieuw model) bij de Nieuwstadpoort, of gebruiken we een huis (`006371`)?
3. **Wijnhuis/raad:** het stadhuis zat in 1535 "ergens anders". Zullen we het wijnhuis aan de Markt (`007948`) ook als
   vergaderplek van de raad gebruiken (verhaalkeuze)?
4. **Leerlooierij:** binnen de muur bij de Streng (`006698`) of buiten de Waterpoort aan het water (dan een nieuw gebouw)?
5. **Herbergnamen:** willen we de echte namen uit de rekeningen gebruiken ("meister Johans huis", "Alyt Bussen huys",
   "Fenne Froikels huys") voor de herbergen? Ze komen uit de jaren 1460-1488, dus de waard in 1535 kan een zoon of weduwe zijn.
6. **Brongebruik:** wil je dat iemand de *Atlas van negen Hanzesteden* (hoofdstuk Hattem door H. Stalknecht) of
   Sypkens Smit (1964) in de bibliotheek inziet? Dat is de beste kans op echte Hattemse winkels en ambachten rond 1500.
7. **Strijdpunt in het referentieboek:** §2.1 zegt dat het stadhuis sinds 1570 in "het oude gasthuis aan de Markt" zit.
   Het monumentenregister zegt dat het gasthuis aan **Kruisstraat 3** tot na 1658 gasthuis bleef, en dat het raadhuis
   (Markt 1) een eigen 16e-eeuwse kern heeft [3]. Moet §2.1 worden aangepast?

## Bronnen
1. F.A. Hoefer, *De rekeningen der stad Hattem 1460-1487*, Bijdragen en Mededeelingen van het Historisch Genootschap 16
   (1895) — https://dbnl.org/tekst/_bij005189501_01/_bij005189501_01_0005.php
2. H.K. Roessingh, "Het Veluwse inwonertal, 1526-1947", en B.H. Slicher van Bath over de agrarische geschiedenis van de
   Veluwe, *A.A.G. Bijdragen* 11 (Wageningen 1964), o.a. p. 88-102 — https://edepot.wur.nl/296373
3. Rijksmonumentenregister, Hattem, o.a. 20968 (Kruisstraat 20), 8396 (Kruisstraat 5), 526268 (Kruisstraat 3, gasthuis),
   20974/20975 (Markt 3/4), 20967 (Kerkstraat 2), 20977 (Markt 8), 20961 (Knorrenburgerstraat 2, pakhuis), 20933
   (Achterstraat 48), 20934 (Adelaarshoek 18), 20984 (Ridderstraat 13), 20963 (Korte Kerkstraat 7), 20946-20948
   (Kerkhofstraat 5-9), 20953 (Kerkstraat 11), 20969 (raadhuis), 20966 (waag) — https://monumentenregister.cultureelerfgoed.nl/monumenten/20968
   (vervang het nummer)
4. Gelders Genootschap, *Cultuurhistorisch advies BSG Hattem* (2010), p. 7-9 —
   https://ruimtelijkeplannen.nl/documents/NL.IMRO.0244.bpBinnenstad-0003/tb_NL.IMRO.0244.bpBinnenstad-0003_4.pdf
5. W. Bloemink, "Het middeleeuwse stadshuis", *Madoc* 10 (1996) 254-262 —
   https://www.dbnl.org/tekst/_mad001199601_01/_mad001199601_01_0060.php
6. C. Lesger, "'Waar het volk is, is de nering'. Bewinkelingspatroon en winkelarchitectuur in Amsterdam, circa 1550-1850",
   *Bulletin KNOB* 114 (2015) 65-83 — https://pure.uva.nl/ws/files/2562304/168888_document.pdf
7. Algemeen beeld (looiers aan stromend water, aan de stadsrand): niet nagezocht voor Hattem of de buursteden, dus
   voorlopig een aanname ❓.
8. Gemeente Utrecht, folder *Historische winkelpuien* (verkoop onder luifels, winkelhuizen nauwelijks van woonhuizen te
   onderscheiden) — https://erfgoed.utrecht.nl/fileadmin/uploads/documenten/zz-erfgoed/publicaties/folders-cultuurhistorie/folder-cultuurhistorie-historische-winkelpuien.pdf
9. P. Brood e.a., *Atlas van negen Hanzesteden*, hoofdstuk "Hattem. Tussen Hanze en Hertog" (H. Stalknecht), p. 58 —
   https://www.bibliotheek.nl/catalogus/titel.438342097.html/atlas-van-negen-hanzesteden (niet ingezien)
10. *Voorloopige lijst der Nederlandsche monumenten*, deel IV Gelderland (1915), Hattem —
    https://dbnl.org/tekst/_voo016voor02_01/_voo016voor02_01_0053.php
11. Historische Vereniging Lochem, schoenmakersgilde (Sint-Crispijn als patroon; alleen via zoekresultaat gezien) —
    https://hglochem.nl/wp-content/uploads/2020/01/LvL-2002-02-32-34-885.pdf
12. PDOK, BAG WFS v2.0 (verblijfsobjecten met `pandidentificatie`) en `rce/ps-ch` (rijksmonumenten) —
    https://service.pdok.nl/lv/bag/wfs/v2_0 · https://service.pdok.nl/rce/ps-ch/wfs/v1_0
