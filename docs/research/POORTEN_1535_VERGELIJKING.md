# Poorten van Hattem 1535: vergelijking met echte stadspoorten en kritiek als game designer

Opgesteld 2026-11-14 (ew-designer). Het gaat over de poorten v3: `Tools/Blender/generators/hattem_gates_1535.py`
(Hoenwaard, Nieuwstad, Dorppoort, Slotpoort, Waterpoort) en `hattem_dijkpoort.py`. Beelden:
`docs/lookdev/poorten_v3_veldzijde.jpg`, `poorten_v3_stadszijde.jpg` en `poorten_v3_blender.jpg`.
Zekerheid: ✅ zeker (bron) · ⚠️ waarschijnlijk · ❓ aanname of ontwerpkeuze. Bronnen staan genummerd [P1]–[P20] onderaan.

---

## 0. De vijf verbeteringen die het meeste opleveren

| # | Verbetering | Waarom | Werk | Waar |
|---|---|---|---|---|
| 1 | **Verwering en onregelmaat op alle poorten**, met dezelfde vertexkleur-aanpak als de muur v3 (vuil onderaan, mos op horizontale vlakken, regenstrepen onder sleuven en kantelen, scheve kantelen, iets bolle gevels). Daarnaast de zandsteen grijzer en vuiler, en een tufstenen voet die aansluit op de muur | Nu zijn de poorten het nieuwste in de stad, terwijl ze in 1535 al 100 tot 140 jaar oud zijn (Dijkpoort ~1400, Hoenwaard herbouwd 1463–1468 ✅ [P1]). Naast de verweerde muur ogen ze als een 19e-eeuwse restauratie | middel | `build_gate()`: `wall_weather()`/`finish()` en `organic()` uit `hattem_walls.py` overnemen (in een gedeelde module zetten); plint in `build_gate()` (nu `MI_Zandsteen` 0,35 m) vervangen door tufsteen tot ~1,3 m, met talud aan de veldzijde |
| 2 | **Hoenwaardsche poort echt naar de Sassenpoort**: veldtorens **rond onderaan en achtkant vanaf halve hoogte op een uitgekraagde boogfries**, aan de stadszijde **hangtorens (arkels)** in plaats van torens vanaf de grond, een **mezekouw met werpgaten** tussen de veldtorens, **nissen voor heiligenbeelden** boven de boog, een dakruiter met **vergulde windvanen** | Zo beschrijven de Voorloopige lijst en het monumentenregister de Sassenpoort ✅ [P2][P3]; vanen op de Hoenwaardsche poort staan in de stadsrekening van 1467/68 ✅ [P1]. Nu staan er vier achtkante torens tot de grond, dus een generiek "kasteeltje" | middel–groot | `corner_tower()`: parameter `round_to` (hoogte waar rond overgaat in achtkant) plus `corbel_frieze` rond de toren; nieuwe `hanging_turret()` voor de stadszijde; nieuwe `machicolation()` (consoles, werpgaten) in de tak `style == "sassen"`; vaan op de dakruiter |
| 3 | **De Nieuwstadpoort mag niet op de Dijkpoort lijken.** Nu hebben beide een vierkante toren met kantelen en een tentdak (zie de veldzijde-collage: bijna dezelfde). Geef de Nieuwstadpoort het **bolwerk buiten de poort** (✅ 1467/68 [P1]) en het **huisje voor de poort** (✅ [P1]), en een ander dak (schilddak met dakkapel of een houten overdekte weergang) | Herkenbaarheid: de speler moet elke poort van ver kunnen benoemen. Het bolwerk geeft ook een echte gameplay-plek (een voorpleintje tussen bolwerk en poort) | middel–groot | Tak `style == "kantelen"`: dak/bekroning variëren; bolwerk en huisje als nieuwe generator (bijv. `hattem_gate_context.py`) of in `hattem_walls.py`; plaatsing via `blockout.json` |
| 4 | **De omgeving van de poort aankleden**: waakhuis (✅ bij de Hoenwaardsche poort en buiten de Dorppoort [P1]), slagboom (*hamei*, ⚠️ [P1]), schampstenen bij de boog, keien met karrensporen, een goot, plassen en modder in plaats van een rond tegelplein op gras, een bank voor de poortwachter, een bus (kanon) op de poort (✅ [P1]) | Nu staat elke poort los in het gras, met twee dezelfde fakkelpalen en een rond stuk bestrating. Echte poorten zijn de drukste plekken van de stad: tol, wacht, wachtende karren. Dit maakt van een poort een plek voor quests en NPC's | middel | Kleine props in `gate_parts_1535.py` (slagboom, bank, schampsteen, waakhuis); grond/decals in Unreal (PCG of een materiaal met karrensporen); `setup_hattem_gates.py` plaatst ze |
| 5 | **Een doorgang die je beleeft**: een gewelf (tongewelf of kruisribgewelf met zandstenen ribben), een deur naar de trap opzij, schietgaten in de zijwanden, een nis met een bank of een haardje voor de wacht, keien en een goot in het midden | De Hoenwaardsche poort is in 1468 "gewelfd en bevloerd" (*wolven, flueren*) ✅ [P1]; de Sassenpoort heeft een kruisgewelf met gebeeldhouwde sluitsteen ✅ [P2]; de Gentpoort een haard en een wenteltrap in de doorgang ✅ [P10]; de Broederpoort schietgaten in de zijwanden ✅ [P6]. Een speler loopt elke dag door deze tunnel: het is de beste plek om te schuilen bij regen en om de wacht te spreken | klein–middel | `build_gate()` na de `op._cutter(... arch_profile ...)`: ribben met `arc_bar` om de ~2 m, een deurnis met `op.window(kind="spits")` in de zijwand, een bank (`bm_box`) in een nis |

---

## 1. Wat de echte poorten laten zien

### 1.1 Sassenpoort, Zwolle (1409): het voorbeeld voor de Hoenwaardsche poort
- **Vierkant bakstenen gebouw met spaarzaam natuursteen** (bergsteen) ✅ [P2]. (Wikipedia zegt "vooral trachiet en tufsteen" [P4]; de Voorloopige lijst van 1915 is preciezer en zegt baksteen, dus wij houden baksteen aan ⚠️.)
- **Veldzijde: twee ronde torens die halverwege achtkant worden**, gedragen door een **uitgekraagde stenen boogfries op gebeeldhouwde consoles**; bovenaan nog zo'n fries ✅ [P2].
- **Stadszijde: veelhoekige hangtorens** (ze staan niet op de grond) ✅ [P3]. Ons model heeft hier traptorens vanaf de grond ❌.
- **Mezekouw met werpgaten tussen de veldtorens**, versierd met nissen in steen ✅ [P2][P3].
- **Boven de poortbogen spitsboognissen voor heiligenbeelden** ✅ [P2].
- **Doorgang: spitsboog met een vierdelig bakstenen kruisgewelf**, zandstenen ribben op gebeeldhouwde consoles, sluitsteen met de aartsengel Michaël ✅ [P2].
- In een hangtoren een Bentheimer latei waaraan de kettingen van het **valhek** hingen; er is een **cel met een ketting** ✅ [P2]. De poort was dus ook bewaarplaats en cachot.
- **Niet 1535**: de kantelen (1898), de dakruiter met spits en de dakkapellen (1894–98; daarvoor een 18e-eeuwse koepel), de klokken (1731/1732), het uurwerk (1937) ✅ [P2][P3]. Een oudere dakruiter is wel waarschijnlijk ⚠️.
- Hoogte: Wikipedia-kopieën noemen 42 of 50 m; dat is onbetrouwbaar. Op foto's ligt de bovenkant van het metselwerk ruwweg op 2 tot 2,5 keer de muurhoogte ❓.
- Beelden: https://commons.wikimedia.org/wiki/Category:Sassenpoort (114 bestanden, met prenten in "Sassenpoort in art").

### 1.2 Dijkpoort, Hattem (~1400): de enige die nog staat
- Bakstenen poortgebouw op een vierkante plattegrond, spitsbogige doorgang, sleuf van een valhek, **overblijfselen van een oude uitkraging**, trap in de muurdikte ✅ [P5][R25]. De arkeltorentjes zijn van Cuypers (1909) ✅.
- **Er was een voorpoort**, met een verbindingsmuur aan de noordwestzijde die in 1923 is vrijgelegd ✅ [P5].
- Poortwachters in de rekeningen: "Henrick van Tongeren" (1460–61), "Aernt van Eensse hudde de poort een jaar lang" (1468/69) ✅ [P1]. In 1475/76 levert meester Bernt "stenen neuzen" voor de Dijkpoort ✅ [P1].
- Beelden: zoeken op Commons: https://commons.wikimedia.org/w/index.php?search=Dijkpoort+Hattem

### 1.3 Koppelpoort, Amersfoort (~1425): land- en waterpoort in één
- Landpoort tussen **twee kleine achtkante torens**; de waterpoort met een **natuurstenen onderbouw** over de Eem, met een tentdak en een derde torentje aan de overkant; aan de binnenzijde een weergang over de hele lengte ✅ [P7].
- Gesloten met een **dubbele tredmolen** (werkt nog) en een **houten mezekouw boven de waterpoort** ✅ [P8].
- Cuypers verving in 1885–86 een verdieping door kantelen, "niet authentiek" ✅ [P8]. Kantelen zijn dus vaak 19e-eeuws, ook bij ons voorbeeld.
- Beelden: https://commons.wikimedia.org/wiki/Category:Koppelpoort (278 bestanden, met prenten)

### 1.4 Kamperbinnenpoort en Monnikendam, Amersfoort
- **Kamperbinnenpoort** (2e helft 13e eeuw): **twee achtkante torens met een boog ertussen** en een **mezekouw met zes werpgaten** aan de veldzijde ✅ [P9]. Bijna geen gebouw, vooral silhouet: torens met een boog.
- **Monnikendam** (~1420–1500): **waterpoort tussen twee zware ronde torens** met een boog erover ✅ [P11]. Laag, breed, gedrongen: het schoolvoorbeeld van een waterpoort die niet hoger is dan de muur.
- (Een "Muntpoort" of "Rondeel" in Amersfoort heb ik niet kunnen vinden ❓.)
- Beelden: https://commons.wikimedia.org/w/index.php?search=Kamperbinnenpoort · https://commons.wikimedia.org/w/index.php?search=Monnikendam+Amersfoort

### 1.5 Kampen: Koornmarktspoort (~1337) en Broederpoort (1465)
- **Koornmarktspoort**: rechthoekig middendeel, aan de rivierzijde **twee torens met achtkante spitsen**, doorgang met een **tongewelf** (resten van een ouder kruisribgewelf), hoog schilddak, **tandlijsten** onder de torendaken, aan weerszijden van de doorgang een **schildhoudende leeuw** (wel later geplaatst) ✅ [P12]. Rond 1840 wit gepleisterd, later weer kaal ✅ [P13].
- **Broederpoort**: 1465 gebouwd, onderhelft origineel, 1615 in renaissancevormen verhoogd; vier torens, veldzijde achtkant, stadszijde **rond onderaan**; **schietsleuven in de zijwanden van de doorgang**; schildhoudende leeuwen aan de veldzijde ✅ [P6][P12].
- **Cellebroederspoort** (1465/1617): twee zware ronde torens, kruisvensters aan de stadszijde, leeuwenkop-sluitstenen ✅ [P12].
- Les: in onze streek is **de stadszijde van een poort vaak rijker** (vensters, beelden, wapens) en de veldzijde gesloten.
- Beelden: https://commons.wikimedia.org/w/index.php?search=Koornmarktspoort+Kampen · https://commons.wikimedia.org/w/index.php?search=Broederpoort+Kampen

### 1.6 Deventer: Bergpoort
- De Bergpoort (oostzijde, met een binnen- en een buitenpoort) is in 1879–80 afgebroken; het bekende poortje in de tuin van het Rijksmuseum is de **Bergpoort van 1619** (werkplaats Hendrick de Keyser), dus te laat voor ons ✅ [P14]. Tekening van Jan van Kessel (~1665) in het Rijksmuseum [P14]. Over de Wijnhuistoren als poort heb ik niets gevonden ❓.
- Les: **binnenpoort + buitenpoort** was normaal in de IJsselsteden (Deventer, Hattem-Dijkpoort, Lübeck).

### 1.7 Elburg: Vischpoort
- Gebouwd in 1392 als **verdedigingstoren zonder doorgang** (Visscherstoren); de doorgang kwam pas later (een bron noemt 1592) ⚠️ [P15]. Een zware vierkante toren in de muur, weinig hoger dan de muur: goed voorbeeld voor een kleine poort zoals de Waterpoort.

### 1.8 Lübeck: Holstentor (1464–1478), baksteengotiek
- **Veldzijde zwaar**: torens springen ~3,5 m vóór het middendeel, muren ~3,5 m dik, weinig vensters, veel schietgaten; **stadszijde vlak, met een gevel en veel vensters** (muren < 1 m) ✅ [P16].
- **Terracottabanden** met wapens en **geglazuurde rode en zwarte baksteen** ✅ [P16].
- Er stonden **drie poorten achter elkaar** (voorpoorten, afgebroken 1808–1853) ✅ [P16]. De Holstentor is ook **verzakt**: niets aan een echte poort staat helemaal recht.

### 1.9 Stendal: Uenglinger Tor (bovenbouw 1450–60)
- Vierkante onderbouw, ronde bovenbouw, **open galerij met siergevels en ronde hoektorentjes**, rijke **blindnissen** en **witgepleisterde schildvormige velden** in het rode metselwerk ✅ [P17]. 27,5 m hoog ✅.
- Les: **witte velden in baksteen** zijn een goedkope manier om een poort een eigen gezicht te geven ⚠️ (voor Hattem niet bekend ❓).
- Beelden: https://commons.wikimedia.org/wiki/Category:Uenglinger_Tor_(Stendal)

### 1.10 Brugge: Gentpoort (~1400)
- Baksteen met natuursteen om de openingen, twee torens met afgeknotte leien tentdaken; **stadszijde vlak met een spitsboognis met een heiligenbeeld**; **in de zijdoorgang een haard en een stenen wenteltrap**; kruisribgewelven op figuurconsoles ✅ [P10]. Het beeld is van 1956 (daarvoor 1905), maar een beeld in een nis is middeleeuws gebruik ⚠️.

### 1.11 Wat de Hattemse stadsrekeningen 1460–1487 over de poorten zeggen ✅ [P1]
- **Hoenwaardsche poort** 1463–64 herbouwd (kalk, zand, steen, baksteen, timmerwerk door meester Verdriet, smid Jan Smyt levert *tralyen* (traliën) en haken); 1467/68 grauwe steen voor de **luken**, "twe vanen" en later **vergulde vanen**, het *loiffwerck* (loopwerk/omloop ⚠️) **geschilderd**, een **waeckhuys** bij de poort getimmerd, een **vijnster**; 1468/69 de poort "toe **wolven**, te **flueren**" (welven en bevloeren) door meester Beernde; een **windas**; een **bus** (geschut) op de poort.
- **Nieuwstadpoort**: "dat **bolwerck** buten der Nyerstatpoirte gemaict", "dat **huysken** voir die Nijerstatpoirte", straat bij de poort aangelegd, een **bus** bij de poort, een *ronneboem* ⚠️ (rolboom/slagboom?).
- **Dorppoort**: "dat **waeckhuis buten die Darppoirte**", een **bussengate** (schietgat voor geschut) gehakt, slot gerepareerd, de poort opnieuw laten "berijden" door de leidekker ❓ (betekenis onzeker), een **hamei** hersteld ⚠️ (Middelnederlands *hamei(de)*: afsluitboom of hek).
- **Waterpoort**: iemand wordt een jaar betaald om haar **op vaste tijden te openen en te sluiten**.
- **Personeel**: vier **poirters** (poortwachters), twee **wakers** (nachtwacht), een vrouw die de **markt en de poorten schoonhoudt**, per poort een betaalde wachter (Willem Bast, Reyner Henricss., Henrick van Tongeren, Laurens Henrixs.). **Weggeld en accijns** zijn inkomsten.
- **Leien en lood** voor de torens bij de poorten.

---

## 2. Algemene kritiek (geldt voor alle poorten)

**Goed** ✅
- Iedere poort heeft een eigen grondvorm, dak en hoogte; de rangorde Hoenwaard > Nieuwstad > Dijkpoort > Dorppoort > Slotpoort > Waterpoort klopt met hun belang.
- Gesloten veldzijde (sleuven) en open stadszijde (spitsboogvensters): precies wat de Holstentor en de Kamper poorten laten zien.
- De doorgang van 3,2 m met een spitsboog, het valhek aan de veldzijde en de deuren aan de stadszijde kloppen (Dijkpoort, Sassenpoort).
- Baksteen met spaarzaam natuursteen klopt (Sassenpoort, Gentpoort, Broederpoort).

**Niet goed**
1. **Te nieuw en te strak**: rechte ribben, kaarsrechte kantelen, schone gele zandsteen, overal dezelfde baksteentextuur. Naast de muur v3 vallen ze uit de toon (verbetering 1).
2. **Te veel dezelfde onderdelen**: dezelfde spitsboog, dezelfde zandstenen boogrand, dezelfde twee sleuven links en rechts, dezelfde twee spitsboogvensters aan de stadszijde, dezelfde fakkelpalen, hetzelfde ronde plein. Spelers zien zulke herhaling meteen ❓.
3. **Te symmetrisch**: echte poorten hebben een traptoren of trap aan één kant (Dijkpoort: trap in de muurdikte; Gentpoort: wenteltrap in een zijdoorgang; Sassenpoort: valhekketting in één toren). Dat geeft één kant met trapvensters, een deurtje, een schoorsteen.
4. **Geen verhaal op de gevel**: geen wapensteen, geen beeldnis, geen jaartal, geen windvaan, geen vlag. Juist die dingen maken een poort herkenbaar (Sassenpoort-nissen, Kamper leeuwen, Gentpoort-beeld).
5. **Geen voorwerken**: alle poorten staan als losse blokken in de muur, met gras tot aan de drempel. In 1535 waren er voorpoorten (Dijkpoort ✅), een bolwerk (Nieuwstadpoort ✅), bruggen (Hoenwaardse brug, Nieuwstadbrug ✅) en waakhuizen ✅.
6. **De grond klopt niet**: een rond tegelplein op gras ziet eruit als een moderne decal. Ervoor hoort een uitgereden zandweg of een keienweg met karrensporen, een goot, schampstenen tegen de boog, paardenmest, plassen.
7. **Fakkels op palen** aan beide kanten van elke poort: openbare verlichting bestond in 1535 niet ❓. Beter: één lantaarn aan het waakhuis of aan een haak in de doorgang, alleen als de poort 's nachts bemand is.
8. **De voet sluit niet aan op de muur**: de muur staat op een tufstenen voet van ~1,3 m, de poorten op een zandstenen plint van 0,35 m. Dat is precies de plek waar het oog de naad ziet.
9. **Vensters overal glas-in-lood**: in een wachtkamer van een poort zijn houten luiken en traliën (*tralyen* ✅ [P1]) waarschijnlijker ⚠️; hooguit één venster met glas.

---

## 3. Kritiek per poort

### 3.1 Hoenwaardsche poort (`style="sassen"`)
- **Goed**: het enige echte landmark, hoog, vier torens, dakruiter; het verschil tussen grote veldtorens en kleine stadstorens is een goede leesbaarheidskeuze.
- **Historisch mis**: (a) de veldtorens zijn achtkant tot de grond; bij de Sassenpoort zijn ze **onderaan rond en vanaf halve hoogte achtkant op een uitgekraagde boogfries** ✅ [P2]; (b) de stadstorens staan op de grond, bij de Sassenpoort zijn het **hangtorens** ✅ [P3]; (c) de **mezekouw** tussen de veldtorens ontbreekt, er staan alleen kantelen (die bij de Sassenpoort van 1898 zijn); (d) geen nissen voor beelden; (e) de vergulde vanen (✅ 1467/68) ontbreken; de dakruiter heeft alleen een eiken staaf.
- **Game design**: dit is de hoofdpoort aan de IJsselkant, met een waakhuis ✅ en een bus op de poort ✅. Ideaal als **uitkijkpunt** (de mezekouw of het torendak als plek waar je over de Hoenwaard en de IJssel kijkt) en als **startpunt van quests** (tol, wacht, bezoekers van over de IJssel). De bovenkant mag van ver glinsteren: vergulde vanen vangen zon, dat is een goedkoop landmark.
- **Kleiner punt**: met een top van 12 m en torens tot ~24 m is hij ruim drie keer zo hoog als de muur (kantelen ~7,5 m). Dat is goed; niet hoger maken.

### 3.2 Nieuwstadpoort (`style="kantelen"`)
- **Goed**: de hoekblokken van natuursteen laten de *hakesteen* uit de rekeningen zien ✅ [R]; dat is een eigen kenmerk.
- **Mis**: (a) van ver dezelfde vorm als de Dijkpoort (vierkante toren, kantelen, tentdak met staaf); (b) de om-en-om-hoekblokken over de hele hoogte, met een tandlijst eronder, ogen 17e-eeuws of neogotisch ❓; in de 15e eeuw zou natuursteen eerder in de voet, de boog en de hoeken onderaan zitten ⚠️; (c) het **bolwerk** (✅) en het **huisje voor de poort** (✅) ontbreken, net als de Nieuwstadbrug.
- **Game design**: de zuidpoort ligt bij de dubbele gracht en het Veen; met het bolwerk ervoor krijg je een **voorplein met twee lagen** (brug, bolwerk, poort) dat je als speler moet doorlopen: een natuurlijke plek voor een controle, een tolhuisje en een wachtrij van karren. Het vleeshuis zou bij deze poort staan ⚠️ [R], dus ook marktverkeer en geur.

### 3.3 Dorppoort (`style="trapgevel"`)
- **Goed**: het silhouet (trapgevel) is meteen anders dan de rest; een poort met een gevel past bij de stadszijde van de Holstentor ✅ [P16] en bij Hanzepoorten in het algemeen ⚠️.
- **Mis**: (a) met de trapgevel **naar het veld** en het rechte blok eronder lijkt hij van ver op een **koopmanshuis** of een raadhuis, niet op een verdedigingswerk; (b) het waakhuis **buiten** de poort ✅ en het **bussengat** ✅ ontbreken; (c) dezelfde gevel aan beide kanten.
- **Game design**: de westpoort naar het dorp en de Veluwe (boeren, schapen, plaggen). Trapgevel alleen aan de **stadszijde**, en aan de veldzijde een gesloten muur met een uitgekraagde borstwering of een schilddak-schild met een schietgat voor een bus. Dan blijft het silhouet uniek (trapgevel boven de daken van de stad) maar de veldzijde zegt "poort". Het waakhuis buiten de poort is een kant-en-klare plek voor een NPC (een wachter die boeren ondervraagt) ❓.

### 3.4 Slotpoort (`style="zadeldak"`)
- **Goed**: laag en eenvoudig past bij een binnenpoort tussen kasteel en stad; hij hoeft niet te imponeren tegenover vijanden van buiten.
- **Mis**: (a) met de puntgevel naar voren, het luik in de top en de schone boog leest hij als een **kapel of schuur**, niet als poort van het hertogelijk slot; (b) niets verbindt hem met het kasteel (Dikke Tinne): geen wapen, geen voorburchtmuur die aansluit, geen ophaalbrug over de kasteelgracht ✅ (het kasteel had een eigen gracht [R]).
- **Game design**: dit is de **grens tussen stad en heer**: een plek voor een andere soort wacht (soldaten van de hertog in plaats van stadspoirters ❓), een plek waar je niet zomaar door mag (toegang als beloning in een quest). Maak dat zichtbaar: een **wapensteen met de Gelderse leeuw** ⚠️ boven de boog, een vlag, de nok **evenwijdig aan de muur** (dan zie je een dakschild en geen kapelgevel), een kleine uitkraging of houten weergang erboven.

### 3.5 Waterpoort (`style="weergang"`)
- **Goed**: niet hoger dan de muur klopt met Monnikendam en de Vischpoort als kleine poort ✅ [P11][P15]; de uitgekraagde borstwering op consoles is mooi en lijkt op de oude uitkraging van de Dijkpoort.
- **Mis**: (a) de Waterpoort gaf **via een trap toegang tot de Streng** ✅ [R]; in het spel staat hij op gras met een rond plein ervoor, dus als landpoort; (b) dezelfde **karrendoorgang van 3,2 m met valhek** als de hoofdpoorten: voor een poort aan een trap naar het water is een smallere doorgang (~1,6–2 m) logischer ❓; het valhek is terecht al weg; (c) van ver is hij niet te onderscheiden van een stuk muur.
- **Game design**: de plek waar **schuiten aanleggen** en waar vis, turf en goederen binnenkomen; geopend en gesloten op vaste tijden ✅ [P1] (dus een tijdslot in het spel). Geef hem een **stenen trap naar een steiger**, meerpalen, een kraanbalk of hijsbalk boven de doorgang ❓, natte en groene treden, een poortje met één deur. Een **houten mezekouw** zoals bij de Koppelpoort ✅ [P8] zou het silhouet laten afwijken van de muur.

### 3.6 Dijkpoort (kort)
- **Goed**: zonder de Cuypers-torentjes, met de uitkraging en het valhek: historisch de best onderbouwde poort ✅. De houten brug ervoor werkt.
- **Mis**: de **voorpoort met verbindingsmuren** ontbreekt ✅ [P5]; het is dus nu een binnenpoort zonder buiten. En hij lijkt op de Nieuwstadpoort (zie 3.2).
- **Game design**: dit is de poort die bezoekers van het echte Hattem herkennen; een **voorpoort met een kleine binnenhof** (brug → voorpoort → hofje → Dijkpoort) maakt hem de beste plek voor de eerste keer dat de speler de stad binnenkomt ❓. Ook de dam in de Streng ligt hier ✅ [R].

---

## 4. Volledige verbeterlijst met prioriteit

Werk: klein = een paar uur in de generator; middel = een dag; groot = meerdere dagen of een nieuwe generator.

### Prioriteit A (doen)
| # | Wat | Waarom (bron) | Werk | Generator |
|---|---|---|---|---|
| A1 | Verwering: vertexkleur (vuil, mos, regenstrepen), lichte vervorming, scheve kantelen, vuile zandsteen | Poorten zijn in 1535 oud ✅ [P1][P5]; aansluiten op muur v3 | middel | `build_gate()`: `finish()`, `wall_weather()`, `organic()` uit `hattem_walls.py` hergebruiken; `battlements()` krijgt `rng` voor kleine verschillen per kanteel; idem in `hattem_dijkpoort.py` |
| A2 | Tufstenen voet met talud aan de veldzijde, zelfde hoogte als de muur | Naad poort/muur; muurkeuze in [R] §2.1 | klein | Plint in `build_gate()` (nu 0,35 m `MI_Zandsteen`) |
| A3 | Hoenwaard: ronde veldtorens → achtkant op boogfries; hangtorens aan de stadszijde; mezekouw; beeldnissen; vergulde vanen | Sassenpoort ✅ [P2][P3]; vanen ✅ [P1] | middel–groot | `corner_tower(..., round_to=...)`, nieuwe `hanging_turret()`, nieuwe `machicolation()`; nissen via `op.window(kind="spits", depth=0.3)` zonder glas |
| A4 | Nieuwstad anders dan Dijkpoort: ander dak, hoekblokken alleen onderaan, bolwerk en huisje ervoor | Bolwerk en huisje ✅ [P1]; leesbaarheid | middel–groot | Tak `"kantelen"` (dak, `range(int(top / 0.5))` → tot ~4 m); bolwerk als nieuw asset |
| A5 | Omgeving: waakhuis, slagboom, schampstenen, bank, bus, keien met sporen, goot; fakkelpalen weg | Rekeningen ✅ [P1]; gameplay | middel | `gate_parts_1535.py` (nieuwe props), `setup_hattem_gates.py`, grondmateriaal in Unreal |
| A6 | Doorgang: ribben/gewelf, deur naar de trap, schietgaten in de zijwand, nis met bank, keien | ✅ [P1][P2][P6][P10] | klein–middel | `build_gate()` rond de doorgang-cutter |

### Prioriteit B (sterk aan te raden)
| # | Wat | Waarom (bron) | Werk | Generator |
|---|---|---|---|---|
| B1 | Waterpoort: smallere doorgang, trap naar de Streng, steiger, meerpalen, natte treden, houten mezekouw | Trap ✅ [R]; Koppelpoort-mezekouw ✅ [P8]; openen op tijd ✅ [P1] | middel | `GATES["SM_Poort_Waterpoort"]` met eigen `pw`; de constante `PW` per poort maken (let op: deurmodellen in `gate_parts_1535.py` moeten dan een smalle variant krijgen); trap/steiger als apart asset |
| B2 | Dijkpoort: voorpoort met verbindingsmuren en hofje | ✅ [P5] | groot | nieuwe functie in `hattem_dijkpoort.py` of eigen generator; blokmodel in `blockout.json` |
| B3 | Slotpoort: nok evenwijdig aan de muur, wapensteen, aansluiting op de voorburcht, ophaalbrug over de kasteelgracht | Leesbaarheid; kasteelgracht ✅ [R]; wapen ⚠️ | klein–middel | Tak `"zadeldak"`: `saddle_roof` met de nok langs Y in plaats van X; wapensteen als `bm_box` + decal |
| B4 | Dorppoort: trapgevel alleen aan de stadszijde, veldzijde gesloten met een schietgat voor een bus; waakhuis buiten | Waakhuis en bussengat ✅ [P1] | klein–middel | Tak `"trapgevel"`: `stepped_gable` alleen voor `s == -1`; aan de veldzijde `gable_wall` of schilddak |
| B5 | Asymmetrie: traptoren of trapvensters aan één kant, een schoorsteen van de wachtkamer, één deurtje naar de weergang | Dijkpoort-trap ✅ [P5]; Gentpoort ✅ [P10] | klein | `build_gate()`: per poort `stair_side=+1/-1`, schuine reeks kleine vensters met `op.window` |
| B6 | Vensters: luiken en traliën in plaats van overal glas | *tralyen* ✅ [P1]; ⚠️ | klein | `op.window(...)` + `MI_Eiken` luik; `MI_GlasInLood` alleen voor de wachtkamer aan de stadszijde |

### Prioriteit C (als er tijd is)
| # | Wat | Waarom (bron) | Werk | Generator |
|---|---|---|---|---|
| C1 | Witgepleisterde nissen/velden of een band geglazuurde koppen op één poort (bijv. de Dorppoort) | Uenglinger Tor ✅ [P17], Holstentor ✅ [P16]; voor Hattem ❓ | klein | nieuw materiaal `MI_Kalk` of vertexkleur-masker |
| C2 | Vlaggen/wimpels op Hoenwaard en Nieuwstad, windvanen op alle spitsen | Vanen ✅ [P1] | klein | eiken staaf in `corner_tower()` en de tentdaken krijgt een vaan-mesh |
| C3 | Een **poortklokje** in de dakruiter (sluitingstijd) | Gebruik ⚠️; de Sassenpoort-klokken zijn van 1731 ✅ [P2], dus geen uurwerk in 1535 | klein | dakruiter in tak `"sassen"` |
| C4 | Uithangend privaat (houten latrine) aan de wachtkamer van een grote poort | Komt voor bij kastelen en torens ⚠️; voor deze poorten niet gevonden ❓ | klein | kleine `bm_box` op consoles aan de zijgevel |
| C5 | Spoor van het valhek: ketting/windas zichtbaar in de wachtkamer (voor een interieur later) | Windas ✅ [P1]; valhekketting Sassenpoort ✅ [P2] | middel | interieur, later |
| C6 | Licht verzakken/scheef staan van een grote poort (een paar centimeter) | Holstentor ✅ [P16]; ❓ voor Hattem | klein | `organic()`-achtige deform per poort |

---

## 5. Gameplay-voorstellen (❓, ter bespreking; niet in DECISIONS.md)
- **Elke poort een functie**: Hoenwaard = IJssel, veer, bezoekers en tol; Nieuwstad = markt en vee, controle bij het bolwerk; Dorppoort = boeren van de Veluwe; Waterpoort = schippers, opent op vaste uren; Slotpoort = alleen met toestemming; Dijkpoort = de eerste binnenkomst.
- **Poortwachters als vaste NPC's** met een eigen waakhuis (rekeningen: vier *poirters*, twee *wakers* ✅ [P1]); 's nachts dicht, met een slagboom en een wachter die je kunt omkopen of overtuigen.
- **Schuilen bij regen** in de doorgang (bank in een nis, haardje zoals in de Gentpoort ✅ [P10]).
- **Uitkijkpunt** op de Hoenwaardsche poort (mezekouw), met zicht op de IJssel en de Hoenwaard.
- **Bus (geschut)** op de Hoenwaardsche en Nieuwstadpoort ✅ [P1] als decor, of later als gebeurtenis.

---

## Bronnen
- [R] `docs/research/REFERENTIEBOEK_1500.md` §2 en §2.1 (Hattem, rekeningen, Voorloopige lijst Gelderland).
- [P1] F.A. Hoefer, *De rekeningen der stad Hattem 1460–1487* (1895), DBNL — https://dbnl.org/tekst/_bij005189501_01/_bij005189501_01_0005.php
- [P2] *Voorloopige lijst der Nederlandsche monumenten*, deel VII Overijssel, Zwolle (Sassenpoort) — https://dbnl.org/tekst/_voo016voor06_01/_voo016voor06_01_0059.php
- [P3] Rijksmonumentenregister 41788 (Sassenpoort) — https://monumentenregister.cultureelerfgoed.nl/monumenten/41788
- [P4] Wikipedia, Sassenpoort — https://nl.wikipedia.org/wiki/Sassenpoort · https://en.wikipedia.org/wiki/Sassenpoort
- [P5] Rijksmonumentenregister 20937 (Dijkpoort, Hattem) — https://monumentenregister.cultureelerfgoed.nl/monumenten/20937
- [P6] Rijksmonumentenregister 23446 (Broederpoort, Kampen) — https://monumentenregister.cultureelerfgoed.nl/monumenten/23446
- [P7] Rijksmonumentenregister 7928 (Koppelpoort, Amersfoort) — https://monumentenregister.cultureelerfgoed.nl/monumenten/7928
- [P8] Wikipedia, Koppelpoort — https://nl.wikipedia.org/wiki/Koppelpoort ; beelden https://commons.wikimedia.org/wiki/Category:Koppelpoort
- [P9] Wikipedia, Kamperbinnenpoort — https://nl.wikipedia.org/wiki/Kamperbinnenpoort
- [P10] Inventaris Onroerend Erfgoed, Gentpoort Brugge (81919) — https://inventaris.onroerenderfgoed.be/erfgoedobjecten/81919 ; https://nl.wikipedia.org/wiki/Gentpoort
- [P11] Rijksmonumentenregister 8053 (Monnikendam, Amersfoort) — https://monumentenregister.cultureelerfgoed.nl/monumenten/8053
- [P12] *Voorloopige lijst*, deel VII Overijssel, Kampen (Koornmarktspoort, Broederpoort, Cellebroederspoort) — https://dbnl.org/tekst/_voo016voor06_01/_voo016voor06_01_0033.php
- [P13] Wikipedia, Koornmarktspoort — https://nl.wikipedia.org/wiki/Koornmarktspoort ; register 23445 — https://monumentenregister.cultureelerfgoed.nl/monumenten/23445
- [P14] Bergpoort Deventer: archief Deventer (bestemmingsplan Buitengracht-Oost, archeologische beschrijving) — https://archief.deventer.nl/besturen/ruimtelijke-plannen/bestemmingsplannen-archief/bestemmingsplannen-a-b/buitengracht-oost/534108-t-buitengracht-oost-bijlage-3-archeologische-beschrijving ; Rijksmuseum, Jan van Kessel, *Gezicht op de Bergpoort en Bergkerk te Deventer* — https://www.rijksmuseum.nl/nl/collectie/object/View-of-the-Bergpoort-and-Bergkerk-in-Deventer--d5530871878d990283fcced4fc1fa4fa
- [P15] Vischpoort Elburg — https://bezoek-elburg.nl/en/locations/3368311868/vischpoort-and-kazematten ; https://www.burgenwelt.org/niederlande/elburg_sm/burgenwelt-elburg_sm-objektseite.pdf
- [P16] Wikipedia (DE), Holstentor — https://de.wikipedia.org/wiki/Holstentor
- [P17] Wikipedia (DE), Uenglinger Tor — https://de.wikipedia.org/wiki/Uenglinger_Tor ; beelden https://commons.wikimedia.org/wiki/Category:Uenglinger_Tor_(Stendal)
- [P18] Kouwenhoven, reconstructie Hattem midden 16e eeuw (CC BY-SA 4.0) — https://commons.wikimedia.org/wiki/File:Hattem_reconstructie_kouwenhoven.jpg (nog niet op poortdetails bekeken; aanrader voor de silhouetten)
- [P19] Sassenpoort-beelden — https://commons.wikimedia.org/wiki/Category:Sassenpoort
- [P20] Waterpoort Sneek (twee achtkante torens, wachthuis boven de brug; ter vergelijking, ~1492/1613) — https://nl.wikipedia.org/wiki/Waterpoort_(Sneek)
