# Werk, economie en vermaak in het karavaanland (1500-1550, met een blik op 2026)

**Status:** onderzoek en voorstel, 2026-11-30. Er is nog niets gebouwd en er is geen config aangepast.
**Plek:** de verzonnen stad Shekaf en omgeving. Basis: vroeg-Safawidisch Perzië, met handel naar Ottomaans gebied.
Verhaal en namen staan in `docs/design/KRACHTEN_EN_REGIO.md`.

## Zo lees je dit document

| Teken | Betekenis |
|---|---|
| **[V..]** | Ik heb de genoemde **passage** gelezen (bijna nooit de hele bron). **Let op:** V1a ken ik alleen via V1; van V5-V8 kreeg ik een automatische samenvatting. Die vijf zijn zwakker (zie 7.1) |
| **[F..]** | Alleen een **zoekfragment of samenvatting** gezien; de pagina zelf niet gelezen. Vóór het bouwen nakijken |
| **aanname** | Aannemelijk, maar niet met een bron voor deze plek en tijd bevestigd |
| **fantasy** | Door ons verzonnen |
| **speelwaarde** | Een getal voor het spel, geen historische prijs |
| *later* | De bron gaat over een latere tijd (vaak 1600-1722). Niet zomaar terugrekenen naar 1535 |

De nummers verwijzen naar hoofdstuk 7. **Sterk bewijs uit precies 1535 is schaars.** Veel bekende beschrijvingen van
Perzië gaan over Isfahan in de 17e eeuw. Daarom staat er steeds bij uit welke tijd een bron komt. Dagritmes,
gereedschapslijsten en speelregels zonder bronteken zijn **aanname** of speelontwerp.

### De belangrijkste punten voor het verhaal
1. **Najaar 1534: een koninklijk verbod.** Een besluit uit de maand Rabi I 941 (ongeveer 10 september - 9 oktober 1534)
   sluit taveernen, gokhuizen, bang- en boza-winkels en muziekhuizen, met zware straffen [V1, p. 153]. Een verhaal in
   1535 begint dus vlak daarna. Dat het besluit ook in Shekaf aankomt en hoe streng het daar wordt nageleefd: fantasy.
2. **Laat in 1535 nog tol betalen.** De latere afschaffing van handelsheffingen hoort bij ongeveer 1563-1565, niet bij 1535
   [V1, p. 132-133; V3, p. 219; F1].
3. **De oorlog raakt de handel.** In juli 1534 bezet een Ottomaans leger Tabriz. Eind 1535 trekt Süleyman zich terug;
   Bagdad blijft Ottomaans [V5].
4. **Water, weg en geld zijn één systeem.** *Afgestemd met `HUIZEN_RANGEN_KLEDING.md` (2026-11-30):* de **bergbron** met
   zeven waterdeuren geeft de stad drinkwater; de **qanat** geeft de velden water. `Shekaf.Water` en de waterakte gaan
   over de qanat en de velden, niet over de waterdeuren. De qanat geeft veldwater en daarmee brood, brood houdt karavanen gaande, en karavanen
   leveren geld op om de qanat te onderhouden. Zo'n kring is ons speelmodel (zie 4b), geen bewezen kringloop.

---

## 1. Werk

### 1.1 Wat de bronnen zeggen
- **Gilden: wees voorzichtig.** Er bestonden al langer groepen vaklieden met een hoofd. Een besluit van Tahmasp
  (regeerde 1524-1576) benoemt in Tabriz één hoofd voor onder meer verluchters, kopiisten, boekbinders, schilders,
  vergulders en papierverkopers [V1, p. 43]. De precieze gilderegels (zoals een stem van twee derde) en de lijst van
  33 gilden gaan over **Isfahan**, vooral in de 17e eeuw of later [V1, p. 53-54; F2]. In dorpen en kleine plaatsen was
  het systeem niet aantoonbaar volledig ontwikkeld [V1, p. 42-43]. Noem het in Shekaf liever een **vakgroep**.
- **Leerlingen (*later*).** Jongens begonnen vaak rond hun zesde als leerling. Zoons van meesters gingen eerst naar
  school en kwamen met 12-15 jaar in de winkel. De afspraak was meestal mondeling; leerlingen kregen vaak vanaf het
  begin wat loon. De leertijd verschilde per vak, naar schatting drie tot tien jaar [V1, p. 106-108]. Dit is
  beschrijvend: kinderen krijgen in het spel geen gevaarlijke of vernederende speelopdrachten.
- **Vrouwen.** Uit Ardabil zijn vrouwen bekend als schenkers, kopers en bezitters van onder meer akkers en stadshuizen;
  in een samenvatting van het archief zijn ze ongeveer een vijfde van de schenkers en kopers [F3, F4]. Bewerking van
  wol en zijde wordt als vrouwenwerk genoemd, maar die bron zegt weinig over 1535 [F5]. Vroedvrouwen, kapsters en
  vrouwelijke bemiddelaars staan in *latere* Safawidische lijsten [V1, p. 131, 211]. Toon vrouwen dus ook als eigenaar,
  schenker, vakvrouw, handelaar en zorgverlener, en niet alleen binnenshuis.
- **Geloof en werk.** Een Italiaanse koopman (ca. 1507-1520) noemt in Tabriz Perzen, Turkmenen, een groep die hij
  "gipsies" noemt, Armeense christenen en Joodse kooplieden uit Bagdad, Kashan en Yazd. Die Joodse kooplieden logeerden
  in een karavanserai [V3, p. 171-172]. Dat is het beeld van één buitenlander. Joodse ververs, zijdewevers, goudsmeden,
  vroedvrouwen en muzikanten staan in een *later* overzicht [V1, p. 210-211]. Koppel een vak nooit vast aan één geloof.
- **Onvrije arbeid.** De bronnen bevestigen dat mensen tegen hun wil gevangen, gekocht en verplaatst werden. Een
  samenvatting noemt Georgische, Armeense en Circassische gevangenen bij veldtochten **vanaf 1540**; in de jaren 1550
  werden veel vrouwen en kinderen meegevoerd [F6]. Rond 1566 schrijft een Engelse koopman dat hij met *twee gekochte
  bedienden* zou reizen [V2, p. 387]. Verderop in de brieven staat een voorstel om een slaafgemaakte tolk te kopen
  [V2, p. 390-391]. Ook herendienst (verplicht, onbetaald werk) bestond; de harde voorbeelden die ik las, zijn *later* [V1, p. 128]. Het grote systeem van *gholams* (hof- en legerdienaren van onvrije afkomst) hoort vooral bij
  Abbas I (regeerde 1587-1629) [F7]. **Spelregel:** je kunt mensen nooit kopen of verkopen. Onvrije personages hebben
  een naam, eigen doelen en keuzes; "vrijkopen" is geen beloning voor de speler.

### 1.2 Beroepenoverzicht
**Bewijs:** **A** = het vak of de taak komt voor in een bron uit of vlak bij 1500-1550, niet per se in deze streek;
**B** = alleen in een oudere, latere of algemene bron; **C** = aanname. Het teken geldt voor **het bestaan van het vak**.
Plek, gereedschap en uren zijn anders gemarkeerd of **aanname**. De uren zijn speeltijd voor een warme dag. In de
winter begint men later. Gebed, rust en vrije dagen verschillen per persoon (zie 3.6).
**Herbruikbaar:** **R** = past op een bestaande activiteit of animatie; **P** = bestaande beweging, nieuw voorwerp;
**N** = nieuwe animatie nodig.

#### Stad en bazaar
| Beroep | Wat en waar | Gereedschap | Dagritme | Spel | Bewijs |
|---|---|---|---|---|---|
| Koopman | Koopt en verkoopt partijen goed; karavanserai, pakhuis | Weegschaal, brieven, zegel | 7-11 handel, 16-19 bezoek | R praten/verkopen | A [V3] |
| Winkelier | Verkoopt uit een klein kraamvak | Weegschaal, stof, mand | 7-12, 15-18 | R verkopen | A [V3] |
| Makelaar (*dallal*) | Brengt koper en verkoper samen, ook voor vrouwen | Notitie, monster | Loopt rond 8-17 | R lopen/praten | B [V1] |
| Geldwisselaar (*sarraf*) | Keurt, weegt en wisselt munten | Weegschaal, toetssteen | 8-12, 15-17 | P wegen | B [V1] |
| Muntslager | Slaat munten in een officiële munt, **niet** in elk dorp | Stempel, hamer | Dagdienst | P hameren | A [F8] |
| Omroeper | Roept besluiten en verloren spullen om op het plein | Stem, eventueel trommel | Korte rondes | R praten | C |
| Straatverkoper | Fruit, snoep, kleine spullen | Schaal, mand | 7-11, 16-19 | R verkopen/lopen | B [V1] |
| Waterverkoper (*saqqa*) | Schenkt water op straat en plein | Leren zak, kom | Vooral 10-16 | N dragen + schenken | A [V1a] |
| Drager (*hammal*) | Tilt balen tussen hof en winkel | Touw, draagkussen | 6-11, 16-18 | P dragen | A [V1a] |
| Lampenman / nachtwaker | Licht en toezicht in steeg of hof | Lamp, stok, sleutels | 18-5 | R wacht + lamp | C |

#### Ambacht
| Beroep | Wat en waar | Gereedschap | Dagritme | Spel | Bewijs |
|---|---|---|---|---|---|
| Bakker | Platbrood uit een oven aan de steeg | Deegplank, lange schep | 4-9, 14-17 | R bakken, N brood pakken | C |
| Molenaar | Graan malen met dier of **watermolen** als er verval is | Molen, zak, schep | 5-12 | R dragen | A molens [F22]; molenaar B [V1] |
| Slager / vleesdrager | Vlees hakken en vervoeren | Mes, blok, haak | 5-11 | P hakken/dragen | B [V1] |
| Kok / gaarkeuken | Soep, rijst, vlees, gebak; hof of stad | Ketel, pollepel | 4-12, 16-20 | R roeren | A hof [F10] |
| Zeepmaker | Kookt talg met loog; aparte, warme werkplaats | Ketel, stok | 6-12 | P roeren | A [V1; besluit 1573] |
| Kaarsen-/lampenmaker | Kaarsen, vet, lampolie | Vorm, ketel | 7-14 | P gieten | B [V1] |
| Leerlooier | Huiden bewerken aan stromend water, buiten de drukte | Kuip, schraper | 5-12 | N schrapen | C |
| Schoenmaker / zadelmaker | Naait leer voor mensen, paarden en muildieren | Els, priem, hamer | 7-12, 15-18 | P naaien | A [V1a]; goed paardentuig ca. 1570 [V2] |
| Wever | Wol, katoen of zijde; huis, dorp of werkplaats | Weefgetouw | 7-12, 15-18 | N weven | A/B [V1, V4] |
| Spinner / wolkaarder | Ruwe vezel tot garen | Spintol, kaarden | Verspreid | N spinnen | B [F5] |
| Zijdewikkelaar | Wikkelt zijdedraad af; alleen waar cocons zijn | Haspel, bak met water | Seizoen | N haspelen | C |
| Verver | Kleurt garen met o.a. indigo of *lac* | Kuip, stok, droogrek | 6-13 | P roeren/hangen | A kleurstoffen [V3]; vak B [V1] |
| Vilt-/tapijtmaker | Rolt vilt; knoopt of weeft tapijten | Rol, water; getouw, kam | Seizoen | N rollen/knopen | A viltmaker [V1a]; tapijt B [V1]; techniek aanname |
| Kleermaker / borduurster | Kleding en goudborduursel | Naald, schaar | 7-12, 15-18 | P naaien | A kleermaker [V1a]; borduren B [F5] |
| Smid / hoefsmid | Nagels, gereedschap, hoefijzers | Aambeeld, blaasbalg | 6-12, 15-17 | R smeden | A [V1a] |
| Koperslager | Kannen, schalen, kookpotten | Hamer, vuur | 7-12, 15-17 | R smeden | A [V1a] |
| Goud-/zilversmid | Sieraden, draad, reparatie; kleine werkplek | Weegschaal, fijn gereedschap | 8-12, 15-18 | P fijn hameren | A [V1a] |
| Pottenbakker | Schalen, waterkannen; tegels alleen bij speciale werkplaats | Draaischijf, oven | 6-12 | N draaischijf | B [V1] |
| Wapenmaker | Pijlen, bogen en ander tuig; kleine groep | Vijl, lijm, pees | 7-14 | P zagen/vijlen | B; pijlmakers bij een leger in de jaren 1470 [V1] |
| Papier-/boekwerker | Kopieert, schildert, verguldt en bindt; alleen bij geld en opdrachtgevers | Pen, inkt, leer, goud | 8-15 bij daglicht | P schrijven | A Tabriz [V1] |

#### Platteland, water en reizen
| Beroep | Wat en waar | Gereedschap | Dagritme | Spel | Bewijs |
|---|---|---|---|---|---|
| Boer / boerin | Graan, groente, fruit; veldjes bij water | Hak, sikkel, ploegdier | 5-10, 16-19 | R schoffelen | A landbouw [V3] |
| Tuinman / wijngaardenier | Bomen, meloenen, wijnstokken; tuinen. Druiven betekent niet automatisch wijnverkoop | Schop, snoeimes | 5-10, 17-19 | R scheppen/wieden | A/B [V3, V4] |
| Imker, plukker | Honing, noten, kruiden; alleen in geschikte natuur | Mand, rook | Seizoen | P plukken | C |
| Herder (dorp of nomaden) | Schapen en geiten; soms kamelen | Staf, fluit, hond | 5-10, 16-19 | R hoeden | B [F11] |
| Nomadenvrouw/-man, weefster | Zuivel, wol, tent, kinderen, dieren; taken verschillen per familie | Karnzak, spintol, weefbank | Bij verplaatsen eerder | N karnen/weven | B/C [F11] |
| Boodschapper (*shatir*) | Brengt bericht of post te voet | Brief, waterzak | Als het nodig is | R lopen/rennen | B [V1] |
| Karavaanleider | Kiest vertrek, rustplaats, route en veilig gezelschap | Papieren, mondvoorraad | Vaak vroeg of 's nachts in warmte: aanname | R wijzen/praten | B; "Carimbassi" in [V3] is mogelijk deze functie |
| Muilezel-/kameeldrijver | Laadt en verzorgt dieren; staat in voor de vracht | Touw, pakzadel, stok | Vertrek, rust, voeren | N laden + pakdier | A [V2, privileges eind jaren 1560] |
| Gids / tolk | Weg, taal en gebruiken uitleggen; mensen uit meer streken | Staf, aantekeningen | Wisselend | R praten/lopen | A tolk [V2] |
| Karavanserai-beheerder | Kamers, poort en goederen; nacht op slot | Sleutels, lamp | 5-22, hulp 's nachts | R deur/praten | B functie [V4]; taak aanname |
| Staljongere / -knecht (16+ in spel) | Water en voer voor paarden, muildieren, kamelen | Emmer, hooivork | 5-9, 16-20 | R voeren | C; leeftijd fantasy |
| Veearts / dierenkenner | Hoeven en zieke pakdieren nakijken | Doek, mes, kruiden | Als het nodig is | P knielen/verzorgen | C |
| Qanatgraver (*moqanni*) | Graaft en herstelt tunnels en schachten | Korte houweel, lamp, schietlood, zak, haspel | Korte ploegdiensten | N kruipend graven, haspel | A/B techniek [F12, V6] |
| Waterverdeler (*mirab*) | Verdeelt water naar rechten en tijd | Waterschaaltje, telsteentjes, schuif | Dag en nacht | P schaaltje + schuif | B [F13, F14] |
| Put-/waterbakverzorger | Maakt waterbak en hof schoon | Emmer, bezem | 5-8 | R vegen/dragen | C |

**Qanat.** Een tunnel haalt grondwater met een heel flauw verval naar buiten. Om de zoveel meter ligt een schacht voor
lucht en toegang; rond de opening ligt de uitgegraven aarde. Een algemene beschrijving noemt ploegen van drie of vier
gravers, leren zakken, haspels, lampen, schietlood en waterpas. De lengte, diepte en snelheid verschillen sterk per
plek [V6]. Graven is gevaarlijk: instorting, te weinig lucht of een fout verval. **Dagdiensten, lonen en precieze
afmetingen voor Shekaf zijn aannames.** Waterklokken waren tot in de jaren 1950 dag en nacht in gebruik; sterren hielpen
bij sommige qanats in de nacht, vooral in de winter [F13]. Dat is een goede, zichtbare spelroutine, maar de precieze
methode in 1535 blijft per plek onzeker.

#### Bestuur, veiligheid en geloof
| Beroep | Wat en waar | Gereedschap | Dagritme | Spel | Bewijs |
|---|---|---|---|---|---|
| Stadshoofd (*kalantar*) / wijkhoofd (*kadkhoda*) | Overlegt met bewoners en bestuur | Zegel, lijst | 8-11, gesprekken | R praten | B, *later* duidelijk [V1, F2] |
| Marktopzichter (*muhtasib*) | Let op maten, prijzen en gedrag; wekelijkse prijslijsten zijn *later* | Weegschaal, lijst | Rondes 8-11, 15-17 | R inspecteren | B [V1] |
| Ordebewaker (*darugha* en ploeg) | Orde en straf; taken verschillen per stad | Staf, wapen, lamp | Wisseldienst | R wacht | B [V1] |
| Belastingpachter / tolman | Koopt het recht om belasting of tol te innen | Weegschaal, kas, zegel | 7-12, 15-18 | R tolcontrole | A [V3] |
| Schrijver / notaris (*katib*) | Contract, brief, inventaris | Rietpen, inkt, zegel | 8-12, 15-17 | P schrijven | B schrijvers; notaris aanname |
| Rechter (*qadi*) | Geschillen en akten; niet elke rechter denkt hetzelfde | Boek, getuigenlijst | 9-12 | R praten/lezen | C voor Shekaf |
| Soldaat / *qizilbash* | Dient een leider of hof. Een "qizilbash" is niet hetzelfde als elke soldaat | Uitrusting per rang | Wacht, mars | R wacht/lopen | A [V2, V5] |
| Garnizoenswacht | Bewaakt poort en route | Lamp, staf of wapen | 3 wachten | R wacht | C |
| Moskeeverzorger / *mu'azzin* | Maakt schoon; roept op tot gebed | Bezem, lamp | Rond gebedstijden | R vegen/praten | mu'azzin B [V1] |
| Geleerde / leraar | Recht, taal, rekenen, sterren; madrasa of huis | Boek, pen | Les 8-11, studie 16-20 | R praten, P schrijven | B onderwijs; rooster aanname |
| *Rawza*-voordrager | Leest verhalen over Karbala; nog **geen** groot toneel | Boek | Bij herdenking | N voorlezen | A/B [F15] |
| Derwisj | Religieuze zoeker in verschillende tradities; geen standaard "tovenaar" | Kleding, kom (verschilt) | Reis, gebed, gesprek | R lopen/praten | B [V1] |
| Priester, rabbijn, Zoroastrische *mobed* | Zorg en eredienst van eigen gemeenschap; alleen als die groep in Shekaf leeft | Eigen boeken en gebruiken | Zelf bepaald | R spreken/lezen | Gemeenschappen A/B; in Shekaf fantasy |

#### Zorg, bouw, huis en vermaak
| Beroep | Wat en waar | Gereedschap | Dagritme | Spel | Bewijs |
|---|---|---|---|---|---|
| Arts / apotheker | Ziekte, kruiden; huis, winkel of soms ziekenhuis | Boek, kruiden, weegschaal | 8-12, huisbezoek | P mengen | A ziekenhuis [V3]; artsen B [V1] |
| Vroedvrouw | Zwangerschap en geboorte; huisbezoek | Doek, kruiden (aanname) | Als het nodig is | P verzorgen, buiten beeld | B [V1] |
| Aderlater / barbier | Zorg en scheren; aderlaten is historische zorg, geen spelbonus | Mes, kom | 7-12, 15-18 | P scheren | B [V1] |
| Badmeester, stoker, masseur | Badhuis (*hamam*): water, vuur, wassen | Emmer, brandhout, doek | 4-12, 15-19 | R dragen, P wassen | A hofbad ca. 1570 [V2]; vak B [V1] |
| Dodenwasser / grafdelver | Zorg voor doden binnen eigen gebruiken | Water, doek, schop | Als het nodig is | R scheppen; wassen niet tonen | B [V1] |
| Metselaar / stukadoor | Bak- of leemsteen, pleister; huizen en waterwerken | Troffel, plank, schietlood | 5-11, 16-18 | R metselen | troffel A [V1a] |
| Leemsteenmaker | Mengt klei en droogt stenen in mallen | Houten mal, schep | 5-11 in droog seizoen | P scheppen/mal | B [V1] |
| Timmerman / houtbewerker | Deuren, kisten, pakzadels; hout kan schaars zijn | Zaag, beitel | 6-12, 15-18 | R timmeren/zagen | C |
| Bediende, kok, kinderoppas | Werk in rijk huis of hof; kan vrij of onvrij zijn | Kan, lamp, keukenspullen | 4-21 in diensten | R serveren | bedienden A [V2]; vormen verschillen |
| Stalmeester / valkenier | Dieren voor hof en jacht | Tuig, handschoen | 5-10, 16-19 | P dierverzorging | C |
| Verhalenverteller / Shahnameh-voordrager | Vertelt verhalen bij een kring of gastheer | Stem; eventueel boek | 16-21 | N verhalengebaren | B, traditie ouder [V1, F16] |
| Worstelaar, acrobaat, goochelaar | Optreden op plein of feest | Mat, touw, bekers | 16-19 | N | worstelen en optreden A [V1a]; hof jaren 1470 [V4] |
| Muzikant, danser, zanger | Hof, huis of feest; vanaf eind 1534 riskant | *Nay*, *daf*, *kamancha* (exact 1535 onzeker) | Avond, besloten | N muziek/dans | A muziekhuizen gesloten [V1] |
| Poppenspeler / schaduwspeler | Korte optredens; echte vorm en plaats onzeker | Doek, poppen, lamp | Schemering | N, later | B [V1] |

**[V1a]** is een boek van Kashifi (gestorven 1504-05) over vakeer en broederschap in **Herat**, zoals Keyvani het
samenvat (p. 246-247). Het boek zelf las ik niet. Volgens die samenvatting staan erin onder meer lofzangers,
waterdragers, rondreizende vertoners, worstelaars, dragers, koorddansers en gooiers met schapenbotjes. Ook stukadoors,
smeden, koperslagers, goud- en zilversmeden, viltmakers, schoenmakers, kleermakers en snoepmakers worden genoemd. Het is een indeling van vakken, geen volkstelling van Shekaf.

### 1.3 Animaties: wat hebben we het meest nodig?
1. **Hergebruik:** verkopen, praten, eten, drinken, dragen, vegen, voeren, hoeden, schoffelen, scheppen, smeden,
   metselen, timmeren, zagen en wachten staan al als activiteit of beweging in het spel. Controleer per beweging de
   kleding, hand en plek; dezelfde naam betekent nog niet dat de beweging bij het nieuwe werk past.
2. **Eerst drie nieuwe bewegingen:** (1) haspel draaien bij een qanatschacht; (2) waterverdeelschuif + schaaltje;
   (3) baal op een pakdier vastmaken.
3. **Daarna:** brood uit een wandoven halen, zittend weven, waterzak uitschenken, pottenbakken en verhalen vertellen.
4. Maak kruipen in een echte tunnel pas als de ruimte en botsing werken. Begin met gravers rond een schacht en
   geluiden van onderen. Zo zijn er minder fouten en is de routine al begrijpelijk.

---

## 2. Economie

### 2.1 Munten rond 1535

| Naam | Wat klopt? | Gebruik in het spel |
|---|---|---|
| **Shahi** | Gewone zilveren munt onder Tahmasp. Musea: Tabriz 938/1531-32 **6,16 g**; Isfahan Muharram 939/1532 **6,20 g**; een munt toegeschreven aan Van 940/1533-34 **6,04 g** [F8]. Tijdens Tahmasps bewind veranderde het gewicht meerdere keren. Geen munt uit 941-942 gevonden | **Ja**, zilver. Gebruik hooguit "ongeveer 6 gram" |
| **Dinar** | Rekeneenheid. Vóór Abbas I: **1 shahi = 50 dinar** [F17] | Alleen in rekeningen; geen losse goudmunt laten betekenen |
| **Toman / tumen** | Rekeneenheid: 10.000 dinar. Een Engelse brief (ca. 1566-67) zegt direct **200 shahi = 1 tumen** [V2, p. 387]. Dat klopt met 50 dinar per shahi. Voor 1535 is dit de beste rekening, geen directe brief uit dat jaar | Voor grote bedragen; **nooit** een stapel "tomanmunten" |
| **Bisti / bist** | Later genoemd in een Engelse brief: ca. 1566-67, 1 shahi = 6 Engelse pence en 1 bist = 2,5 pence [V2, p. 391]. Dat geeft 2,4 bist per shahi: bijna 2,5 als een bist 20 dinar was (eigen controle, naam-waarde aanname) | Nog niet als munt in 1535; mag in later document |
| **Koperen *fels* (meervoud *fulus*)** | Koperen kleingeld bestond; een Engels verslag noemt ca. 1570 gouden, zilveren en koperen munten [V2, p. 436]. Waarde en geldigheid waren waarschijnlijk plaatselijk: **aanname** | **Ja** als klein bedrag; de vaste wisselkoers hieronder is speelwaarde |
| **Larin** | Gebogen zilverdraadmunt, vooral bij de Perzische Golf en zeehandel. De bronnen die ik las, dekken vooral de 16e-17e eeuw en zijn niet sterk genoeg voor 1535 in de bergen [V7, F18] | Hooguit zeldzaam handelsgoed; vóór gebruik beter nakijken |
| **Dukaat / gouden *ashrafi*** | Buitenlandse gouden munten waren bekend. Een Italiaanse koopman had in 1507-1520 duizenden dukaten bij zich [V3]. De precieze *ashrafi*-koers in 1535 is niet bevestigd | Alleen voor grote handel, met gewichtscontrole |
| **Akçe / aspro** | Een Italiaans verslag noemt betaling in *aspri* in Tabriz rond 1507-1520 [V3, p. 172]. Of dat Ottomaanse of plaatselijke zilverstukken waren, is niet duidelijk | Wisselaar mag vreemde munten keuren; geen vaste koers |
| **Abbasi** | Hoort bij Abbas I, later in de eeuw [F17] | **Niet in 1535** |

De munten hadden zowel een naam als een gewicht en een zilverwaarde. Een geldwisselaar kan dus zeggen: *"De naam is
goed, maar hij is te licht."* Dat is een goede reden voor een **sarraf**. Wegen op 0,1 gram is voor het spel voldoende.

**Voorstel voor speelgeld (alles speelwaarde):**
`1 shahi = 20 fels`. Gewoon brood = 1 fels. De beurs toont liever `1 shahi en 7 fels` dan `27`.
Stuivers uit Hattem wisselt een sarraf voor **4 fels per stuk**, als zeldzame munten uit het westen. Dat is geen
historische koers; gewicht en zilver van de stuivers moeten apart worden onderzocht. Zonder wisselaar kun je in Shekaf
niet met stuivers kopen.

### 2.2 Prijzen en loon: wat mogen we gebruiken?
Ik vond **geen betrouwbare brood- en dagloonprijs voor 1535** in deze streek. De onderstaande Engelse handelsprijzen
zijn **30 jaar later**, uit noordelijke handelsplaatsen en vaak voor grote partijen. Gebruik ze als achtergrond:

| Goed | Prijs in brief uit 1566-1569 | Let op |
|---|---|---|
| Ruwe zijde, Shamakhi | 60-70 shahi per batman [V2, p. 388, 392] | 1 batman hier ongeveer 7 Engelse pond |
| Ruwe zijde, Lahijan in de zomer | 38 shahi per **Lahijan-batman** van ruim 40 pond [V2, p. 413] | Andere maat, plaats en tijd; net door oorlog getroffen. **Niet direct vergelijken** |
| Aluin | 2 tot 2,5 bist per batman [V2, p. 389, 392] | Plaats en maat horen erbij |
| Rijst | 0,5 bist per batman [V2, p. 392] | Geen maaltijdprijs |
| Galappels | 0,5 bist per batman [V2, p. 392] | Grondstof voor o.a. inkt of verven; gebruik is algemene kennis |
| Peper | 32 of 18 shahi per plaatselijke batman [V2, p. 392, 396-397] | Aparte brief en waarschijnlijk andere omstandigheden |
| Gember | 18-20 shahi per batman [V2, p. 392] | Noordelijke handelslijst |
| Koper | 20-25 shahi per batman [V2, p. 392] | Invoerprijs |
| Engelse *kersey* (wollen stof) | 150-160, elders 180 shahi per stuk [V2, p. 388, 391] | Import; pas sterk genoeg voor **na** 1560, niet voor Shekaf in 1535 |

Eén muildier droeg volgens een andere brief **60 batman zijde** [V2, p. 397]. Een lading tegen 60-70 shahi zou
3.600-4.200 shahi of **18-21 toman** kosten. Dat is onze rekensom uit twee brieven, geen genoteerde verkoop. Het laat
wel zien waarom een zijdekaravaan bewaking nodig heeft en een gewone klant geen hele muildierlading koopt.

### 2.3 Maten en ruil
- **Man / batman** verandert per plaats en soort. Alleen al in de Engelse brieven staan ongeveer 7 pond, 12 pond en
  ruim 40 pond [V2, p. 388, 392, 413]. Dat is grofweg 3,2 kg, 5,4 kg en 18 kg, als we moderne Engelse ponden gebruiken.
  Schrijf dus altijd "stadsman van Shekaf" in plaats van een algemene vaste man. **Fantasy voor de oude maat van Shekaf:
  4 kg**; zo kan de speler de maat makkelijk met een klein gewicht nabouwen.
- **Meskal/mithqal** is een gewicht voor kleine, dure waren. Het precieze lokale gewicht niet bepalen zonder bron.
- **Ruil** komt echt voor in grote handel: volgens een Engelse brief wilden Armeense handelaren zijde tegen wollen
  stof ruilen [V2, p. 396]. Gewone winkels kunnen ook iets bijschrijven of ruilen: **aanname**. Laat alleen een paar
  herkenbare ruilen toe, bijvoorbeeld 3 gerepareerde waterzakken voor 1 voerzak (**speelwaarde**).
- Kies één maat voor elke partij: zie eerst maat, gewicht en koers, en koop daarna. Geef nooit een historische
  omrekening die voor alle steden zou gelden.

### 2.4 Karavanserai, bazaar en handelswegen
- **Een karavanserai** is een beschermde rust- en handelsplek met ruimte voor mensen, dieren en goederen. Volgens een
  reiziger uit de jaren 1470 werden in een andere Perzische stad overdekte handelsruimtes 's nachts afgesloten. In Yazd
  zaten kleine winkels rond een handelshof met afsluitbare toegangen [V4, p. 72-73]. Een koopman in Tabriz noemt
  karavanserais waar buitenlandse handelaren verbleven [V3, p. 172]. Dit is ruim vóór Abbas I. **Zijn grote netwerk
  van gebouwen hoort bij een latere tijd**; kopieer daarom niet zomaar een bekende "Shah Abbasi"-karavanserai [F19].
- **Bazaar:** groepjes winkels en werkplaatsen hoorden vaak bij elkaar. Een bezoeker aan Tabriz noemt in 1507-1520
  zijde, edelstenen, kleurstoffen en stoffen uit Aleppo, Bursa en Constantinopel [V3, p. 173]. Zo zijn Ottomaanse
  contacten zichtbaar. Een volledig vaste wijk per vak of 33 vaste gilden in Shekaf is *later* en voor ons fantasy.
- **Vervoer:** muildieren en kamelen. In privileges voor Engelse handelaren uit het eind van de jaren 1560 moesten kameeldrijvers
  instaan voor de goederen en hun afspraak nakomen. Er kon een begeleider mee naar een veilige plek [V2, p. 418-419].
  Dit past bij zoeken, bemiddelen en schade vergoeden, ook zonder vechten. Een precieze dagafstand en 's nachts reizen
  heb ik niet sterk bevestigd; noem het **aanname**.

### 2.5 Gilden, belasting, grond en krediet
1. **Pachters innen geld.** In Tabriz (ca. 1507-1520) kocht iemand het recht om winkels, vaklieden en handel te belasten.
   Winkeliers betaalden elke dag. De tol op verkochte goederen was volgens deze buitenlandse koopman **5% voor moslims
   en 10% voor christenen**; doorvoer werd meestal naar gewicht geregeld [V3, p. 172-173]. Dit was een ongelijke regel,
   geen spelvoordeel op basis van geloof. Cijfers zijn voor **Tabriz**, niet bewezen voor Shekaf.
2. **Verschillende heffingen.** Belasting op grond, opbrengst, huizen en dieren verschilde per gebied en tijd [F20, F21].
   Rond **1571** noemt D'Alessandri een zesde deel van graan en andere opbrengst en 5% van huizenhuur [V3, p. 226].
   Hij noemt voor **kudden** ook 15 bisti per 40 schapen en zegt dat dit drie dukaten waard is. Dat past niet bij
   de andere brieven uit die tijd (daar zou 15 bist ongeveer 6 shahi zijn, terwijl kooplieden één dukaat op 13 shahi
   rekenden [V2, p. 391, 413]); **gebruik deze omrekening niet**.
3. **Tol in 1535 niet uitzetten.** D'Alessandri noemt een hoge oude tol van ongeveer een zevende en zegt rond 1571 dat
   de tollen zes jaar eerder waren afgeschaft [V3, p. 219]. Volgens Keyvani volgde de
   afschaffing van de handelsheffing *tamgha* op opstanden van kooplieden. Een besluit uit 971 (1563-64) ontsloeg
   ook geldwisselaars van een aparte heffing [V1, p. 132-133]. Een andere samenvatting noemt 1565 [F1]. Alles is
   **later** dan 1535. Het is niet zeker dat deze berichten over precies dezelfde maatregel gaan. Het zevende deel
   bewijst ook geen vast tarief in 1535.
4. **Grond en deelpacht.** Iemand kon land en vaak ook water of zaaigoed inbrengen, terwijl een gezin de grond bewerkte.
   De opbrengst werd volgens afspraak gedeeld [F20]. Grond kon ook van de kroon of privé zijn, voorwaardelijk toegewezen
   worden (zoals *soyurghal*) of bij een waqf horen; hoe dat rond Shekaf verdeeld zou zijn, is een **aanname**. Een los waterrecht en een stuk land hoeven niet van dezelfde
   persoon te zijn. Vaste verhouding van 50/50: **speelwaarde**, niet historisch.
5. **Waqf.** Dat is een schenking waarvan de opbrengst voor een vast doel dient, zoals een gebouw of hulp. In Ardabil
   hoorden in het begin van de 16e eeuw onder meer akkers, molens, winkels en karavanserais bij schenkingen aan een
   heiligdom [F22]. Vrouwen konden schenken [F3, F4]. Een beheerder mag de kas van de qanat in ons spel niet
   zomaar leeg halen of naar zijn eigen familie overboeken; wie mag beslissen, staat in de waqf-akte. De waqf van Shekaf,
   zijn kas en zijn regels zijn **fantasy**.
6. **Krediet:** kooplieden zonden en inden schulden; in de Engelse brieven zijn schuldenaars, vervangers en borgen
   duidelijk te zien [V2, p. 387, 398]. Rente en regels verschilden. Een brief met **uitgestelde betaling, getuige en
   onderpand** is voor het spel genoeg. Geen historische rente invullen.
7. **Marktprijzen:** een *muhtasib* kon maten en prijzen controleren. Een vaste wekelijkse brood- en vleesprijs en
   het uithangen van weegschalen zijn pas in latere bronnen goed te zien [V1, hoofdstuk 4.2]. In Shekaf mag hij de
   weegschaal controleren; een stadsbord voor broodprijs is **fantasy**.

### 2.6 Handelswaar die past
| Groep | Passend | Waar het vandaan kan komen; let op |
|---|---|---|
| Voedsel en voer | Graan, gerst, rijst, vruchten, groente, noten, zuivel en schapenvlees | Rijst kwam vooral uit natte streken [F10]; niet overal dagelijks voor iedereen. Groente, graan en gerst worden in/bij Tabriz genoemd [V3, p. 171] |
| Stoffen | Ruwe en geweven zijde, wol, katoen, fluweel, vilt | Kashan en Yazd bekend als textielsteden in de jaren 1470 [V4]; zijde in het noorden [V2, V3] |
| Kleur en werkspullen | Indigo, rode *lac*, aluin, galappels, huiden, metalen | Voor 1535 vooral kleurstoffen uit [V3]; de prijzen uit 1566-69 zijn later [V2] |
| Dure, kleine lading | Parels, musk, lapis/ultramarijn, specerijen | Dure handel komt voor in Tabriz [V3]; geen berg goud in iedere winkel |
| Stadse spullen | Koperen kom, leren waterzak, mand, mes, lamp, kruik, zeep, stof | Vakken onderbouwd in 1.2; exact model, prijs en vindplaats van Shekaf zijn aanname |
| Uit Ottomaans gebied of Venetië | Wollen en zijden stoffen, zilvergeld | Handel met Aleppo en Bursa was er [V3]; voer later in 1535 een stilgevallen route in |
| Niet als standaard | Thee, koffie, tabak, aardappel, maïs, tomaat, chilipeper, ananas, kalkoen | Zie 3.5; meerdere zijn te laat, onzeker of horen niet bij de gewone handel |

### 2.7 Oorlog, droogte en rovers
- **Oorlog:** in 1534-35 stonden Ottomaanse en Safawidische legers in hetzelfde strijdgebied [V5]. Dat kan handel,
  eten en nieuws raken. De gevolgen verschilden per streek; Shekaf was een **verzonnen tussenplek**, niet bewezen als
  belegerde stad. Bekende verwoeste streken in 1548-49 horen bij een **latere** veldtocht [V5]. In het spel valt in de
  oorlog eerst een handelsroute weg, daarna wordt nieuws of voedsel duurder.
- **Droogte en schade aan water:** lager water betekent minder ruimte voor gewassen. De precieze oogst- en waterdaling
  in 1535 is **speelwaarde**. Toon het eerst aan lage bakken, lege velden, vragen om een andere waterbeurt en kleine
  broodvoorraad. Een slecht resultaat is geen straf van een god en ook geen "fout" van een hele groep.
- **Rovers:** onveilige wegen kwamen voor. Een Engelse brief uit ongeveer 1566 zegt dat mensen vanwege roof niet durfden
  te reizen toen plaatselijk gezag ontbrak [V2, p. 398]. Maar een Italiaanse koopman noemt in het begin van de
  16e eeuw een bergstreek op de weg naar Bitlis juist vrij van rovers [V3]. Niet elke weg is dus vol vijanden.
  Maak rovers verschillende mensen: verjaagde bewoners,
  niet-betaalde soldaten, smokkelaars of gewone dieven (fantasy). Praten, omweg, eten geven, bewijs, hulp en bescherming
  zijn goede oplossingen. Gevecht is een laatste keuze, niet steeds de beste beloning.

---

## 3. Vermaak en het dagelijks leven

### 3.1 Wat is bruikbaar rond 1535?
| Vermaak | Wat weten we? | Zo doen we het in Shekaf |
|---|---|---|
| **Verhalen en Shahnameh** | Het voordragen van de Shahnameh is veel ouder dan 1500. Safawidische bronnen noemen vertellers en Shahnameh-voordragers; de Hamza-verhalen en de Shahnameh waren bekende onderwerpen [V1, F16]. Een groot hofhandschrift van de Shahnameh werd in de 16e eeuw gemaakt; één blad is van ca. 1530-35 [F23] | Huisbinnenplaats, plein of ontvangst in de karavanserai. Gebruik een **zelf geschreven verhaal**, geen hele bewerkte Shahnameh-scène |
| **Poëzie** | Perzische gedichten, boeken en voordracht hoorden bij geleerden en hof. Het gezelschap en onderwerp verschilden: algemeen aannemelijk, niet elk dagelijks gebruik los bewezen | Hamani kan een goede regel kiezen of aandachtig luisteren. Geen "magische poëzie" |
| **Muziek en dans** | Zangers en instrumenten waren er, maar het koninklijke verbod uit 1534 sluit muziekhuizen en een latere bron zegt dat veel muzikanten vertrokken [V1, F24]. Niet elke vorm van zang of instrument kun je uit dat besluit als overal "verboden" lezen. Precieze gewone instrumenten in 1535 nog uitzoeken | Besloten fluit- of trommeloefening; bekend lied buiten het verbod; risico komt van een klacht, niet van "geheime tovermuziek". Dans niet als misdaad of verleidingsbeeld gebruiken |
| **Worstelen en kracht** | Worstelaars aan het hof van Uzun Hasan in de jaren 1470 [V4]. Een boek van vóór 1505 uit Herat noemt worstelaars als publiek vak [V1a]. Er is geen tekst- of gebouwbewijs voor een **zurkhana vóór de Safawiden**; de oudste bekende vermelding is Safawidisch en niet precies gedateerd [F25] | Afgezet stuk zand of mat, met één leraar. Geen grote moderne ring, klokken en vaste rituelen |
| **Boogspel met appel** | Een verslag beschrijft hoe deelnemers in **1508** in het voorbijgaan een gouden of zilveren appel van een hoge mast schoten [V3, p. 110-111]. Dat was een hofspel | Een houten schijf op een paal, eerst **staand** schieten; een echt paard komt later |
| **Wolven op het plein** | In de jaren **1470** werd er op vrijdag een gevecht gehouden met wolven die aan touwen werden gebracht en daarna werden losgelaten. Paarden raakten in paniek en mensen vielen [V4]. Dat is ouder dan Shekaf; *latere* bronnen noemen wolvenvangers als vak [V1] | Niet als leuk minigame gebruiken. Een bang, ontsnapt dier veilig redden of de oorzaak oplossen kan wel (fantasy) |
| **Polo (*čowgan*)** | Een Iraanse poloafbeelding in een museum is uit **1552** [F26]. Polo was ouder; niet elke stad had een officieel veld en niet iedereen had geld voor een paard | Afstandelijke rijke wedstrijd, daarna een simpele slagproef te voet. Geen volledig paardenpolospel in fase A |
| **Jacht, valkerij** | Jacht hoort bij bezit, dieren en rang. Precieze vormen in Shekaf zijn **aanname** | Dieren observeren of een veilige spoortocht. Geen jagen om beloning of zeldzame soorten |
| **Schaak en backgammon (*nard*)** | Schaak was in Perzië eeuwenlang bekend; nard was ook ouder [F27]. Dit zegt niet dat overal en door iedereen werd gespeeld | Korte rustige spelavond zonder inzet. Geen gokbeloning |
| **Kaarten (*ganjafa*)** | Acht reeksen kaarten worden al onder Ismail en Tahmasp genoemd; een gedicht hierover hoort bij ca. **1514-1515** [F28]. Gokken blijft na 1534 gevoelig | Kijken of patroon spelen zonder geld; als Persoon A speelt, hoeft Persoon B het niet goed te vinden |
| **Knokkelbotjes** | Een oude vaktekst noemt mensen die een gokspel met botjes aanbieden [V1a]. Het besluit van 1534 raakt gokhuizen | Laat botjes in een oud kistje zien. Geen kansspel met geld |
| **Acrobaten, goochelaars, poppen** | Koorddansers en goochelaars staan in oudere vaktekst [V1a]; poppenspelers staan in een *latere* lijst [V1] | Kleine optredens. Zorg voor verschillende vakmensen, geen groep zwervers als grap of dief |

### 3.2 Samen eten, badhuis en tuinen
- **Eten:** een kookboek uit **1521** noemt onder meer gevuld gebak, rijstgerechten, zure stoofschotels, brood en
  soepen. Het is vooral een **hofkookboek** [F10]. Daarom: brood, een eenvoudige linzen- of graansoep en plaatselijke
  kruiden voor gewone bewoners (**aanname**), en duurdere rijst, gebak of vlees voor gasten of een feest. Niet ieder
  huishouden eet elke dag polow. Schapenvlees, groente en fruit worden rond Tabriz ook genoemd [V3].
- **Badhuis:** geschikt voor wassen, praten, scheren, hoofdmassage en elkaar ontmoeten. Algemene bronnen noemen
  aparte gebouwen of andere tijden voor mannen en vrouwen; plaatselijke uren lopen uiteen [F29]. Een Engels verslag van
  ca. 1570 noemt een bad van de sjah [V2, p. 437], niet een vaste publieke tijd. **Speelrooster:** vrouwen 8-12 uur,
  mannen 14-19 uur, schoonmaak daartussen. Toon alleen de ingang, gang, voorkamer, wasdoek, emmer en geluid. Geen naakte
  personages en geen peepshow.
- **Tuinen:** Tabriz en Qom hadden volgens Italiaanse verslagen tuinen met groenten, fruit of wijngaarden [V3, p. 171;
  V4, p. 73]. Een koele zitplek met schaduw en een kleine waterloop past. **Een bekende tuin, plein of paleis van Isfahan
  in Shekaf is tijdfout of kopie**. Werk met ons eigen plein en alleen gedeelde basisvormen.

### 3.3 Feesten en herdenking
| Moment in 1535 | Wat moet goed? | Gebruik |
|---|---|---|
| **Nowruz (begin lente)** | Een eeuwenoud feest rond de lente-equinox. Een studie zegt dat Nowruz als **formele Safawidische hofceremonie** pas later in de 16e eeuw sterker werd; eerder waren vieringen aan het hof vooral klein of privé [F30]. Ook voor gewone mensen staat een lokaal feestprogramma hiermee niet vast | Kleine verschillende huis- of binnenplaatsscènes; een gezamenlijk plein in Shekaf is fantasy |
| **Ramadan 941** | Ongeveer **6 maart - 4 april 1535** volgens onze rekenkalender, zeker één dag onzekerheid. Nowruz rond **10-11 maart** valt dan in de vastenmaand | Wie vast, eet bij daglicht niet; anderen hoeven dat niet. Niet elk huis viert Nowruz hetzelfde |
| **Einde Ramadan** | Rond **5 april 1535** (berekend) | Verkoop en bezoek kunnen veranderen; geen automatisch verplicht stadsfeest |
| **Offerfeest 941** | Rond **12 juni 1535** (berekend) | Houd het bij kleding, bezoek en delen. Geen slachthandeling nodig |
| **Ashura 942** | Rond **11 juli 1535** (berekend). De verhalen uit een boek van 1502 vormden een basis voor de *rawza*-voordracht [F15]. Grootschalig *ta'ziya*-theater is **veel later** en hoort hier niet | Rouw en steun, stil lezen in kleine kring. Vrije, herkenbare ruimte voor andere groepen. **Geen** grote toneeloptocht als cultuurspektakel |
| **Vrijdag en religieuze dagen** | Gebruiken verschillen per groep, plaats en persoon. Vrijdag is niet "iedereen vrij" | Een tijd om samen te komen of juist door te werken; niet alle winkels sluiten |

De omrekeningen naar 1535 zijn **onze tabelberekening** (Juliaanse kalender). Echte maansikkelbeslissingen konden een
dag verschillen. Gebruik dit alleen om te kiezen dat een gebeurtenis in lente of zomer ligt, **niet** voor een religieus
advies of onbedoeld getoonde exacte kalender. Gebruik nooit de moderne Gregoriaanse datum als bronjaar.

### 3.4 Verschillen per rang, geloof en persoon
- **Hof of rijke familie:** ontvangst, jachttoezicht, paard, boeken, muziek vóór of buiten het toezicht, mooie stof.
  Zij hebben meer bezit én meer gezag. Dat maakt hen niet automatisch verstandiger of eerlijker.
- **Koopman of vakgroep:** weegmoment, bezoek, gesprek, verhaal, bad en spel. Een jonge medewerker heeft niet
  evenveel rusttijd als een meester. Soms vallen werk en vermaak op dezelfde plek samen: verhalen bij het werk
  (aanname).
- **Boeren en karavaanleden:** korte momenten na werk of in de schaduw, reisverhalen, zang, eten. In de droogte of bij
  gevaar is er minder rust. De rijke stad is niet altijd "beschaafd" en het dorp niet altijd "primitief".
- **Nomaden:** beweging en dieren hebben eigen planning. Huizen of tenten verschillen; "nomade" is geen enkele groep
  of automatisch rover. Laat mensen elkaar kennen, ruzies oplossen en zelf kiezen wat zij met vreemden delen.
- **Religie:** Shekaf kan sjiitische en soennitische moslims, joodse, Armeens-christelijke en zoroastrische inwoners
  hebben, met bezoekers uit meer plaatsen (**fantasy** voor Shekaf). Macht, belasting of lokale regels konden ongelijk
  zijn [V3, F31]. Safawidische heersers steunden sjiisme en dwongen mensen ook; plaatselijke ervaringen en tempo
  verschilden. Toon ook verschillen **binnen** elke groep. Geloof is geen beroep, alarmteken, karakter of vijandtype.
- **Alcohol, muziek en spel:** de meningen liepen uiteen en de regels konden strenger worden. Bewoners kunnen een
  verbod steunen, overtreden, ontlopen of ertegenin gaan. Geen persoon moet alleen vanwege geloof "verplicht" wijn
  aanbieden of juist melden.
- **Vrouwen:** vertellers, vroedvrouwen, schenkers, ambachtsvrouwen, reizigers en eigenaren kunnen eigen gesprekken en
  missies hebben. Maak dat niet afhankelijk van een romantische relatie. Niet iedere vrouw mag overal hetzelfde: geef
  een reden (familie, rang, plaats of voorkeur), geen simpele algemene regel.

### 3.5 Tijdfouten om te vermijden

| Niet als gewone zaak in 1535 gebruiken | Waarom |
|---|---|
| **Koffiehuizen** | Encyclopaedia Iranica denkt dat de eerste misschien al onder Tahmasp (1524-1576) begonnen, maar ze staan pas onder Abbas I in bronnen [F32]. Een Frans hoofdstuk vindt koffie in 16e-eeuwse medische teksten, maar beschrijft koffiehuizen pas in de 17e eeuw [V8]. Koffie kan dus zeldzaam of medisch zijn; **een gewoon koffiehuis in 1535 is niet bewezen** |
| **Tabak, pijpen en waterpijpen** | De bronnen spreken elkaar tegen. Het meeste bewijs wijst op ongeveer 1590-1605; één algemene vermelding legt het vroeger [F33]. Houd **1535 rookvrij**; een waterpijp (*ghalyan*) mag niet in de achtergrond staan |
| **Een theehuis met samovar** | Thee was mogelijk later in de 16e eeuw bekend; duidelijke medische beschrijvingen en een theehuis in Isfahan komen uit de 17e eeuw. Als volksdrank breekt thee pas later door [V8]. **Geen dagelijkse theecultuur of samovar in 1535** |
| **Naqqali in een koffiehuis** | De voordracht is ouder; het bekende koffiehuisdecor niet. Gebruik plein, bezoek of hofje |
| **Zurkhana met vaste ronde kuil en rituelen** | Niet bewezen vóór de Safawiden en de oudste tekst is niet precies te dateren [F25]. Gebruik een gewone worstelplek |
| **Groot *ta'ziya*-theater** | Een geleidelijke ontwikkeling; bewaard toneel en grootschalige vormen horen vooral bij de 18e-19e eeuw [F15]. In 1535 alleen een kleine, respectvolle voordracht |
| **Naqsh-e Jahan, Ali Qapu, Chehel Sotun (Isfahan), de Sjahmoskee of de Allahverdi Khan-brug** | Dit zijn bekende gebouwen uit de bouwperiode van Abbas I of later; het plein in het bijzonder is rond 1600 aangelegd (algemene kennis, aparte architectuurcontrole nodig). Niet als decor of exacte kopie. Een *Chehel Sotun* in **Qazvin** is een ander, 16e-eeuws gebouw [V5] |
| **Het grote karavanserainetwerk van Abbas I** | Hij begon later. Niet elk gebouw dat "Shah Abbasi" heet is van hem [F19]. Eigen oudere karavanserai gebruiken |
| **Abbasi-munt, vaste 33 gilden, grote handelscompagnieën** | Horen bij latere tijden [V1, F17] |
| **Qazvin als hoofdstad** | Tahmasp verhuist later: 1548 of 1555 (bronnen noemen een verschillend moment) [V5, V9]. In 1535 is **Tabriz** nog de hoofdstad, al was het kort bezet [V5] |
| **Alles even vroom of alles even streng** | Het besluit van 1534 is echt. Dat bewijst nog niet dat iedereen in elke stad gehoorzaamde of dezelfde regels had [V1] |

### 3.6 Gebed en privacy in routines
Bied een *eigen* rustmoment van 10-25 speelminuten, afhankelijk van persoon en plek. Voor een personage dat regelmatig
bidt kan dit bij passende daglichttijden vallen; de planning kan verschillen en vijf vaste volle blokken per dag
hoeven niet zichtbaar te zijn. Laat een gebed altijd uitpraten, kom niet tussenbeide en geef de speler geen punten
voor kijken. Een knop als "Bidden" voor gemak of hogere statistieken is niet passend.

---

## 4. Spelvertaling
Alles in dit hoofdstuk is **spelontwerp**. Getallen zijn **speelwaarde**; namen van personen, gebouwen en groepen
zijn **fantasy**. Alleen Hamani heeft krachten (besluit 2026-11-27); er is dus geen winkel met magische spullen.

**Plekken:** karavanserai *De Drie Lantaarns*, bazaarstraat, bakkerij, molen, waterverdeler, qanatschacht, veldjes,
badhuis, moskee en school, plein, poort met tolhuis, nomadenkamp, kloof en verlaten wachtpost.

### 4a. Vijftien dagritmes
Warme dag; in de winter begint alles 1-1,5 uur later. "Rust" is slapen, bidden, eten of stilzitten, per persoon
verschillend. De looptijd zit in het blok waarin iemand vertrekt. Nieuw werk kan eerst een bestaande beweging gebruiken
(zie 1.3).

| # | NPC | Dagritme (uren en plek) | Verandert als... |
|---|---|---|---|
| 1 | **Bakker** | 4-9 bakken (bakkerij) / 9-11 verkopen (bazaar) / 11-14 rust thuis / 14-17 bakken / 17-19 verkopen / 19-20 eten / 20-4 slapen | meel op: naar de molen, daarna bij de karavanserai vragen |
| 2 | **Molenaar** | 5-10 malen (molen) / 10-12 zakken brengen / 12-15 rust / 15-18 malen / 18-21 eten en praten / 21-5 slapen | graan op: molen staat stil, hij repareert |
| 3 | **Boerin** | 5-10 veld / 10-15 rust thuis / 15-17 markt / 17-19 water geven / 19-21 samen eten / 21-5 slapen | haar waterbeurt is 's nachts: 1-3 bij de schuif, daarna slapen tot 7 |
| 4 | **Waterverdeler** | 5-7 water meten / 7-11 schuiven langs / 11-15 rust / 15-18 ruzies bespreken (plein) / 18-20 meten / 20-5 slapen; een andere NPC doet de nacht | water laag: extra ronde en overleg met bewoners |
| 5 | **Qanatgraver** | 5-9 schacht / 9-10 eten in de schaduw / 10-12 gereedschap nakijken / 12-16 rust / 16-18 schachten langs / 18-21 gezin / 21-5 slapen | onveilig: niet naar beneden, boven de anderen waarschuwen |
| 6 | **Karavanserai-beheerster** | 5-8 poort open, gasten uit / 8-11 kas en kamers / 11-14 rust / 14-18 balen en stal nakijken / 18-21 gasten ontvangen / 21-22 poort dicht, ronde / 22-5 slapen | late karavaan: nachthulp doet open |
| 7 | **Staljongere (16+)** | 5-8 voeren / 8-10 vegen / 10-15 rust of leren / 15-18 water geven / 18-21 helpen bij aankomst, eten / 21-5 slapen | geen karavaan: hulp in de moestuin |
| 8 | **Kameeldrijver** | Reisdag: 4-9 reizen / 9-11 afladen / 11-16 slapen / 16-18 dieren verzorgen / 18-21 eten en verhalen / 21-4 slapen. Rustdag: 6-10 tuig herstellen / 10-16 rust / 16-19 bazaar / 19-21 eten / 21-6 slapen | onveilige weg: wacht op een groep of neemt een omweg |
| 9 | **Sarraf** | 7-12 wegen en wisselen / 12-15 rust / 15-18 brieven en krediet / 18-21 eten, gesprek of schaak / 21-7 slapen en ochtend thuis | lichte munten gevonden: langere controle, rij voor de deur |
| 10 | **Weefster en werkplaatsbazin** | 6-11 weven / 11-14 eten en rust / 14-17 garen kiezen en verkopen / 17-20 bezoek en eten / 20-6 slapen | geen garen: ze herstelt stof en onderhandelt met de nomaden |
| 11 | **Nomadenherderin** | 4-9 met de kudde / 9-11 zuivel maken / 11-16 rust in de schaduw / 16-19 weiden / 19-21 spinnen en vertellen / 21-4 slapen | droogte: ander kamp en een andere route |
| 12 | **Tolman** | 6-7 eten / 7-12 poort / 12-15 rust / 15-18 poort en lijst / 18-19 kas overdragen / 19-22 gezin / 22-6 slapen | kas leeg: wachters krijgen te laat betaald, hij zoekt hulp |
| 13 | **Poortwacht (dagploeg)** | 6-14 op post / 14-16 eten / 16-19 vrij (plein) / 19-21 gezin / 21-5 slapen / 5-6 klaarmaken; twee andere NPC's staan van 14-22 en 22-6 | rovers: dubbele wacht, maar dan blijft een andere plek leeg |
| 14 | **Vroedvrouw** | 6-7 eten / 7-10 huisbezoek / 10-14 rust thuis / 14-17 bezoek / 17-21 bazaar en gezin / 21-6 slapen | oproep (ook 's nachts): ze gaat meteen en slaapt later |
| 15 | **Vertelster** | 7-8 eten / 8-11 schrijven en voorlezen / 11-15 rust thuis / 15-18 nieuws horen in de bazaar / 18-20 vertellen op plein of hof / 20-22 eten / 22-7 slapen | strenge controle: kleine kring in een huis |

**Controleregels**
- Niemand staat op twee plekken tegelijk. Nachtwerk wordt door andere NPC's gedaan.
- Gebruik liefst hooguit zes plekwisselingen per dag. Kleine bezigheden kunnen op dezelfde plek. Zo loopt er minder vast.
- Een NPC die door Hamani is **overgenomen**, gaat daarna verder vanaf zijn echte plek en tijd. Hij krijgt niet nog
  eens loon voor een stuk werk dat al is geteld.

### 4b. Eén economische kringloop: water, brood, weg

```
 qanat --> velden --> graan --> meel --> brood --> bewoners en karavanen
   ^                                                        |
 onderhoud <-- waqf-kas <-- kamerhuur <-- KARAVANEN <-------+
                  ^                        |     ^
             winkelhuur                    v     |
                                  tol --> wachters --> veilige weg
```

**Kort:** water geeft brood, brood houdt karavanen gaande, en karavanen betalen het onderhoud van het water én een
veilige weg. **Er zijn twee kassen:** de *waqf-kas* betaalt qanat, karavanserai, les en zorg; de *tolkas* betaalt
wachters. Geld gaat niet vanzelf van de ene naar de andere kas.

#### Wat het spel al kan (nagekeken in de code, 2026-11-30)
| Bestaat | Gevolg voor Shekaf |
|---|---|
| `UEWEconomySubsystem`: graan -> meel -> brood. Molenaar 4 -> 4, bakker 2 -> 12, boer 1 per stuk werk in de oogsttijd | Dezelfde keten gebruiken; water bepaalt het dagdoel van de oogst |
| **Voorraad wordt bewaard als `Economie.<goed>`, zonder regio** | **Oplossen vóór fase A:** Hattem en Shekaf gebruiken in dezelfde save anders dezelfde voorraad. Voorstel: `Economie.Shekaf.<goed>`; de Hattem-sleutels blijven zoals ze zijn, zodat oude saves werken |
| Oogst is vast dag 196-288; beginvoorraad is 400 graan, 8 meel, 30 brood | Per regio instelbaar maken. Voorstel Shekaf: oogst dag 140-199 (60 dagen; hangt af van de gekozen hoogte) |
| Beroepen worden herkend aan een heel woord in de naam; productie telt aan het **begin** van een stuk werk | Voor Shekaf een eigen beroeps-id gebruiken. Terugdraaien moet ook de productie terugdraaien |
| Broodprijs is 1, of 2 bij minder dan 10 brood; andere winkelprijzen staan vast | Met dezelfde twee stappen beginnen |
| NPC's krijgen 2 munten per stuk werk. Dat loon komt **niet** uit een kas | Alleen het loon van wachters en waqf-personeel uit een kas halen; de rest later |
| Koopt een NPC brood, dan krijgt de bakker de omzet. Koopt de **speler** iets, dan verdwijnen de munten (`BuyFor` betaalt geen verkoper) | Eén betaalstap voor NPC en speler |
| De winkel gebruikt altijd `DA_Item_Stuiver` en het woord "stuiver" | Eerst een munt per regio mogelijk maken |
| `SetFact`/`GetFact` bewaren hele getallen | Genoeg voor water, weg, kassen en keuzes |

#### Vijf nieuwe waarden
Allemaal hele getallen: `Shekaf.Water` 0-10 (begin 6), `Shekaf.Weg` 0-10 (begin 6), `Shekaf.WaqfKas` (begin 60 fels),
`Shekaf.TolKas` (begin 40 fels) en `Shekaf.Akte` (begin -1 = nog niet gekozen). Graan, meel en brood gebruiken de
voorraad per regio.

#### Rekenvoorbeeld
- **Brood:** 20 bewoners x 1 brood + karavanen gemiddeld 4 per dag (10 per 30 dagen x 12 brood) = **24 per dag**.
  Dat zijn 2 baksels van 12, dus 4 meel en 4 graan: één keer malen.
- **Nodig per jaar:** 365 x 4 = **1.460 graan**. Oogst: 60 dagen x 25 = **1.500** bij water 10, dus net genoeg. Bij
  water 5 is het 60 x 12 = **720**; er ontbreken dan **740**. Zaaigoed en bederf tellen nog niet mee.
- **Inkoop:** een gewone karavaan brengt bij tekort 6 graan mee. Met 10 karavanen per 30 dagen is dat ongeveer
  **730 per jaar**: dat dekt het tekort bijna, en de beginvoorraad van 400 vult de rest aan. Met 4 karavanen is het
  ongeveer **290**, en wordt brood dus duur. In fase A wordt de inkoop nog niet van een kas betaald; dat is een bewuste
  vereenvoudiging.
- **De oogst halen:** de code geeft nu 1 graan per stuk werk. Geef elke regio **één dagdoel** van `2,5 x water`,
  naar beneden afgerond, verdeeld over het afgemaakte oogstwerk. Vijf keer zoveel boeren is niet nodig.

| Per 30 dagen | Veilig: 10 karavanen | Matig: 7 karavanen | Onveilig: 4 karavanen |
|---|---|---|---|
| Waqf-kas erbij: 6 fels kamerhuur per karavaan + 5 winkels x 4 fels | 60 + 20 = **80** | 42 + 20 = **62** | 24 + 20 = **44** |
| Waqf-kas eraf: les en zorg 15 + personeel 25 + qanat 30 | **70** | **70** | **70** |
| **Waqf-kas als alles wordt betaald** | **+10** | **-8** | **-26** |
| Tolkas erbij: 4 fels per karavaan | **40** | **28** | **16** |
| Tolkas eraf: loon wachters | **40** | **40** | **40** |
| **Tolkas als alles wordt betaald** | **0** | **-12** | **-24** |

#### Regels per 30 dagen
1. **Karavanen:** `Weg` 6-10 = 10 karavanen; 3-5 = 7; 1-2 = 4.
2. **Betalen:** eerst de inkomsten erbij. De waqf betaalt daarna zorg, personeel en tot slot de qanat. De tolkas betaalt
   de wachters. Te weinig voor een hele post? Dan wordt die post **niet** betaald en blijft het geld in de kas. Een kas
   wordt nooit negatief.
3. **Water:** qanat betaald = +1 (hooguit 10); niet betaald = -1. Een instorting = direct -2. Droogte = in die periode
   hooguit 5, ook na onderhoud; daarna telt de oude waarde weer.
4. **Weg:** wachters betaald = +1 (hooguit 10); niet betaald = -1. Oorlogsgebeurtenis = eenmalig -3. Onbetaalde
   wachters praten eerst over hun loon; er verschijnt niet meteen een bende.
5. **Brood:** minder dan 10 = prijs 2 (bestaat al). Minder dan 5 = ook hooguit 1 brood per klant (nieuw).
6. **Remmen:** water wordt nooit lager dan 2 en weg nooit lager dan 1. Na twee perioden met een broodtekort komt er één
   hulpkaravaan met 20 graan. Niemand sterft door dit systeem, en een hoofdmissie loopt er nooit door vast. Buurthulp
   (een missie) kan een lage waarde altijd met 1 verbeteren. Zo blijft er een weg terug.
7. **Terugdraaien:** munten, voorwerp, voorraad en kas horen bij **één** gebeurtenis. Anders kan de speler geld of brood
   kopiëren. Een vastgelegde grote keuze draait niet terug.

#### Proefberekening (24 perioden, buiten het spel)
Een klein script rekende alleen water, weg en de twee kassen door (zonder graan, droogte, missies of de akte).

| Begin | Laagste waarden na een periode | Na 24 perioden |
|---|---|---|
| Normaal (water 6, weg 6) | water 7, weg 7 | water 10, weg 10, waqf-kas 300, tolkas 40 |
| Oorlog in periode 2 | water 7, weg 5 | water 10, weg 10, waqf-kas 264, tolkas 16 |
| Laag begin (water 3, weg 2) | water 4, weg 3 | water 10, weg 10, waqf-kas 168, tolkas 12 |

Geen kas werd negatief en het gebied herstelde in alle drie de gevallen. **Maar het is nu te makkelijk:** zonder nieuwe
tegenslag wordt alles 10 en blijft er steeds meer waqf-geld over. Probeer daarom in fase A jaarlijkse slijtage
(bijvoorbeeld water -3), af en toe een duidelijk aangekondigde tegenslag, en een grens van 100 fels per kas. Wat boven
die grens komt, gaat naar een zichtbaar doel, zoals herstel van het badhuis. Daarna opnieuw doorrekenen, ook met graan.

#### Oorzaak in 1535, gevolg in 2026
De akte legt vast waarvoor de waqf-kas is en welke gezinnen recht hebben op water. **Een reparatie uit 1535 houdt een
qanat niet vanzelf bijna 500 jaar in stand.** Alleen onderhoud door nieuwe generaties doet dat. De akte, kopieën en
gewoonten helpen hen daarbij (**fantasy-verklaring**). Droogte en latere keuzes tellen ook mee.

| Keuze in 1535 | `Akte` | Meteen | In 2026 |
|---|---|---|---|
| Qanat hersteld, akte met getuigen en **twee kopieën** | 3 | waqf-kas -20, water +2 | De oase leeft. Bewoners kunnen hun recht aantonen en geven zelf rondleidingen; water verdelen blijft lastig |
| Qanat hersteld, maar geen kopie bewaard | 2 | waqf-kas -20, water +2 | Er stroomt nog een beetje water. Bewoners en een handelaar maken ruzie over het recht; de speler zoekt bewijs |
| Wachters geholpen met een **afgesproken lening**, akte bewaard | 1 | waqf-kas -20, tolkas +20 | De karavanserai is beter bewaard, de qanat staat droog. Herstel vraagt onderzoek en overleg |
| Akte vervalst of weggehaald | 0 | waqf-kas -20, Hamani krijgt een kleine beloning, weg -1 | De akte duikt op bij smokkelaars. Zonder herkomst heeft het dorp er weinig aan; teruggave opent een nieuw spoor |

Begint de speler met minder dan 20 fels in de waqf-kas, dan moet hij eerst hulp regelen. Bij `Akte = 1` mag de lening
alleen als beheerder, akte en betrokken bewoners dat toestaan. Het blijft een lening: volgende perioden moet de tolkas
terugbetalen als dat kan (stappen van 5 fels). Elke uitkomst heeft in 2026 een route naar herstel; geen keuze straft
een hele geloofsgroep.

### 4c. Winkelideeën
Prijzen in **fels** (speelwaarde). In fase A volgt alleen gewoon brood de voorraad. Er is geen JSON aangepast; dit zijn
nog geen bestaande winkelsleutels of `DA_Item_*`-bestanden.

| Winkel | Waren (prijs in fels) | Gebruik |
|---|---|---|
| **Bakkerij** | Gewoon brood 1 (schaars 2), sesambrood 2, reisbrood 3 | Honger; eten voor een karavaan |
| **Groenteboer** | Uien 1, kruiden 1, meloen in het seizoen 2, gedroogd fruit 3 | Seizoenen zichtbaar maken |
| **Gaarkeuken** | Linzensoep 2, graansoep 2, rijstgerecht 5, gebak 4 | Rijst alleen als er een karavaan is geweest |
| **Zuivel van de nomaden** | Yoghurt 2, gedroogde zuivel 3, boter 4 | Alleen als het kamp dichtbij is |
| **Leerwerk** | Riem 6, waterzak 8, reistas 16; tuig repareren 5 | Water en bagage (later) |
| **Koperslager** | Lampje 7, kom 8, kan 14; deuk repareren 4 | Licht en reparatiemissies |
| **Stoffenwinkel** | Hoofddoek 6, katoenen doek 8, wollen deken 18, lapje zijde 40 | Bescherming tegen zon en kou |
| **Pottenbakker** | Kom 2, olielamp 4, waterkruik 5 | Water meenemen of bewaren |
| **Kruidenwinkel** | Kruidenmengsel 3, verband 3, rozenwater 8 | Geen wondermiddel; rozenwater rond 1535 nog nakijken |
| **Papier en boeken** | Pen 2, vel papier 3, inkt 4, kort afschrift 20 | Bewijs en brieven; een handschrift is veel duurder |
| **Reisspullen bij de karavanserai** | Lampolie 2, slaapplek 2, touw 3, voerzak 4, kamer 6 | Voorbereiden op een reis |
| **Sarraf (dienst)** | Een stuiver wordt 4 fels; kosten 1 fels per keer. Munt nakijken 1 | Eerst laten zien hoeveel je krijgt |
| **Museumwinkel 2026** | Kaart, thee, kom van een plaatselijke maker en replica; eigen munt later kiezen ❓ | Replica's duidelijk herkenbaar. **Geen echte oudheden te koop** |

**Geld verdienen:** een bericht brengen 2 fels, balen sjouwen 2, een halve dag helpen 4, een grotere zoektocht 8-15.
Een kamer, gunst, les of informatie is vaak een betere beloning dan veel geld.
**Nooit te koop:** mensen, spullen uit graven, gestolen erfgoed of voorwerpen met krachten.

### 4d. Acht vormen van vermaak
Je kunt niet om geld gokken, en winnen is nooit nodig voor het hoofdverhaal. Elk spel heeft een rustige stand (meer
tijd of geen snelle knoppen), of je kunt alleen kijken. De regels zijn van ons en niet historisch.

1. **Verhalenkring:** kies drie keer hoe het verhaal verdergaat: moed, list of medeleven. Elke keuze die past bij de
   hint uit het publiek geeft 1 punt. Bij 2 of 3 punten hoor je een gerucht. Het verhaal is zelf geschreven.
2. **Worstelen:** wie het eerst twee rondes wint. Kies **duwen, uitwijken of vastpakken**: duwen wint van vastpakken,
   vastpakken van uitwijken en uitwijken van duwen. Gelijke keuze = opnieuw. De houding van de tegenstander is een hint.
3. **Boogspel:** schiet vijf pijlen op een houten appel die heen en weer beweegt. Midden = 2 punten, rand = 1. Met
   7 van de 10 punten win je. Iedereen blijft achter de streep. Later eventueel te paard.
4. **Kort spel met nardstenen:** elk 3 stenen op een eigen baan van 9 vakken. Gooi om de beurt een dobbelsteen:
   1-2 = één vak, 3-4 = twee en 5-6 = drie. Wie als eerste alle stenen over het laatste vak heeft, wint.
5. **Schaakpuzzel:** één stelling en hooguit drie eigen zetten. De mogelijke zetten zijn zichtbaar en je mag
   terug. Eerst nakijken welke regels rond 1535 golden.
6. **Besloten muziek:** speel een ritme van 4-8 slagen na. Vier goede herhalingen = klaar. Hard spelen trekt sneller
   een controleur aan. Word je gewaarschuwd, dan kun je stoppen, zachter spelen of praten.
7. **Waterbeurt:** laat een schaaltje drie keer vollopen. Open de schuif bij het begin en sluit hem na de derde keer.
   Op tijd = de boerin vertrouwt je meer. Te vroeg of te laat = je kunt het samen herstellen. Nooit schade aan de oogst.
8. **Poloproef te voet:** tik in 90 seconden een houten bal door drie poortjes. Geen paarden of botsingen.
   Een echte wedstrijd te paard is hooguit een idee voor fase C.

**Zonder spelregels:** samen eten, in een tuin zitten of luisteren naar iemand die voorleest. Een gebed of religieuze
herdenking wordt **nooit** een minigame.

### 4e. Tien aanleidingen voor zijmissies
1. **De lichte munt.** Een sarraf weigert het geld van een weduwe. De munten zijn echt, maar te licht. Wie heeft ze
   onderweg verwisseld, en waarom krijgt juist zij de schuld?
2. **Twintig tellen te lang.** Een waterschaaltje loopt te langzaam vol: het gaatje zit half dicht. De ene familie
   kreeg dagenlang te veel water, de andere te weinig. Repareer het en spreek samen een eerlijke inhaalbeurt af.
3. **Muziek achter drie deuren.** Na het verbod verdwijnt een trommel. De eigenares wil blijven spelen; haar broer is
   bang voor straf. Bescherm hen, bemiddel of geef hen aan, met blijvende gevolgen.
4. **De verkeerde maat.** Twee verkopers gebruiken allebei het woord "man", maar hun gewichten verschillen. Zoek de
   oude ijkgewichten en laat hen kiezen welke maat in het contract komt.
5. **Brood voor de weg.** Een karavaan heeft 12 broden nodig, maar dan komen de buren tekort. Verdeel het eten, vraag
   de nomaden om hulp of zoek een andere voorraad.
6. **De stille schacht.** Een graver hoort het water niet meer. Onderzoek vanaf boven lucht, geluid en scheuren, en
   help de ploeg een veilige keuze te maken. Zomaar afdalen helpt niet.
7. **Het laatste loon.** Drie onbetaalde wachters hebben een karavaan beroofd. Help de slachtoffers, zoek het
   verdwenen loon en bepaal hoe de wachters het goedmaken.
8. **De appel die niet viel.** Bij het boogspel krijgt een jonge boogschutter de schuld van vals spel. Een kapotte as
   bewijst iets anders, maar de maker had al gewaarschuwd. Wie negeerde dat?
9. **Twee kopieën (beide tijden).** In 2026 ontbreekt een zin in de waterakte. Zoek in 1535 een getuige en zorg voor
   een tweede kopie. Samen met het gebruik door bewoners is dat later bewijs.
10. **Te mooi voor de catalogus (2026).** Een kom te koop was volgens de verkoper "altijd in de familie". Een reparatie
    uit 1535 wijst naar een andere plek. Verzamel bewijs zodat het museum de kom officieel kan terugvragen.

Missies 2, 5, 6, 7 en 9 veranderen de kringloop; 1, 3, 4, 8 en 10 veranderen vooral vertrouwen of informatie. Een
gevolg wordt één keer geteld, daarna als wereldfeit bewaard en pas dan als nieuws verteld.

---

## 5. Vergelijking met 2026: de verzonnen oase bij Shekaf
Plaats, instellingen en mensen zijn **fantasy**, zonder echte hedendaagse personen, partijen of conflicten.

| 1535 | 2026 | Wat laten we zien? |
|---|---|---|
| Waterverdeler met schaaltje en schuif | Waterbeheer met meters, overleg en plaatselijke kennis | Oude kennis kan nog gebruikt worden; een meter lost een ruzie niet vanzelf op |
| Karavanserai als rustplek | Restauratie, onderzoek of klein gastenverblijf | Werk en bezoek, maar ook hogere huren, drukte en slijtage. In 2023 kwamen 54 Perzische karavanserais op de Werelderfgoedlijst [F9]; het verzonnen Shekaf hoort daar niet bij |
| Vakvrouw en leerlingen | Werkplaats, les of verkoop via internet | Makers bepalen zelf wat ze delen. Hun vak is werk, geen toneelstuk voor toeristen |
| Contract, zegel en getuigen | Museum en archief zoeken de herkomst uit | Eén bon bewijst nog niet dat iemand de rechtmatige eigenaar is |
| Roof van een karavaan | Grafroof, vervalste papieren en kunstsmokkel | Het UNESCO-verdrag van 1970 noemt onder meer inventarissen en uitvoercertificaten [F34]. Landen hebben ook eigen regels; het verdrag lost niet elke zaak op |
| Dorpen en nomaden delen routes | Dorp, nomaden en bezoekers zoeken een balans | Niet iedereen wil toerisme. Nomaden horen ook bij het heden |

**Echt voorbeeld:** in het dorp Meymand verdienen mensen onder meer aan ambacht en toerisme. Bewoners maken zich ook
zorgen over gevolgen voor cultuur, samenleving en omgeving. Onderzoekers vinden het belangrijk dat zij meebeslissen
[F35]. Dat voorspelt niet wat er in Shekaf gebeurt.

**Werk in 2026:** archeoloog, restaurator, waterbeheerder, archivaris, gids, chauffeur, weefster, kok, winkelier,
leraar, bewaker en vertegenwoordiger van de bewoners. Archeologen graven niet zomaar alles op: vastleggen, beschermen,
toestemming en overleg horen bij het werk. Thee kan in 2026 **wel** op tafel staan.

---

## 6. Fases, hergebruik en doel-PC
Volgens het ontwerp komt de regio **na M7**, tenzij de gebruiker iets anders kiest. Zet gekozen werk eerst in
`docs/ROADMAP.md`. Begin klein (ongeveer 500 x 500 m ❓), niet met een hele stad.

### Fase A: een kringloop die je begrijpt
- Voorraad, munt en oogsttijd per regio; oude Hattem-saves testen. Daarna pas winkels.
- **6 volledige dagritmes:** bakker, molenaar, boerin, waterverdeler, beheerster en poortwacht (dagploeg). De avond-
  en nachtwacht zijn eerst eenvoudige NPC's.
- De keten graan -> meel -> brood en de vijf waarden uit 4b, met één berekening per 30 speeldagen. Een testcommando
  (bijvoorbeeld `ew.Shekaf`, **bestaat nog niet**) laat zien wat erbij komt, eraf gaat en waarom.
- Bakkerij, groenteboer en sarraf; boogspel **of** verhalenkring; missies 2 en 5. Dat kan eerst als blokmodel.
- **Klaar als:** een normaal jaar, droogte en een onveilige weg elk 360 speeldagen goed lopen (kassen nooit negatief,
  herstel blijft mogelijk); opslaan en laden dezelfde waarden geeft; kopen in Shekaf Hattem niet verandert; en
  terugdraaien geen geld of brood kopieert.

### Fase B: een levend gebied
- Alle 15 dagritmes, drie of vier extra winkels, de qanathaspel, één stilstaand pakdier en zichtbaar laag water.
- De waqf-keuze met eerst **twee** versies van 2026 (levend bij `Akte` 2-3, droog bij 0-1); verschillen tussen de vier
  uitkomsten zitten eerst in gesprekken en voorwerpen. Missies 1, 3, 6, 7 en 9; worstelen, nard en waterbeurt.
- **Klaar als:** dagritmes 7 speeldagen goed lopen, 1535 en 2026 dezelfde `Akte` lezen, en iemand met kennis van de
  Perzische cultuur vrijwillig naar teksten, kleding en rituelen heeft gekeken.

### Fase C: verdiepen
- Extra ketens (wol -> garen -> stof en huid -> leer -> tuig), seizoenskampen, krediet en meer routes.
- Alle vier de uitkomsten in 2026 ook zichtbaar in het landschap; missies 4, 8 en 10; muziek, schaakpuzzel en poloproef
  te voet. Paarden of een bewegende karavaan alleen na een aparte proef.
- Pas na metingen: meer NPC's, een begaanbaar stuk tunnel of ingesproken verhalen.

### Hergebruik uit Hattem
| Bestaat al | Nieuw of aanpassen |
|---|---|
| Economie, winkels, inventaris, wereldfeiten, gevoelens en gedachtenlogboek | Regio, munt, water, weg, twee kassen en één betaalstap |
| Dagritmes, stratengraaf, deuren, zitten, slapen en praatjes | Eigen plekken, routes, teksten en rustmomenten |
| Smeden, voeren, hoeden, scheppen, schoffelen, metselen, timmeren, zagen en verkopen | Haspel, waterschuif, balen vastmaken, weven en schenken |
| Warmtebronnen, voorraad zichtbaar op kramen, tolgesprek en `Schieten` | Schaduw en dorst, waterbak, weegschaal en appelmast |
| Blender, ImageMagick en de Kimodo-route | Perzische gebouwen, kleding en voorwerpen |

`Schieten` hoort misschien bij een bestaand wapen. Controleer eerst of er een **boogbeweging** is; anders telt het
boogspel als een nieuwe animatie (N).

### Grenzen voor de RTX 2070 SUPER (8 GB)
Het projectdoel blijft 60 fps op 1440p met upscaling, hooguit 16,6 ms per GPU-frame, hooguit ongeveer 6,5 GB VRAM en
hooguit ongeveer 10 GB geheugen voor het spel. **De volgende getallen zijn startpunten om te meten, geen meetresultaat:**
- Hooguit 20 NPC's met volledig gedrag in de buurt, waarvan 8-12 duidelijk in beeld. NPC's ver weg worden alleen
  "op papier" doorgerekend.
- Hooguit 4 pakdieren dichtbij. Een kameel beweegt anders dan een paard; gebruik daarom eerst een goed stilstaand dier.
- Gedeelde 2K-textures en kleine, gedeelde materialen; 4K alleen voor een heel belangrijk voorwerp.
- Eerst een eenvoudig wateroppervlak met geluid. Geen waterberekening, lange tunnel of dichte stof in het hele gebied.
- De kringloop rekent alleen bij een gebeurtenis en één keer per 30 dagen, niet elke frame. Meet een druk plein apart.
- **Alleen gratis tools:** Unreal (controleer de actuele licentievoorwaarden), Blender, ImageMagick, Audacity en Git.
  Controleer bij Kimodo, MotionBricks en elk los model of bestand eerst de gebruiksvoorwaarden. Gratis te downloaden is
  niet altijd gratis te gebruiken in een spel.

---

## 7. Bronnen en onzekerheden

### 7.1 [V]-bronnen: passages gelezen, met hun beperkingen
Bij **V1a, V5, V6, V7 en V8** las ik de oorspronkelijke tekst **niet zelf**: V1a ken ik via een ander boek, en bij de
andere vier gaf het leesprogramma een samenvatting. Behandel die vijf dus als zwakker dan V1-V4.

- **[V1]** Mehdi Keyvani, *Artisans and guild life in the later Safavid period*, proefschrift, Durham University, 1980.
  Gaat vooral over **ca. 1597-1722**, met enkele stukken over de 16e eeuw. Ik las delen van onder meer p. 41-55, 61-64,
  106-108, 128-133, 152-154, 210-211 en 246-247, uit een scan met leesfouten. Het besluit van 941/1534 staat op p. 153
  (noot 30). https://etheses.durham.ac.uk/id/eprint/7492/ (pdf: https://etheses.durham.ac.uk/id/eprint/7492/1/7492_4557.PDF)
- **[V1a]** Kashifi, *Futuvvat-nama-yi Sultani* (Herat; schrijver gestorven in 1504-05), alleen via V1, p. 246-247.
- **[V2]** E. Delmar Morgan en C.H. Coote (red.), *Early Voyages and Travels to Russia and Persia*, deel 2, Hakluyt
  Society, 1886. Ik las delen van p. 387-398, 412-419 en 433-437: Engelse brieven en verslagen uit ongeveer
  **1566-1574**. https://archive.org/details/earlyvoyagestrav02morguoft
- **[V3]** *A Narrative of Italian Travels in Persia in the Fifteenth and Sixteenth Centuries*, Hakluyt Society, 1873.
  Ik las delen van Angiolello (feest in 1508, p. 110-111), een onbekende koopman (begin 16e eeuw; de uitgave laat hem in
  1520 uit Tabriz vertrekken; p. 170-173 en 177-178) en D'Alessandri (ca. 1571, p. 218-219 en 223-226).
  https://archive.org/details/narrativeofitali00greyrich
- **[V4]** *Travels to Tana and Persia*, Hakluyt Society, 1873. Ik las korte delen van Barbaro over de **jaren 1470**:
  wolven, worstelaars, handelshoven, Kashan, Qom en Yazd (o.a. p. 72-73).
  https://archive.org/details/travelstotanaper00barbrich
- **[V5]** Wikipedia, *Tahmasp I*, samenvatting van het eerste deel. https://en.wikipedia.org/wiki/Tahmasp_I
- **[V6]** Wikipedia, *Qanat*, samenvatting van het eerste deel; algemene techniek.
  https://en.wikipedia.org/wiki/Qanat
- **[V7]** Wikipedia, *Larin (currency)*, samenvatting. https://en.wikipedia.org/wiki/Larin_(currency)
- **[V8]** *Le café en Iran des Safavides et des Qājārs à l'époque actuelle*, OpenEdition; samenvattingen van het eerste
  deel. https://books.openedition.org/iremam/2641
- **[V9]** Columbia University, kort lesblad *Tahmasp I*, helemaal gelezen. Noemt **1548** als jaar waarin de hoofdstad
  verhuisde; V5 noemt **1555**. https://projects.mcah.columbia.edu/nehasian/shahnamah/flash/text/tahmasp.pdf

De oude reisverslagen bevatten vooroordelen over geloof, vrouwen en hele volken. Ik gebruik alleen waarnemingen, geen
oordelen. V2-V4 zijn oude (soms vertaalde) uitgaven, en de scan kan fouten bevatten.

### 7.2 [F]-bronnen: alleen zoekfragmenten of samenvattingen
Encyclopaedia Iranica, Exeter, UNESCO, Khamseen, Numista en een algemene geschiedenissite gaven fout 403. Een pagina van
het Metropolitan Museum gaf fout 429 en het Fitzwilliam Museum een certificaatfout. Die blokkades heb ik niet omzeild.
**Geen enkele F-pagina is volledig gelezen.** Van andere F-bronnen bekeek ik ook alleen het zoekresultaat. Controleer
een feit daarom eerst voordat het in een quest of tekst komt.

- **[F1]** Afschaffing van heffingen rond 1565 (algemene site, noemt Bert Fragner):
  https://www.ancient-history-sites.com/?p=138691
- **[F2]** Iranica, *Kadḵodā*: https://www.iranicaonline.org/articles/kadkoda
- **[F3]** F. Zarinebaf-Shahr, *Economic Activities of Safavid Women in the Shrine-City of Ardabil*, 1998 (abstract):
  https://core-prod.cambridgecore.org/core/journals/iranian-studies/article/economic-activities-of-safavid-women-in-the-shrinecity-of-ardabil/44F6E93EFEE0B332BA0C62FC6D67E508
- **[F4]** Algemene samenvatting van dat onderzoek: https://www.ancient-history-sites.com/?p=138698
- **[F5]** Vrouwen en textiel onder de Safawiden (breed; niet specifiek 1535): https://sanad.iau.ir/en/Article/991726
- **[F6]** Slavernij en gevangenschap (algemene site): https://www.ancient-history-sites.com/?p=138699; verder lezen:
  Iranica, *Barda and Barda-dāri*, https://www.iranicaonline.org/?p=9986
- **[F7]** Wikipedia over het *gholam*-systeem: https://en.wikipedia.org/wiki/Gholaman-e_khasseh-ye_sharifeh en
  https://en.wikipedia.org/wiki/Circassians_in_Iran (de tweede legt het begin bij Tahmasp en de volledige uitbouw bij Abbas I)
- **[F8]** Fitzwilliam Museum, shahi's van Tahmasp: Tabriz 938, https://data.fitzmuseum.cam.ac.uk/id/object/256304;
  Isfahan 939, https://data.fitzmuseum.cam.ac.uk/id/object/256300; Van 940,
  https://data.fitzmuseum.cam.ac.uk/id/object/256306
- **[F9]** UNESCO, *The Persian Caravanserai*: https://whc.unesco.org/en/list/1668
- **[F10]** Iranica over kookboeken: https://www.iranicaonline.org/?p=7752; vertaling van het kookboek uit 1521:
  https://prospectbooks.co.uk/products-page/current-titles/a-persian-cookbook; rijst per streek (algemene site):
  https://www.ancient-history-sites.com/?p=138700
- **[F11]** Iranica, *Nomadism*: https://www.iranicaonline.org/articles/nomadism en *Baḵtīārī Tribe*:
  https://iranicaonline.org/articles/baktiari-tribe. Geen directe bron voor taken van vrouwen of zuivel in 1535 gevonden
- **[F12]** Iranica, *Kāriz*: https://www.iranicaonline.org/articles/kariz_1
- **[F13]** Nash, Labbaf Khaneiki en Semsar Yazdi, *Traditional Timing of Qanat Water Shares*:
  https://ore.exeter.ac.uk/repository/handle/10036/3545
- **[F14]** UNESCO-dossier over de Perzische qanat: https://whc.unesco.org/document/152821
- **[F15]** Muharram, *rawza* en *ta'ziya*: https://www.iranicaonline.org/?p=3574 en
  https://en.wikishia.net/view/Muharram_mourning. Het jaar 1502 kwam in het zoekresultaat uit een **zwakke,
  door AI gemaakte encyclopedie** (https://grokipedia.com/page/Ta'zieh): eerst apart nakijken. Hetzelfde geldt voor de
  precieze tijd waarin *ta'ziya*-toneel ontstond
- **[F16]** Iranica over *naqqali*: https://www.iranicaonline.org/?p=45230; vergelijking van Hamza en Rustam:
  https://www.cambridge.org/core/journals/bulletin-of-the-school-of-oriental-and-african-studies/article/hamza-versus-rustam-comparing-the-hamzanama-with-the-shahnama/2258FF3E6C58ADE3DA7F0CCAFEB4B2F4
- **[F17]** Iranica, *ʿAbbāsī* (shahi, dinar en toman): https://www.iranicaonline.org/?p=4419
- **[F18]** Larin: https://livehistoryindia.com/story/forgotten-treasures/larin-the-currency-of-the-seas
- **[F19]** Iranica, *Caravansary*: https://iranicaonline.org/articles/caravansary; waarom de naam "Shah Abbasi" geen
  bewijs is (algemene site): https://www.ancient-history-sites.com/?p=189689
- **[F20]** Deelpacht en landbouw: algemene Safawidische samenvatting,
  https://www.ancient-history-sites.com/?p=138686. Het Iranica-fragment over deelpacht gaf geen duidelijke titel;
  mogelijk is het https://www.iranicaonline.org/?p=10078. Eerst controleren
- **[F21]** Iranica, *Fiscal System iv*:
  https://iranicaonline.org/articles/fiscal-system-iv-safavid-and-qajar-periods. Ook gebruikt als startpunt voor *soyurghal*;
  de precieze regels rond 1535 zijn niet gecontroleerd
- **[F22]** N. Musalı over uitbreiding van de waqfs in Ardabil onder Ismail I:
  https://www.skhodoznavstvo.org.ua/index.php/journal/article/download/342/340/
- **[F23]** Metropolitan Museum, *The Shahnama of Shah Tahmasp*:
  https://www.metmuseum.org/essays/the-shahnama-of-shah-tahmasp; een blad uit ca. 1530-35:
  https://www.metmuseum.org/art/collection/search/452171
- **[F24]** *Safavids Kings and Music* (abstract): https://www.magiran.com/paper/1533367/safavids-kings-and-music?lang=en
- **[F25]** H. Chehabi, Iranica, *Zur-ḵāna*: https://iranicaonline.org/articles/zur-kana
- **[F26]** Walters Art Museum, poloafbeelding uit 1552: https://art.thewalters.org/detail/81382
- **[F27]** Iranica, *Chess* (met een passage over nard): https://iranicaonline.org/articles/chess
- **[F28]** Iranica, *Card Games*: https://www.iranicaonline.org/articles/card-games; gedicht uit ca. 1514-15:
  https://artsandculture.google.com/story/mAURmEF2_zvSCA
- **[F29]** Iranica, *Bathhouses*: https://www.iranicaonline.org/articles/bathhouses/bathhouses-i-general/; algemeen
  nieuwsartikel met uren (tijd niet duidelijk): https://www.tehrantimes.com/news/418693/
- **[F30]** Bespreking van Y. Goto over Nowruz aan het hof: https://journals.openedition.org/abstractairanica/28402
- **[F31]** Iranica over Joodse gemeenschappen:
  https://www.iranicaonline.org/articles/judeo-persian-communities-iv-medieval-to-late-18th-century; buurten van
  minderheden (vooral latere voorbeelden):
  https://cambridge.org/core/journals/iranian-studies/article/communitarian-neighborhoods-and-religious-minorities-in-iran-a-comparative-analysis/40D82415AD6244668C5CDCBA6DEF7640;
  bekering in Iran (fragment over het opleggen van sjiisme):
  https://resolve.cambridge.org/core/journals/iranian-studies/article/problems-of-conversion-among-iranian-jews-in-the-seventeenth-and-eighteenth-centuries/7FE135A468BB568C801BC64511283EE5
- **[F32]** Iranica, *Coffeehouse*: https://iranicaonline.org/articles/coffeehouse
- **[F33]** Iranica, *Tobacco*: https://www.iranicaonline.org/articles/tobacco; afwijkende datum bij *Ḡalyān*:
  https://www.iranicaonline.org/articles/galyan-; W. Floor, *The Art of Smoking in Iran*:
  https://core-prod.cambridgecore.org/core/journals/iranian-studies/article/art-of-smoking-in-iran-and-other-uses-of-tobacco/971E3BF4D063F9A15FE2CA0F68D48849
- **[F34]** UNESCO, verdrag van 1970: https://en.unesco.org/fighttrafficking/1970
- **[F35]** Meymand: onderzoek, https://vssd.birjand.ac.ir/article_3875_en.html; reisverslag,
  https://www.worldnomads.com/stories/connection/this-is-where-i-belong

**Beelden om later te bekijken** (alleen de catalogusfragmenten gezien): Harvard Art Museums, *Nighttime in a City*
(toegeschreven aan Mir Sayyid Ali, Tabriz, ca. 1540), https://hvrd.art/o/303390, en *Nomadic Encampment* (ca. 1540),
https://hvrd.art/o/216252. Een miniatuur is kunst, geen foto. Gebruik haar niet als texture zonder dat de rechten
duidelijk zijn.

### 7.3 Onzekerheden
1. **Shekaf:** streek en hoogte zijn nog niet gekozen. Die bepalen water, oogst, talen, bestuur en routes. Het
   Zagrosgebergte is nu alleen een mogelijke richting.
2. **Gewone prijzen en lonen:** voor 1535 niet gevonden. Ook de plaatselijke maat, belasting en kopermunten ontbreken.
3. **Munten:** voor 941-942 (juli 1534 - juni 1536) vond ik geen gedateerde shahi. Zoek dit na in een muntencatalogus,
   zoals die van Stephen Album. "Ongeveer 6 gram" komt van losse munten uit 938-940, niet van een officiële maat.
4. **Besluit van 1534:** ik las alleen Keyvani's korte weergave. We weten niet hoe elke plaats het uitvoerde. V5 noemt
   berouw in 1533 en een apart edict in 1556. V9 koppelt publiek berouw aan Tahmasps twintigste jaar. Houd dit uit elkaar.
5. **Mensen die weinig in bronnen staan:** over werk van vrouwen, kinderen, bedienden, onvrije mensen, minderheden en
   nomaden rond 1535 is mijn bewijs dun.
6. **Vermaak:** dat een spel of instrument bestond, zegt nog niet wie het gebruikte en met welke regels. Muziek,
   spelregels, rituelen en badtijden hebben een extra controle nodig. Dat geldt ook voor de data van gebouwen in 3.5.
7. **Bewijsletters in 1.2:** die gelden voor een vak in een ruime periode of streek. Een A bewijst niet dat het vak in
   Shekaf voorkwam. Gereedschap en uren zijn bijna overal aannames.
8. **Kalender:** de islamitische data zijn met een rekentabel omgezet naar de Juliaanse kalender. Ze kunnen minstens één
   dag afwijken. De datum van Nowruz is een schatting.
9. **Niet gelezen:** het reisverslag van Michele Membré (1539-1542) past heel goed bij deze tijd, maar ik vond geen vrije
   tekst. Ook veel academische artikelen kon ik niet helemaal lezen. Begin een volgende controle hiermee.
10. **Spel:** prijzen, balans, hoeveelheid NPC's en prestaties zijn niet getest. De codecontrole was lezen, niet bouwen
    of spelen.

### 7.4 Keuzes voor de gebruiker ❓
1. Waar ligt het verzonnen Shekaf ongeveer, en hoe hoog?
2. Gebruiken we `fels` en `shahi`, met als speelwaarde 1 shahi = 20 fels?
3. Wordt "water, brood, weg" de kringloop, met de waterakte als band tussen 1535 en 2026?
4. Beginnen we met de **verhalenkring** of het **boogspel**? Voorstel: de verhalenkring. Die past goed bij geruchten en
   heeft minder nieuwe techniek nodig als er nog geen boogbeweging is.
