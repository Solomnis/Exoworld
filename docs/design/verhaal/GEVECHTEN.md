# Exoworld: gevechten en bijzondere ontmoetingen

**Stand:** 2026-11-30, ontwerp. **Er bestaat nog geen gevechtssysteem, gevechts-AI of metgezel-AI.** Alle aantallen zijn
startwaarden die nog gemeten moeten worden. Hoort bij `QUESTS.md`, `SCRIPT.md` en `../../research/karavaanland/`.

## 1. Regels voor elke ontmoeting

1. **Codes:** `wp:` is een wapen en `dr:` een dier of breukwezen. Dit zijn **archetypes**: geen bouwinstructies, kalibers,
   merken, laadstappen of werking van echte wapens.
2. **Winnen is niet hetzelfde als doden.** Een tegenstander kan vluchten, zich overgeven of praten. Een lege
   houdingsbalk geeft een opening om te ontwapenen of vast te zetten. Geen afmaakanimaties, martelen of buit van doden.
3. **Altijd een gewone afweer.** Elke gevaarlijke aanval heeft een zichtbaar en hoorbaar begin. Doodgaan en terugdraaien
   is nooit de bedoelde oplossing. **Terugdraaien kan pas na HQ13 en niet in HQ19 t/m HQ24.**
4. **Krachten zijn extra.** Alleen Hamani heeft ze. Tijdens een overname staat hij weerloos stil; schade verbreekt de band.
   Het astrolabium werkt dan niet. Ruis, wilskracht, zichtlijn en getuigen blijven een risico. Breukwezens en dieren
   kun je in deze ontmoetingen niet overnemen. Kinderen zijn nooit tegenstander of doelwit.
5. **Talora** (vanaf HQ09): **wegwijzen** (toont gevaar of een zijroute), **afleiden** (geluid, een fluitpijl wp:P07 of soms
   charme vóór het gevecht) of **boog** (wp:B01 met wp:P03, in 1535). Ze helpt hooguit eens per ~15 s ❓, kiest zelf een
   veilige plek, blokkeert geen deur en raakt Hamani nooit. Wordt ze geraakt, dan trekt ze zich **zelf** terug tot de
   volgende fase. Je hoeft haar nooit te redden, en zonder haar is elke ontmoeting te winnen. In 2026 gebruikt ze haar boog niet.
6. **Charme** (CH01-CH07 in `QUESTS.md`) kan een ontmoeting alleen **vooraf** verkleinen of omzeilen. Als het gevecht al
   bezig is, werkt charme niet. Een mislukte poging maakt iemand alerter, maar sluit geen andere route.
7. **Checkpoints:** bij het begin en na elke fase. Na een nederlaag behoud je eerdere keuzes. Na twee nederlagen kun je
   rustiger aanvallen, langere signalen of "ontmoeting omzeilen" kiezen. Dat kost geen beloning of einde.
8. **Dieren** waarschuwen eerst en vluchten zodra het kan. Ze leveren geen trofee op. **Breukwezens** zijn eigen
   fantasywezens. Niemand in het spel koppelt ze aan een heilige tekst, gebed, geloof of vloek.

**Prestatiegrens voor alles (RTX 2070 SUPER, 8 GB, 16 GB RAM):** nu minstens 30 fps, einddoel 60 fps op 1440p met upscaling.
Hooguit **8 actieve deelnemers dichtbij** (met Hamani en Talora), hooguit **3 aanvallers tegelijk**, één groot breukwezen,
2 lampen met schaduw en één groot Niagara-effect. Andere mensen staan stil, zijn ver weg of alleen te horen. Zakt het onder
30 fps, dan gaan eerst aantallen, schaduwen en effecten omlaag. "Grens" in de tabel is de extra grens per ontmoeting.

## 2. Alle ontmoetingen

★ = bijzondere ontmoeting of eindbaas (8 in totaal).

| ID | Naam | Quest | Plek | Tegenover Hamani | Grens |
|---|---|---|---|---|---|
| GV01 | Twee knechten en een stok | HQ02 | Dijkpoort 1535 | 2 boze knechten | 4 mensen dichtbij, geen effecten |
| GV02 | De wacht bij de schuur | HQ04 | Dijk 1535 | 3 wachters, te vermijden | 7 mensen, 1 lamp met schaduw |
| **GV03 ★** | Twee waterstanden | HQ05 | Dijk 1535/2026 | Overlopende dijk, geen vijand | 6 bewoners, 2 vaste waterhoogtes, 1 effect |
| GV04 | Nacht bij de lading | HQ08 | Kleine karavaanplek 1535 | 3 hongerige dragers, optioneel | 6 mensen, 2 stilstaande pakdieren |
| GV05 | Drie wegen naar het kamp | HQ10 | Kloof/B/U 1535 | 6 rovers, hooguit 5 tegelijk dichtbij | 8 deelnemers, 1 hond, 5 tenten |
| **GV06 ★** | De man die op loon wachtte | HQ11 | B 1535 | Ilyas en 3 helpers | 6-8 mensen, 1 vuur |
| **GV07 ★** | Schaduw boven de kloof | HQ12 | Oostroute/G 1535 | 1 moederluipaard; jongen blijven buiten het gevecht | 1 VOL-dier, jongen ver/stil |
| GV08 | Nacht bij de schrijfkist | HQ14 | K 1535 | 4 mannen van Taleb | 8 deelnemers, 2 lampen |
| **GV09 ★** | De tweede tik | HQ14 | Hof van K 1535 | Toghan, te voet | 3 mensen in de kring, publiek stil |
| **GV10 ★** | De drie stromen | HQ15 | [NIEUW] bak onder S, 1535 | Stroomnaad | 1 spline-wezen, 3 waterstanden, geen vloeistofsimulatie |
| GV11 | Naalden in de wind | HQ17 | B/kloof 2026 | 1 zwerm Meetvliegen | 1 Niagara-zwerm, max. 300 deeltjes ❓ |
| **GV12 ★** | De derde tijd | HQ18 | [NIEUW] machinekamer onder B, 2026 | Drietorsie | 1 VOL-wezen, 4 mensen, 1 ruimte |
| GV13 | Het rolluik | HQ19 | B/K 2026 | 4 beveiligers, sluipen | 6 mensen, geen voertuigachtervolging |
| **GV14 ★** | De lege kist | HQ20 | [NIEUW] depot 2026 | Maud, Felix en 2 beveiligers; gesprek | 6-7 mensen, geen wapens |
| GV15 | Wortels op de dijk | HQ22 | Dijk/veerstoep, beide tijden | 3 Braamlopers, 1 wortel | 8 deelnemers, 1 effect |
| **GV16 ★** | Twee oevers | HQ23 | Veerhuis 2026 | Ruben, zijn lijnen en zijn besluit | 4 mensen, 1 voorbereid venster |
| GV17 | Het loon van drie wachters | ZQ07 | Weg 1535 | 3 wachters, optioneel | 6 mensen, 1 stilstaand muildier |
| GV18 | Drie wolven | ZQ15 | N 1535 | 3 wolven | 3 VOL-wolven, 1 hond, kudde op afstand als VAT |
| GV19 | Stil langs het spoor | ZQ16 | Kloof 2026 | 2 opdringerige fotografen; geen vijanden | 4 mensen, luipaard alleen als spoor of geluid |

## 3. Gewone ontmoetingen

### GV01 - Twee knechten en een stok (HQ02)
- **Groep en wapens:** Geert en Lubbert, boze stalknechten: wp:S08 en wp:K09. Hamani heeft wp:S08.
- **Fases:** 1) ruzie en duwen; 2) één van hen zwaait met zijn stok; 3) bij een lage houding wil Geert praten. Lubbert volgt.
- **Omgeving/tegenspel:** tonnen, muur en ruimte om weg te lopen. Een stap opzij of een blok met de staf geeft tijd.
- **Krachten/metgezel:** luisteren onthult hun loonruzie; een losse ton duwen is mogelijk. Talora is nog niet bekend.
- **Uitweg/falen:** vertel dat Berend een getuige is, geef hun geld terug of roep Gerlach. Verlies = Gerlach grijpt in; checkpoint voor de ruzie.

### GV02 - De wacht bij de schuur (HQ04)
- **Groep en wapens:** 3 poortwachters van Alert: wp:S06, wp:S08 en wp:K09. Eén kan Aleid herkennen. Niemand valt de vluchtelingen aan.
- **Fases:** 1) wachters zoeken; 2) als ze Hamani zien, vragen ze een verklaring; 3) alleen na weigering proberen ze hem tegen te houden.
- **Omgeving/tegenspel:** sloot, schuur, licht en twee paden. Opletten, hurken en om de lamp lopen werkt. De dijk is geen dodelijke val.
- **Krachten/metgezel:** luisteren of een passend idee kan een wachter afleiden; overnemen is alleen mogelijk nadat het later is geleerd, en dus niet in de slice. Talora is nog niet bekend.
- **Uitweg/falen:** dijkrecht, oversteek, Gerlach, overgave. Bij overgave komt Alert zelf en mag de speler alsnog kiezen. Laat de speler geen keuze meer toe, dan geldt 3.

### GV04 - Nacht bij de lading (HQ08)
- **Groep en wapens:** Omar, Niko en Sami, dragers zonder werk: wp:S06, wp:K09 en wp:W03. Ze willen eten en geen dode dieren. Andere karavaanleden hebben wp:S08 of wp:D05.
- **Fases:** 1) geluid bij de voedselzak; 2) vraag om eten of bedreiging; 3) bij een gevecht trekken ze zich na één verloren houding terug.
- **Omgeving/tegenspel:** zakken, kist, licht en een uitweg. Een lasso heeft een duidelijke werplijn; stap opzij, snijd het touw door of zoek dekking.
- **Krachten/metgezel:** luisteren naar honger, zak wegduwen. Talora is nog niet bekend.
- **Uitweg/falen:** deel eten, maak licht of roep Salim. Als je verliest, raakt de karavaan een zak kwijt. Salim regelt een nieuwe.

### GV05 - Drie wegen naar het kamp (HQ10)
- **Groep:** 6 rovers (zie `WAPENS_1500.md` §3.2): **ontslagen soldaat Murad** (wp:Z01 of wp:Z03, wp:A06, wp:A12), **oorlogsvluchteling Levon** (wp:S08, wp:W02, wp:D05),
  **voormalig jager Roni** (wp:B01, wp:P03-P05, wp:D05), **tolheffer zonder bevel Rashid** (wp:S06, wp:H05), **stedeling Parvin** (wp:D06, wp:H03) en
  **wacht Parviz** (wp:K09, wp:W03, wp:H01). Hun herkomst, taal en reden zijn verschillend. De andere vluchters komen alleen in verhalen terug.
- **Fases:** 1) kies ingang of onderhandel; 2) bereik Nazdar via de knoopcode of de poort; 3) vertrek volgens **haar** plan. Na verlies van twee posten trekt de groep terug.
- **Omgeving:** middenroute, westpad via U of oostelijke richel; tenten, rotsen, losse touwen en een stil waarschuwingsvuur. Er is altijd een veilige terugweg. De hond (dr:Z11) blaft en kan worden afgeleid, niet gedood.
- **Tegenspel:** dekking tegen een pijl, geen rechte lijn voor de lasso, schilden vanaf de zijkant en waarschuwing voor rollende stenen.
- **Krachten:** luister naar honger of een route, duw losse stenen of neem een volwassen wacht over met een groot risico op getuigen. Zonder kracht is de moeilijkheid gelijkwaardig.
- **Talora:** aanwezig. Wijst twee routes, schiet een waarschuwingspijl of gebruikt **CH01** vóór het gevecht. Ze kan bij U blijven zonder dat dit haar of de uitkomst schaadt.
- **Uitweg/falen:** betaal of ruil, toon bewijs, sluip, vecht, geef over of volg Nazdars noodplan. Verlies = teruggetrokken naar U; kies daarna opnieuw tussen routes en loop voor `Nazdar.Vrij = 2` in het veilige noodplan. Het kamp krijgt geen vlaggetje "leeggeruimd".

### GV08 - Nacht bij de schrijfkist (HQ14)
- **Groep en wapens:** 4 betaalde mannen van Taleb, voor wie het een dienst is en geen geloofskwestie: wp:S06, wp:K06, wp:D05, wp:H01, wp:H05, wp:A11 en wp:A12.
- **Fases:** 1) ze zoeken in het donker de kist; 2) één houdt de deur dicht, één loopt rond; 3) bij onthulde opdracht of verloren doorgang vluchten ze.
- **Omgeving/tegenspel:** luiken, schuifdeur, lichtgrens, papieren die niet kapot mogen en twee gangen. Gebruik tafels als tijdelijke dekking; loop rond het knotsbereik.
- **Krachten:** hoor de vluchtroute, fluister een passend "controleer de deur", of duw een los luik. Overnemen kan, maar wordt altijd gezien als het papier verplaatst wordt. Terugdraaien kan tot het vastgelegde besluit.
- **Talora:** aanwezig. Beveiligt haar eigen kaart, niet Hamani's papier. Gebruikt **CH03** bij Sohrab alleen **vooraf**; daarna komen zijn gevoelens terug in ZQ17.
- **Uitweg/falen:** verplaats de kist met Yusof, zet bewoners op wacht, verberg een kopie of praat met de mannen over hun loon. Verlies = kopie van Yusof en een langere bespreking met Ester.

### GV11 - Naalden in de wind (HQ17)
- **Groep:** Meetvliegen (dr:F12), een kapotte zwerm meetnaalden die bewegingen nadoet. Geen natuurdieren, plaagverhaal of wezens met bewustzijn.
- **Fases:** 1) naalden volgen beweging; 2) bij stilte gaan ze uit elkaar; 3) Sepideh zet de bron uit of je volgt een aangegeven kabel met haar hulp.
- **Omgeving/tegenspel:** schaduw, houten schermen, vaste veilige plekken. Stilstaan geeft zichtbaar meer ruimte. Een felle flits heeft een alternatieve geluidscue en geen snelle knippering.
- **Krachten:** duwen kan een los scherm verplaatsen. Luisteren heeft bij deze machine geen gesprek. Terugdraaien geeft een tweede kans, maar is niet nodig.
- **Talora:** aanwezig, wijst patroon en omweg, gebruikt geen boog. Haar mening vooraf vragen geeft hooguit het genoemde vertrouwenspunt.
- **Uitweg/falen:** zet bron uit, volg kabel, wacht of neem de omweg. Verlies = teruggang naar kastje; Sepideh maakt de onderbroken route trager en veiliger.

### GV13 - Het rolluik (HQ19)
- **Groep:** 4 beveiligers, onder wie Koen. Ze zijn gewone werknemers, met een verzonnen uniform zonder echt logo en geen bijzondere wapens in beeld.
- **Fases:** 1) kijk wie wie controleert; 2) kies de uitgang; 3) als je wordt gezien, wacht met handen zichtbaar, verklaar wat je zoekt of loop rustig weg.
- **Omgeving/tegenspel:** rolluiken, kisten, geluid, licht en drie uitgangen. Er zijn geen auto-achtervolgingen of geweldsscore.
- **Krachten:** luisteren geeft zorgen over een vreemde rit. Influisteren kan niet iemands taak of plicht breken. Overnemen staat hier uit: het terrein is te druk en onveilig. Het astrolabium is gestolen.
- **Talora:** aanwezig na haar terugkeer; **CH05** bij Koen is optioneel. Zijn latere vraag om een pasje mag haar charme laten mislukken.
- **Uitweg/falen:** Omid legt jullie eerlijke reden uit, Hana haalt jullie op, de achteruitgang blijft open of Koen laat je gaan. Word je aangehouden, dan houdt Omid bewijs en reist iedereen veilig terug. Geen politiegevecht.

### GV15 - Wortels op de dijk (HQ22)
- **Groep en middelen:** 3 **Braamlopers** (dr:F08), takkenbundels uit verkeerde begroeiing. Ze horen bij één zichtbare wortel. Dit zijn geen bokken, duivelse wezens of religieuze figuren. Gebruik wp:S08, snoeigereedschap of een kleine afzetting.
- **Fases:** 1) wortels blokkeren mensen; 2) elke Braamloper volgt een andere groeilijn; 3) vind en verdeel de gezamenlijke wortel. Daarna vallen ze uiteen in takken.
- **Omgeving/tegenspel:** hoge plekken, brede loopplanken, licht en rustige mensenstromen. Nooit drie groepen aan een los touw binden.
- **Krachten:** duw een stuk hout. Luisteren of overnemen werkt niet. Het astrolabium is gestolen.
- **Talora:** aanwezig, markeert de veiligste wegen en regelt mensen. In het 1535-gedeelte kan ze een waarschuwingspijl schieten. Anderen besluiten over de evacuatie.
- **Uitweg/falen:** snoei de wortel, leid bewoners om of maak een barrière. Bij verlies haalt Wil of Evert mensen terug en begint het spel bij de laatste veilige plek.

### GV17 - Het loon van drie wachters (ZQ07)
- **Groep en wapens:** Reza, Davit en Jawad zijn drie onbetaalde wachters, met wp:S06, wp:S08, wp:K09, wp:B01, wp:H01 en wp:A12. Dit is een optionele confrontatie.
- **Fases:** 1) dreigen en waarschuwen; 2) bescherm de kar of praat met één wachter; 3) bij herstel van loon of verlies van houding stoppen ze.
- **Omgeving/tegenspel:** karavaan, schaduw, kar, veilige uitgang; gewone dekking en waarschuwing bij een schot.
- **Krachten:** luister naar schuld of duw een losse plank. Overnemen kan maar heeft directe gevolgen voor getuigen. Na HQ13 kun je terugdraaien, maar vóór een besluit. Alle routes werken zonder.
- **Talora:** als ze mee is, kan ze een waarschuwingsschot of een betere plek wijzen. Ze hoeft de groep niet te beïnvloeden.
- **Uitweg/falen:** loonboek, werk, terugbetaling of getuigenis van Zeynab. Verliezen kost voedsel of tijd; geen geplunderde lichamen, en altijd een gesprek.

### GV18 - Drie wolven (ZQ15)
- **Groep:** 3 wolven (dr:Z29) en een familiehond (dr:Z11). De schapen en geiten (dr:Z02 en dr:Z03) blijven verder weg. Middelen: wp:S08, wp:B01 en wp:P07 **alleen als signaal of waarschuwing**.
- **Fases:** 1) ze naderen op afstand; 2) met geluid, vuurkorf of geleide kudde verliezen ze belangstelling; 3) na een zichtbare terugtrekking eindigt het direct.
- **Omgeving/tegenspel:** brede uitgang, rots en vuurkorf; ren niet recht achter de dieren. Een afgegeven vluchtweg blijft open.
- **Krachten:** optioneel luisteren als dat later is toegestaan ❓; dieren overnemen kan niet. Duw alleen een los voorwerp, geen dier. Terugdraaien verandert hun gevoel niet.
- **Talora:** kijkt naar het terrein en kan wp:P07 gebruiken. Zara bepaalt de kudde.
- **Uitweg/falen:** weglokken, verplaatsen of een nacht wachten. Verlies = Baran, Zara en de kudde trekken zich terug naar K. Geen dodelijke straf voor één gemiste worp.

### GV19 - Stil langs het spoor (ZQ16)
- **Groep:** 2 enthousiaste fotografen zijn **geen vijanden**. Ze blokkeren het pad. Het luipaard (dr:Z27) is alleen aanwezig via sporen en geluiden. Geen wapens.
- **Fases:** 1) zie hun route; 2) vraag Omid of Hana om hulp; 3) help hen via een ander pad, deel informatie of wacht.
- **Omgeving/tegenspel:** struik, bord, geluid en twee veilige plekken. Blijf ver van jongen en een mogelijk nest.
- **Krachten:** luisteren is nooit nodig; overnemen staat uit omdat dit een open gesprek is. Het astrolabium is niet nodig.
- **Talora:** als zij meegaat, leest ze het landschap en leidt ze mensen met route-uitleg. Ze gebruikt geen charme, want Omid handelt het gesprek af.
- **Uitweg/falen:** Omid en Hana praten met hen of de tocht wordt omgeleid. Een foto op afstand kan onscherp zijn zonder locatie. De uitkomst gaat door.

## 4. Acht bijzondere ontmoetingen

### GV03 ★ - Twee waterstanden (HQ05)
**Geen gevecht.** Een oude, lagere dijk en een nieuwe, hogere dijk schuiven in elkaar over. Dezelfde grond voelt op de ene
plek hoog en op de andere laag. Er is **geen** bevroren tijd en Hamani kan niet zelf tussen de beelden schakelen.
- **Groep en wapens:** zes bewoners in drie kleine groepen. Geen vijanden; wp:S08 is hooguit steun.
- **Fases:** 1) **kijken:** markeer plekken die in beide tijden hoog zijn; 2) **helpen:** breng planken en een touw naar drie groepen; 3) **wachten:** laat het water
  in een zichtbaar ritme zakken en steek samen over; 4) **terugzien:** kijk wat `Hattem.Schuur` in 2026 heeft veranderd.
- **Omgeving:** planken, hekken, palen, oude dijk, nieuw asfalt en twee vaste waterhoogtes. Geen zwemgedeelte of onzichtbare stroom die de speler verplicht meesleurt.
- **Tegenspel:** elk veilig stuk heeft een duidelijk symbool, geluid en ondertitel. Water komt pas na een herhaald signaal op.
- **Krachten/anders:** duw een losse plank of luister naar mensen om te horen wie hulp nodig heeft. Zonder kracht doen bewoners die planken met jou.
  Ruben wijst vanaf de andere kant. **Talora is nog niet ontmoet.** De slice heeft nog geen terugdraaien.
- **Uitweg/falen:** kies een rustige route om alle groepen te helpen. Water kost hooguit goederen. Als je te laat bent, wachten groepen op een veilige plek; je gaat verder vanaf de laatste.
- **Grens:** vaste watervlakken, geen simulatie. Hooguit 6 bewoners dichtbij; overige op afstand. Een statisch beeld van de andere tijd kan een dure live scène vervangen.

### GV06 ★ - De man die op loon wachtte (HQ11)
**Ilyas is geen endbaas die dood moet.** Hij draagt wp:Z01, wp:K07 en wp:A07. Drie helpers hebben samen wp:Z03, wp:D06, wp:S01, wp:B01, wp:H02, wp:A06 en wp:A11.
Anderen hebben gewone wapens, met wp:S06, wp:D05, wp:K09, wp:W03, wp:H01 en wp:A12 als mogelijke verschillen; nooit allemaal tegelijk.
- **Fases:** 1) laat de partijen uitspreken wat ze kwijtraakten; 2) wie wil, kan oefenen, dreigen of vechten op open terrein; 3) na een verloren houding vraagt
  Ilyas om een oordeel van **zijn eigen mensen**. Parvin laat zien dat er verschillende meningen zijn. Dan worden afspraken vastgelegd.
- **Omgeving:** vuur, lage balken, drie ingangen, veilige plek voor papieren. Nooit een brandend kamp als spektakel.
- **Tegenspel:** Ilyas kondigt zijn zware slag aan met een pas achteruit; breek zijn houding nadat hij slaat. Helpers stoppen als de kist of hun vluchtweg wordt veiliggesteld.
- **Krachten:** luisteren kan twijfel over het loon verraden. Overnemen van Ilyas verbreekt het gesprek niet: daarna vragen mensen waarom hij anders deed. Terugdraaien is nog niet geleerd.
- **Talora:** aanwezig, vergelijkt rekening en bewaakt haar eigen grens. **CH02** bij Mansur werkt alleen vóór het gesprek. Talora kan ook een waarschuwing of schot
  geven, maar blijft uit de kring en is nooit verplicht. Hamani ziet nu dat haar glimlach iets kan openen. Dat geeft hem echte twijfel.
- **Uitweg/falen:** Esters brief en Parvins briefje; werk, bewonersoverleg of vrije doortocht. Geef je je over, dan leidt Nazdar het gesprek. Bij nederlaag vertrekt niemand zomaar met de kist; je begint na dit gesprek opnieuw.

### GV07 ★ - Schaduw boven de kloof (HQ12)
Een luipaard (dr:Z27) beschermt twee jongen. **Vecht nooit met de jongen.** Het gaat om ruimte geven, niet om een prooi doden.
- **Groep en wapens:** één volwassen dier dichtbij en twee jongen buiten de kring. Hamani heeft wp:S08; Talora gebruikt wp:B01 met wp:P07 alleen om een geluid te maken.
- **Fases:** 1) sporen, vallend grind en waarschuwingsgeluid; 2) bij te dichtbij komen een duidelijke sprong en direct een terugtrekweg; 3) als je afstand houdt of het
  dier haar jongen kan bereiken, verdwijnt het naar boven.
- **Omgeving:** vluchtpad, hoge rots, geluid aan de zijkant, uitgang naar G en een rustige plek. Je kunt ook omkeren en via het westen gaan.
- **Tegenspel:** pauzeer, stap opzij, houd de staf voor je of maak afstandsgeluid. Een sprong heeft een aanloop, schaduw en ondertitel.
- **Krachten:** duw een losse plank als scherm. Dieren niet overnemen of influisteren; luisteren is ❓ en niet nodig. Terugdraaien is nog niet geleerd.
- **Talora:** aanwezig, ziet sporen en maakt geluid. Daarna is R1: haar enige goede kaart ligt al open vóór Hamani zijn geheim deelt.
- **Uitweg/falen:** wachten, omweg, geluid. Als Hamani geraakt wordt, stapt hij met Talora achteruit; geen dood op beeld. Je begint bij de eerste sporen en hebt een rustigere route.

### GV09 ★ - De tweede tik (HQ14)
Toghan wil zeker weten dat de aktevergadering niet op geruchten draait. Hij gebruikt de **Naslaglans** (fantasyvoorwerp met wp:S01 als basis) en wp:A07 of wp:A11. Hij
vecht te voet in een afgesproken kring met publiek op afstand. **Alleen het voorwerp** geeft één seconde na een rake steek een zwakke tik op **dezelfde plek in de ruimte**.
- **Groep en wapens:** Toghan met de lans, Hamani met wp:S08. Een scheidsrechter legt de afspraken uit.
- **Fases:** 1) vraag eerst om bewijs. Of 2) ontdek de **tweede tik** met een rustig oefenmoment en blijf niet staan waar hij een steek plaatste. 3) Toghan draait om zijn eigen
  gemarkeerde plekken heen. Na een gebroken houding kijkt hij opnieuw naar de papieren. Hij vraagt voor zijn oordeel naar een getuige. Wat daarna gebeurt, hangt af van het gesprek.
- **Omgeving:** markeringen op de vloer, ruimte aan de rand, publiek, uitgang. Een tweede tik volgt nooit iemand.
- **Tegenspel:** stap van de lichtplek weg, loop langs de lange punt, breek zijn houding na zijn steek. Zijn waarschuwing is zichtbaar en hoorbaar.
- **Krachten:** luisteren geeft alleen zijn huidige gedachte, duwen kan een losse mat wegduwen. Hij weerstaat overnemen in deze scène. Terugdraaien kan, maar leert niemand
  anders iets; één tik mag door terugdraaien **niet** opnieuw uit de oude tijd komen. Zijn magie-achtige voorwerp doet het voor iedereen hetzelfde.
- **Talora:** aanwezig. **CH04 mislukt altijd.** Ze laat het zonder schaamte bij een gewone bewijsvraag of wijst gevaar aan; ze schiet niet in de kring. Haar keuze over de meetfout
  volgt na dit gevecht/gesprek. Haar gezicht als marktgezicht of echte gezicht staat nooit centraal in een aanval.
- **Uitweg/falen:** akte/getuige kan hem laten meewerken (`Toghan.Kant = 1`), vragen om neutraliteit (`Toghan.Kant = 2`), of na een eerlijke kring vertrekken (`Toghan.Kant = 3`). Verliest Hamani, dan mag hij
  alsnog de papieren tonen. De akte gaat door.

### GV10 ★ - De drie stromen (HQ15)
In de oude waterbak onder S vormt zich **Stroomnaad** (dr:F03): een scheurvorm met losse ringen van steen en kabel. Het is
geen krokodil, draak of religieus wezen. **Het doel is water rustig maken, niet iets doden.**
- **Groep en wapens:** één omgevingswezen, geen bemande aanval. Nooit een echte zee of zwemstuk.
- **Fases:** 1) zie drie golven van links, midden en rechts; 2) zet een schuif op een gunstige stand en ga over een vaste brug; 3) als de drie ritmes gelijk lopen, valt de naad
  zachtjes uit elkaar. Een mislukte volgorde maakt het waterritme trager, zonder dat het lichaam je achtervolgt.
- **Omgeving:** drie vaste waterstanden, schuiven met lichte/hoorbare signalen, brede loopbrug en noodtrap. K's drinkwater en de
  zeven waterdeuren horen hier niet bij.
- **Tegenspel:** aflezen, wachten, oversteken of handmatig sluiten. Geen misselijkmakende camera; stuit je op een gebogen beeld, dan blijft je scherm gecentreerd.
- **Krachten:** duw een stroef stuk van een schuif. Luisteren of overnemen werkt niet. Terugdraaien kan drie losse schuiven bijstellen, niet een vast besluit of de handregel.
- **Talora:** aanwezig, leest golfafstanden en kan zelf één schuif doen. Ze vergist zich een keer en corrigeert dat hardop: een stap in haar eigen verhaal. Als zij niet schuift, doet Yadgar dat buiten de bak.
- **Uitweg/falen:** lees, wacht of verstel met de hand. De trap blijft open. Verlies = een rustiger waterniveau en eerder gevonden schuiven blijven bekend.

### GV12 ★ - De derde tijd (HQ18)
De **Drietorsie** (dr:F14) is **geen dier uit een godsdienstig visioen**. Zij heeft drie draaiende delen met een lege kern: één volgt 1535, één 2026 en één een moment tussen beide. Er zijn geen hoorns, kronen of
teksten. Hamani moet de drie delen in hetzelfde rustige ritme brengen.
- **Groep en wapens:** één breukwachter in één kleine machinekamer. Hamani, Talora, Sepideh en Ruben zijn aanwezig; geen wapens.
- **Fases:** 1) zie en hoor welke ring het begin geeft; 2) breng twee delen gelijk met kleine veilige schakelaars; 3) wacht tot Ruben de overbelaste schakel vasthoudt, zodat Hamani weg
  kan stappen. Zijn **daad is gemeend**; 4) breng de laatste ring gelijk. De Drietorsie wordt kleiner, en Ruben ziet een meting die tot jaren kan reiken.
- **Omgeving:** drie kleuren **plus** drie vormen en geluiden, afgebakende ring, twee uitgangen en een noodzetting.
- **Tegenspel:** elke slinger begint met een ringpatroon; wacht tussen twee uitslagen. Een fout geeft één extra ritmische cyclus, geen dodelijke straf.
- **Krachten:** duwen kan een los deel op zijn plek houden. Dit wezen heeft geen gedachten om te beluisteren en is niet over te nemen. Terugdraaien kan hooguit één fase herstellen; Ruben ziet daarbij een meetsprong.
- **Talora:** aanwezig, rekent de volgende veilige tussenpoos uit. **Alleen als zij dit aanbiedt**, kan Hamani één kort ritmesignaal uit haar gedachten horen. Na twee tikken stopt het. Weigert
  de speler, dan wisselen ze hetzelfde signaal met een meetkoord. Beide opties hebben dezelfde kans en beloning.
- **Uitweg/falen:** Sepideh schakelt naar de langere, manuele volgorde. Iedereen trekt zich tussen fases terug. Het gevecht eindigt als de lijn stabiel is, niet als iemand sterft.

### GV14 ★ - De lege kist (HQ20)
**Een gespreksontmoeting zonder wapens.** Maud en Felix weten iets over het transport. Ze zijn geen massaal bewapend misdaadleger. Hamani en Talora willen weten waar het astrolabium,
de opname en de papieren heen gaan.
- **Groep en wapens:** Maud, Felix, twee beveiligers, Hamani en Talora; Tijn kan later meedoen. In 2026 geen open wapens en geen namaakwapens als pressiemiddel.
- **Fases:** 1) kijk welke twee beweringen over de herkomst elkaar tegenspreken; 2) laat iemand zelf een leverkopie erbij halen; 3) kies of Maud meehelpt, wordt gemeld of vertrekt. De gevonden kopie
  is in elk geval genoeg voor de handleiding.
- **Omgeving:** lichte zaal, lege kist, etiketten, twee deuren en papieren. Geen dief-rol als beloning; stap naar achteren als iemand gespannen raakt.
- **Tegenspel:** onjuiste papieren, stilte en Mauds afleiding. Geef iemand de tijd, zoek ondersteunend bewijs of vertrek via Omid.
- **Krachten:** geen overname: te druk en alles wordt gefilmd. Luisteren is geen bewijs en Maud merkt jullie reactie. Niets wordt gestolen of vernietigd; het astrolabium is al weg.
- **Talora:** aanwezig. **CH06** kan Felix eerlijke leverinformatie laten geven. **Maud ziet het spel direct** en vergelijkt het met haar eigen vak. Talora maakt van haar geen grap
  of slachtoffer en zegt liever wat ze echt bewijst. Zonder charme helpt Tijns vervoerbon.
- **Uitweg/falen:** toegestane meldingen, een ruil van informatie, rustig vertrek of kopie van Sepideh. Word je gestopt, dan komt Noor met haar archiefrecht of Tijn met zijn bon. Het bewijs kan **nooit** definitief verdwijnen.

### GV16 ★ - Twee oevers (HQ23)
**De finale is geen wapengevecht.** Ruben heeft twee verbindingen met de oude machine ingesteld: de **linkeroever** (12 maart) en de
**rechteroever** (nu). Het uit elkaar gaan van beide kan een venster openen of losmaken wat Laleh veiligstelde. Ruben schreeuwt niet: hij legt uit waarom hij Laleh niet nog een keer wil laten gaan.
- **Groep en wapens:** Ruben, Hamani, Talora en Ineke op afstand, zonder wapens. Laleh verschijnt later in het venster. Geen enkel gewapend
  leger bewaakt de ruimte.
- **Fases:**
  1. **Maak beide lijnen veilig:** lees rustige lampen, zet drie schakels in een goede volgorde en geef Ruben ruimte om weg te gaan. Als je zijn plan snel wilt tegenhouden, zet hij een extra stap terug en ontstaat een risico.
  2. **Laat Ruben reageren:** bewijs uit HQ20, hoe je Shokufehs waarheid behandelde, zijn vriendschap en `Astrolabium.Gegeven` openen gesprekskeuzes. Geen score of "doodsbalk".
     Vraag, toon, wacht of breek het gesprek af. Alleen tijdens de eerste waarschuwing in deze fase kun je hem overnemen; dan eindigt het als het overnemen stopt, en hij voelt dat iemand anders zijn stem gebruikte.
  3. **Houd de hendels rustig:** Ruben probeert door de tweede opening te gaan. Pak of duw losse kabels uit de weg, zet een stap terug bij een oplichtend teken en geef
     hem opnieuw ruimte. Een gewone knie-/duwaanval is geen route om het plan echt op te lossen.
  4. **Luister naar Laleh:** het venster wordt helder. Haar 41 tellen gaan langzaam voorbij omdat haar tijd anders loopt. Talora houdt een teller bij, maar ze kan niet alles voor Hamani
     opvangen. Laleh kiest om door te gaan. Vraag **haar** wat ze wil, niet wat Ruben graag hoort.
  5. **Kies en laat kiezen:** beslis Ruben's afhandeling, vraag Talora's mening als je wilt en kies een einde. Bij einde 4 bevestigt de speler tweemaal dat Ruben mag doorgaan. Talora verlaat op dat moment
     haar meetplek, voordat Hamani erachter komt of hij gelijk had. Laleh wordt **niet** teruggetrokken. Zij loopt zelf door het venster om te helpen met de schade.
- **Omgeving:** veilige loopruimte, twee grote maar eenvoudige hendels, één venster, ankerlijn en uitgang. Alles heeft een geluid, tekst en vorm. Er is geen tijd die zomaar bevriest, bruggenpuzzel of monsterleger.
- **Tegenspel:** stap weg als een hendel brandt, verplaats een los kabelblok, gebruik de noodstop na fase 1. Elk gesprek gaat verder bij een van de twee veilige lijnen.
- **Krachten:** luisteren bevestigt geen schuld; Ruben kan rekenen, denken of zwijgen. Duwen kan alleen losse kabels verplaatsen. Overnemen heeft gevolgen voor
  `Ruben.Lot` en hoe Talora en Laleh reageren. **Terugdraaien staat uit** omdat het astrolabium in de machine zit. Je kunt Laleh niet door het venster overnemen. De finale is zonder enige kracht uit te spelen.
- **Talora:** aanwezig; ze spreekt Ruben en Hamani aan, kijkt naar haar meetwerk en gebruikt **geen charme op Ruben**, want hij rouwt. Ze gaat bij einde 1-3 door met het meetwerk waaraan ze begonnen was. Bij einde 4 stopt ze direct. Haar keuze voor haar huis en relatie blijft van haar, ook als ze geliefden zijn (R6).
- **Ruben:** kies voor tijd, bewijs en een echt gesprek om getuigenis (`Ruben.Lot = 1`) of zwijgen met bewijs (`Ruben.Lot = 2`) mogelijk te maken. Na een overname of als je hem zonder gesprek vastzet, kan hij vluchten (`Ruben.Lot = 3`). In einde 4 is
  het altijd `Ruben.Lot = 4`. Niemand hoeft te sterven.
- **Uitweg/falen:** bij te veel onrust begin je opnieuw bij de laatste veilige lijn met de vastgelegde keuzes. Een gesprek zonder nieuwe bekentenis kan via de aanwezige bewijzen toch een afloop krijgen. Een per ongeluk aangeraakte
  hendel start nooit einde 4. Alle vier de eindes hebben een andere bevestiging; je leest altijd eerst de prijs.
- **Grens:** hooguit 4 mensen, één groot licht en **één venster**. Maak het venster vooraf op: een vaste scène of lage resolutie; geen twee volledige live werelden. Gebruik dit systeem later ook voor de epiloog.

## 5. Tien gewone dieren als rustige ontmoeting

Deze ontmoetingen zijn zijsfeer en geen nieuwe gevechten. Ze testen wanneer een dier weg mag blijven:
1. **dr:Z08** wil niet opstaan. Salim vindt de knellende riem.
2. **dr:Z12** jaagt op muizen bij de meelvoorraad in K.
3. **dr:V09** bekijkt een glimmende penning, maar steelt geen verplichte sleutel.
4. **dr:R02** waarschuwt in G. Je loopt er met ruimte omheen.
5. **dr:I25** blijft onder een steen. Wie eerst kijkt, hoeft er niet langs.
6. **dr:I01** nadert een veld. De boeren kiezen zelf of ze afdekken, lawaai maken of wachten.
7. **dr:I10** heeft een nest in de kloof. Er is een omweg.
8. **dr:Z16** rent weg als de groep te dichtbij komt.
9. **dr:V27** vliegt op en verraadt de veiligste plek niet altijd.
10. **dr:Z38** loopt in 2026 langs een oud raampje: herkenbaar, maar niet bezeten.

## 6. Dekking van alle wapens en dieren

"Dekking" = dit ID krijgt later een plek in het spel. Dat kan ook handel, vitrine, kleding, achtergrond of een
minigame zijn. **Niet alles komt in de hoofdquests.** Fase A/B/C en de respectregels uit de onderzoeksbestanden
blijven gelden. Een streepje (`Z01-Z05`) betekent alle nummers daartussen, met dezelfde soort code.

### 6.1 Alle 108 wapensoorten (`wp:`)

| Waar | Codes | Gebruik |
|---|---|---|
| **Hoofd- en zijquests** (HQ01-HQ15, ZQ07, ZQ08, ZQ15) | wp:Z01, wp:Z03, wp:D05-D06, wp:S01, wp:S06, wp:S08, wp:K06-K07, wp:K09, wp:B01, wp:P03-P05, wp:P07, wp:W01-W03, wp:H01-H03, wp:H05, wp:A06-A07, wp:A11-A12 | Gewone verschillende rollen; kleine groepen; bij ZQ15 alleen waarschuwing |
| **Oefenplek K, jager of karavaan** (later) | wp:Z05, wp:D01-D03, wp:S03-S05, wp:K04, wp:K10, wp:B02-B03, wp:P01-P02, wp:P08, wp:V03, wp:H06, wp:A01-A05, wp:A13-A15, wp:A20 | Losse NPC's, demonstraties en opdrachten; niet allemaal tegelijk |
| **Stadswacht, Bronrots of belegeringsscène** (stad fase C) | wp:Z02, wp:Z04, wp:Z06-Z07, wp:S02, wp:S07, wp:K01-K03, wp:B04-B06, wp:V01-V02, wp:V04-V07, wp:G01-G14, wp:H04, wp:H07-H08, wp:A08, wp:A10, wp:A16-A19 | Wachten, één aangewezen kanonploeg, vaste objecten, oude buit of scène; geen vrij bestuurbare kanonnen |
| **Museum, hofvitrine of herkomstvraag** (1535 en 2026) | wp:Z08-Z12, wp:D04, wp:K05, wp:K08, wp:A09 | Uniek stuk met eigenaar of replica met uitleg; geen buit uit graven |
| **Kleine minigame of vaste scène** | wp:B07-B08, wp:P06, wp:P09, wp:W04-W06 | Boogspel, vogeljacht zonder beloning voor beschermde dieren, of rustige historische scène; W05 heeft geen gif |

T01-T12 (twijfelgevallen) horen **niet** bij de 108. Ze krijgen eerst een bronkaart. Schrappen mag alleen met akkoord van
de gebruiker.

### 6.2 Alle 150 dieren en breukwezens (`dr:`)

| Waar | Codes | Gebruik |
|---|---|---|
| **Hoofdquests** | dr:Z01, dr:Z04-Z06, dr:Z08, dr:Z11, dr:Z22, dr:Z27, dr:Z36, dr:V09, dr:V22, dr:V24, dr:V28-V29, dr:R11, dr:R16, dr:I13, dr:I24, dr:I26, dr:F03, dr:F08, dr:F12, dr:F14 | Sfeer, aanwijzing, vermijdbaar dier of duidelijk fantasiewezen |
| **Zijquests** | dr:Z02-Z03, dr:Z12, dr:Z29, dr:R17, dr:V01, dr:Z38 | Kudde, wolven, kat, veilige weg of meetgeluid |
| **Kloof, G en ruïnes** | dr:Z18, dr:Z21, dr:Z24, dr:Z30-Z33, dr:V02, dr:V04, dr:V06-V08, dr:V10, dr:V14-V15, dr:V17-V18, dr:V20, dr:R01-R09, dr:R12-R14, dr:I05-I09, dr:I11, dr:I14, dr:I25, dr:F01, dr:F05-F07, dr:F09-F11, dr:F13, dr:F15-F20 | Achtergrond, nacht, sporen, kleine ontmoeting of late breukplek; nooit een heilige vijand |
| **Steppe, velden, rivierbos en bergen** | dr:Z07, dr:Z10, dr:Z13-Z17, dr:Z23, dr:Z25-Z26, dr:Z28, dr:Z39-Z41, dr:V03, dr:V05, dr:V11-V13, dr:V16, dr:V19, dr:V21, dr:V23, dr:V25-V27, dr:V30-V31, dr:V36, dr:R10, dr:I01-I04, dr:I10, dr:I12, dr:F02, dr:F04 | Groot of beschermd dier alleen als het bij de plek past; VER/VAT voor verre groepen; grote breukwezens altijd te vermijden |
| **K, erven, bazaar, handel of herkomst** | dr:Z09, dr:Z19-Z20, dr:Z34-Z35, dr:Z37, dr:V32-V35, dr:R15, dr:W01, dr:W03-W10, dr:I15-I23 | Vee, reiziger, menagerie, product, geneeskundige prop, geluid of museumstuk |
| **Vast breukbeeld van de zee** | dr:W02 | Alleen een schaduw of rug in een laat breukbeeld. Er ligt geen zee bij Shekaf |

**Respect:** breukwezens zijn losse Exoworld-vormen. Bewoners zeggen niet dat heilige teksten over onze breuk gaan. De onderdelen
F11-F16 worden geluid, beweging of ritme en geen kopie van een religieus visioen. Er zijn geen gebeds-, offer- of
kruisaanvallen. Laat kenners en gelovigen meelezen vóór de definitieve tekst ❓.

## 7. Voordat je iets kunt bouwen

- [ ] Maak eerst één stafoefening op `L_Proving_Flat`. Test een gewone afweer zonder krachten.
- [ ] Meet GV01, GV03 en GV05 met dezelfde camera en kijk naar 30 fps. Meet daarna pas grote vijanden of kanonnen.
- [ ] Speel elke ontmoeting zonder Talora, zonder krachten en zonder charme. Probeer ook alle opties na verlies, terugkeer en herladen.
- [ ] Test Talora's terugtrekplek, deuren, boogbaan, wisselende tijd en het draaiboek. Zij mag nergens verplicht worden.
- [ ] Laat wezens, mensen, kleding en geloof beoordelen door de mensen over wie het gaat, niet alleen via een online filter.
