# Exoworld: quests

**Stand:** 2026-11-30, ontwerp. **Nog niets gebouwd**, tenzij er "bestaat al" staat. Hoort bij `VERHAALLIJN.md`,
`GEVECHTEN.md` (GV-nummers) en `SCRIPT.md` (scènes `S-HQ..` en `S-ZQ..`).

## 0. Zo lees je dit

- **HQ01-HQ24** = hoofdquests, **ZQ01-ZQ20** = zijquests.
- **Codes met voorvoegsel:** `wp:Z01` is wapen Z01 en `dr:Z01` is dier Z01. De onderzoeksbestanden gebruiken sommige
  nummers voor allebei. **Schrijf dus nooit een los nummer als `Z01`.**
- **Plekken:** K, W, S, G, B, U, N, kloof en weg staan op de 500 x 500 m-kaart in `HUIZEN_RANGEN_KLEDING.md` §4.5.
  **[NIEUW]** betekent: een kleine plek die nog niet op die kaart staat.
- **Geld:** fels en stuivers zijn speelwaarden. Hulp wordt ook beloond met kennis, een kamer of een gunst. Een quest geeft nooit
  mensen, grafvondsten, gestolen erfgoed of vreemde krachten als beloning.

### Algemene regels (gelden voor elke quest)
1. **Route zonder krachten.** Luisteren, influisteren, duwen en overnemen zijn nooit nodig, behalve bij de veilige uitleg in
   **HQ02, HQ06 en HQ13**. Daar kan de speler kijken en lezen in plaats van oefenen (toegankelijkheid).
   **Een dier overnemen komt in geen enkele quest voor.**
2. **Niemand onmisbaar.** Een quest loopt ook verder als een belangrijke NPC weg of boos is. Dan vertelt iemand anders het
   nodige, ligt er een papier of komt het gesprek later. Talora kan niet omkomen, vastlopen of iets blokkeren (GV-regels).
3. **Falen:** na verslagen worden begin je bij het laatste veilige punt met dezelfde, al vastgelegde keuzes. Mislukt een
   plan, dan ontstaat een kostbaarder vervolg (tijd, reputatie of goederen), geen zwart scherm met "fout".
4. **Vastgelegd:** als een feit in een stap wordt gezet, draait dat niet terug. Het spel toont daar **"Dit blijft"**. Een
   gewoon gesprek of gevecht ervoor kan wel terug. Persoonlijke gesprekken over vertrouwen gaan nooit terug.
5. **Getuigen tellen één keer per gebeurtenis.** Alleen een gezien bovennatuurlijk moment verhoogt `Getuige.*` met 1
   (hooguit 10). Met uitleg, hulp of excuus kan het 1 omlaag. Een teruggedraaid moment telt niet, behalve als een camera
   buiten de terugdraaizone het filmde. Dan is dat vooraf zichtbaar.
6. **Overname:** elke overname van een volwassene telt, ook als het "goed afliep". Het feit krijgt +1. De persoon houdt
   een gat in het geheugen over en kan vragen stellen. Opbiechten of er stilletjes mee wegkomen hebben andere gevolgen.
7. **Talora:** telepathie staat altijd uit, behalve haar eenmalige toestemming in HQ18 voor alleen luisteren.
   Zij staat in de regel **Metgezel**. **Charme** is haar eigen vaardigheid en geen kracht (§1.1).
8. **Economie van Shekaf:** veranderingen komen één keer, blijven tussen 0/minimum en maximum en volgen
   `WERK_ECONOMIE_VERMAAK.md` §4b. De akte gaat alleen over qanat en velden. Drinkwater komt van de bron en de zeven deuren.

## 1. Alle wereldfeiten

**Elke naam heeft één betekenis.** Alleen hele getallen, zodat dit past bij `SetFact/GetFact`. Alles behalve
`TolBetaald_Dijkpoort` is nieuw of een voorstel. De vijf `Shekaf.*`-waarden komen uit het economieplan.

| Feit | Waarden en betekenis | Start | Wordt gezet in |
|---|---|---:|---|
| `TolBetaald_Dijkpoort` | 0 = niet betaald, 1 = tol betaald (**bestaat al**) | 0 | HQ01 / bestaande tolbaas |
| `Verhaal.HQ` | 0-24 = hoogste voltooide hoofdquest | 0 | na elke hoofdquest |
| `Hattem.Schuur` | 0 = nog niet gekozen, 1 = dijkrecht, 2 = geheime oversteek, 3 = schout kiest | 0 | HQ04 |
| `Hattem.Berend` | 0 = nog niet, 1 = belofte om terug te komen, 2 = eerlijk "ik weet het niet" | 0 | HQ07 |
| `School.Vertrouwen` | 0-3 = hoe de school Hamani vertrouwt | 0 | HQ02, HQ06, ZQ11 |
| `Overname.Aantal` | 0 of hoger = aantal geslaagde overnames van volwassenen | 0 | bij elke overname |
| `Overname.Bekend` | 0 = verzwegen of niet gebeurd, 1 = Hamani heeft het uit zichzelf aan een betrokkene verteld | 0 | HQ06, ZQ14, HQ21 |
| `Getuige.Hattem1535` | 0-10 = bekendheid van vreemd gedrag in Hattem | 0 | getuigensysteem |
| `Getuige.Shekaf1535` | 0-10 = bekendheid van vreemd gedrag rond Shekaf | 0 | getuigensysteem |
| `Getuige.Online2026` | 0-10 = online bekendheid in 2026 | 0 | getuigensysteem |
| `Ruben.Band` | 0-3 = van zakelijk tot vriendschap; vertrouwen voorkomt het verraad niet | 0 | HQ03, HQ05, HQ17, HQ18 |
| `Ruben.Waarschuwing` | 0 = onbekend, 1 = Hamani weet dat Ruben de derde waarschuwing wegklikte | 0 | HQ20 |
| `Ruben.Lot` | 0 = open, 1 = getuigt, 2 = zwijgt en bewijs beslist, 3 = vlucht naar 1535, 4 = leeft met open breuk | 0 | HQ23 |
| `Nazdar.Vrij` | 0 = nog niet, 1 = gepraat/betaald, 2 = geslopen, 3 = gevochten | 0 | HQ10 |
| `Rovers.Ilyas` | 0 = open, 1 = werk en herstel, 2 = aan de bewoners overgedragen, 3 = vertrokken | 0 | HQ11 |
| `Banafsheh.Belofte` | 0 = nog niet, 1 = beloofd het verhaal terug te brengen, 2 = verhaal terug bij haar | 0 | HQ13, HQ22 |
| `Astrolabium.Houder` | 0 = gemeenschap, 1 = Hamani leent het, 2 = Ruben, 3 = in de machine | 0 | HQ13, HQ19, HQ23 |
| `Astrolabium.Vervanging` | 0 = nog niet, 1 = koperen meetinstrument, 2 = sterrentabel met waterkom | 0 | HQ13 |
| `Shekaf.Akte` | -1 = nog niet, 0 = vervalst/weg, 1 = lening voor wachters, 2 = hersteld zonder kopie, 3 = hersteld met twee kopieën | -1 | HQ14 |
| `Shekaf.Water` | 0-10 = staat van qanat en veldwater | 6 | economieplan, HQ14, ZQ02, ZQ06, ZQ09 |
| `Shekaf.Weg` | 0-10 = veiligheid van de karavaanweg | 6 | economieplan, HQ11, HQ14, ZQ05, ZQ07 |
| `Shekaf.WaqfKas` | 0 of hoger = fels voor onder meer qanat, les en zorg | 60 | economieplan, HQ14 |
| `Shekaf.TolKas` | 0 of hoger = fels voor wachters | 40 | economieplan, HQ14, ZQ07 |
| `Toghan.Kant` | 0 = open, 1 = steunt echte akte, 2 = neutraal, 3 = na duel vertrokken | 0 | HQ14 |
| `Astrolabium.Gegeven` | 0 = nog niet gekozen, 1 = aan Ruben gegeven, 2 = geweigerd (hij stal het toch) | 0 | HQ19 |
| `Charme.Sohrab` | 0 = Sohrab nu niet opnieuw bespeeld, 1 = Talora gebruikte in HQ14 opnieuw charme bij Sohrab | 0 | HQ14 |
| `Laleh.Opnames` | 0-4 = gevonden opnames; nummer 3 is eerst onvolledig | 0 | HQ17, HQ20 |
| `Laleh.Handleiding` | 0 = onvolledig, 1 = volledige sluitinstructies | 0 | HQ20 |
| `Smokkel.Maud` | 0 = open, 1 = werkt mee, 2 = gemeld, 3 = ontsnapt | 0 | HQ20 |
| `Shokufeh.Waarheid` | 0 = nog niet, 1 = alles verteld, 2 = Hamani zweeg | 0 | HQ21 |
| `Bewijs.Openbaar` | 0 = nog niet, 1 = Ineke publiceert, 2 = Shokufeh beslist, 3 = Hamani houdt het achter | 0 | HQ21 |
| `Steunpunt.Hattem` | 0 = niet klaar, 1 = klaar om een jaar waar te nemen en te herstellen | 0 | HQ22 |
| `Steunpunt.Shekaf` | 0 = niet klaar, 1 = klaar om een jaar waar te nemen en te herstellen | 0 | HQ22 |
| `Talora.Grens` | 0 = nog niet besproken, 1 = haar altijd geldende grens is uitgesproken | 0 | HQ12 |
| `Talora.Draaiboek` | 0 = nog niet, 1 = afspraak om terugdraaien te vertellen | 0 | HQ13 |
| `Talora.Vertrouwen` | 0-4 = door eerlijk gedrag, niet door cadeaus | 0 | HQ09-HQ22, ZQ18, ZQ19 |
| `Talora.Luisteren` | 0 = altijd uit en niet aangeboden, 1 = één keer met toestemming, 2 = Hamani wees haar aanbod af | 0 | HQ18 |
| `Talora.Getuigenis` | 0 = nog niet, 1 = zij vertelt haar fout in HQ14, 2 = zij vertelt die later | 0 | HQ14, HQ21 |
| `Talora.Reputatie` | 0-10 = hoe bekend haar charmetrucs rond Shekaf zijn; hoger geeft meer wantrouwen, maar is geen score voor haar waarde | 0 | geslaagde of doorziene charme; daalt door ZQ17 |
| `Talora.Interesse` | 0 = Hamani heeft niets gezegd, 1 = Hamani heeft zijn gevoel uitgesproken | 0 | HQ16 |
| `Talora.Band` | 0 = reisgenoten, 1 = vrienden, 2 = wederzijds geliefden | 0 | HQ21 |
| `Talora.Thuis` | 0 = nog niet, 1 = zij kiest 1535, 2 = zij kiest 2026 | 0 | HQ22 |
| `Einde.Keuze` | 0 = nog niet, 1 = loslaten, 2 = een jaar loslaten, 3 = breuk bewaken, 4 = losgetrokken knoop | 0 | HQ23 |
| `Einde.Thuis` | 0 = geen vaste tijd, 1 = Hamani kiest 1535, 2 = Hamani kiest 2026 | 0 | HQ24 |
| `ZQ01.Uitkomst` t/m `ZQ20.Uitkomst` | 0 = niet klaar; 1-3 = uitkomst die bij die zijquest staat | 0 | alleen de genoemde zijquest |

**Talora's vertrouwen** kan met 1 stijgen bij: eerlijk luisteren naar haar plan (HQ09), eerlijk zijn over terugdraaien
(HQ13), haar laten spreken (HQ14), vóór een riskante keuze naar haar mening vragen (HQ17) en fouten toegeven (HQ21).
Een keer **daadwerkelijk** liegen in HQ13, HQ17 of HQ19 maakt het 1 lager, met een minimum van 0. Een oprecht gesprek in
HQ21 herstelt één punt. Elk moment telt één keer. Hulp in ZQ18 en ZQ19 kan ook +1 geven. Het maximum is 4.

**Talora kiest zelf, het spel volgt deze regels:**
- Ze vertelt haar fout in HQ14 als `Talora.Vertrouwen` minstens 2 is. Anders vertelt ze hem in HQ21. Je kunt haar niet
  dwingen. Beide keuzes zijn eerlijk en leiden verder.
- **Romantiek (keuze gebruiker: ja):** als `Talora.Interesse = 1` **en** `Talora.Vertrouwen` minstens 2 is, zegt ze in HQ21 dat
  zij hetzelfde voelt. Ze vraagt daarna wat Hamani **nu** wil. Alleen als hij ja zegt, worden ze geliefden. Bij te weinig
  vertrouwen zegt ze dat ze er niet klaar voor is. Anders blijven ze vrienden, of reisgenoten als het vertrouwen 0 is.
  **Geen cadeaupunten; liefdesgesprekken draaien niet terug; vriendschap geeft dezelfde quests en beloningen.**
- Ze kiest **2026** als `ZQ19.Uitkomst = 2`: in die quest besluit zij zelf om daar verder te leren. Anders kiest ze
  **1535**. Romantiek verandert deze keuze nooit.

### 1.1 Charme: hulp van Talora

**Charme** is slim sociaal spel: flirten, zelfvertrouwen, afleiden, bluffen, onderhandelen en iemands ijdelheid zien. Het
is **geen magie** en het mechaniek bestaat nog niet.

1. **Vraag het haar.** De speler vraagt: "Zie jij een andere weg?" Talora stelt zelf iets voor of weigert. Hamani kan haar
   niet dwingen of bevelen om iemand te verleiden. Haar marktgezicht is haar eigen keuze.
2. **Kijk eerst.** Een korte aanwijzing toont wat iemand wil, zoals erkenning of een gesprek. Dat komt uit gedrag, niet uit
   zijn gedachten. Je kiest een aanpak (**gesprek**, **bluf** of **afleiding**) of stopt. De uitkomst hangt af van de
   persoon, je aanpak en `Talora.Reputatie`. Er wordt niet gegokt en ook de speler krijgt hier geen kledingkeuzes.
3. **Drie uitkomsten:** het werkt, het werkt half (minder tijd of een lastige vraag) of hij ziet het spel. Bij
   `Talora.Reputatie` 3 of hoger wordt een aanpak één stap moeilijker. **De andere route is altijd al beschikbaar** en kost
   nooit meer hoofdquests, voorwerpen of mogelijke eindes.
4. **Grenzen:** alleen volwassenen. Niet bij iemand die dronken is, rouwt of van haar afhankelijk is. Geen aanraking zonder
   instemming, belofte van seks of relatie, naakt, seks als betaling, dwang of verdoving. Zegt iemand nee, dan stopt het.
5. **Gevolgen:** bij de charmeproeven hieronder komt er één keer +1 bij `Talora.Reputatie` als een truc **werkt of wordt
   doorzien** (maximum 10). Als zij stopt voordat iemand er iets van merkt, verandert er niets. ZQ17 kan de waarde
   verlagen. Een man kan teleurgesteld of jaloers zijn, of zijn werk kwijtraken. Niemand is verplicht Talora te vergeven.
6. **Getuigensysteem:** omstanders maken een **gewone** herinnering van het type **charme** (wie, waar, wanneer en
   uitkomst). Dat telt **niet** als magie en verhoogt `Getuige.*` dus niet. In 1535 wordt het roddel in dezelfde
   buurt; in 2026 kan een collega een bericht sturen. Als het moment echt wordt teruggedraaid, verdwijnen die herinnering
   en de reputatieverandering mee. Alleen Hamani weet het nog en hij vertelt het haar volgens het draaiboek.
7. **Eerlijk tegenover Hamani:** hij is **geen charmedoel**. Een grap of flirt tussen hen geeft geen voordeel, beloning of
   vertrouwenspunt.

| ID | Quest | Volwassen man | Wat Talora kan doen | Kan misgaan / gevolg | **Andere route** |
|---|---|---|---|---|---|
| **CH01** | HQ10 | Parviz, 35, wacht bij B | Hem met een gesprek over zijn trouwe hond even van de oostpost weghouden | Te mooie vraag = hij roept een maat. Hij mag nee zeggen | Nazdars knoopcode, betalen, een andere sluiproute, vechten of wachten |
| **CH02** | HQ11 | Mansur, 39, schrijver van Ilyas | Zijn handschrift prijzen en een verhaal over haar naam vertellen, zodat hij het loonboek laat zien | Hij laat maar één bladzijde zien of wantrouwt haar. Hamani gaat aan haar verhaal twijfelen | Esters brief of Parvins schuldbewijs |
| **CH03** | HQ14 | Sohrab, 30, vroeger klerk | Opnieuw zijn kennis gebruiken om te horen wanneer de kist wordt verplaatst | Hij geeft de tijd, herkent dan het oude spel en voelt zich weer gebruikt. `Charme.Sohrab = 1` | Yusofs rooster, bewoners op wacht of de deur in het zicht houden |
| **CH04** | HQ14 | Toghan, 34, ruiter | Zijn trots aanspreken om uitstel te krijgen | **Werkt nooit:** hij herkent het spel en vraagt om bewijs, zonder Talora te straffen | Papieren, getuigen, duel of neutraliteit |
| **CH05** | HQ19 | Koen, 33, beveiliger | Zijn verhaal over zijn saaie nachtdienst laten uitvertellen terwijl Hamani vertrekt | Hij vraagt snel naar een pasje. Andere omgangsvormen maken haar eerste grap onhandig | Omid, Hana, achteruitgang of rustig wachten |
| **CH06** | HQ20 | Felix, 45, medewerker van Maud | Zich voordoen als kritische koper die zijn oog voor kunst prijst | Maud herkent de truc; Felix moet uitleggen waarom hij zo veel zei | Vervoersbon van Tijn, erfgoedcontact of bewijs |
| **CH07** | ZQ01 | Rahim, 51, sarraf | Zijn trots op eerlijke gewichten aanspreken | Hij leest haar spel en rekent voor iedereen hardop | Wegen, vragen en Esters bonnetje |

In de finale gebruikt Talora **bewust geen charme bij Ruben**. Hij rouwt en dat valt buiten haar grens.

## 2. Overzicht van de hoofdquests

| ID | Naam | Tijd / plek | Talora | Bouw | Belangrijkste vaste uitkomst |
|---|---|---|---|---|---|
| HQ01 | De laatste overtocht | 1535, veerstoep, Dijkpoort, Markt | Afwezig: nog niet ontmoet | Slice | Touw; krachten beginnen |
| HQ02 | Te veel stemmen | 1535, Hattem | Afwezig: nog niet ontmoet | Slice | Eerste krachten onder controle |
| HQ03 | De weg zonder paarden | 2026, Dijkpoort/dijk | Afwezig: nog niet ontmoet | Slice | Ruben ontmoet |
| HQ04 | De schuur aan de dijk | 1535, dijk | Afwezig: nog niet ontmoet | Slice | `Hattem.Schuur` |
| HQ05 | Twee waterstanden | 1535/2026, dijk | Afwezig: nog niet ontmoet | Slice | Gevolg zichtbaar |
| HQ06 | Vraag het eerst | 1535, school ❓ | Afwezig: nog niet ontmoet | Later | Toestemming en overname |
| HQ07 | De gedroogde tulp | 2026/1535, Hattem | Afwezig: nog niet ontmoet | Later | Reisreden; `Hattem.Berend` |
| HQ08 | De lange weg | 1535, drie kleine reisplekken | Afwezig: nog niet ontmoet | Later | Naar het karavaanland |
| HQ09 | De Drie Lantaarns | 1535, K/W/weg | **Aanwezig; eerste ontmoeting** | Later | Plan voor Nazdar |
| HQ10 | De gids die niet wachtte | 1535, kloof/B/U | Aanwezig | Later | `Nazdar.Vrij` |
| HQ11 | De kist van Ester | 1535, B/K | Aanwezig | Later | `Rovers.Ilyas` |
| HQ12 | Het oog in de rots | 1535, oostroute/G | Aanwezig | Later | Haar grens is duidelijk |
| HQ13 | Het ding aan de spijker | 1535, W/K | Aanwezig | Later | Astrolabium geleend |
| HQ14 | Wie het water toekomt | 1535, K/[NIEUW] schachtplek | Aanwezig | Later | `Shekaf.Akte` |
| HQ15 | De drie stromen | 1535, S/[NIEUW] oude bak, K | Aanwezig, steekt mee over | Later | Anker K open |
| HQ16 | Dezelfde poort | 2026, K/W/N | Aanwezig | Later | Ruben ziet terugdraaien |
| HQ17 | Vier opnames | 2026, B/kloof/U | Aanwezig | Later | Vier opnames |
| HQ18 | De derde tijd | 2026, [NIEUW] machinekamer onder B | Aanwezig | Later | Haar keuze over luisteren |
| HQ19 | Het lege foedraal | 2026, B/K | **Bij de diefstal afwezig:** ze controleert bij Sepideh haar kaart; daarna aanwezig | Later | Astrolabium gestolen |
| HQ20 | Zonder herkomst | 2026, weg/K/[NIEUW] depot | Aanwezig | Later | Handleiding en waarheid |
| HQ21 | Twee borden | 2026, Hattem, huis van Shokufeh | Aanwezig | Later | Bewijs; liefde of vriendschap |
| HQ22 | Het natte land | 1535/2026, Hattem/K | Aanwezig | Later | Steunpunten; `Talora.Thuis` |
| HQ23 | Twee oevers | 2026, Veerhuis | Aanwezig | Later | Eindkeuze en Ruben |
| HQ24 | Wat blijft | 1535/2026, meerdere plekken | Afhankelijk van haar keuze; haar afloop is altijd te zien | Later | Epiloog |

## 3. Hoofdquests

### HQ01 - De laatste overtocht
- **Tijd/plek en voorwaarde:** 12 maart 1535; veerstoep aan de IJssel, Dijkpoort, Markt. Start van een nieuw spel.
- **Opdrachtgever/doel:** Berend vraagt Hamani om vóór de avond touw te halen en te helpen met een overtocht.
- **Stappen:** 1) Kijk rond en praat met Berend. 2) Betaal tol of vraag Gerlach om uitstel. 3) Haal touw bij de markt en kies of
  je terugkomt via de dijk of langs de kade. 4) Roei een rustig stukje. 5) Help bij de golf en houd het touw vast.
- **Keuzes:** geld of gunst bij de tol; eerlijk praten of wegkijken als Berend over het veer begint. De golf zelf is niet te voorkomen.
- **Zonder geweld/krachten:** volledig zonder gevecht en krachten. De eenvoudige roeiproef heeft een rustige stand. Je kunt Berend laten roeien.
- **Dieren, wapens, gevechten:** dr:V09 en dr:V22 als sfeer ❓; wp:S08 als gewone staf. Geen gevecht.
- **Beloning/feiten:** touw en een warme slaapplek. `Verhaal.HQ = 1`; tol volgt `TolBetaald_Dijkpoort = 1` als je betaalt.
- **Gevolgen:** 1535: de veerschuit is beschadigd en mensen praten over een "golf zonder wind". 2026: op dezelfde oever gaat tegelijk het alarm van het Veerhuis af. Dat zie je later.
- **Falen:** te lang wegblijven? Berend haalt je op. Krijg je het touw niet goed beet? Het gesprek begint bij het vastgrijpen opnieuw.

### HQ02 - Te veel stemmen
- **Tijd/plek en voorwaarde:** volgende ochtend, 1535; Berends huis, Markt, Dijkpoort, kerkplein. `Verhaal.HQ = 1`.
- **Opdrachtgever/doel:** Berend stuurt Hamani naar Evert, omdat die "met stille dingen omgaat".
- **Stappen:** 1) Loop door de ruis en leer één gedachte kiezen. 2) Probeer bij een volwassene een passend idee in te fluisteren.
  3) Duw een losse ton van een trap. 4) Kalmeer bij Gerlach een ruzie tussen twee knechten. 5) Vind het stuk straat in de poortsteen.
- **Keuzes:** stappen met krachten of met oplettendheid; knechten sussen of vechten. Evert vertellen wat je hoorde (`School.Vertrouwen = 1`) of eerst zwijgen.
- **Zonder geweld/krachten:** twee stappen zijn een **uitlegquest**: je mag ze oefenen of als rustige uitlegscène bekijken. De ruzie en poort zijn altijd op te lossen door te praten, te kijken en een stok te gebruiken.
- **Dieren, wapens, gevechten:** GV01; dr:V24, dr:Z11; wp:S08, wp:K09 en optioneel een kort zwaard als later Hattem-wapen.
- **Beloning/feiten:** rustoefening, kaartje van de poort. Een vreemde actie die iemand ziet geeft `Getuige.Hattem1535` +1. `Verhaal.HQ = 2`.
- **Gevolgen:** 1535: andere groet van Evert en de knechten. 2026: op de plek in de poortsteen zitten twee straatstenen; een bord noemt een restauratie.
- **Falen:** te lang bij de mensenmassa? Evert vindt je en legt het op een rustige plek uit. Als je in het gevecht verliest, komt Gerlach tussenbeide; de schade kost later een gunst.

### HQ03 - De weg zonder paarden
- **Tijd/plek en voorwaarde:** 21 maart 2026; Dijkpoort en stuk dijk. `Verhaal.HQ = 2`.
- **Opdrachtgever/doel:** de splitsing in de poort lokt Hamani. Daarna wil hij heelhuids terug.
- **Stappen:** 1) Raak een stuk touw bij de poort aan; het anker gaat kort open. 2) Steek rustig een straat over. Verkeerslichten, voetgangers en geluid helpen.
  3) Reageer op iemand met een telefoon of een politieauto. 4) Praat met Ruben. 5) Lees het bord bij de schuur. 6) Ga terug door de poort.
- **Keuzes:** de waarheid zeggen, een verhaal verzinnen of zwijgen; je laten filmen, vriendelijk vragen te stoppen of wegstappen. Vraag wie Laleh was of laat Ruben met rust.
- **Zonder geweld/krachten:** helemaal te spelen. Auto's zijn nooit een dodelijk doolhof. Het spel laat een veilige voetgangersroute en begrijpelijke hulp zien.
- **Dieren, wapens, gevechten:** geen dieren nodig, geen gevecht. De staf kan beter in het waakhuis blijven; ook dan kom je verder.
- **Beloning/feiten:** Rubens noodkaart op papier en eerste perceptienotities. Praten of hulp vragen geeft `Ruben.Band` +1. Een geplaatst filmpje geeft `Getuige.Online2026` +1. `Verhaal.HQ = 3`.
- **Gevolgen:** 2026: het bord bij de schuur zegt eerst dat in 1535 **drie mensen werden weggestuurd**; er staat geen naam. 1535: Hamani weet dit en kan anders kiezen.
- **Falen:** verdwaald? Wil (of een museummedewerker) legt uit hoe je bij de poort komt. Als je door de politie wordt aangesproken, brengt Ruben je later met een uitgestelde afspraak weg. Er komt geen gevangenisquest.

### HQ04 - De schuur aan de dijk
- **Tijd/plek en voorwaarde:** avond 1535; schuur buiten de Dijkpoort, dijk, schouthuis. `Verhaal.HQ = 3`.
- **Opdrachtgever/doel:** Aleid vraagt drie plaatsen voor één nacht. Hamani moet aan haar, Hille, Wolter en Gerlach vragen wat zij willen.
- **Stappen:** 1) Hoor eerst wat er aan de hand is. 2) Vraag iedereen naar haar/zijn wens. 3) Kies één plan met voorbereiding. 4) Laat Aleid de
  keuze bevestigen. 5) Voer het uit. **Dit blijft.**
- **Keuzes:** **1 - dijkrecht:** vind een oude gewoonte voor mensen buiten de poort en laat Alert die opschrijven. Aleid getuigt **zonder valse naam**.
  **2 - oversteek:** Berend brengt hen voor zonsopgang over de IJssel. Aleid kiest wie mee wil. **3 - schout kiest:** Hamani doet niets of draagt het aan Alert over. Die laat hen weggaan,
  zonder gevangenis, executie of geweld in beeld. Eerder genoemde tegenargumenten blijven hoorbaar; de speler wordt niet als monster neergezet.
- **Zonder geweld/krachten:** bewijs, een gunst van Gerlach, een omweg of Berends boot. Influisteren (alleen als het past), duwen of overnemen kan een probleem eenvoudiger, maar ook zichtbaarder maken.
- **Dieren, wapens, gevechten:** GV02 is vermijdbaar; dr:Z11 op afstand; wp:S06, wp:S08 en wp:K09. Geen gevecht tegen vluchtelingen.
- **Beloning/feiten:** Aleids weefknoop als herkenning, of de betrouwbaarheid van iemand die je hielp. **`Hattem.Schuur = 1`**, **`Hattem.Schuur = 2`** of **`Hattem.Schuur = 3`**. `Verhaal.HQ = 4`.
- **Gevolgen:** 1 in 1535: geregeld nachtonderdak; 2026: een huis aan de dijk met vrijwilliger Wil. 2 in 1535: de groep komt veilig over, maar de schuur verdwijnt; 2026: open dijk en een brief over hun weverij. 3 in 1535: wachthuis op de plek; 2026: gerestaureerd wachthuis, waar Noor hun namen terugvindt.
- **Falen:** tijd voorbij? De schout kiest, dus 3. Gaat een plan mis, dan lost Gerlach of Berend het met een zichtbare prijs op; de drie mensen worden niet gedood om de speler te straffen.

### HQ05 - Twee waterstanden
- **Tijd/plek en voorwaarde:** middag, 1535 en 2026 vloeien tijdelijk samen op de dijk. `Verhaal.HQ = 4`.
- **Opdrachtgever/doel:** Berend roept om hulp. Ruben meet aan de andere kant wanneer de breuk terugtrekt.
- **Stappen:** 1) Bekijk de twee dijkhoogtes en markeer ze. 2) Help drie kleine groepen naar een plek die in beide tijden hoog is. 3) Breng een touw naar een veilige
  haak. 4) Wacht tot het water rustig is en bekijk de schuurplek in 2026. 5) Ruben toont een signaal van een tweede station.
- **Keuzes:** eerst Aleids mensen of Berend, maar iedereen kan worden gered; Rubens hulp accepteren (`Ruben.Band` +1) of alleen met bekenden werken. Wat je na HQ04 ziet, verandert niet meer.
- **Zonder geweld/krachten:** iedere groep is met loopplanken, touw, roepen en een veilige route te helpen. Duwen maakt planken lichter.
- **Dieren, wapens, gevechten:** GV03; dr:Z01 als ver dier, dr:V22; wp:S08 alleen als steun. Geen tegenstanders om te doden.
- **Beloning/feiten:** een korte blik op station Zuid en een breukfragment voor een tekening. Gezien bovennatuurlijk gedrag: passend `Getuige.*` +1. `Verhaal.HQ = 5`.
- **Gevolgen:** 1535: dorpelingen zien dat hulp bij hoog water telt. 2026: één van de drie schuurversies en Rubens eerste echte meetspoor. **Slice eindigt hier** met een opgeloste lokale keuze, een groot mysterie en geen schijneinde.
- **Falen:** een groep wacht op een veilige heuvel en kan opnieuw geholpen worden. Water pakt voorraad af; geen onzichtbare tijdlimiet doodt mensen. Dezelfde HQ04-uitkomst blijft bewaard.

### HQ06 - Vraag het eerst
- **Tijd/plek en voorwaarde:** 1535, school bij de kerk ❓. `Verhaal.HQ = 5`; wordt buiten de slice gebouwd.
- **Opdrachtgever/doel:** Evert helpt Hamani zijn kracht in te perken, **nadat** hij met Evert over risico's heeft gesproken.
- **Stappen:** 1) Kies rustig een gedachte, en stop op verzoek. 2) Laat Katrijn zelf kiezen of ze meedoet aan een raadspel met een open vraag. 3) **Evert** biedt zich vrijwillig aan. Neem hem
  kort over, loop door een veilige kamer, stop binnen 20 s en hoor wat hij kwijt is. 4) Maak zichtbaar wat toestemming betekent.
- **Keuzes:** rustig stoppen of de oefening voortzetten terwijl Evert nog ja zegt; later **vertellen** (`Overname.Bekend = 1`) of weglaten wat er precies gebeurde. Een open, veilige uitkomst geeft `School.Vertrouwen` +1.
- **Zonder geweld/krachten:** toegankelijkheidsstand: lees of bekijk de hele oefening. Je hoeft nooit iemand ongewild over te nemen om verder te komen.
- **Dieren, wapens, gevechten:** geen; het is een veiligheidsoefening met een volwassen docent. **Uitleg van overnemen.**
- **Beloning/feiten:** vaardigheid "stoppen op een teken" en een plek om vragen te stellen. Alleen een echte oefening geeft `Overname.Aantal` +1. `Verhaal.HQ = 6`.
- **Gevolgen:** 1535: Katrijn spreekt Hamani aan op wat hij vertelt of weglaat. 2026: het schoolarchief bevat haar notities. Hamani zet luisteren **standaard uit** bij vaste reisgenoten.
- **Falen:** de oefening mislukt altijd veilig: Evert verbreekt het teken, Katrijn loopt weg of Hamani kiest niet mee te doen. Evert legt dan de regels uit.

### HQ07 - De gedroogde tulp
- **Tijd/plek en voorwaarde:** 2026, Rubens werkplek en huis van Shokufeh; daarna veerstoep 1535. `Verhaal.HQ = 6`.
- **Opdrachtgever/doel:** Ruben vraagt waar de breuk ontbreekt; Shokufeh geeft zelf toegang tot Lalehs notitieboek.
- **Stappen:** 1) Zie Rubens signaal van station Zuid. 2) Vraag Shokufeh om toestemming om te kijken. 3) Leg familieverhaal, tekening en tijdlijn naast elkaar.
  4) Vraag hoe je verder moet. 5) Neem eerlijk afscheid van Berend.
- **Keuzes:** Shokufeh over je eerste oversteek vertellen of de details nog bewaren; Berend een **belofte** (`Hattem.Berend = 1`) of **"ik weet het niet"** (`Hattem.Berend = 2`) geven. **Dit blijft.**
- **Zonder geweld/krachten:** volledig gesprek en bewijs. Lees de Nederlandse tekst met hulp of laat iemand hem voorlezen.
- **Dieren, wapens, gevechten:** geen gevecht; een gewone gedroogde tulp, geen magisch voorwerp.
- **Beloning/feiten:** kopie van de schets en reisbrief aan een zus in Shekaf. `Hattem.Berend = 1` of `Hattem.Berend = 2`. `Verhaal.HQ = 7`.
- **Gevolgen:** 1535: Berend gaat anders om met het veer. 2026: Ruben en Shokufeh houden contact. Dat Hamani in **1535** de onbekende reiziger uit het verhaal wordt, staat nu vast.
- **Falen:** Shokufeh weigert eerst? Geef haar tijd; Ruben kan een openbaar verhaal laten zien. Het boek steel je nooit om verder te komen.

### HQ08 - De lange weg
- **Tijd/plek en voorwaarde:** eind maart tot september 1535; kleine plekken in Venetië, Aleppo en langs de weg. `Verhaal.HQ = 7`.
- **Opdrachtgever/doel:** Hamani reist naar Shekaf; schrijver Lena, reiziger Salim en de karavaan helpen onderweg.
- **Stappen:** 1) Laat een havenbrief overschrijven. 2) Ontmoet Salim in een khan en kies hoe jullie samen reizen. 3) Bescherm 's nachts een laadplek of
  deel eten. 4) Leer drie gewone woorden die niet van de breuk afhankelijk zijn. 5) Kom aan bij K.
- **Keuzes:** bescheiden of gehaast reizen; goederen delen of verdedigen; een verhaal eerlijk of grappig vertellen. Geen route verandert de datum waarop je aankomt.
- **Zonder geweld/krachten:** GV04 vervalt door eten te delen, op wacht te staan of de lading te verplaatsen.
- **Dieren, wapens, gevechten:** dr:Z04, dr:Z06, dr:Z08 en dr:V24; wp:S06, wp:S08, wp:K09, wp:W03 en wp:D05. GV04 is optioneel.
- **Beloning/feiten:** Salims introductie en "reiswoorden" in het notitieboek. `Verhaal.HQ = 8`.
- **Gevolgen:** 1535: Salim komt bij K met de speler aan. 2026: op een moderne kaart staat een stukje van de oude reisroute. De tocht zelf veroorzaakt geen groot extra wereldfeit.
- **Falen:** lading kwijt? De karavaan vertrekt later, maar Salim regelt vervoer. Je komt altijd **begin september** aan.

### HQ09 - De Drie Lantaarns
- **Tijd/plek en voorwaarde:** september 1535; weg, K en W. `Verhaal.HQ = 8`.
- **Opdrachtgever/doel:** Mahrokh laat Hamani en Salim binnen, zolang Hamani helpt met een lagere waterstand. **Talora** meet juist waarom die daalt.
- **Metgezel:** Talora is eerst hoorbaar onder een dakgoot. Ze is niet verloren, gevangen of onder de indruk van Hamani. Na de meting mag hij zich aanmelden als vervanger voor haar koord.
- **Stappen:** 1) Krijg toegang van Mahrokh. 2) Ontstop met Talora een goot. 3) Vergelijk drie watermerken bij W. 4) Vraag wie de laatste metingen deed. 5) Talora vertelt over Nazdars koord en het kamp; kies wat je eerst doet.
- **Keuzes:** haar meetplan volgen (`Talora.Vertrouwen` +1) of zelf een snellere maar onzekere test doen; informatie met bewoners delen of alleen met haar.
- **Zonder geweld/krachten:** stappen kunnen met emmer, koord, trap, uitleg en een tweede persoon. Talora zegt direct dat Hamani **niet** in haar hoofd hoeft te kijken om iets te begrijpen. Hij zegt nog niets over zijn krachten.
- **Dieren, wapens, gevechten:** dr:Z04, dr:Z08, dr:V29 als sfeer; Talora's wp:B01 staat rustig aan de muur en wp:S08 is Hamani's staf. Geen gevecht.
- **Beloning/feiten:** kamer voor drie nachten en Talora's voorlopige kaart. `Verhaal.HQ = 9`.
- **Gevolgen:** 1535: K blijft open omdat de bewoners de goot herstellen. 2026: bij W staat haar vroegste meetmerk, eerst onder de naam van Yadgar.
- **Falen:** goot kapot? Hovsep en Mahrokh slepen water met emmers. Hamani krijgt minder kamerkorting; de quest gaat door.

### HQ10 - De gids die niet wachtte
- **Tijd/plek en voorwaarde:** september 1535; kloof, B, U en drie routes. `Verhaal.HQ = 9`.
- **Opdrachtgever/doel:** Talora mist gids Nazdar; Nazdar bereidt in het kamp al haar eigen ontsnapping voor.
- **Metgezel:** Talora leest het terrein en stelt twee routes voor. Ze kan afleiden met signalen of wp:B01, maar hoeft geen enkele stap te doen. Als Hamani alleen gaat, wacht zij bij U met Nazdars koord. Zij wordt niet gevangen.
- **Stappen:** 1) Kies voorbereiding: informatie van Zara, prijs van Ilyas of een route bij Mahrokh. 2) Observeer B. 3) Laat Nazdar via een knoop weten dat hulp er is. 4) Volg **haar** plan of stel het samen bij. 5) Breng wie mee wil naar K.
- **Keuzes:** **praten/betalen** (`Nazdar.Vrij = 1`), **sluipen** (`Nazdar.Vrij = 2`) of **vechten** (`Nazdar.Vrij = 3`). Wat uiteindelijk de doorslag geeft, bepaalt het feit. Nazdar kan na afloop zelf kiezen om te vertrekken.
- **Zonder geweld/krachten:** meerdere fysieke routes, betalen met werk of onderhandelen. Overnemen of influisteren is nooit nodig en geeft extra getuigenrisico. **Charme (optioneel): CH01**; Parviz kan haar doorzien.
- **Dieren, wapens, gevechten:** GV05; dr:Z11 en dr:Z22; wp:S06, wp:S08, wp:Z01, wp:Z03, wp:D05, wp:D06, wp:K09, wp:B01, wp:P03-P05, wp:W01-W03, wp:H01, wp:H03, wp:H05, wp:A06, wp:A12.
- **Beloning/feiten:** Nazdars kaart van de west- en oostroute. **Dit blijft:** één waarde voor `Nazdar.Vrij`. `Verhaal.HQ = 10`.
- **Gevolgen:** 1535: route-informatie en spanningen in B veranderen. 2026: Hana noemt welke route veilig bleef. Het feit geeft in HQ11 een andere, maar altijd speelbare opening.
- **Falen:** ontdekt? Trek terug, betaal een hogere prijs of volg Nazdars noodplan. Als iedereen mislukt, loopt zij 's nachts zelf naar U. Dan geldt `Nazdar.Vrij = 2` en krijg je een duidelijke vervolghint.

### HQ11 - De kist van Ester
- **Tijd/plek en voorwaarde:** 1535; B en K. `Verhaal.HQ = 10`.
- **Opdrachtgever/doel:** Ester zoekt de kist met papieren. Nazdar kent Ilyas' wachtwoorden; Ilyas zoekt loonbewijs.
- **Metgezel:** Talora vergelijkt oude rekeningen en herkent "de koperen hemelschijf". Ze laat onderhandelen graag aan Ester en Nazdar over.
- **Stappen:** 1) Vraag Ester, Parvin en Ilyas wat er misging. 2) Vind of open de kist met toestemming, waar dat kan. 3) Lees de loonafspraken. 4) Los eerst gevaar op en maak daarna afspraken. 5) Vraag wie de oude reparatie opschreef.
- **Keuzes:** **werk/herstel**: teruggave, bewijs en een proef als wachters (`Rovers.Ilyas = 1`); **overdracht**: laat bewoners beslissen (`Rovers.Ilyas = 2`); **vertrek**: laat de groep gaan zonder belofte (`Rovers.Ilyas = 3`). **Dit blijft.**
- **Zonder geweld/krachten:** met Esters brief, Parvins schuldbewijs en Nazdars getuigenis. Luisteren is geen bewijs in een gesprek; je mag iemand wel uitnodigen iets hardop te zeggen. **Charme (optioneel): CH02**. Daarna twijfelt Hamani of haar verhaal over haar naam tegen **hem** wel eerlijk was. Zonder CH02 hoort hij van Nazdar over de verschillende versies.
- **Dieren, wapens, gevechten:** GV06; dr:Z06, dr:Z08 en dr:Z11; wp:Z01, wp:Z03, wp:D05, wp:D06, wp:S01, wp:S06, wp:K07, wp:K09, wp:B01, wp:W03, wp:A06, wp:A07, wp:A11, wp:A12, wp:H01, wp:H02.
- **Beloning/feiten:** Esters vertrouwen, rekening voor de hemelschijf. Bij 1: `Shekaf.Weg` +1 (hooguit 10). Bij 3: -1 (minstens 1). `Verhaal.HQ = 11`.
- **Gevolgen:** 1535: werk, rechtspraak of verplaatste dreiging op de weg. 2026: kleine namenlijst van mensen met en zonder loon. Geen groep draagt voor altijd het label rover.
- **Falen:** kist beschadigd? Ester kent een deel uit haar hoofd. Weg bij B? Parvin of Nazdar laat een ander deel bij K zien. De weg wordt niet door één nederlaag afgesloten.

### HQ12 - Het oog in de rots
- **Tijd/plek en voorwaarde:** 1535; oostroute en G. `Verhaal.HQ = 11`.
- **Opdrachtgever/doel:** Banafsheh weet alleen dat Behruz "eerst in de rots zat en toen in het nut". Talora wil met hem de oude sterrenmerken controleren.
- **Metgezel:** meet mee aan het kijkgat en zegt waar ze haar hand legt. **R1 Vertrouwen:** ze toont haar **enige goede kaart** vóór zij iets van hem vraagt. Na de luipaard vertelt Hamani over al zijn krachten. **Zij stelt de grens.** Als hij eerst wil zwijgen, vraagt ze bij het gat in haar aantekeningen om eerlijkheid; hij vertelt het dan alsnog.
- **Stappen:** 1) Ga via een van twee routes naar G. 2) Wacht op een veilig moment bij de luipaard en haar jongen. 3) Vergelijk **drie echte sterposities** met Behruz' strepen; er komt geen lichtstraal door het gat. 4) Lees de droge notitie. 5) Voer het gesprek over krachten en toestemming. **Dit blijft.**
- **Keuzes:** zelf rekenen of Talora/Yusof laten rekenen; de luipaard weglokken, wachten of via de westkant gaan. Bij haar grens kun je alleen **ja, duidelijk** of een vraag stellen voor je ja zegt. De grens zelf is geen keuze voor de speler.
- **Zonder geweld/krachten:** stilte, geduld, geluid op afstand, schuilplek. Een rekenfout wordt rustig verbeterd en is geen val. Het kijkgat is geen gevaarlijke machine. Respecteer menselijke resten.
- **Dieren, wapens, gevechten:** GV07; dr:Z22, dr:Z27, dr:Z36, dr:R11 en dr:I24; Talora heeft wp:B01 en wp:P07 alleen als signaal. Hamani heeft wp:S08. Vecht niet met de jongen.
- **Beloning/feiten:** Talora maakt ruimte in haar werkboek voor **haar** vragen aan Hamani. `Talora.Grens = 1`. `Verhaal.HQ = 12`.
- **Gevolgen:** 1535: de strepen blijven zitten en zijn opgetekend als meetgegevens. 2026: op een bord staat dat ze van een sterrenkundige waren, niet van een schatkaart.
- **Falen:** luipaard blokkeert de route? Ga terug, gebruik de westelijke omweg of wacht tot dageraad. Puzzel fout? Talora geeft haar werkwijze en later ook het antwoord. Het gesprek gaat door.

### HQ13 - Het ding aan de spijker
- **Tijd/plek en voorwaarde:** 1535; [NIEUW] klein afdak van de waterverdeler naast W, werkplaats in K. `Verhaal.HQ = 12`.
- **Opdrachtgever/doel:** Yadgar laat zien dat het astrolabium bij de nachtelijke veldbeurten hoort. Banafsheh wil dat het vak overleeft voordat zij het uitleent.
- **Metgezel:** Talora heeft er jaren naast gewerkt, maar dacht dat zo'n krom ding alleen een oud meetinstrument was. Als zij Yadgar met een vriendelijke leugen had kunnen overtuigen, vertelt ze hem toch eerlijk over de kist van Ester en de oude rekening. Ze vraagt om bewijs voor Hamani's kracht. Na de eerste terugdraai laat ze hem uitleggen wat verdwenen is en begint het **draaiboek**.
- **Stappen:** 1) Vraag hoe het werk gebeurt; pak het instrument niet van de muur. 2) Vervang het bij bewoners. 3) Voer een nachttest zonder astrolabium uit. 4) Krijg het **op leenbasis**. 5) Oefen met maximaal ~8 s terugdraaien. 6) Spreek met Talora over eerlijkheid. **Dit blijft.**
- **Keuzes:** **koperen meetinstrument** van Rostam en Sirvard (`Astrolabium.Vervanging = 1`) of **sterrentabel plus waterkom** van Yusof en Yadgar (`Astrolabium.Vervanging = 2`). Banafsheh beloven dat je het verhaal terugbrengt (`Banafsheh.Belofte = 1`); zo niet, dan leent zij het alleen tot haar onafhankelijke getuige akkoord is.
- **Zonder geweld/krachten:** de vervanging en nachttest werken zonder. **Uitleg van terugdraaien:** veilige oefening, met lees- en kijkstand.
- **Dieren, wapens, gevechten:** dr:V24, dr:Z38 als sfeer. Geen gevecht.
- **Beloning/feiten:** **`Astrolabium.Houder = 1`** en `Banafsheh.Belofte = 1`. Eerlijk zijn zet `Talora.Draaiboek = 1` en geeft `Talora.Vertrouwen` +1. Verzwijg je iets in de oefening, dan zakt haar vertrouwen met 1; daarna krijg je een herstelkans. De afspraak volgt alsnog. `Verhaal.HQ = 13`.
- **Gevolgen:** 1535: waterbeurten gaan door en het gekozen vak krijgt leerlingen. 2026: een koperen werkplaats of handgeschreven tabel bij W. Het oorspronkelijke instrument blijft, zoals in het familieverhaal, vanaf eind 1535 spoorloos.
- **Falen:** de nachttest mislukt? Maryam en Yadgar doen een eerlijke inhaalbeurt. Banafsheh laat nog een makersoptie doen. Geen mensen verliezen hun water door jouw fout.

### HQ14 - Wie het water toekomt
- **Tijd/plek en voorwaarde:** 1535; K. Voor het schachtonderzoek is er een kleine plek **[NIEUW]** buiten de 500 m-kaart ❓. Als die ontbreekt, vertelt Yadgar bij K wat er is gemeten. `Verhaal.HQ = 13`.
- **Opdrachtgever/doel:** Maryam en de qanatploeg willen een akte. Mirza Taleb wil hun geld lenen of nemen voor een garnizoen zonder loon.
- **Metgezel:** Talora geeft haar kaart als bewijs. Zij kiest zelf of ze haar meetfout vertelt (zie §1). Daarna kiest **Hasan** of hij daar iets over wil zeggen. Hamani kan haar geheim niet als drukmiddel gebruiken. **R2 Conflict:** ze maken ruzie over Sohrab, jaloezie en overnemen. Ze spreken af charme en overnames altijd te melden. Het gesprek komt er **ook als niemand is bespeeld of overgenomen**.
- **Stappen:** 1) Onderzoek schacht/kaart en hoor Maryam, Daryush, Hasan, Yusof, Yadgar en Abdolkarim. 2) Is er minder dan 20 fels in de waqf-kas? Regel dan eerst betaalde buurthulp. 3) Bescherm de kist met papieren. 4) Hoor Taleb en Toghan. 5) Houd een open bijeenkomst en bevestig één uitkomst. **Dit blijft.**
- **Keuzes:** zie de tabel hieronder. Daarnaast kan Toghan de echte akte steunen (`Toghan.Kant = 1`), neutraal blijven (`Toghan.Kant = 2`) of na een duel vertrekken (`Toghan.Kant = 3`).

| Akte | Besluit | Extra voorwaarde / gevolg in 1535 |
|---:|---|---|
| **3** | Qanat herstellen; akte met getuigen en **twee kopieën**. Abdolkarim bewaart één kopie en Ester de andere | 20 fels waqf-kas; Water +2. Yusof of Ester maakt de tweede kopie |
| **2** | Qanat herstellen, maar geen kopie bewaard | 20 fels waqf-kas; Water +2 |
| **1** | **Lening** aan wachters met toestemming van beheerder, akte en betrokken bewoners | Waqf-kas -20 en Tolkas +20. De lening moet later worden terugbetaald |
| **0** | Akte vervalst of weggehaald | Waqf-kas -20, Weg -1, Hamani krijgt 8 fels; Talora geeft hem duidelijk tegengas |

- **Zonder geweld/krachten:** vergelijk vormen en data, laat getuigen spreken, regel geld en bescherm de papieren door mensen te spreiden. Luisteren levert nooit rechtsgeldig bewijs op. **Charme (optioneel): CH03** bij Sohrab (`Charme.Sohrab = 1` als het werkt) en **CH04** bij Toghan (werkt nooit).
- **Dieren, wapens, gevechten:** GV08 (nacht bij de schrijfkist) en GV09 (Toghan); dr:Z05; wp:Z01, wp:S01, wp:S06, wp:D05, wp:K06, wp:H01, wp:H05, wp:A07, wp:A11, wp:A12. Toghans Naslaglans gebruikt wp:S01 en is een uniek fantasyvoorwerp. Geen beloning.
- **Beloning/feiten:** toegang tot het gesprek over water. Luister je vóór de bijeenkomst naar Talora's voorbereiding, dan `Talora.Vertrouwen` +1. Daarna vertelt ze haar fout openbaar (`Talora.Getuigenis = 1`) of later (`Talora.Getuigenis = 2` in HQ21). Zet één `Shekaf.Akte`-waarde en voer de economische gevolgen één keer uit. `Verhaal.HQ = 14`.
- **Gevolgen:** 2026: **3** = levende oase, bewoners hebben bewijs, verdeling blijft lastig; **2** = nog wat water, ruzie en zoektocht naar bewijs; **1** = beter bewaarde karavanserai, droge qanat en gezamenlijk onderzoek; **0** = de akte duikt op bij smokkelaars en geeft een spoor voor teruggave. Elke uitkomst kan later herstellen. **Geen enkele keuze verandert de zeven waterdeuren.**
- **Falen:** kist kwijt in GV08? Yusof brengt een werkversie en Ester zijn getuigenis; kies opnieuw wat deze waard is. Eindig je zonder besluit, dan dringt Abdolkarim aan op 2. Ook met te weinig geld is er hulp en loopt de quest niet vast.

### HQ15 - De drie stromen
- **Tijd/plek en voorwaarde:** begin oktober 1535; S, **[NIEUW]** kleine oude bak onder S, daarna K. `Verhaal.HQ = 14`.
- **Opdrachtgever/doel:** Yadgar vraagt waarom drie stromen samen slaan. Hamani wil met het astrolabium het anker naar 2026 openen.
- **Metgezel:** Talora bestudeert de loop, markeert keuzes en leidt haar eigen schuif. Na de ontmoeting kiest ze of ze meegaat. Ze stelt de **handregel** voor en bewijst hem met een gewoon stuk touw. **Ze zegt zelf ja.**
- **Stappen:** 1) Lees Yadgars drie waterstanden. 2) Ga veilig de bak in; kruipen of zwemmen is niet nodig. 3) Laat de drie stromen rustig lopen zonder K's drinkwater te gebruiken. 4) Keer terug naar K. 5) Vraag of Talora meegaat. 6) Gebruik het astrolabium bij de poort en steek samen over.
- **Keuzes:** in welke volgorde schuiven en of Yadgar of Talora een eindstand instelt. Vraag eerst om een oefening met de handregel; maak nooit een verborgen oversteek. De quest gaat door als Talora eerst meer tijd vraagt; dan blijft ze die avond in K en steekt jullie de volgende ochtend samen over.
- **Zonder geweld/krachten:** drie gewone schuiven met geluid en zichtbare waterstand. Duwen maakt een schuif lichter. Geen kwelling, slangen of val.
- **Dieren, wapens, gevechten:** GV10; breukwezen **Stroomnaad** (dr:F03), dr:Z36, dr:I26 en dr:R16 als rustige aanwijzing. Geen wapengevecht.
- **Beloning/feiten:** een veilig anker bij K en een notitie van Yadgar: "Dit zijn mijn cijfers, ook de foute." `Verhaal.HQ = 15`.
- **Gevolgen:** 1535: K blijft drinkbaar; de Stroomnaad valt uiteen en laat een meetbaar spoor na. 2026: bij K ligt het anker, en er ontstaat een naadpad tussen Hattem en Shekaf.
- **Falen:** waterstand onhandig? Yadgar zet de schuiven terug naar het begin. Het anker mislukt bij twijfel of schade en wacht tot iedereen gereed is.

### HQ16 - Dezelfde poort
- **Tijd/plek en voorwaarde:** oktober 2026; K, W en N. `Verhaal.HQ = 15`.
- **Opdrachtgever/doel:** Sepideh en Omid willen weten waarom de sensor bij W na jaren weer waarden geeft. Ruben komt om station Zuid te herstellen.
- **Metgezel:** Talora bekijkt eerst waterleiding en kaart en vraagt naar benedenstroomse gebruikers. Ze onderzoekt zelf de satellietkaart. Na het ongeluk schrijft ze alleen op wat Hamani haar eerlijk vertelt.
- **Stappen:** 1) Wen aan 2026 zonder grapstereotypen. 2) Zie wat `Shekaf.Akte` nu heeft veranderd. 3) Ontmoet Sepideh, Omid, Hana en Ruben. 4) Houd een geplande steiger veilig. 5) Als die toch breekt, red Omid zonder terugdraaien **of** draai het moment terug. 6) Rubens apparaten zien altijd een schommeling van de kracht. Wat hij precies begrijpt, ontstaat in het gesprek.
- **Keuzes:** help eerst Omid of de steiger (allebei zijn te redden); wel of niet terugdraaien; eerlijk uitleggen of nog zwijgen. **R3 Gevoel:** Hamani kan zijn gevoel uitspreken (`Talora.Interesse = 1`) **of** voor vriendschap kiezen. Talora vraagt tijd en hoeft nog niet te antwoorden. **Dit blijft.**
- **Zonder geweld/krachten:** Omid is te redden met een plank, waarschuwing en ladder. Ook dan laat het astrolabium bij een dreigende val een uitslag in Rubens metingen achter. Dit nare moment vraagt dus geen echte schade.
- **Dieren, wapens, gevechten:** dr:Z02, dr:Z03, dr:V28 en dr:V29 als sfeer; geen gevecht of wapens.
- **Beloning/feiten:** toegang tot Sepidehs meetdagboek en Hana's routekaart. Zag iemand de terugdraaikracht? Vul passend `Getuige.Online2026` aan. `Verhaal.HQ = 16`.
- **Gevolgen:** 1535: ongewijzigd tijdens dit bezoek. 2026: de aktevariant is zichtbaar; Ruben weet dat een tijdssprong van seconden kan.
- **Falen:** stort de steiger in? Dan wordt niemand gedood. Omid krijgt hulp en is later minder mobiel. Ruben ziet de meting en helpt. Je gaat verder met meer uitleg.

### HQ17 - Vier opnames
- **Tijd/plek en voorwaarde:** oktober 2026; B, kloof en U. `Verhaal.HQ = 16`.
- **Opdrachtgever/doel:** Sepideh vond delen van Lalehs dataopslag. Ruben helpt ze technisch te herstellen, maar houdt één deel verborgen.
- **Metgezel:** Talora vergelijkt echo's en landschapspunten en leest randnotities hardop voor. Vraag haar eerst wat ze van een riskante meting denkt. Zij helpt beslissen, zonder steeds Hamani's plan te keuren.
- **Stappen:** 1) Sepideh wijst vier veilige meetkastjes aan. 2) Vind opname 1 en 2. 3) Overleef of omzeil de Meetvliegen. 4) Hoor **een geknipte** derde melding en opname 4 met een ander soort stilte. 5) Vraag Ruben wat hij weet en vraag Talora wat zij anders hoort.
- **Keuzes:** welke opname eerst; Ruben direct aanspreken of eerst bewijs verzamelen. Luister je vóór de meting naar Talora's plan, dan stijgt haar vertrouwen met 1. Liegen maakt het lager, maar kan later worden hersteld.
- **Zonder geweld/krachten:** stil staan, kabels volgen, machines met Sepideh uitzetten. Talora's pijlen zijn niet nodig om kastjes te bereiken. Geen telefoon om een opname te openen zonder Hamani's vertaalkracht.
- **Dieren, wapens, gevechten:** GV11; Meetvliegen (dr:F12), gewone vliegen dr:I13 als sfeer. Talora heeft **geen** open wapen in 2026.
- **Beloning/feiten:** vier opnames, waarbij nummer 3 nog niet compleet is: `Laleh.Opnames = 4`. Samen een foute meting met Ruben herstellen geeft `Ruben.Band` +1. `Verhaal.HQ = 17`.
- **Gevolgen:** 2026: Sepideh en Laleh krijgen meer erkenning; Ruben zegt dat hij "zich bij één stuk iets niet herinnert". 1535: pas na terugkeer kan Talora haar eigen aantekeningen vergelijken.
- **Falen:** kastje kapot? Sepideh heeft een back-up op papier of kaart en het gesprek klinkt later. Een gemiste Meetvliegenroute geeft een langere veilige route, geen verloren opname.

### HQ18 - De derde tijd
- **Tijd/plek en voorwaarde:** oktober 2026; **[NIEUW]** afgesloten machinekamer onder B. `Verhaal.HQ = 17`.
- **Opdrachtgever/doel:** Sepideh wil het station veiligstellen. Ruben wil de laatste meetdata. Hamani moet de verbinding rustig maken.
- **Metgezel:** Talora berekent wanneer elk van de drie ringen veilig is. In de herrie kan zij **aanbieden** dat Hamani één kort signaal bij haar beluistert. Zij tikt twee keer als het voorbij is. Wijs je het af, dan communiceren jullie met het gewone koord. Ook zo lukt alles.
- **Stappen:** 1) Schakel kamerlucht veilig in. 2) Meet de drie fasen. 3) Breng ze in gelijk ritme. 4) Ruben houdt een overbelaste schakel net lang genoeg vast om Hamani te redden. 5) Lees samen de meetuitkomst. Ruben herkent een weg naar jaren.
- **Keuzes:** **haar aanbod toestaan** (`Talora.Luisteren = 1`) of **bedanken en weigeren** (`Talora.Luisteren = 2`); rekenwerk aan Sepideh of Ruben geven. Beide keuzes laten alle vier de personages meehelpen. **Dit gesprek blijft.**
- **Zonder geweld/krachten:** ritme, lampen en schakelaars zijn zichtbaar en hoorbaar. De Drietorsie hoeft niet gedood te worden. Niemand krijgt een krachtbesturing.
- **Dieren, wapens, gevechten:** GV12; breukwachter **Drietorsie** (dr:F14), geen echt dier. Geen wapen nodig.
- **Beloning/feiten:** volledige stationmeting. Ruben redde iemand: `Ruben.Band` +1. `Verhaal.HQ = 18`.
- **Gevolgen:** 2026: station Zuid stopt met gevaarlijke pieken; Ruben heeft zijn berekening. 1535: overloop bij B wordt tijdelijk kleiner.
- **Falen:** Drietorsie raakt onrustig? Alle betrokkenen trekken zich terug. Sepideh schakelt naar een langere manuele volgorde. Niemand wordt opgegeten of gedwongen.

### HQ19 - Het lege foedraal
- **Tijd/plek en voorwaarde:** eind oktober 2026; onderzoekskamp B en K. `Verhaal.HQ = 18`.
- **Opdrachtgever/doel:** Ruben vraagt om het astrolabium voor **één testmeting** voor hij opruimt.
- **Metgezel:** **Afwezig tijdens het gesprek en de diefstal.** Zij controleert met Sepideh of het dorp dezelfde kaart krijgt als het lab. Ruben bood haar die nacht, op weg naar buiten, een studieplek en haar naam op een kaart aan als ze twee dagen zou zwijgen. **Ze weigerde en vertelt het meteen aan Hamani.** Haar kaartkopie blijkt nog te kloppen. Ze is nooit gevangen of in gevaar gebracht om Hamani te lokken.
- **Stappen:** 1) Beslis of je het instrument tijdelijk geeft of weigert. 2) Neem de rest van de avond op. 3) Ruben steelt het (meteen of via een lege kofferwissel). 4) Je vindt foedraal, brief en een spoor van een transport. 5) Praat met Talora; zij laat zien dat ze uit zichzelf Lalehs Perzische kanttekeningen kopieerde.
- **Keuzes:** **geven** (`Astrolabium.Gegeven = 1`) of **weigeren** (`Astrolabium.Gegeven = 2`): de diefstal en het verhaal gaan door, maar zijn brief, jullie gesprek en HQ23 veranderen. Als Talora later vraagt hoe hij aan het instrument kwam, kun je eerlijk zijn, zwijgen of liegen. Liegen geeft -1 vertrouwen. **Dit blijft.**
- **Zonder geweld/krachten:** gesprek en zoeken zijn genoeg. Met luisteren merk je dat Ruben telt, maar je kunt zijn volledige plan niet uit hem halen. Influisteren lukt niet tegen dit plan in. **Charme (optioneel, na haar terugkeer): CH05** bij Koen om GV13 te vermijden.
- **Dieren, wapens, gevechten:** GV13 is een vermijdbare sluip-/vluchtontmoeting met beveiligers. Geen gevecht tegen Ruben.
- **Beloning/feiten:** een kopie van haar handschrift. `Astrolabium.Houder = 2`. Bij geven wordt haar aanbeveling om altijd een kopie te bewaren later persoonlijk. Bij weigeren zegt zij dat je je aan je woord hield, ook al werd het toch gestolen. `Verhaal.HQ = 19`.
- **Gevolgen:** 2026: transport naar het depot van Maud, daarna naar het Veerhuis. 1535: geen directe verandering; zonder instrument kan niemand terugdraaien.
- **Falen:** GV13 laat je altijd ontsnappen via Omid, Hana of een achteruitgang. Een gemiste brief komt via Tijn of Sepideh. Niemand hoeft Ruben neer te slaan.

### HQ20 - Zonder herkomst
- **Tijd/plek en voorwaarde:** begin november 2026; weg, K en **[NIEUW]** klein depot buiten de kaartrand. `Verhaal.HQ = 19`.
- **Opdrachtgever/doel:** Talora en Sepideh willen bewijs en een veilige kopie. Hamani volgt de kist om het astrolabium te vinden.
- **Metgezel:** Talora leest de aantekeningen, zorgt voor veilige kopieën en geeft mensen de tijd om ze te lezen. Zij onderhandelt ook als Hamani haar dat laat doen.
- **Stappen:** 1) Spreek Tijn en volg zijn echte leveringen; hij is niet kwaadaardig. 2) Vergelijk vitrines en aktes. 3) Bereik Maud op basis van bewijs, met bluf of via een medewerker. 4) Vind het volledige bestand van de derde melding. 5) Leg opname, Talora's kopie en meetgegevens naast elkaar. Het resultaat: de sluitinstructies.
- **Keuzes:** **samenwerking** met concrete teruggave (`Smokkel.Maud = 1`), **melden** bij bevoegde mensen (`Smokkel.Maud = 2`) of **ontsnapping** met alleen een kopie (`Smokkel.Maud = 3`). Niemand koopt of houdt gestolen erfgoed.
- **Zonder geweld/krachten:** papieren, museum-/erfgoedcontact, medewerker en discrete uitweg. **Charme (optioneel): CH06** bij Felix; Maud doorziet het spel. Duwen is niet nodig. Een overname is hier uit voorzorg niet beschikbaar: er zijn camera's, veel ruis en iedereen heeft een eigen gesprek nodig.
- **Dieren, wapens, gevechten:** GV14; geen diergevecht of wapens. Historische wapens staan alleen als opgenomen museumstukken of replica's in beeld; niet stelen.
- **Beloning/feiten:** `Ruben.Waarschuwing = 1` en **`Laleh.Handleiding = 1`**. `Verhaal.HQ = 20`.
- **Gevolgen:** 2026: bij een open zaak kan Noor meer handelswaar met een herkomst checken. 1535: akte-uitkomst helpt te begrijpen waar een kopie ontbreekt, maar verandert niets automatisch. Het astrolabium blijkt al naar Hattem te zijn verplaatst.
- **Falen:** Maud vlucht? Er ligt een kopie bij Sepideh, in een pakket van Tijn of bij Noor. Daarom zijn de laatste instructies altijd te vinden.

### HQ21 - Twee borden
- **Tijd/plek en voorwaarde:** 2026; Shokufehs keuken en Hattem. `Verhaal.HQ = 20`.
- **Opdrachtgever/doel:** Shokufeh vraagt waarom haar dochter stierf. Ineke vraagt het hele team wat er met de gegevens moet gebeuren.
- **Metgezel:** Talora krijgt in de keuken een eigen plek en luistert naar Shokufeh zonder een vervangdochter te worden. Ze bespreekt eventueel haar fout, en hoe zij naar Hamani kijkt. **Haar gesprek kan nooit terug.**
- **Stappen:** 1) Kies of je Shokufeh alles vertelt. 2) Laat haar kiezen wat ze nu wil weten. 3) Vraag Ineke wat openbaar kan of moet. 4) Talora vertelt als dat nog nodig is haar fout (`Talora.Getuigenis = 2`). 5) **R4:** Talora en Hamani vertellen elkaar wat ze willen. Bij wederzijds ja volgen een liefdesverklaring, een eerste kus en een fade-out. Anders kiezen ze voor vriendschap. 6) Bekijk samen de instructies.
- **Keuzes:** **Shokufeh alles vertellen** (`Shokufeh.Waarheid = 1`) of **zwijgen** (`Shokufeh.Waarheid = 2`). Bewijs **direct via Ineke** (`Bewijs.Openbaar = 1`), **via Shokufeh** (`Bewijs.Openbaar = 2`) of **achtergehouden door Hamani** (`Bewijs.Openbaar = 3`). Hamani en Talora volgen de regels uit §1. Hij kan zijn overname opbiechten (`Overname.Bekend = 1`). Een eerlijk gesprek over een fout kan haar vertrouwen met 1 herstellen. **Dit blijft.**
- **Zonder geweld/krachten:** volledig. Romantiek vraagt geen actie, gift of statistiek en geeft hetzelfde aantal spelbeloningen als vriendschap. De zin "nee" krijgt geen boze straf.
- **Dieren, wapens, gevechten:** geen.
- **Beloning/feiten:** Shokufeh geeft Talora een boek met handgeschreven aantekeningen en Hamani een ovenschaal. Het kan ook een briefje worden als hij weinig deelt. **`Talora.Band = 2`** bij wederzijdse liefde (nooit via charme of terugdraaien), anders **`Talora.Band = 1`** voor vriendschap, of **`Talora.Band = 0`** als het vertrouwen 0 is. `Verhaal.HQ = 21`.
- **Gevolgen:** 2026: onderzoek, rechtszaak of intern vervolg, afhankelijk van bewijs. 1535: geen instant verandering; jullie nemen alleen mee wat jullie opgeschreven of beleefd hebben.
- **Falen:** Shokufeh stuurt je weg? Ineke helpt haar opnieuw contact te leggen. De juiste instructies blijven mogelijk. Talora gaat nooit tegen haar zin mee naar Hattem; zij kiest deze tocht zelf.

### HQ22 - Het natte land
- **Tijd/plek en voorwaarde:** november 1535 en 2026; Hattem, school ❓, dijk, K en W. `Verhaal.HQ = 21`.
- **Opdrachtgever/doel:** in beide tijden lekken dijken en waterplekken. Evert en Wil in Hattem en Yadgar en Sepideh in Shekaf zetten hun eigen teams klaar.
- **Metgezel:** Talora regelt waar mensen eerst naartoe gaan. Zij kiest voor een spoor of opleiding in 2026, alleen als ze die met ZQ19 zelf mogelijk heeft gemaakt; anders kiest ze voor Shekaf. Haar keuze hangt niet af van Hamani. **R5 Eigen leven:** hij mag verdrietig zijn, maar haar niet ompraten.
- **Stappen:** 1) Ontmoet de bestaande hulpgroepen. 2) Kies in beide regio's of je helpt om een steunpunt veilig te maken. 3) Verplaats mensen en verbind ze met voorraad. 4) Breng Banafsheh het volledige verhaal, of laat Yusof het voor haar optekenen. 5) Kijk of de extra hulp klaar is. 6) Open een veilige weg naar het Veerhuis.
- **Keuzes:** **Hattem helpen voorbereiden** (`Steunpunt.Hattem = 1`) of overlaten (`Steunpunt.Hattem = 0`). Hetzelfde voor **Shekaf** (`Steunpunt.Shekaf = 1` of `Steunpunt.Shekaf = 0`). Als het nodig is, kunnen de andere bewoners dit zonder grote quest overnemen. Banafshehs belofte nakomen (`Banafsheh.Belofte = 2`) of later sturen (blijft 1). Talora zegt **1535** of **2026**: `Talora.Thuis = 1` of `Talora.Thuis = 2`.
- **Zonder geweld/krachten:** zandzakken, schuiven, signaallampen, lokale kennis en wachten bieden voldoende steun. Een overname is niet nodig en brengt extra gevolgen.
- **Dieren, wapens, gevechten:** GV15 tegen drie Braamlopers (dr:F08) als groeiende begroeiing uit de breuk; dr:Z01, dr:Z04 en dr:V22 in de buurt als aparte groepen. wp:S08 en gereedschap; breek de gezamenlijke wortel, niet elk lichaam.
- **Beloning/feiten:** Talora geeft Hamani een kopie van haar waarnemingen, **niet haar eigen werkboek**. Verder route, gereedschap en plannen voor een langere sluiting. `Verhaal.HQ = 22`.
- **Gevolgen:** 1535 en 2026: afhankelijk van bestaande keuzes zijn de ploegen anders samengesteld, maar ze lossen het zelf op. Einde 2 is alleen beschikbaar als beide steunpunten klaar zijn; mogelijke opties worden eerlijk getoond.
- **Falen:** steunpunt niet klaar? De basisploeg kan mensen nog steeds veilig evacueren. Vóór je naar HQ23 gaat, mag je teruggaan om het ontbrekende steunpunt alsnog te helpen. Elk einde waarvoor je geen steunpunt nodig hebt, blijft open.

### HQ23 - Twee oevers
- **Tijd/plek en voorwaarde:** 12 november 2026; Veerhuis bij Hattem, veerstoep als anker. `Verhaal.HQ = 22`.
- **Opdrachtgever/doel:** stop Ruben vóór zijn venster een vaste knoop kapotmaakt en vraag Laleh wat zij wil.
- **Metgezel:** Talora staat bij de lijnen, meet twee waterstanden en spreekt Ruben zelf aan. **R6:** zij geeft haar mening over het einde als Hamani die vraagt, maar wil niet de reden voor zijn keuze zijn. Bij Ruben gebruikt ze geen charme. Zij helpt eerst mensen veilig te houden en kan **niet** het loslaten voor Hamani doen. Als hij voor einde 4 kiest, trekt zij haar hand van de lijnen. Daarna gaat ze waarschuwen. Ze raakt niet gewond om het drama te vergroten.
- **Stappen:** 1) Maak beide lijnen veilig. 2) Praat met Ruben; bewijs, vriendschap en Shokufehs waarheid kunnen helpen. 3) Overleef zijn sluitroute en open het venster. 4) Luister naar Laleh: zij kiest om door te tellen, ook als zij heel boos of bang is. 5) Kies wat je met Ruben doet. 6) Kies een einde met een duidelijke bevestiging. 7) Neem waar nodig afscheid.
- **Keuzes:**
  - **Einde 1:** laat Laleh haar 41 tellen afmaken en laat daarna zelf los (`Einde.Keuze = 1`).
  - **Einde 2:** als beide steunpunten en de handleiding er zijn: laat Laleh afmaken, houd een jaar beperkt vast en laat stap voor stap los (`Einde.Keuze = 2`).
  - **Einde 3:** laat Laleh afmaken, stop Ruben, maar houd je eigen kant vast (`Einde.Keuze = 3`).
  - **Einde 4:** wijk **na twee waarschuwingen** opzij en laat Ruben vóór tel 41 haar hendel losmaken (`Einde.Keuze = 4`). Hamani en Ruben trekken Laleh **niet** naar zich toe. Ze kiest zelf om hulp te gaan bieden.
- **Ruben:** vraag hem om te stoppen en luister. Aanvaard zijn keuze: getuigen (`Ruben.Lot = 1`) of zwijgen (`Ruben.Lot = 2`). Een overname of brute sluiting zonder gesprek zorgt voor `Ruben.Lot = 3`. Bij einde 4 is het altijd `Ruben.Lot = 4`.
- **Zonder geweld/krachten:** schakelaars veilig zetten, mensen aanspreken, bewijs, tijd geven. **Terugdraaien is niet beschikbaar.** De gevonden aanwijzingen en het gesprek zijn belangrijker dan een aanval.
- **Dieren, wapens, gevechten:** GV16; geen dieren of wapens nodig. Beide lijnen zijn zichtbaar, en er is een rustige spelstand.
- **Beloning/feiten:** een geloofwaardige afloop op basis van jouw keuzes. `Astrolabium.Houder = 3`; daarna één `Einde.Keuze` en één `Ruben.Lot`. `Verhaal.HQ = 23`.
- **Gevolgen:** zie §11 in de verhaallijn. De breuk veroorzaakt niet plots een bevroren wereld. Elk einde verandert **beide tijden**.
- **Falen:** hapert Hamani of trekt Ruben het venster zelf te ver open? Je komt terug bij het laatste lijnpunt; keuzes daarvoor blijven. Eindigt een gesprek zonder oplossing, dan is zwijgen plus bewijs genoeg voor `Ruben.Lot = 2` en gaan beide eindes door. Je kunt nooit per ongeluk einde 4 starten.

### HQ24 - Wat blijft
- **Tijd/plek en voorwaarde:** direct daarna, of bij einde 2 één jaar later; Hattem 1535/2026 en Shekaf 1535/2026. `Verhaal.HQ = 23`.
- **Opdrachtgever/doel:** afronden wat echt is veranderd, zonder een nieuwe vijand.
- **Metgezel:** haar afloop volgt `Talora.Thuis`, `Talora.Band` en het gekozen einde (zie §11 in de verhaallijn). Bij einde 1 en 2 gaan ze samen verder of nemen ze afscheid. In einde 3 maakt zij het uit en in einde 4 is de relatie voorbij. Intieme momenten hebben een fade-out. **Deze wordt altijd getoond of verteld**, ook als ze elders is.
- **Stappen:** bij eindes 1 en 2: zeg in een veilige scène vaarwel, kies na de laatste opening `Einde.Thuis = 1` of `Einde.Thuis = 2` en loop door twee korte plekken. Bij 3 en 4: kom aan bij hulp- of meetposten met `Einde.Thuis = 0`. Bekijk getuigen, schuur, akte, Shokufehs bewijs en Talora's kaart.
- **Keuzes:** 1535 of 2026 in einde 1/2. In 3 en 4 zijn er geen "veilige" woonkeuzes. Je kunt nog één respectvolle boodschap kiezen zonder Laleh opnieuw te laten beslissen.
- **Zonder geweld/krachten:** lopen en praten. Na einde 1 of de laatste dag van 2 zijn er **geen krachten of verstaanhulp**. Geleerde woorden zijn genoeg voor kleine zinnen.
- **Dieren, wapens, gevechten:** alleen rustige sfeerdieren en museumstukken. Geen gevecht.
- **Beloning/feiten:** slotnotitie met drie echte gevolgen, geen "perfect"-stempel. `Verhaal.HQ = 24`.
- **Gevolgen:** elke uitkomst laat verlies, hulp en een gevolg voor een ander zien, in 1535 en 2026. Geen einde keert Lalehs keuze zomaar om.
- **Falen:** er kan niets misgaan. Na afsluiten mag je naar een gemarkeerd speelpunt vóór HQ23 terugkeren om een ander einde te zien. Dat is een keuze voor de speler, niet een geheime tijdreis in het verhaal.

## 4. Overzicht van de zijquests

| ID | Naam | Tijd / plek | Vroegst na | Fase | Uitkomsten |
|---|---|---|---|---|---|
| ZQ01 | De lichte munt | 1535, K/bazaarplek ❓ | HQ13 | Later | 1 hersteld, 2 groep betaalt, 3 openbaar gemaakt |
| ZQ02 | Twintig tellen te lang | 1535, W | HQ13 | Later | 1 samen inhalen, 2 alleen nu gelijk, 3 publiek melden |
| ZQ03 | Muziek achter drie deuren | 1535, huisset/K | HQ13 | Optioneel | 1 veilig ritme, 2 stoppen zonder straf, 3 angst leidt tot klacht |
| ZQ04 | De verkeerde maat | 1535, K/bazaarplek ❓ | HQ13 | Optioneel | 1 één stadsman, 2 twee eerlijk genoemd, 3 rechter kiest |
| ZQ05 | Brood voor de weg | 1535, K/N | HQ11 | Later | 1 delen, 2 nomaden ruilen, 3 groep wacht |
| ZQ06 | De stille schacht | 1535, [NIEUW] schachtplek | HQ14 | Later | 1 sluiten, 2 verstevigen, 3 omleiden |
| ZQ07 | Het laatste loon | 1535, weg/K | HQ11 | Later | 1 terugwerken, 2 getuigenis, 3 verzoening met later herstel |
| ZQ08 | De appel die niet viel | 1535, K/[NIEUW] boogplek ❓ | HQ13 | Optioneel | 1 maker herstelt, 2 schutter spreekt, 3 spel stopt |
| ZQ09 | Twee kopieën | 1535 + 2026, K/archief | HQ16 | Later | 1 ontbrekende zin, 2 lening/recht, 3 herkomst teruggevonden |
| ZQ10 | Te mooi voor de catalogus | 2026, K/museumhoek | HQ16 | Optioneel | 1 terugvragen, 2 onderzoeken, 3 verhaal in reparatiecursus |
| ZQ11 | De gelezen regel | 1535, Hattem, school ❓ | HQ06 | Later | 1 voorlezen, 2 schrijven, 3 nog tijd nemen |
| ZQ12 | De klok die niet had geluid | 1535, kerkplein/dijk | HQ05 | Optioneel | 1 gerust, 2 bericht, 3 eerlijke onzekerheid |
| ZQ13 | Zestien seconden Hamani | 2026, Hattem | HQ03 | Optioneel | 1 privé, 2 eigen uitleg, 3 archief met toestemming |
| ZQ14 | Het gat in de middag | 1535, Hattem of K | HQ06 + één extra overname | Optioneel | 1 bekend, 2 afstand, 3 later teruggekomen |
| ZQ15 | Drie wolven, één kudde | 1535, N | HQ10 | Later | 1 weggelokt, 2 ander pad, 3 kudde verplaatst |
| ZQ16 | Sporen die niemand verkoopt | 2026, kloof/N | HQ17 | Optioneel | 1 pad dicht, 2 publiek geïnformeerd, 3 route aangepast |
| ZQ17 | Wat hij dacht te horen | 1535, K | HQ14 | Later | 1 openbaar herstel, 2 werkbewijs en afstand, 3 nog geen gesprek |
| ZQ18 | De kaart onder de kaart | 1535, K/G/[NIEUW] schachtplek | HQ12 | Later | 1 eerlijke foutkaart, 2 twee kaarten, 3 publieke kaart |
| ZQ19 | Een naam in de rand | 1535 + 2026, K/archief | HQ16 + ZQ18 | Later | 1 archief krijgt nieuwe naam, 2 zelf in 2026 leren, 3 bron blijft plaatselijk |
| ZQ20 | Het derde bord | 2026, huis van Shokufeh | HQ21 | Optioneel | 1 eigen recept, 2 gedeeld boek, 3 leeg bord blijft |

**Alle zijquests zijn te weigeren of te onderbreken.** De ZQ-uitkomst verandert niet als je een gesprek herhaalt.
De quests met `Shekaf.Water` of `Shekaf.Weg` veranderen die waarde **hoogstens één keer**. Vertrouwen of kennis is de beloning
bij de andere quests.

## 5. Zijquests

### ZQ01 - De lichte munt
- **Start/plek/voorwaarde:** 1535, kraam van sarraf Rahim bij K of later bazaar ❓; na HQ13. Weduwe Pari krijgt de schuld.
- **Stappen:** muntgewicht controleren, routes van één munt navragen, de bezorger zelf laten vertellen.
- **Keuzes/uitkomst:** `ZQ01.Uitkomst = 1` een onderwaarde wordt hersteld; `ZQ01.Uitkomst = 2` drie mensen delen verlies; `ZQ01.Uitkomst = 3` Rahim meldt het openlijk.
- **Krachten/anders:** luisteren mag maar is geen bewijs; schaal, notitie en vragen werken. **Charme (optioneel): CH07** bij Rahim. Geen gevecht of dieren. **Beloning:** 6 fels of gunst en betrouwbare munten.
- **Gevolgen/falen:** 1535: Pari houdt of herstelt haar contact. 2026: een kas met correct gewicht of drie namen. Mislukt het weeggesprek, dan helpt Abdolkarim.

### ZQ02 - Twintig tellen te lang
- **Start/plek/voorwaarde:** 1535, waterplaats W; na HQ13. Maryam merkt ongelijk veldwater op, Yadgar vermoedt haar kom, **niet** drinkwater.
- **Stappen:** twee kommen tellen, kleine verstopping opruimen, met alle gezinnen een inhaalbeurt maken.
- **Keuzes/uitkomst:** `ZQ02.Uitkomst = 1` samen inhalen; `ZQ02.Uitkomst = 2` vanaf nu gelijk zonder teruggave; `ZQ02.Uitkomst = 3` fout publiek bij de ploeg melden. Geen gevecht.
- **Krachten/anders:** duwen kan een steen weghalen; hand, naald of hulp van Talora kan ook. dr:R17 als geluid, optioneel dr:I26. **Beloning:** `Shekaf.Water` +1 (maximum 10), een goed schaaltje en vertrouwen.
- **Gevolgen/falen:** 1535: de werktijd wordt eerlijker. 2026: een oude kom met een gaatje en uitleg. Gaat je meting fout, dan telt Maryam opnieuw en verliest niemand water door het spel.

### ZQ03 - Muziek achter drie deuren
- **Start/plek/voorwaarde:** 1535; binnenplaatsset of K, na HQ13. Mehri verstopt haar trommel; Farid is bang door een bekend besluit van 1534. Dat het besluit precies zo in Shekaf wordt gevolgd, is fantasy.
- **Stappen:** vraag beiden apart wat ze willen, beoordeel luidheid en buurt, kies een ruimte met toestemming.
- **Keuzes/uitkomst:** `ZQ03.Uitkomst = 1` zacht spelen; `ZQ03.Uitkomst = 2` deze week stoppen maar trommel houden; `ZQ03.Uitkomst = 3` een klacht melden. **Geen verraad is nodig voor beloning.**
- **Krachten/anders:** ritmespel heeft een rustige stand en stopt op verzoek. Geen gevecht, geloof als vijand of dans als blikvanger. **Beloning:** een ritme als geluidskaart of een stiller familieantwoord.
- **Gevolgen/falen:** 1535: muziekgroep of spanning verandert. 2026: huiswerkplaats met trommel of een verslag van een geweigerde klacht. Niemand wordt als "fout geloof" gestraft.

### ZQ04 - De verkeerde maat
- **Start/plek/voorwaarde:** 1535, K of later bazaar ❓; na HQ13. Ester en Rostam bedoelen een andere "man".
- **Stappen:** zoek twee gewichten, vergelijk hun papieren, laat partijen **zelf** een maat kiezen.
- **Keuzes/uitkomst:** `ZQ04.Uitkomst = 1` één fictieve stadsman; `ZQ04.Uitkomst = 2` twee maten duidelijk op het contract; `ZQ04.Uitkomst = 3` Abdolkarim laat hen uitspreken voordat er een oordeel komt.
- **Krachten/anders:** controleren op zicht, gewicht en gesprek. Geen gevecht; dr:Z06 draagt hooguit de zakken. **Beloning:** gunst of 4 fels. Geen kruiselingse belediging.
- **Gevolgen/falen:** 1535: begrijpelijk contract; 2026: twee gewichten naast elkaar in archief/museum. Te snel besluiten leidt tot een echte herziening.

### ZQ05 - Brood voor de weg
- **Start/plek/voorwaarde:** 1535, K en N; na HQ11. Karavaan vraagt 12 broden, anders wachten Daryush en buren.
- **Stappen:** tel voorraad, vraag dragers en Zara, beslis **met** beide groepen hoeveel brood wie kan missen.
- **Keuzes/uitkomst:** `ZQ05.Uitkomst = 1` gelijk delen; `ZQ05.Uitkomst = 2` ruil met nomaden; `ZQ05.Uitkomst = 3` karavaan wacht op meel. `Shekaf.Weg` +1 bij uitkomst 1 of 2 (max. 10); bij 3 geen verandering.
- **Krachten/anders:** koken, dragen en praten. dr:Z02, dr:Z03, dr:Z08 als dieren; geen gevecht. **Beloning:** brood en weersinformatie van Zara.
- **Gevolgen/falen:** 1535: goede hulpafspraak of eerlijk wachten; 2026: een gedeeld oogstfeest of meeloopdag van Hana. Als brood op is, levert N linzen; niemand sterft van honger.

### ZQ06 - De stille schacht
- **Start/plek/voorwaarde:** 1535, kleine schachtplek **[NIEUW]**, na HQ14. Hasan hoort geen stroom. **Niemand kan in de oude smalle tunnel kruipen.**
- **Stappen:** bovenop meten, luisteren naar stenen, schuifgeluid vergelijken, de ploeg de veilige uitkomst laten kiezen.
- **Keuzes/uitkomst:** `ZQ06.Uitkomst = 1` sluiten; `ZQ06.Uitkomst = 2` schacht van buitenaf steunen; `ZQ06.Uitkomst = 3` de veldbeurt omleiden. `Shekaf.Water` +1 bij 2 of 3 (maximum 10), bij 1 niet.
- **Krachten/anders:** duwen of luisteren is optioneel. Geen gevecht; dr:Z36 laat luchtsporen zien. **Beloning:** oude meetkaart of plek in de ploeg.
- **Gevolgen/falen:** 1535: andere velden krijgen eerlijk water. 2026: meetpunt, verhaal of dichte steen. Als onderzoek mislukt, kiest Hasan de veilige sluiting.

### ZQ07 - Het laatste loon
- **Start/plek/voorwaarde:** 1535, weg/K, na HQ11. Drie wachters kregen geen loon en stalen van een karavaan. Slachtoffer Zeynab wil haar spullen en uitleg.
- **Stappen:** steun Zeynab, vind loonboek en spullen, kies herstel met **alle** betrokkenen.
- **Keuzes/uitkomst:** `ZQ07.Uitkomst = 1` werk, teruggave en uitleg; `ZQ07.Uitkomst = 2` zorgvuldige getuigenis; `ZQ07.Uitkomst = 3` de betrokkenen spreken later over herstel. Bij 1 of 2: `Shekaf.Weg` +1 en `Shekaf.TolKas` -5 als er minstens 5 fels is; bij 3 niet.
- **Krachten/anders:** GV17 is optioneel; gesprek zonder krachten is gelijkwaardig. wp:S06, wp:S08, wp:K09, wp:B01, wp:H01 en wp:A12; dr:Z06. **Beloning:** vertrouwen of een maaltijd, geen gestolen spul.
- **Gevolgen/falen:** 1535: weg en kas, zoals gekozen; 2026: Zeynabs handelskast of getuigenis. Als de kas leeg is, ruilt men arbeid voor herstel. Nooit een doodlopende quest.

### ZQ08 - De appel die niet viel
- **Start/plek/voorwaarde:** 1535, kleine boogplek **[NIEUW]** bij K ❓, na HQ13. Samir krijgt de schuld voor een hapering; werkplaatsleider Kiana kreeg een waarschuwing, maar wuifde die weg.
- **Stappen:** check as en waarschuwingsnotitie, spreek de maker en Samir, probeer een rustig doelspel. Kiana mag zelf een fout erkennen.
- **Keuzes/uitkomst:** `ZQ08.Uitkomst = 1` herstel door Kiana; `ZQ08.Uitkomst = 2` Samir vertelt als eerste; `ZQ08.Uitkomst = 3` spel stopt tot iedereen gerustgesteld is. Geen weddenschap.
- **Krachten/anders:** je mag kijken in plaats van schieten. Geen gevecht of magische voordelen. wp:B01 en wp:P03 als boogsetje; dr:V24. **Beloning:** veilige schietoefening of een technische notitie.
- **Gevolgen/falen:** 1535: veilige as en eerlijk verhaal; 2026: appelhanger met herkomst of hergebruikte as. Een slecht schot verandert niet wie gelijk had.

### ZQ09 - Twee kopieën
- **Start/plek/voorwaarde:** eerst 2026, archiefplek bij K; daarna 1535, K; na HQ16. Noor, Sepideh en Yusof vergelijken papieren. **De bestaande keuze `Shekaf.Akte` blijft vastliggen.**
- **Stappen:** noteer welk papier of welke zin mist, zoek een getuige uit 1535, vraag wat zij mag laten bewaren en breng eerlijk verkregen notities terug.
- **Keuzes/uitkomst:** **3:** de ontbrekende zin in één van de twee kopieën vinden (`ZQ09.Uitkomst = 1`). **1 of 2:** een getuigenis over lening of waterrecht bewaren (`ZQ09.Uitkomst = 2`). **0:** de herkomst van een vervalsing laten erkennen (`ZQ09.Uitkomst = 3`). Als iemand weigert, vraag je toestemming om alleen een beschrijving te maken; dat geeft dezelfde uitkomst. `Shekaf.Water` +1 één keer, omdat gebruik nu beter uit te leggen is (maximum 10).
- **Krachten/anders:** kies hardop welk papier je meeneemt; neem niet zomaar iets mee. Alleen Hamani kan steeds oversteken; Talora volgt **alleen met haar toestemming en de handregel**. Geen gevecht. **Beloning:** gedeelde kopie en gunst van Noor.
- **Gevolgen/falen:** 1535: een extra getuige bewaart feiten; 2026: duidelijker wat bij de gekozen akte klopt. Papier weg? Gebruik echte herinneringen van meerdere mensen en zeg dat het een reconstructie is.

### ZQ10 - Te mooi voor de catalogus
- **Start/plek/voorwaarde:** 2026, museumhoek bij K, na HQ16. Noor en Omid krijgen een kom met een vage herkomst. Een reparatie past bij 1535, maar bewijst nog geen eigendom.
- **Stappen:** vergelijk reparatie, papieren en verhalen; vraag museum en bewoners om verdere stappen; volg geen persoon op straat.
- **Keuzes/uitkomst:** `ZQ10.Uitkomst = 1` museum vraagt officieel om teruggave; `ZQ10.Uitkomst = 2` meer herkomstonderzoek; `ZQ10.Uitkomst = 3` bewoners kiezen voor een les over de reparatie. Ga niet zelf handelen of inbreken.
- **Krachten/anders:** gewoon speurwerk, met Talora als optionele kenner. Geen gevecht, dieren of te koop erfgoed. **Beloning:** duidelijke documentatie en reparatiekennis.
- **Gevolgen/falen:** 1535: je herkent de maker als je later langskomt; 2026: teruggaveverzoek, open dossier of les. Ontbreekt bewijs, dan kan het museum de kom niet als zekere vondst tonen.

### ZQ11 - De gelezen regel
- **Start/plek/voorwaarde:** 1535, school ❓, na HQ06. Katrijn, 19, wil een zelf bewaarde regel voorlezen, maar stottert. Geen magische genezing.
- **Stappen:** vraag hoe zij geholpen wil worden, kies voorlezen/schrijven/pauze, laat anderen rustig luisteren.
- **Keuzes/uitkomst:** `ZQ11.Uitkomst = 1` voor kleine groep lezen; `ZQ11.Uitkomst = 2` als briefje delen; `ZQ11.Uitkomst = 3` later zelf terugkomen. `School.Vertrouwen` +1 bij elke respectvolle keuze, één keer (maximum 3).
- **Krachten/anders:** Hamani luistert **niet** naar haar gedachten. Geen gevecht of wapens. **Beloning:** een zelfgeschreven regel om mee te nemen.
- **Gevolgen/falen:** 1535: meer mensen horen haar eigen stem; 2026: een regel in de schoolvitrine. Duwt de speler haar, dan stopt Evert het gesprek en kan de speler later excuses aanbieden.

### ZQ12 - De klok die niet had geluid
- **Start/plek/voorwaarde:** 1535, kerkplein en dijk; na HQ05. Koster Jasper wordt aangesproken op een **klokgeluid dat niet van de kerk kwam**. Geen heilige handeling of puzzel.
- **Stappen:** vraag naar het geluid, vergelijk met de nacht bij de dijk, bespreek wat je zeker weet en wat je mag vertellen.
- **Keuzes/uitkomst:** `ZQ12.Uitkomst = 1` geruststellen met een feit; `ZQ12.Uitkomst = 2` een neutraal bericht voor bewoners maken; `ZQ12.Uitkomst = 3` zeggen dat je het nog niet weet. Als je eerlijk bent, zakt `Getuige.Hattem1535` met 1 (minimum 0).
- **Krachten/anders:** eerlijke uitleg of gewone navraag werkt, en luisteren naar Jasper hoeft niet. Geen gevecht of religieuze vijand. **Beloning:** rustiger plein en lantaarnlicht.
- **Gevolgen/falen:** 1535: minder of beter begrepen angst; 2026: oude notitie van het verkeerd verklaarde geluid. Een foute bewering maakt een gerucht groter; je kunt dit later corrigeren.

### ZQ13 - Zestien seconden Hamani
- **Start/plek/voorwaarde:** 2026, Hattem, na HQ03. Anouk maakte een clip waarop Hamani niet duidelijk ja zei.
- **Stappen:** praat met Anouk, kies wat de clip mag laten zien, en overleg met Noor over wat Hamani wil delen. Talora doet alleen mee na HQ16 en met **haar eigen toestemming**.
- **Keuzes/uitkomst:** `ZQ13.Uitkomst = 1` clip privé; `ZQ13.Uitkomst = 2` nieuwe clip met Hamani's uitleg; `ZQ13.Uitkomst = 3` zonder gezicht in het archief, **met toestemming**. `Getuige.Online2026` daalt met 1 bij alle drie (minimum 0).
- **Krachten/anders:** geen influisteren of telefoondiefstal; vraag vriendelijk, ook als het antwoord nee is. Geen gevecht. **Beloning:** perceptienotitie of contact met archief, geen fans als prijs.
- **Gevolgen/falen:** 1535: later zijn perceptieregels anders; 2026: de online versie wordt duidelijker. Wijst Anouk alles af, dan mag je officieel vragen het te verwijderen. Daarna kan `Uitkomst = 1` volgen zonder dwang.

### ZQ14 - Het gat in de middag
- **Start/plek/voorwaarde:** 1535, Hattem of K; alleen als `Overname.Aantal` na HQ06 nog een keer is gestegen, bij een **volwassene die daar nu veilig te spreken is**. De oefening met Evert telt niet als "extra" ongewilde overname. De quest verschijnt niet bij te weinig informatie.
- **Stappen:** vind de betrokkene, vraag eerst of diegene erover wil praten, vertel of luister, kies een herstelvoorstel. De persoon beslist en mag wegblijven.
- **Keuzes/uitkomst:** `ZQ14.Uitkomst = 1` Hamani bekent en luistert; `ZQ14.Uitkomst = 2` hij houdt afstand op verzoek; `ZQ14.Uitkomst = 3` bij een later gesprek komt de persoon zelf terug. Een bekentenis zet `Overname.Bekend = 1` en geeft `Getuige.Hattem1535` **of** `Getuige.Shekaf1535` -1 (minimum 0), maar geen vergeving op bestelling.
- **Krachten/anders:** geen nieuwe overname om te bewijzen hoe goed het was. Geen gevecht of dier. **Beloning:** een eerlijk gesprek, geen extra kracht.
- **Gevolgen/falen:** 1535: iemand heeft meer controle over het eigen verhaal. 2026: een naamloos verslag over "missende tellen" als de persoon dat wil. Een weigering sluit andere quests niet af.

### ZQ15 - Drie wolven, één kudde
- **Start/plek/voorwaarde:** 1535, N, na HQ10. Wolven zoeken drinkwater. Zara's familie weet al wat waarschijnlijk werkt.
- **Stappen:** vraag hun plan, kies vuur en geluid, een ander pad of tijdelijke opvang; houd mensen en dieren buiten gevaar. Geen dodelijke opdracht.
- **Keuzes/uitkomst:** `ZQ15.Uitkomst = 1` weggelokt; `ZQ15.Uitkomst = 2` route veranderd; `ZQ15.Uitkomst = 3` kudde een nacht bij K. Gebruik Talora's voorspelling alleen als aanvulling.
- **Krachten/anders:** vuurkorf, hond, herdersroute, schutting of wachten. dr:Z29, dr:Z11, dr:Z02 en dr:Z03; wp:S08, wp:B01, wp:P07. GV18 is optioneel en nooit nodig. **Beloning:** veilige graasroute en weerinformatie.
- **Gevolgen/falen:** 1535: dieren en mensen passen hun tocht aan; 2026: Hana weet waar de oude waterplek lag. Zijn de wolven er toch, dan trekt de kudde zich terug. Geen huisdieren als verplichte slachtoffers.

### ZQ16 - Sporen die niemand verkoopt
- **Start/plek/voorwaarde:** 2026, kloof en N, na HQ17. Omid en Hana vinden sporen van een beschermde luipaard; iemand wil foto's verkopen om de plek druk te maken.
- **Stappen:** haal het lokbord weg, breng het spoor in kaart zonder precieze plek te delen, vraag bewoners hoe bezoekers het beste kunnen lopen.
- **Keuzes/uitkomst:** `ZQ16.Uitkomst = 1` tijdelijk pad dicht; `ZQ16.Uitkomst = 2` uitleg zonder locatie; `ZQ16.Uitkomst = 3` bezoekersroute aangepast met Hana. **Geen jacht of foto-opdracht op korte afstand.**
- **Krachten/anders:** sporen, afstand, geluid en omweg zijn genoeg. dr:Z27, dr:Z22 en dr:V01; GV19 is een verplaatsing van de drukte, geen gevecht met een luipaard. **Beloning:** veilige kaart en Omids slechte grap.
- **Gevolgen/falen:** 1535: in je notitieboek staat een luipaardspoor. 2026: gebied met bescherming en onzekerheid. Als een foto al online staat, vervaagt Hana het bord en waarschuwt Omid mensen zonder geheime plaats.

### ZQ17 - Wat hij dacht te horen
- **Start/plek/voorwaarde:** 1535, K, na HQ14. Sohrab (30) verloor twee jaar geleden zijn baan, nadat hij Talora een archief liet zien. Hij vraagt **haar** om een gesprek, niet Hamani. Als `Charme.Sohrab = 1`, is hij ook boos over HQ14.
- **Stappen:** vraag of Hamani welkom is; hoor wat Sohrab kwijt is en wat hij toen zelf koos; laat Talora zonder marktgezicht antwoorden; zoek een oplossing die **hij** wil.
- **Keuzes/uitkomst:** `ZQ17.Uitkomst = 1` Talora vertelt openbaar wat zij deed en Yusof getuigt over zijn werk; `ZQ17.Uitkomst = 2` hij krijgt een eerlijk werkbewijs, maar wil afstand; `ZQ17.Uitkomst = 3` hij wil nu niet praten, en zij laat een bekentenis bij Mahrokh achter die hij zelf mag gebruiken. Hamani kan advies geven, maar Talora spreekt zelf. Bij 1 of 2 wordt `Talora.Reputatie` 2 lager (minimum 0), bij 3 wordt die 1 lager.
- **Krachten/anders:** geen charme, krachten of gevecht. dr:Z12 als sfeer. **Beloning:** een eerlijk getuigenis en een rustigere omgeving, geen vergeving op bestelling. Dezelfde beloning bij vriendschap en liefde.
- **Gevolgen/falen:** 1535: Sohrab werkt weer, vertrekt met zijn werkbewijs of kiest later. 2026: Noor vindt zijn naam of de bekentenis in het archief. Praat Hamani steeds voor Talora, dan vraagt Sohrab hem te wachten en gaat het gesprek verder.

### ZQ18 - De kaart onder de kaart (Talora's lijn, deel 1)
- **Start/plek/voorwaarde:** 1535, K, G en **[NIEUW]** kleine schachtplek, na HQ12. Talora vindt onder haar oude kaart de meetlijn waarmee ze haar fout verstopte. **Zij vertelt alleen wat ze zelf wil.**
- **Stappen:** vergelijk kaartlagen, vraag Hasan wat **hij** wil terugkrijgen, spreek met Daryush en laat Talora beslissen over haar kaart. Je kunt niet alles met een krachtpuzzel oplossen.
- **Keuzes/uitkomst:** `ZQ18.Uitkomst = 1` één versie met duidelijke correctie; `ZQ18.Uitkomst = 2` twee versies naast elkaar met uitleg; `ZQ18.Uitkomst = 3` Talora maakt een openbaar te bekijken kaart nadat Hasan akkoord is. Hamani kan steunen of twijfels uitspreken, maar **zij tekent en kiest**.
- **Krachten/anders:** luisteren naar haar staat uit. Geen gevecht. wp:B01 en dr:V29 alleen als sfeer. **Beloning:** samenwerking, `Talora.Vertrouwen` +1 (maximum 4) en een nieuw meetpunt; ook bij vriendschap.
- **Gevolgen/falen:** 1535: Hasan krijgt zijn werkplek of een publiek herstel terug; 2026: oude lagen tonen waarom veranderingen belangrijk waren. Als zij nog niet wil praten, stopt de quest **zonder verlies**. Ze pakt hem later weer op. Daryush hoeft geen excuses te aanvaarden om de quest af te ronden.

### ZQ19 - Een naam in de rand (Talora's lijn, deel 2)
- **Start/plek/voorwaarde:** 1535 en 2026, K/archief, na HQ16 **en ZQ18**. In 2026 wordt haar kaart onder de naam van een oom bewaard. **Talora beslist wat er met haar werk gebeurt.**
- **Stappen:** vergelijk met haar eigen meetpunt en papier, luister naar Noor, Sepideh en Yadgar, vraag waar zij haar werk wil bewaren en maak een correctie **die zij goedkeurt**. Alleen met haar toestemming volgt ze over de tijdgrens.
- **Keuzes/uitkomst:** `ZQ19.Uitkomst = 1` archief krijgt haar naam terwijl zij haar werk thuis wil afmaken; `ZQ19.Uitkomst = 2` **zij** vindt in 2026 een opleiding en besluit daar verder te leren; `ZQ19.Uitkomst = 3` het originele papier blijft in Shekaf 1535 met een kopie voor het archief. Na een open gesprek laat Hamani zien dat hij twee mogelijkheden kan ondersteunen, maar kiest **zij** één. `Talora.Vertrouwen` +1 (max. 4). In HQ22 kiest ze bij 2 **zelf 2026**; anders 1535.
- **Krachten/anders:** lezen, bewijs en praten. Geen gevecht, dieren of geheime identiteit. **Beloning:** haar naam correct in een kaart en een kopie zoals zij wil. Geen romantiek nodig.
- **Gevolgen/falen:** 1535: de gekozen kaart en kopieën blijven bewaard; 2026: een duidelijke naam, opleiding of herkomstbrief. Geeft iemand geen toestemming, dan kan ze een eigen beschrijving maken of het dossier sluiten. Als ze wegblijft, blijft `Talora.Thuis` in HQ22 gewoon 1.

### ZQ20 - Het derde bord
- **Start/plek/voorwaarde:** 2026, keuken van Shokufeh, na HQ21. Op de dag na het gesprek blijft één bord leeg. Shokufeh vraagt of je wilt helpen, niet om haar op te lossen.
- **Stappen:** kijk naar Lalehs lijst, kies een eenvoudig gerecht, vertel één fijne herinnering **alleen als Shokufeh daarom vraagt**. Talora kan haar eigen gerecht noemen zonder Laleh te vervangen.
- **Keuzes/uitkomst:** `ZQ20.Uitkomst = 1` Shokufehs eigen aangepaste recept; `ZQ20.Uitkomst = 2` een boek met herinneringen dat **zij** bewaart; `ZQ20.Uitkomst = 3` het lege bord staat even op tafel en gaat dan terug in de kast.
- **Krachten/anders:** niets nodig. Geen gevecht. **Beloning:** een kom soep, een persoonlijk verhaal en een leuke ruzie over hoe dik de plakken moeten zijn. Geen romantische druk.
- **Gevolgen/falen:** 1535: nieuwe woorden in Hamani's notitieboek; 2026: een grappig of stil stuk familiegeschiedenis. Brandt het eten aan, dan eet Shokufeh er alsnog een stukje van of haalt frietjes.

## 6. Wie is afhankelijk van wie?

```text
SLICE: HQ01 -> HQ02 -> HQ03 -> HQ04 -> HQ05  (eigen eindpunt, zonder school, metgezel of Shekaf)
                                      |
LATER:                                +-> HQ06 -> HQ07 -> HQ08 -> HQ09 -> HQ10 -> HQ11
                                                                          |
 HQ12 (grens) <------------------------------------------------------------+
   |
 HQ13 (astrolabium, draaiboek) -> HQ14 (akte) -> HQ15 (samen oversteken)
                                                  |
 HQ16 -> HQ17 -> HQ18 -> HQ19 -> HQ20 -> HQ21 -> HQ22 -> HQ23 -> HQ24
                                                  |       |
 Einde 1, 3 en 4: genoeg met HQ23                 |       +-- epiloog
 Einde 2: alleen met Handleiding + 2 steunpunten -+

HQ05 -> ZQ12     HQ03 -> ZQ13     HQ06 -> ZQ11 en (als extra voorwaarde geldt) ZQ14
HQ10 -> ZQ15     HQ11 -> ZQ05 en ZQ07
HQ13 -> ZQ01, ZQ02, ZQ03, ZQ04 en ZQ08     HQ14 -> ZQ06
HQ16 -> ZQ09 en ZQ10     HQ17 -> ZQ16     HQ21 -> ZQ20
HQ14 -> ZQ17 (niet afhankelijk van gebruikte charme)
HQ12 -> ZQ18 -> (ook na HQ16) ZQ19 -> Talora kiest later zelf 1535 of 2026
```

Elke zijquest is optioneel. **ZQ09 gebruikt alle aktewaarden 0-3 en verandert de akte niet.** ZQ17 geeft de gevolgen
van charme een eigen verhaal, ook als de speler charme nooit koos. Een groot of onbekend breukdier is nooit nodig om de wereld verder te laten draaien.

## 7. Wat bouwen we wanneer?

### Eerst: verticale slice Hattem (30-60 minuten, FASE 7)
- **HQ01-HQ05**, met een **eerste bezoek aan 2026** en de causaliteitsboog `Hattem.Schuur` met **drie echte uitkomsten**.
  Samen een begin en een afgerond einde, met daarna een zichtbaar open spoor.
- **Alleen nodig:** Hattem 1535 (bestaat grotendeels), een klein stukje dijk/Dijkpoort 2026, veerstoep als scène, één
  schuurplek, basisdialoog, causaliteit, oversteken, rustige krachten en GV01-GV03. Zet de gesprekken
  in het bestaande JSON-systeem om naar echte keuzes in fase 6. **Krachten, oversteken, 2026 en causaliteit bestaan nog niet.**
- **Niet nodig:** de school, overnemen, astrolabium, terugdraaien, Talora, charme, romantiek, Shekaf, economie voor een tweede regio,
  dieren dichtbij, paarden en het Veerhuis van binnen. Die zijn pas later nodig.
- **Testen:** uitkomst 1-3 na opslaan/laden zichtbaar in 2026; twee watersituaties; geen probleem bij verkeerd
  antwoord, verlies, terugkeer of te laat komen.

### Later: hoofdverhaal en klein karavaanland (na M7)
- **HQ06-HQ08**; daarna **HQ09-HQ15** op de bestaande plekken van 500 x 500 m, daarna 2026 en finale. Bouw eerst kleine stukken:
  K/W/N, B/U/kloof, G, Talora, een gesprek, één zijmissie. Voer daarna akte en oude bak toe.
- Bouw zijquests in dezelfde kleine stappen. Begin met ZQ02, ZQ05, ZQ07, ZQ11, ZQ15, ZQ17, ZQ18 en ZQ19. Daarna ZQ06 en ZQ09.
- Nieuwe plekken zijn kleine losse ruimtes: afdak naast W, schachtplek, bak onder S, kamer onder B en depot. Ze staan
  **niet als bestaand terrein** op de huidige kaart. Laat de gebruiker deze kaartuitbreidingen bekijken ❓.

### Optioneel of laatste uitbreiding
- ZQ01, ZQ03, ZQ04, ZQ08, ZQ10, ZQ12, ZQ13, ZQ14, ZQ16 en ZQ20.
- De zeven waterdeuren, hele stad en grote breukdieren (zoals dr:F02) komen nooit als verplichting in de hoofdlijn.

## 8. Plaats van de tien aanleidingen uit het onderzoek

| `WERK_ECONOMIE_VERMAAK.md` | Zijquest | Plek |
|---|---|---|
| 1 De lichte munt | ZQ01 | K/bazaar |
| 2 Twintig tellen te lang | ZQ02 | W |
| 3 Muziek achter drie deuren | ZQ03 | huis/K |
| 4 De verkeerde maat | ZQ04 | K/bazaar |
| 5 Brood voor de weg | ZQ05 | K/N |
| 6 De stille schacht | ZQ06 | schachtplek |
| 7 Het laatste loon | ZQ07 | weg/K |
| 8 De appel die niet viel | ZQ08 | kleine boogplek |
| 9 Twee kopieën | ZQ09 | K/archief, beide tijden |
| 10 Te mooi voor de catalogus | ZQ10 | museumhoek 2026 |

**Slavernij:** in dit voorstel is er **geen** hoofd- of zijquest waarin de speler een mens koopt, wint of "vrijkoopt",
en er is geen verplicht personage over dit onderwerp in het eerste gebied. Als de gebruiker dit onderwerp later toch wil,
is eerst apart onderzoek en een zelfstandig verhaal met een eigen stem nodig ❓.
