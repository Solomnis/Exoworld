# Open ruimtes in en om Hattem, 1535: wat komt er? (ew-designer, 2026-11-07)

Dit stuk hoort bij het roadmappunt "Open ruimtes invullen" en "Huizen mooier: lelijke zijkant -> tuin". Het gaat over de
feedback in `Feedback/7-11-2026/`. Tekens zoals in het referentieboek: ✅ bron, ⚠️ bron maar plek of omvang afgeleid,
❓ aanname of ontwerpkeuze. Bronnummers staan in `REFERENTIEBOEK_1500.md`. Omrekening: UE X = (RD_x − 201330)·100,
UE Y = (498760 − RD_y)·100 (cm; X oost, Y zuid).

## Uitvoerlijst (kort, in volgorde)
1. **Terrein (techart, `build_hattem_heightmap.py`):** vul de rechthoekige kuilen tussen de grachten bij de Dorppoort op
   (RD 201080–201130 × 498745–498790, tot ~3,0 m NAP). Haal ook de natte vlekken daar uit `water_mask.npy`. Zet de
   smalle geul in de zuidoosthoek (x ≈ 201476–201492, y 498612–498720, 2–3 m diep) terug naar maaiveld, of maak er
   een ondiepe goot van (≤ 0,4 m). De heuvel bij de Verkentoren blijft staan: dat wordt de wal.
2. **Blockout (designer + techart, `blockout.json`):** voeg een sleutel `open_spaces` toe: polygonen met een `type`
   (`werf`, `hof`, `boomgaard`, `varkenshof`, `wal`, `doelen`, `erf`) en de plekken van de props (zie §1–3 en §4).
3. **Landmasker (`build_hattem_landmask.py`):** binnen de muur worden alleen de echte straten en de walgang `pad`. Erven
   worden gras of tuinaarde: moestuinbedden via het akkerkanaal (G) met de ploegrichting (B) als bedrichting. Werf en
   varkenshof krijgen modder (R). Hierdoor verdwijnt het kale zand.
4. **Nieuwe generator `Tools/Blender/generators/erf_1535.py`:** vlechtheg (2 en 4 m, hek-poortje), moestuinbed,
   kippenren met hok, houtstapel (tegen een muur), waslijn met palen, putwip, afdak/aanbouw (lessenaarsdak), mesthoop,
   strokorf met bijenschans, varkenskot, bank. Hergebruik `props_1535.py` (ton, kuip, kar, schop, hooivork, hakblok,
   zak) en `market_1535.py` (manden, waterput).
5. **Nieuwe generator `Tools/Blender/generators/doelen_1535.py`:** doelheuvel met schijf, schutterskeet, papegaaistang
   (wip) met houten vogel, schragen en bank. Voor de werf: stapels baksteen, balken op klossen, kalkkuip, zaagbok,
   kraan/lier.
6. **Begroeiing (`build_hattem_scatter.py`):** nieuwe categorie `tuin` (fruitbomen, kool/kruiden, vlier, brandnetels
   bij de mesthoop). Verhoog de grens van `stad_bomen` van 10 naar ~40, alleen in de `open_spaces`. Er is nog een mesh
   voor een fruitboom nodig (appel/peer, laag en breed) en een voor kool/kruiden.
7. **Plaatsing (nieuw `Tools/Unreal/setup_hattem_erven.py`, zoals `setup_hattem_market.py`):** leest `open_spaces` en de
   erfregel (§4) en zet de props op maaiveld.
8. **NPC's (`setup_npcs.py` / dagritme, later Smart Objects):** routinestops voor de metselaar en de timmerman (werf),
   een tuinvrouw en een varkenshoeder (hof), en de schutters (zondagmiddag op de doelen). Maak praatplekken bij de put
   (zie `NPC_GROEPSGEDRAG.md` L2).
9. Pas daarna: quests en verborgen hoekjes (§1–3, "Spel").

---

## 0. Waar zijn de screenshots? (vaststelling)
| Screenshot | Wat te zien | Plek | Zekerheid |
|---|---|---|---|
| *Bedenk hoe dit stuk groot open ruimte leuk benut kan worden* | De speler staat binnen de muur. Voor hem staat een vierkante poorttoren met doorgang en twee fakkelpalen, rechts daarvan op ~25 m een ronde toren. Links staan een groot huis en een klein huisje tegen de muur. De grond is kaal zand en loopt op naar de muur | **Binnenterrein bij de Waterpoort** (poort RD 201519, 498705; Bourgondische toren 201505, 498683, 26 m zuidelijker, dus rechts als je naar het oosten kijkt). Het kleine huisje is het pand van ~5 m bij 201512, 498720. Kijkrichting oost-noordoost vanaf ~201475, 498680. Open deel ~**RD 201460–201515 × 498645–498705** = **UE X 13 000…18 500, Y 5 500…11 500** | ⚠️ (de Hoenwaardsche poort heeft ook een ronde toren aan de zuidkant, maar daar staan huizen tot tegen de poort) |
| *Nog een stuk open ruimte* | De speler staat tussen huizen, voor hem is een open zandvlak met een bult. In het midden staat een ronde toren, rechts loopt de muur naar voren. Achter de muur ligt vlak groen land | **Zuidoosthoek bij de Verkentoren** (201465, 498632). Kijkrichting zuidoost vanaf ~201435, 498690. De bult is in AHN tot +7,5 m tegen de muur (omgeving +5 m). Open deel ~**RD 201445–201495 × 498615–498670** = **UE X 11 500…16 500, Y 9 000…14 500** | ⚠️ (de bult en de ronde toren in het midden passen alleen hier) |
| *wat komt hier* | Gras, met rechthoekige kuilen en wallen. Water links en rechtsboven | **Tussen de binnen- en de buitengracht, net ten zuiden van de Dorpsweg bij de Dorppoort.** De kuilen liggen op RD 201085–201125 × 498752–498782 (bodem ~1,9 m, rand ~3,0 m NAP); UE X −24 500…−20 500, Y −2 200…+800. Links ligt de buitengracht, rechtsboven de binnengracht. De kuilen staan zo in de AHN (modern, vermoedelijk vijvers of een tuin ❓) en `water_mask.npy` ziet ze deels als water | ✅ (plek in de hoogtekaart gemeten) / ❓ (wat de kuilen nu zijn) |
| *Ik vind deze kant van het huisje niet mooi…* (context) | Een kale bakstenen zijgevel met één venster en één deur, aan een open zandvlak | Algemeen probleem, zie §4 | — |

De twee open stukken binnen de muur liggen dus naast elkaar en vormen samen het **hele zuidoostelijke binnenterrein**
(~100 × 90 m). Dat is nu kaal zand, omdat het landmasker binnen de muur alles wat geen huis is als `pad` tekent.

## Wat weten we over onbebouwde grond in Hattem rond 1535?
- **Doelen tussen de grachten:** "Tusschen deze grachten lagen de doelen der schutters" [21, inl. p. 98] ✅. De stad
  betaalt "den olden schutten ... doe sie die papegoy schoten" (1470/71) en noemt "der jonghen schutten doell"
  (1470/71) [21] ✅. Er waren dus twee schutterijen (oud en jong), elk met een eigen doel, en er werd op de papegaai
  geschoten. De schutters schoten op feestdagen: "des hiligen dages gaen schieten ter doelen" [21] ✅. Wapens: de
  stad betaalt "totten vromden armburste" (kruisboog, 1467/68) en "den schutten hair covelen" (kogels, 1478/79) [21] ✅.
  Kruisboog en vuurwapen bestonden dus naast elkaar.
- **De wal:** "den jonge schutten geschenct 1 ton biers, dat sye den wal to dege solden maken" (1485/86) [21] ✅.
  Achter of tegen de muur lag een aarden wal, en het kasteel lag "binnen den wal" [21] ✅. Dat de bult bij de
  Verkentoren een rest van die wal is, is niet bewezen ❓. Het past wel bij de ligging tegen de muur.
- **Een hof in het bolwerk:** "Item van den hof int bolwerck 2 ℔" (ontvangst, pacht) [21] ✅. De stad verpachtte dus
  een tuin "in het bolwerk". Dat bolwerk lag waarschijnlijk buiten de Nieuwstadpoort ("dat bolwerck buten der
  Nyerstatpoirte") ⚠️. Er was ook een **Bolwerkstoren** in de zuidmuur, naast de Verkentoren [21]. Een stadstuin aan de
  zuid(oost)kant is dus plausibel ⚠️.
- **Het Heilige Geest had een hof in de Nieuwstad** ("bij des Hilligen Geestes hoff in der Nijstat", 1473/74) [21] ✅:
  instellingen hadden tuinen aan de zuidkant.
- **Vleeshuis:** een overdekte hal, door Hoefer "vermoedelijk" bij de Nieuwstadpoort geplaatst [21] ⚠️.
- **Waterpoort:** "vermoedelijk aan de oostzijde", met een trap vanaf de Streng. Ze werd door een poortwachter "up ende
  toe geslaten" (1463/64), en er werd aan getimmerd (1481/82) [21] ✅. Materiaal kwam over het water: grijze steen
  over de IJssel, stenen van Windesheim, kalk uit Zwolle [21] ✅. Een opslag- en werkplaats achter de Waterpoort ligt
  dus voor de hand ❓.
- **Beeld van de stad:** de reconstructie van Kouwenhoven (2010) toont tuinen en boomgaarden aan de zuidkant [29] ⚠️
  (een tekening, geen bron). Kleine ommuurde steden hadden in de 16e eeuw veel onbebouwde erven met moestuinen,
  boomgaarden, stallen en bleekvelden binnen de muren (algemeen beeld, o.a. de stadsplattegronden van Van Deventer
  [20]) ⚠️. Voor Hattem zelf is de kaart van Van Deventer nog steeds niet bekeken ❓.
- **Varkens in de stad:** in laatmiddeleeuwse steden gewoon en vaak in keuren aan banden gelegd (algemeen) ⚠️. De naam
  **Verkentoren** kan van *verken* (varken) komen ❓. Dat is niet bevestigd, maar wel een mooi aanknopingspunt.

---

## 1. Plek A: de Waterpoort-werf (binnenterrein bij de Waterpoort)
**Ligging:** RD 201460–201515 × 498670–498705 (UE X 13 000…18 500, Y 5 500…9 000), maaiveld ~4,7–5,0 m. Het
oostelijke stuk tot ~6 m van de muur blijft vrij als **walgang** (verdediging en de weg naar de torens) ❓.

**Wat komt er (voorstel):** de **stadswerf**. Hier komt het bouwmateriaal binnen dat over de Streng wordt aangevoerd,
en hier werken de stadsmetselaar en de stadstimmerman aan muur, poorten en torens.
Historisch: de ambachten (metselaar meester Bernt, timmerlieden, leidekker, kalk, stenen en leien) staan ✅ in de
rekeningen [21]. De werf op deze plek is ❓ (ontwerpkeuze, logisch bij de Waterpoort).
- **Gebouwen/props:** een open **timmerloods** (houten stijlen, rieten lessenaarsdak, 10 × 5 m) tegen de
  noordkant. Verder: balken op klossen, een **zaagkuil** of zaagbok met schulpzaag, **stapels baksteen**
  (kloostermoppen, rood), een stapel leien, een **kalkkuip** en een mortelbak, kuipen, kar(ren), een ladder tegen de
  muur, een **houten kraan met lier** of treerad (klein, bij de poort, om vracht van de trap te takelen ❓) en
  een steiger tegen de Bourgondische toren (die is "in onderhoud").
- **Vegetatie:** weinig. Vertrapt gras en modder bij de poort, brandnetels en vlier in de hoek, één oude eik of
  lindeboom als schaduwboom ❓.
- **NPC's:** de metselaar (mortel mengen, stenen sjouwen), de timmerman (zagen), een knecht met de kar, en de
  poortwachter die de Waterpoort 's ochtends opent en 's avonds sluit ✅ [21]. 's Middags zitten ze bij een ton
  bier op de balken (praatkring L2).
- **Spel:** (a) klimroute over de balkstapels en de steiger naar de weergang (traversal, `AEWLadder`); (b) klusjes
  zoals stenen dragen of een kar duwen (`AEWPushable`) voor geld of reputatie; (c) een quest "de Waterpoort 's nachts":
  wie laat er na sluitingstijd iets binnen? (smokkel over de grens tussen Gelre en Habsburg). Verborgen hoekje: de
  ruimte onder de timmerloods, of een gat in de muur achter een stapel balken.
- **Techniek:** `open_spaces` type `werf`. Het landmasker geeft modder (R) bij de poort en vertrapte grond. Props uit
  een nieuw onderdeel van `erf_1535.py` (bouwmateriaal) plus `props_1535.py` (kar, kuip, ton, schop, hakblok). De
  steiger kan uit dezelfde balk-functies. De geul (x ≈ 201476–201492) dichtmaken, of er een open **goot** van maken
  die regenwater naar de Waterpoort afvoert ❓.

## 2. Plek B: de hof bij de Verkentoren (zuidoosthoek)
**Ligging:** RD 201445–201495 × 498615–498670 (UE X 11 500…16 500, Y 9 000…14 500). Hierin ligt de bult (tot +7,5 m)
tegen de muur tussen de Bolwerkstoren en de Verkentoren.

**Wat komt er (voorstel):** een **stadshof met boomgaard en moestuin** (verpacht, zoals "den hof int bolwerck" ✅/⚠️
[21]), met daarachter de **wal** en in de hoek een **varkenshof**.
- **De wal (de bult):** een met gras begroeide **aarden wal** tegen de muur, met een pad omhoog naar de
  Verkentoren. Bovenop heb je een uitzichtpunt over de Nieuwstad, het Veen en de Hoenwaard. De wal bestond ✅ [21]; dat
  deze bult er een rest van is, is ❓.
- **Boomgaard (noordelijke helft, ~30 × 25 m):** 8–12 lage, brede **appel- en perenbomen** in losse rijen, gras
  eronder, een **bijenschans** met 3–5 strokorven (strokorven zijn in de 16e eeuw gangbaar ⚠️), een bank, een ladder
  tegen een boom en manden met fruit (in het najaar).
- **Moestuin (westkant, tegen de achtergevels van de huizen op 201441–201447):** bedden van ~1,2 m breed met paden
  ertussen, kool, rapen, uien, peen (geel of paars ❓, zie `MARKT_1535.md`), kruiden en bonen aan stokken, een
  **vlechtheg** van wilgentenen eromheen met een poortje, een **putwip**, een regenton, gereedschap en een
  tuinhuisje of afdak.
- **Varkenshof (hoek bij de Verkentoren, ~12 × 10 m):** een laag **varkenskot** met plankenhek, modder, een trog
  en 2–4 varkens ❓ (de naam Verkentoren ❓). Een **mesthoop** zo ver mogelijk van de put.
- **NPC's:** een tuinvrouw of pachter (wieden, water halen bij de put, kool snijden), een kind dat de varkens voert of
  hoedt (`NPC_GROEPSGEDRAG` L5), en 's avonds een wachter op de Verkentoren. Bij het vleeshuis (als we dat bij de
  Nieuwstadpoort zetten ⚠️ [21]) komt af en toe een slager varkens ophalen.
- **Spel:** (a) een rustige, mooie plek bij zonsopkomst, met het uitzicht vanaf de wal; (b) verzamelen: fruit, kruiden
  (later alchemie of genezing), honing; (c) een quest met een **ontsnapt varken** door de stad (komisch,
  stadsverkenning); (d) **verborgen hoekje**: de luwe hoek tussen wal, muur en toren, uit het zicht van de straat. Dat
  is een plek voor een geheime bijeenkomst van **wederdopers** bij nacht (verhaalkeuze, want dopers in Hattem zijn ❓,
  zie het referentieboek §1), of voor een verstopte buidel. In de toren zelf zit later een interieur (roadmap
  "torens later betreedbaar").
- **Techniek:** `open_spaces` met de types `boomgaard`, `hof` (moestuin), `varkenshof` en `wal`. In het landmasker:
  boomgaard = gras, moestuin = akkerkanaal (G) met een eigen ploegrichting (B) per bed, varkenshof = modder (R), wal =
  gras met een pad (A) omhoog. In de scatter: categorie `tuin` (fruitboommesh nodig; de bijenschans, het varkenskot en
  de vlechtheg in `erf_1535.py`). De heuvel blijft; controleer alleen dat de helling naar de toren < 35° is (lopen).

## 3. Plek C: de schuttersdoelen tussen de grachten (bij de Dorppoort)
**Ligging:** de strook tussen de binnengracht (19 m) en de buitengracht (11 m), ten zuiden van de Dorpsweg. Breedte
50–60 m (bij y 498 800: x 201061–201120; bij 498 720: 201100–201151; bij 498 680: 201142–201202). Doelbaan van
~**RD 201100, 498785 → 201150, 498695** (~100 m, naar het zuidzuidoosten): UE X −23 000 → −18 000, Y −2 500 → +6 500.
De verhoging ten noorden van de kuilen (RD 201085–201115 × 498795–498815, +5,1 m) is volgens het advies van 2010
"waarschijnlijk een restant van de wal" tussen de grachten [28] ✅/⚠️. Die blijft staan, met de Dorpsweg ernaast.

**Wat komt er:** **de doelen van de oude en de jonge schutters** ✅ [21] (de plek tussen de grachten is ✅; het precieze
stuk bij de Dorppoort is ⚠️, want hier is de strook het breedst en het dichtst bij een poort).
- **Inrichting:** twee evenwijdige **schietbanen** (oude schutters: kruisboog; jonge schutters: handboog en
  haakbus ⚠️), elk met aan het eind een **aarden doelheuvel** (~2,5 m hoog, met plaggen bekleed) met een strobaal en
  een ronde schijf of "blaas" als doel. Lengte ~60–90 m ❓. Verder: een **schutterskeet** (houten huisje met afdak,
  banken, een rek voor bogen en een kist), schragen met een ton bier ✅ ("1 ton biers" [21]), en een hoge
  **papegaaistang** of wip (~15–20 m ❓) met een houten vogel bovenop ✅ (papegaaischieten [21]). Een vlechtheg of
  plankenschutting langs de Dorpsweg houdt voorbijgangers uit de schootslijn ❓.
- **Vegetatie:** kort gemaaid of begraasd gras op de banen, riet en knotwilgen langs de grachtranden (de knotwilgmesh
  staat al op de roadmap), een paar eiken bij de keet, brandnetels achter de doelheuvels.
- **NPC's:** de schutters oefenen op zon- en feestdagen ✅ [21] ('s middags, na de mis ❓), met toeschouwers in een
  halve kring (`NPC_GROEPSGEDRAG` L4). Op andere dagen: een schuttersknecht die de doelen herstelt en een herder met
  schapen die het gras kort houdt ❓.
- **Spel:** (a) een **schietwedstrijd** als minigame (kruisboog of boog), met geld, reputatie of toegang tot de
  schutterij (stadsmilitie: een ingang in de politiek van Gelre tegenover Habsburg); (b) het **papegaaischieten** als
  jaarfeest: wie de vogel afschiet is een jaar *schutterskoning* (quest en feest-scène met veel NPC's); (c) **verborgen**:
  verloren pijlen en bouten in het riet en de grachtrand zoeken (verzamelen), en een plek waar je 's nachts onzichtbaar
  de stad uit kunt via de gracht (smokkel en vluchtroute). (d) Een magie-moment hier krijgt meteen veel getuigen
  (Getuigensysteem).
- **Techniek:** de kuilen opvullen in `build_hattem_heightmap.py` (opvulvak RD 201080–201130 × 498745–498790 naar de
  rand, ~3,0 m, en zacht laten aansluiten). Twee doelheuvels erop modelleren of als mesh. De vlekken uit
  `water_mask.npy` halen (`build_hattem_water.py` / `check_water_1535.py` opnieuw draaien). Landmasker: gras, en een
  vertrapt pad (A) van de Dorpsweg naar de keet. Props uit `doelen_1535.py`. Plaatsing in `setup_hattem_erven.py`.
  Controleer of de Dorppoort-brug(gen) uit het roadmappunt "Bruggen 1535" hier aansluiten.

---

## 4. Algemene regel: kale zijgevels en binnenterreinen ("erfregel")
Historische basis: stadshuizen hadden een smalle voorgevel aan de straat en daarachter een **achtererf** met moestuin,
stal of schuur, put, beerput en mesthoop. Vrije zijmuren waren vaak blind of hadden weinig openingen (brandmuur) [14]
✅/⚠️. Erven werden afgezet met vlechtwerk of planken ❓ (algemeen beeld, Bruegel-schilderijen). Een blinde zijmuur aan
een open stuk grond is dus historisch juist. Maar het stuk grond ervoor was **gebruikt**, niet leeg. Precies dat lost de
erfregel op.

**Regel voor de techart (per huis, op `blockout.json`):**
1. **Vind vrije gevels:** een zij- of achtergevel met ≥ 3 m vrije grond tot het volgende pand of de muur (de huizen-
   generator kent dit al als `exposure`). Ligt die gevel aan een **straat** (NWB-straat binnen de ring, ±3 m), dan
   blijft de strook vrij (straatzijde). Anders hoort de grond tot het **erf** van dat huis: tot halverwege het
   volgende pand, en maximaal 15 m diep.
2. **Gevel aankleden (altijd, als de gevel > 6 m lang en vrij is), kies 1–2 uit:**
   - een **afdak/aanbouw** met lessenaarsdak tegen de gevel (2–3 m diep, riet of planken): stal, kippenhok of
     bergplaats. Dit dekt het grootste deel van de kale muur af (kans 40%);
   - een **houtstapel** (brandhout, 1,5–2 m hoog, 2–5 m lang) tegen de muur, met een hakblok ervoor (kans 50%);
   - **gereedschap** tegen de muur (ladder, hooivork, schop), een **regenton** onder de dakgoot, een **bank** bij de
     deur (kans 30% elk);
   - klimop of wilde wingerd? **Nee** (wilde wingerd komt uit Amerika ❌). Wel mag mos/vocht onderaan (staat al in de
     verwering).
3. **Erf inrichten (bij erf > 40 m²):**
   - een **vlechtheg** van wilgentenen (1,0–1,4 m) op de erfgrens, met één **poortje** naar de straat of steeg;
   - een **moestuin**: 2–6 bedden van 1,2 m breed, met de lengte haaks op de gevel (masker: akkerkanaal + richting);
   - een **kippenren** (vlechtwerk, 3 × 2 m, met een hok op palen) met 3–6 kippen (later, als er kippen zijn);
   - een **waslijn** tussen twee palen of tussen paal en gevel (linnen, hemden), bij zon (koppelen aan het weer: niet
     bij regen);
   - een **fruitboom** (bij erf > 80 m², 1–2 stuks), een **vlier** in de hoek, brandnetels bij de mesthoop;
   - een **mesthoop/beerput** achterin, ≥ 8 m van de put en van de straat.
4. **Water:** één **putwip of windasput** per 3–6 erven, op een gedeelde plek (praatplek L2: vrouwen, ochtend).
   Afstand tussen putten ≥ 25 m. Niet in de moestuin.
5. **Niet doen:** geen siergazons, geen bloemperken met sierbloemen in rijen, geen grind, geen rechte strakke hekken,
   geen tuinen aan de straatkant van de voorgevel (daar hooguit een stoep of bank), geen bomen tegen de stadsmuur
   (verdediging ❓) en niets op de walgang (~4–6 m langs de binnenkant van de muur).
6. **Variatie:** een vaste seed per huis (zoals in `hattem_houses.py`). Hooguit 1 op 4 erven is "slordig" (kar, mand,
   omgevallen ton). Zo'n 1 op 6 is "verwaarloosd" (onkruid, kapotte heg): een plek voor arme bewoners of een leeg
   huis (questhaak).

**Techniek:** de regel kan als functie in een nieuw script `Tools/Terrain/build_hattem_erven.py`. Dat schrijft een
`erven`-lijst in `blockout.json` of een eigen `erven.json` (polygonen + props + zaadjes). `build_hattem_landmask.py`
en `build_hattem_scatter.py` lezen die lijst (maskers en tuinbegroeiing), en `setup_hattem_erven.py` plaatst de props.
Voor de meshes is één generator `erf_1535.py` genoeg, met varianten per lengte. De afdakjes kunnen eventueel als
optie in `hattem_houses.py`, zodat ze één mesh met het huis vormen (geen naden, geen clipping).

## Open vragen
- De kaart van Van Deventer van Hattem (1558–1573) bekijken: tekent hij tuinen of boomgaarden in de zuidoosthoek, en
  doelen tussen de grachten? ❓
- Wat de AHN-bult bij de Verkentoren en de geul ernaast nu zijn (een latere tuin? een bolwerk?) ❓
- De herkomst van de naam Verkentoren ❓; de plek van het vleeshuis ⚠️.

## Bronnen
Zie `REFERENTIEBOEK_1500.md`: [14] stadshuizen en brandkeuren; [20] Jacob van Deventer; [21] Hoefer, *De rekeningen der
stad Hattem 1460–1487* (1895), o.a. p. 97–99, 103, 107, 124 en de rekeningen 1467/68, 1470/71, 1473/74, 1478/79,
1481/82 en 1485/86 (citaten hierboven), https://dbnl.org/tekst/_bij005189501_01/_bij005189501_01_0005.php;
[28] Cultuurhistorisch advies binnenstad Hattem (2010); [29] Kouwenhoven, reconstructie Hattem midden 16e eeuw.
Verder: `MARKT_1535.md` (putwip/windas [6], peen), `GEHUCHTEN_1535.md` (erfregels buiten de muur), `NPC_GROEPSGEDRAG.md`.
Hoogtes en plekken: eigen metingen in `Art/Terrain/Hattem_1535/heightmap_2541x2033.r16`, `water_mask.npy` en
`blockout.json` (2026-11-07).
