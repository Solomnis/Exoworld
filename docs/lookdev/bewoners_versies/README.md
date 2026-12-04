# De zeven bewoners in tien versies (gestart 2026-12-03, onderwerp 4)

Na Mahrokh: Yadgar, Hovsep, Kamran, Golnar, Salim, Ahmed, Jalal krijgen eigen kleding met dezelfde werkwijze
(`Tools/Blender/kleding/`, `Tools/Unreal/mahrokh_kleding.py` als voorbeeld). V17 had nog geen antwoord; dit is mijn
advies (E), zie VRAGEN.

**Conceptbeelden** (SDXL, eigen opdrachten, seeds 1535/1536; `docs/design/karavaanland/concept/bewoners_sdxl.jpg`,
kolommen: Yadgar, Hovsep, Kamran, Golnar, Salim, Ahmed, Jalal; boven 1535, onder 1536). Gekozen richting:
| Bewoner | Keuze | Kleding |
|---|---|---|
| Yadgar (62, mirab) | boven | witte tulband, lange donkerblauwe jas met sjerp, witte broek, grijze baard, meetstok |
| Hovsep (55, stal, Armeens) | geen (pet/hoed te modern) | eigen ontwerp: ronde vilten muts, bruine wollen jas met leren riem, laarzen |
| Kamran (16, staljongen) | onder | ongeverfde linnen tuniek, touwgordel, wijde broek, blootsvoets |
| Golnar (34, weefster) | onder | indigo jurk, oker lijfje, hoofddoek met band |
| Salim (36, karavaanman) | boven | witte tulband, lichte gestreepte mantel, reisdoek, riem met mes |
| Ahmed (44, zijdehandelaar) | onder | witte tulband, groene kaftan met bont aan de mouwen, gele laarzen |
| Jalal (51, pachter) | boven | eenvoudige tulband, vale blauwe tuniek tot de knie, touwgordel, schop |

**Plan ❓:** werkwijze van Mahrokh algemeen maken (`kleding.py` met maten/kleuren per bewoner, mannenskelet van Taro) →
per ronde één of twee bewoners aankleden → slotronde met groepsfoto in de hof.

| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v01 | conceptbeelden; startfoto: de bewoners zijn nog Taro/Ada in moderne kleding (hoodie, spijkerbroek, sneakers) | alles: geen eigen kleding |
| v02 | gereedschap per persoon (`-- --wie <naam>` in Blender, `--wie` in Unreal; PERSONEN met kleuren en onderdelen; Mahrokh komt er precies hetzelfde uit); **Golnar** aangekleed: indigo jurk, oker lijfje zonder mouwen, oker sjerp met knoop, lichte hoofddoek (BP_Golnar, uiterlijk "Golnar") | Golnar af op hoofdlijn; jurk in de zon nog te lichtblauw; de zes mannen zijn nog modern (Taro) |

**Les (v02):** een kopie van BP_Ada brengt vaste materialen (blouse, broek) mee op Torso en Legs; die gaan vóór de
materialen van de nieuwe mesh. Het script maakt `override_materials` nu leeg (Golnar was magenta, grijs en paars).
| v03 | **mannen** op Taro's lichaam: zelfde skelet, vormen per hoogte omgerekend naar Ada-maat (`naar_vrouw`/`terug` langs de botten), kleding gebouwd en teruggerekend; capuchon, koordjes en onderband van zijn hoodie weg; **tulband** op maat van het hoofd. **Yadgar**: donkerblauwe jas, witte sjerp met knoop, witte tulband (BP_Yadgar, bron Taro) | werkt in het spel; maar zie de speeltest van 2026-12-03: de kleding lijkt "met klei gevormd, niet als textiel" |

**Speeltest 2026-12-03 (gebruiker):** kleding als dikke klei. Volgende versies gaan over op **stofsimulatie in Blender**
(patroonstukken om het lichaam laten vallen), zie `docs/FEEDBACK_2026-12-03.md` (F). Eerst de snelle fouten (A).

**Ronde 2 (2026-12-03, ew-kleding): patroonkleding voor Golnar en Yadgar (`-- --patroon`, nog niet in het spel).**
| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v04 (Blender) | **Golnar**: genaaide tuniek (indigo) + rok + nieuwe genaaide hoofddoek (kap + cape, zie Mahrokh v14); **oker lijfje** nu als laag óp de gevallen tuniek (kopie van voor- en achterpand vanaf 0,93 m, midden voor open, 7 mm naar buiten; de oude schil van de blouse lag binnen de tuniek). **Yadgar**: genaaide tuniek op Taro's lichaam (in vrouwenmaat gebouwd, botten ook omgerekend, teruggerekend bij de export), lange mouwen, rok eronder (lange jas), witte sjerp, tulband zoals hij was (`kleding2_golnar_*.png`, `kleding2_yadgar_*.png` in de scratchpad) | Yadgar: naad mouw-voorpand 0,69 cm (na samenvoegen dicht); lijfje volgt de plooien van de tuniek (geen eigen stof); importeren en looptest in het spel |

**Lessen (ronde 2):** de hoodie van Taro heeft boorden met romp-gewichten: in het botslichaam gaven die vliezen van de
taille naar de polsen en de tuniek bleef haken (rek 400 %); rompunten nu alleen binnen |x| < 0,27 m (alleen mannen).
Langere panden bij Taro raakten de handen; de jas = tuniek tot de heup + gesimuleerde rok onder de sjerp (zoals Mahrokh).
| v04 (spel) | Mahrokh, Golnar en Yadgar met de genaaide kleding in Unreal (`v04.jpg`: Golnar met nieuwe hoofddoek, lijfje en jurk; Yadgar van achter) | werkt; nog: hoekige vouwen op Yadgars rug, puntje op de kruinnaad van de hoofddoek, de vijf andere mannen (Hovsep, Kamran, Salim, Ahmed, Jalal) nog modern |

**Ronde 3 (2026-12-04, ew-kleding): trapjes en kruin opgelost, de vijf andere mannen aangekleed (`--stof --patroon`).**
| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v05 (Blender) | **Yadgars rug glad**: tuniek na het samenvoegen gestreken (`patroon.strijk`, Taubin 8x) en mannenjas stijver tegen buigen (wol 1,5 -> 4; rek 38 -> 27 %), voor alle patroonstukken. **Hoofddoek**: bovenrand voor 5 cm ingezakt (coupenaad), geen puntje meer op de kruin. **Hovsep**: bruine wollen jas tot halverwege de kuit, leren riem, donkere ronde vilten muts, donkere broek. **Kamran**: ongeverfde linnen tuniek tot de knie, touwgordel met knoop, kalotje, wijde lichte broek. **Salim**: lichte mantel met bruine strepen, bruine reisdoek als sjerp, witte tulband. **Ahmed**: groene kaftan met bontrand aan de mouwen, gele sjerp, hoge witte tulband. **Jalal**: vale blauwe tuniek tot de knie, touwgordel, eenvoudige tulband, wijde lichte broek (`v05_blender.jpg`: voor, en Yadgars rug voor/na; `kleding3_<naam>_*.png` in de scratchpad) | nog niet in het spel; Hovseps muts oogt wat als een helm; strepen en bont zijn vlakken van het net (2,2 cm), geen textuur; geen laarzen (Taro's schoenen in leerkleur) |

**Lessen (ronde 3):** Taro's lichaam heeft **geen benen** (bijgesneden onder de spijkerbroek, en die gaat in het spel
weg omdat Legs het hoofddeksel draagt): een jas korter dan de enkel heeft een broek nodig. Die komt uit de spijkerbroek
(gewichten kloppen); de gesplitste naden eerst samenvoegen, anders kieren en verdwenen hele pijpstukken als "eilandje".
Kamran: wijde broek gekozen (concept: wijde broek, blootsvoets) in plaats van een langere tuniek; zo blijft de knielengte
van een staljongen. `smooth_laplacian_vert` met volumebehoud ontplofte op de naden; een eigen Taubin-filter niet.
Een kleine wijziging in het patroon (kruin 3,5 cm) gaf een geknepen vouw voor in de cape: de sim is chaotisch, dus
elke wijziging opnieuw bekijken (5 cm was goed bij Golnar en Mahrokh).

**Ronde 4 (2026-12-04, ew-kleding): zachte vilten muts voor Hovsep, eigen schoenen en laarzen voor de zes mannen.**
| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v06 (Blender) | **Hovseps muts** geen helm meer (`vilten_muts`, muts `soort="vilt"`): profiel dat om het hoofd draait met een opgerolde rand (7 mm) die óp het hoofd ligt, 2,5 cm boven de wenkbrauwen (voorhoofd vrij), achter 2,2 cm lager; de kruin bolt 1,5 cm óver de rand en loopt laag en rond af (1,2 cm boven de kruin van het hoofd), top iets scheef naar achter, zachte golven. **Schoenen** (`schoenen`, `SK_<Naam>_Schoenen.fbx`, voor het onderdeel **Feet** in plaats van Taro's sneakers in leerkleur): leest van hiel tot teen (uit de sneaker gemeten, smaller) + schacht langs het been (per hoogte en richting de enkelstomp en de broek + 5 mm), samen voxel-remesh, gestreken, zool plat op -1,8 cm (zoals de sneaker), bovenrand recht gesneden, 2,5 mm dik, slots **Leer** en **Zool**. Gewichten: voet `foot`/`ball` (naar de tenen), boven de enkel (8,5-16 cm) overvloeiend naar de spijkerbroek (`calf_twist_01`, `calf_twistCor_02`, `ankle_fwd/bck`). **Hovsep**: bruine laarzen tot halverwege de kuit (33 cm, voor hoger), broek erin gestopt; **Ahmed**: gele zachte laarzen (30 cm), iets puntige neus; **Yadgar, Kamran, Salim, Jalal**: enkelhoge leren schoenen (15 cm) in eigen kleur (`kleding4_*.png` in de scratchpad; `v06_blender.jpg`) | nog niet in het spel; plooien in de laars zijn regelmatige ringen (geen echte val); rok splijt in de loophouding (broek zichtbaar voor het bovenbeen, al zo sinds ronde 3); Kamran draagt nu schoenen (concept: blootsvoets, maar Taro's lichaam heeft geen voeten) |

**Lessen (ronde 4):**
- **Helm of muts zit in het silhouet:** rechte wanden, platte top en overal dezelfde afstand tot het hoofd lezen als een
  helm, ook met een rolrand. Een muts ligt onderaan strak óp het hoofd en is het breedst bóven de rand (de kruin bolt
  over de rol), hoog op het voorhoofd en achter lager. Het hoofdveld neemt de oren mee (max-straal): onder ~1,51 m
  (vrouwenmaat) wordt elke rand opzij breed; daarom de rand erboven.
- **Taro's lichaam heeft alleen een enkelstomp** (3-13,5 cm, rond de enkel), geen voet: de schoen moet die stomp
  omsluiten (tot 15 cm hoog), en bij een jas tot de enkel blijft de rest van het been leeg.
- **Metaballs voor een schoen:** te slecht te sturen (losse bolletjes, maat hangt af van de overlap). Gesloten
  ringen (leest + schacht) die door een voxel-remesh verenigd worden wel: maten kloppen precies.
- **Naar buiten duwen langs de normalen van de broek** gaf een richel (zoom en bovenrand van de stomp) en kuiltjes; niet
  nodig: de schacht uit het veld + marge laat na het strijken 0 punten doorsteken (gemeten met `closest_point_on_mesh`).
- **Het lichaam heeft in Blender twee armature-modifiers** (`root` uit de FBX en `Armature` uit `load_body`) en vervormt
  in een houding dubbel; voor de export maakt dat niets uit (het lichaam gaat niet mee), maar de loopfoto toont daarom
  alleen de kleding.
- Feet-onderdeel in plaats van extra slots in de mantel: de schoenen volgen dan dezelfde leader pose als de sneakers,
  en een bewoner zonder `Zool` houdt gewoon de sneakers met de leerkleur.

## v06 in het spel (2026-12-04) — `v06_spel.jpg`
Alle acht bewoners met genaaide kleding en (mannen) eigen schoenen in de karavanserai; paarden matter.
**Eigen score tegen de rubric** (`docs/moodboards/bewoners/MOODBOARD.md`), vóór de regisseur:
R1 silhouet 1 · R2 plooien 1 · R3 dikte 1 · R4 lagen/sluiting 1 · R5 hoofddeksel **0** (Salims tulband leest als
gebreide muts zonder wikkelslagen; Mahrokhs doek als dikke capuchon) · R6 schoeisel 1 · R7 materiaal 1 · R8 kleur 1
(Salims strepen goed) · R9 slijtage **0** (alles schoon) · R10 beweging ? (looptest nog niet) · R11 verschil 2 ·
R12 tijd/plek 1. → Volgende: hoofddeksels met wikkelslagen (R5), slijtage/stof (R9), looptest (R10).
Paarden: rug van het grijze paard glanst nog; staarten lezen als stijve strengen (feedback D: echt haar).

### v06 looptest met volgcamera (2026-12-04) — `v06_volgcamera.jpg` (Salim, Hovsep, Ahmed, Mahrokh)
- Ahmeds tulband: gestapelde horizontale ringen ("bijenkorf"), geen wikkelslagen (R5 = 0 bevestigd).
- Ahmeds kaftan: groot groen paneel steekt opzij uit bij de rechterheup, ook in stilstand (R10).
- Mahrokh: rode mantel steekt door de witte hoofddoek bij de schouders (gekartelde gaten); witte band om het middel oogt als dikke buis (R3/R10).
- Salim: goed in stilstand; zijn pot gaat door de borst (rekwisiet).
- Camera bij Hovsep te dichtbij (alleen rug); de NPC's liepen weinig in deze 6 s: echte looptest nog doen.
→ Doorgegeven aan de kledingagent (ronde 5).

**Ronde 5 (2026-12-04, ew-kleding): de twee nullen uit de eigen score (R5 hoofddeksel, R9 slijtage).**
| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v07 (Blender) | **Tulbanden met wikkelslagen** (`tulband_wikkel`, vervangt `tulband`): één lange doek als spiraal om een kalotje (slot **Kap**), elke slag 5-5,5 mm verder naar buiten en hoger, zodat de onderrand van elke slag als dunne stofrand over de vorige valt; per slag wisselt de kanteling (diagonalen die voor kruisen), lengteplooien en golvende breedte per band, begin achter onder de volgende slag, einde voor-rechts ingestopt, bovenste slag rolt naar binnen over het kalotje. **Salim** 6 slagen + los afhangend einde achter, bruin kalotje; **Ahmed** 8 slagen, hoog en bol, rood kalotje met 12 ribben en knopje; **Jalal** 4 smalle slagen, kalotje nauwelijks zichtbaar; **Yadgar** 6 slagen, donkerblauw kalotje. Hovseps vilten muts en Kamrans kalotje ongewijzigd. **Hoofddoek vrouwen**: dikte 3 -> 1,2 mm, kap dichter op het hoofd (marge 2 -> 1,3 cm), gezichtsopening ruimer, cape 22 -> 26 cm (valt over schouders in plaats van als kraag), **Golnar** met oker band om de doek (concept "hoofddoek met band"). **Slijtage** (`slijtage`): vertexkleur `Slijtage` in de FBX (R = 1 - stof, G = 1 - verbleking; wit = schoon): stof aan zomen/mouwranden/sjerpeinden (afstand tot de onderrand), opspattend van de grond, op de knieën (voorkant), vlekken (ruis), schoenen aan zool en neus, verbleking op wat naar boven kijkt (schouders, bovenkant hoofddeksel). Per persoon `vuil`: Salim 1,0, Kamran/Jalal 0,9, Hovsep 0,8, Yadgar 0,6, Golnar 0,45, Mahrokh 0,35, Ahmed 0,25. Foto's tonen de kleur zoals M_EW_Weefsel hem rekent (`foto_kleuren`). **Volgcamera-punten**: Mahrokhs cape krijgt onder 1,36 m de gewichten van de mantel (tot 1,43 m overvloeiend naar hals/hoofd) en ligt overal ≥ 9 mm buiten de mantel (`cape_op_mantel`, ook Golnar); sjerp 6 -> 2,5 mm dik. (`v07_blender.jpg`: rij 1 hoofden, rij 2 heel, rij 3 zoom en schoenen; `kleding5_*.png` in de scratchpad) | nog niet in het spel (Unreal: M_EW_Weefsel moet eerst vertexkleur lezen, zie onder); verbleking is op lichte stof nauwelijks te zien; geen rafels; hoofddoek van de vrouwen blijft van voren een kap (te weinig vrije val, voor rechts een verfrommelde vouw in de cape); Ahmeds uitstekende rokpand uit de volgcamera niet nagebootst in Blender |

**Eigen score v07 (Blender, nog niet in het spel):**
- **R5 hoofddeksel: 1** (mannen bijna 2: de vier tulbanden tonen in elke richting losse slagen met dunne randen, diagonaal
  kruisend, ingestopt einde en kalotje, en lezen niet meer als muts; vrouwen 1: dunner en de cape valt in plooien, maar
  de kap om het gezicht blijft een capuchonvorm). Pas 2 na een foto uit het spel.
- **R9 slijtage: 1** (stofrand van ~20 cm aan de zoom, knieën, schoenen; reizigers duidelijk vuiler dan Ahmed; maar
  verbleking aan de schouders valt op lichte stof weg, er zijn geen rafels, en het werkt pas in het spel na de
  materiaalwijziging).

**Lessen (ronde 5):**
- Een tulband leest als tulband door de **randen**, niet door rollen in de straal: een spiraal waarvan elke slag een
  paar mm buiten de vorige ligt geeft vanzelf dunne overlappende randen met schaduw. De bovenste slag moet hoger
  beginnen en dan naar binnen rollen, anders staat de slag eronder als een muur met hoorntjes rond het kalotje.
- Na de dikte (solidify) heeft een mesh geen open randen meer; een zoom vind je terug aan de korte rib langs de
  normaal (de dikte).
- Vertexkleur coderen met **wit = schoon**: meshes zonder vertexkleur geven in Unreal wit terug en blijven dus schoon.
- Een band op gevallen stof: per hoogte de straal zoeken (straal van buiten naar binnen), niet het verste punt per
  richting (dan zweeft hij achter, waar de doek naar binnen loopt).

## v07 in het spel (2026-12-04) — `v07_spel.jpg`
Boven: Salim, Ahmed, Mahrokh, Golnar dichtbij; onder: Salim, (Ahmed mislukt: camera in de helling), Jalal, Golnar wijder.
- **R5:** tulbanden van Salim en Jalal lezen nu als gewikkelde doek (geen muts meer) → 1-2. Hoofddoeken van de vrouwen
  vallen in plooien over de schouders, maar het gezicht zit nog in een kap → 1. Ahmeds tulband nog niet goed in beeld.
- **Mahrokh:** geen rood meer door de hoofddoek (opgelost). De witte sjerp oogt nog vrij breed.
- **Ahmed:** het uitstekende rokpand is niet meer te zien; wel een gekartelde groene rand onder de sjerp (hemdzoom).
- **R9:** slijtage is in het spel nauwelijks te zien bij middaglicht; zomen iets donkerder. Nog 1.
- **Zwevend broodje (echte spelfout, opgelost):** het brood bij "Eten" hing aan het onzichtbare stuurskelet
  (CharacterMesh0) i.p.v. het MetaHuman-lichaam, omdat het uiterlijk pas na de eerste bezigheid vastzit. Nu zoekt
  `UEWHeldPropComponent` elke tick opnieuw tot het lichaam er is → `v07_brood_in_hand.jpg` (Ahmed, Golnar).
  Ook `ew.CamNPC` zet de speler nu achter de camera i.p.v. ervoor.

### v07 looptest (2026-12-04, 13:00 wisseling) — `v07_looptest.jpg` (Hovsep, Kamran, Jalal; 8 s per persoon)
- Hovsep loopt: jas volgt het lichaam, geen scheuren; aan de zij komt bij de pas iets lichts onder de jas uit (broek/been?).
- Kamran drinkt: de kroes zit nu in de hand (fix van vandaag); tuniek rustig.
- Jalal loopt en bukt: bij de pas lichte vlekken op de voorkant van de tuniek: de broek steekt door de tuniek.
- **R10 = 1** (lopen werkt, maar broek door tuniek bij grote pas). Volgende ronde: tuniek bij het bovenbeen ruimer of
  broekgewichten onder de tuniek gelijk aan die van de tuniek (zoals `cape_op_mantel`).

## v08 (ronde 6, 2026-12-04, ew-kleding) — `v08_blender.jpg`
Uit de looptest en de foto's in het spel (v07): broek door de korte tuniek/jas (R10), Ahmeds gekartelde zoom onder
de sjerp, hoofddoek van de vrouwen van voren een kap (R5), slijtage in middaglicht onzichtbaar (R9).
Rij 1: grote stap (zij) en bukken (schuin), v07 links / v08 rechts, voor Jalal, Kamran, Hovsep (`stap_test.py`:
bovenbeen 35/20 graden, bukken romp 40 + dijen 55 + knieën 75). Rij 2: hoofden Golnar en Mahrokh, v07 en v08.
Rij 3: Ahmeds middel (voor/zij/achter) en zomen met stof.

| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v08 (Blender) | **Broek onder de rok** (`broek_onder_rok`): broekpunten onder de tuniek/jas krijgen de gewichten van het dichtstbijzijnde rokpunt en liggen ≥ 1 cm binnen de rok; de overgang loopt van 2 cm onder tot 4 cm boven de zoom (proef 1 met 10 cm ónder de zoom gaf een knik net onder de knie bij bukken: Jalals zoom ligt op kniehoogte). **Korte tuniek** (`rok`, zoom boven 30 cm): onderaan volgt de rok de bovenbenen tot 92 %. **Ahmed**: kaftan houdt op onder de sjerp (`tuniek_tot=0.935`), geen groene rafelzoom meer. **Hoofddoek vrouwen**: opening hoger en breder met onregelmatige rand, alleen de bovenste helft vastgespeld; na proef 1 (las nog als kap) **voor open van kin tot borst** (`open_hals` 6 cm, cape voor open in plaats van achter) en **kap als trapezium** (`omtrek_onder` 64 → 76 cm aan de hals): de doek valt vanaf de slapen langs de wangen en hangt met twee panden over de borst, kin en hals vrij (zoals de witte doeken in de miniaturen, B1). **Slijtage**: volle stofband 8 cm boven de zoom (rand golft, tot 15 cm uitlopend), knieën sterker, schoenneus helemaal bestoven, stofkleur donkerder (0,36/0,24/0,12, ook in `Tools/Unreal`), minder ruis-verzwakking; Ahmed blijft schoon (vuil 0,25). Mahrokh `--stof --proef` (oude ring-hoofddoek, zonder patroon): MANTEL 40650 punten, ongewijzigd. | nog niet in het spel; Hovsep: bij diep bukken een klein verfrommeld stukje broek tussen jaszoom en laarsrand (knie); hoofddoek: kruinnaad sluit voor boven het voorhoofd niet (3,6 cm, al sinds v07: puntje boven het voorhoofd, bij Golnar onder de band), voorpanden vrij stijf en vlak; Mahrokhs hals toont nu de halsrand van de mantel |

**Eigen score v08 (Blender, nog niet in het spel):**
- **R3 dikte: 1** (ongewijzigd: dunne randen aan doek en tuniek, maar de jas van Hovsep plooit nog als dikke ribbels).
- **R5 hoofddeksel: 1** (mannen 2 in Blender; vrouwen nu een doek die valt in plaats van een kap, maar de panden zijn
  stijf en de bovenrand rafelt boven het voorhoofd; 2 pas na een foto uit het spel).
- **R9 slijtage: 1** (duidelijk zichtbare stofband, knieën en schoenen in Blender; nog niet getoetst in middaglicht).
- **R10 beweging: 1** (Blender: broek komt bij Jalal en Kamran in stap en buk nergens meer door de tuniek, bij Hovsep
  niet meer door de jas; restje bij Hovseps knie; in het spel nog te toetsen met de looptest).

**Lessen (ronde 6):**
- Twee lagen die over elkaar liggen moeten **dezelfde gewichten** hebben waar ze elkaar bedekken (zoals de cape op de
  mantel); de overgang naar eigen gewichten hoort net bóven de zoom, niet eronder: wat onder de zoom zichtbaar is moet
  zijn eigen been volgen, anders knikt het bij de knie.
- Een kap leest als capuchon door twee dingen: de **gesloten rand onder de kin** en een kap die de wangen volgt. Een
  grotere opening helpt nauwelijks; voor open tot de borst plus een kap die naar de hals uitloopt (trapezium) wel.
- Een naad die leeg wordt (cape voor open: geen rugnaad) moet de meetcode niet breken: lege naden overslaan.

## v08 in het spel (2026-12-04) — `v08_spel.jpg`
Boven: Golnar, Mahrokh (dichtbij), Ahmed (rug). Rijen: Hovsep loopt en bukt, Kamran drinkt, Jalal loopt en bukt.
- **R5:** hoofddoeken voor open, vallen als doek over de borst (geen capuchon meer); tulbanden gewikkeld → mannen 2, vrouwen 1-2.
- **R9:** stofband aan de zoom nu zichtbaar bij middaglicht (Kamran, Jalal, Hovsep); Ahmed schoon → 2.
- **R10:** bij lopen en bukken steekt de broek niet meer door tuniek of jas (Hovsep, Jalal) → 2.
- Ahmed van achter: geen rafelzoom meer.
- Bijzaak: vlak na een camerasprong toont een NPC soms nog 1-3 s het oranje stuurlichaam (ver-LOD/uiterlijk laadt).
  Bij de eerste start na een import langer (shaders). Bekijken bij de regisseursronde.
**Eigen stand:** R1 1 · R2 1 · R3 1 · R4 1 · R5 2/1 · R6 1 · R7 1 · R8 1 · R9 2 · R10 2 · R11 2 · R12 1.
Volgende: moodboard aanvullen (gewone reizigers, Armeens, gedragen wol/linnen), dan de regisseur.

## v08b: echte stof per stofsoort (2026-12-04, regisseur verbetering 1, R7) — `v08b_stof_spel.jpg`
`Tools/Unreal/stof_materiaal.py` bouwt M_EW_Weefsel opnieuw met drie textuurparameters (Detail, Normaal, RuwKaart)
uit CC0-scans van ambientCG (`Art/Textures/Shared/Stof/`, niet in git; geen account nodig) en zet per
MI_<Naam>_<Slot> de stofsoort: wol (Fabric031), linnen (Fabric036), katoen (Fabric001, tulbanden/hoofddoeken),
vilt (Fabric034, kalotjes/muts), zijde (Fabric035, Ahmeds kaftan, ruwheid 0,66), bont (Fabric084), leer (Leather014).
Slijtage uit ronde 5 blijft. Kleuren gedempt: Ahmeds groen, Golnars indigo/oker, gele sjerp.
- Op 2-3 m: wol van Hovsep korrelig en mat, Ahmeds kaftan met lichte glans; hoofddoeken met plooien en stofvlekken.
- Lessen: Unreal-Python heeft geen PIL (gemiddelde helderheid vooraf berekend, lineair); ruwheidskaart = sampler Masks.
- **Let op:** `mahrokh_kleding.py --slijtage-opnieuw` bouwt M_EW_Weefsel zonder texturen; daarna altijd
  `stof_materiaal.py` opnieuw draaien. Na elke import van kleding: `stof_materiaal.py --alleen-mi` (nieuwe slots).
  De gedempte kleuren staan nog in `stof_materiaal.py` (KLEUR); overzetten naar PERSONEN na ronde 7.

## v09 (ronde 7, 2026-12-04, ew-kleding) — `v09_blender.jpg`
Werk op het oordeel van de regisseur (`docs/moodboards/bewoners/OORDEEL_v08.md`): verbetering 2 (pasvorm en snit van
de mannen) plus de geometriedelen van 1 (sjerpen van gevouwen stof) en 3 (Jalals tulband, Hovseps muts). Materialen
en R7 doet de hoofdsessie (niet aangeraakt). Rijen in `v09_blender.jpg`: voor, zij, achter (alle acht, volgorde
Mahrokh, Golnar, Yadgar, Hovsep, Kamran, Salim, Ahmed, Jalal); hoofden schuin; grote stap en bukken (Jalal, Kamran,
Hovsep, Ahmed, Yadgar). Workbench-foto's in Blender (materiaalkleur), nog niet in het spel.

**Bron werkvolk (#8, #10 bekeken):** de drijver op het Khalili-blad (Qazvin ca. 1575) draagt een nauwe, donkere jas met
nauwe mouwen; aan de pols komt een oranje onderlaag uit; om het middel een witte doek als gordel, voor geknoopt met
hangende einden; daaronder een rok tot de knie, smalle donkere broek, zachte laarsjes en een kleine witte tulband om een
donker kalotje dat boven uitsteekt. De knecht op het Met-blad (3e kwart 16e eeuw): korte rode jas, nauw, voor dicht,
witte doek om het middel, tulband met donker kalotje. Dus: nauw boven, doekgordel met knoop, hemd/onderlaag aan pols en
hals, kalotje zichtbaar, niets van een Europese tuniek met touw.

| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v09 (Blender) | **Pasvorm mannen (R13/R1):** pand 70 → 58 cm (omtrek 1,40 → 1,16 m), mouw 50 → 40 cm; botslichaam 1,5 cm (romp) en 1,2 cm (armen) binnen Taro's ruime hoodie (`romp_in`/`arm_in`); mouw taps naar de pols (75 %) **ná** de simulatie (`mouw_taps`): een trapezium-patroon en krimp in de simulatie lieten de mouwen beide instorten (rek 270-460 %, mouwen in de romp). **Overslag/open voorkant (R4):** het voorpand heeft een V-hals (`patroon.overslag_hals`); soort "kruis" (Yadgar, Kamran, Salim, Ahmed, Jalal): het linkerpand slaat schuin over naar de rechterzijnaad, met een beleg van 3 cm dat 2,4 mm op het pand ligt (`overslag_band`, eigen rand met schaduw) en een **strikje** onder de rechterarm; soort "open" (Hovsep, chukha #11): V tot onder de borst met twee belegranden. **Hemd (R4):** staande boord, bef in de V en manchetten die 3-4 cm onder de mouw uitkomen (`hemd`, nieuw slot **Hemd**; bij Hovsep donker oker = arkhalugh). **Werkvolk (R12, #8-10):** Kamran en Jalal geen touw meer maar een doekgordel met knoop en hangende slippen; korte nauwe jas met overslag, wijde broek blijft. **Sjerpen (R2/R3):** `sjerp_gevouwen`: 2 (Ahmed 3) wikkelslagen die schuin over elkaar liggen, 3 lengteplooien die bij de knoop samenkomen, band daar 35 % smaller, randen naar binnen gerold; `knoop_gevouwen`: een bolle band om de sjerp en twee slippen die boven samengetrokken zijn, naar onder breder worden en tot ~70 graden draaien. Geldt ook voor de vrouwen (en Mahrokh zonder patroon). **R5:** Jalal 6 lossere slagen (laag 5 → 6,8 mm, kanteling 1,8 → 3 cm, meer plooi), kalotje steekt 3,8 cm boven uit (zoals #8/#10); Hovsep een **arakhchi** (`arakhchi`: lage, bijna rechte wand van 4 cm, platte, licht afgeronde top, 24 doorgestikte groeven) i.p.v. de vilten muts; hoofddoek vrouwen zachter (buigen 0,7 → 0,5; proef met 0,38 opende de kruin) en `kruin_glad` strijkt de frommel boven het voorhoofd weg. | nog niet in het spel; boven de sjerp bloest de stof nog iets (krimpband taille); de bovenrand van boord/bef is licht gekarteld (stralen op het voxel-botslichaam); bef en beleg zijn vlak (geen eigen plooi); Jalals kalotje is groot en licht; Kamrans lichte gordel op lichte jas (kleur: hoofdsessie); Hovseps arakhchi oogt op het kale hoofd nog wat hard |

**Stap- en buktest** (`stap_test.py`, voor en na, Jalal, Kamran, Hovsep, Ahmed, Yadgar): broek blijft onder tuniek/jas,
geen nieuwe doorsteken; beleg, strik en hemd volgen. Bij Hovsep in de stap een klein licht vlekje bij de riem (rand
van de bef in de open V), verder geen regressie.
**Mahrokh `--stof --proef`:** MANTEL 40650 → **46748** punten: de gevouwen sjerp (2 lagen x 120 x 13 punten, dubbel door de
dikte) en de nieuwe knoop met slippen vervangen de gladde ring en de bol; verder ongewijzigd.

**Eigen score v09 (Blender, alleen de punten die ik aanraakte):**
- **R1 silhouet: 2 in Blender** (romp 24 cm smaller, Ahmed van achter geen ton meer, duidelijk nauw boven / wijd onder);
  het bloezen boven de sjerp houdt het in het spel misschien op 1.
- **R2 plooien: 1** (sjerpen nu met lengteplooien en lagen, slippen draaien; rug en bef nog vrij glad).
- **R3 dikte: 1-2** (sjerp en slippen dun als doek, beleg 2,2 mm; de jassen zelf ongewijzigd).
- **R4 lagen/sluiting: 2 in Blender** (alle zes mannen overslag of open voorkant + hemd aan hals en pols, sjerp/riem
  met hangende einden; vrouwen al eerder 2 lagen).
- **R5 hoofddeksel: 1-2** (Jalal leest als gewikkelde doek om een kalotje; Hovsep een plat kalotje i.p.v. een muts;
  vrouwen zachter en zonder frommel; nog te toetsen in het spel).
- **R12 plek/tijd: 1-2** (snit werkvolk volgens #8/#10, arakhchi volgens #11; de drijvers op #8 hebben smallere,
  donkere broeken dan onze wijde - bewust zo gelaten volgens de lijst per bewoner).
- **R13 pasvorm: 2 in Blender** (mouwen en romp op het lichaam, schoudernaad op de schouder, taps naar de pols).

**Lessen (ronde 7):**
- Een tunica nauwer maken kan gewoon met de patroonmaat + een kleiner botslichaam; de mouwen taps maken **niet** in
  het patroon (trapezium) of met krimp in de simulatie: beide lieten de mouwen instorten. Achteraf de onderste 60 %
  van de mouw naar de armas trekken (nooit dichter dan 7 mm bij het botslichaam) werkt wel en is stabiel.
- Een overslag lees je aan een **rand**: een strook van 3 cm die 2-3 mm op het pand ligt, plus een strikje waar hij
  vastzit. Punten precies op de rand van een gat vallen soms buiten de UV-kaart: strook 5 mm van de rand beginnen.
- Een hemd hoeft geen kledingstuk te zijn: boord, bef en manchetten als schilletjes 3 mm op het botslichaam
  (stralen vanuit de as) zijn genoeg, zolang de mantel er ≥ 5 mm overheen valt.
- Hoofddoek: zachter dan buigen 0,5 / afschuif 15 opent de kruinnaad (gat boven op het hoofd).

## v09 in het spel (2026-12-04) — `v09_bewijs.jpg`, `v09_yadgar.jpg`
Vaste bewijsfoto's: alle acht van dichtbij om 12:24 (Yadgar mislukt: camera in de helling bij de waterplaats; apart
`v09_yadgar.jpg`, alleen van ver/achter), looptest 13:00 Hovsep (lopen + bukken), Kamran (drinken), Jalal (lopen + bukken).
Ronde 7 + stof per soort + Hemd-slots. Fout gevonden en opgelost: als de oude mesh niet gewist kon worden (BP gebruikt
hem), hield de import de oude slotnamen (Kamrans hemd kreeg de mantelstof); nu wordt de oude mesh opzij gezet (`Oud/`).
Groepsfoto op 10 m (R11) nog niet: de bewoners staan verspreid; daarvoor is een opstelcommando nodig.

### v09 groepsfoto en voeten (2026-12-04) — `v09_groep_voeten.jpg`
Nieuw testcommando `ew.Opstellen <x> <y> [tussenruimte] [yaw] [loop cm] [naam+naam+...]` (C++, EWDailyRoutineComponent):
zet de bewoners op een rij, dagritme stil, rekwisieten weg. Vaste bewijsset: `Tools/Scripts/bewijs/bewoners_bewijs.sh`
(groepsfoto op 10 m, voeten in drie beelden; loop-/draaitest via negatieve loopafstand werkt nog niet: ze bleven staan).
Van links: Jalal, Ahmed, Salim, Kamran, Hovsep, Yadgar, Golnar, Mahrokh. Alle acht op 10 m uit elkaar te houden;
Hovsep (bruin, open jas) en Kamran (licht, kalotje) nu verschillend. Schoenen en laarzen staan op de grond.

## v10 (ronde 8, 2026-12-04, ew-kleding) — `v10_blender.jpg`
Werk op het oordeel van de regisseur (`docs/moodboards/bewoners/OORDEEL_v09.md`): verbetering 2 (bloes boven de sjerp,
Mahrokhs mouw) plus het geometriedeel van 3 (Kamran, arakhchi, Ahmeds mouwband) en de vrouwendoeken. Materialen niet
aangeraakt (hoofdsessie). Rijen in `v10_blender.jpg`: voor, zij, achter (Mahrokh, Golnar, Yadgar, Hovsep, Kamran,
Salim, Ahmed, Jalal), hoofden schuin, romp schuin, stap en bukken (Jalal, Kamran, Hovsep, Ahmed, Yadgar). Workbench in
Blender, nog niet in het spel.

| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v10 (Blender) | **Romp plat boven de sjerp (R1/R2/R13):** oorzaak gevonden: het botslichaam van de mannen kwam uit Taro's hoodie, die bij de buik (zak/onderband) 4 cm vóór de borst uitbolt (voorkant y -0,165 bij de taille, -0,126 bij de borst). Nu mag het botslichaam boven de sjerp voor en opzij niet verder dan de borst + 1 cm (`mahrokh_botslichaam(plat=...)`). Daarna `romp_plat` ná de simulatie (zoals `mouw_taps`): voor- en achterpand tussen sjerp en borst houden 15 % van hun overmaat boven het botslichaam + 1 cm (naar 60 % bij de borst, 100 % bij de schouder), Taubin-gestreken (weg met bulten en hoekige vlakjes) en zachte **trekplooien** (4,5 mm, smalle ruggen) als waaier van de schouders naar de knoop van de sjerp (achter naar het midden van de rug). Gem. 5-7 mm ingetrokken, ~1300 punten per man. **Mahrokh:** mouw taps ná de simulatie: bovenarm 85 %, pols 28/44 cm (`taps_van`/`taps_boven`); een smaller patroon (37 cm) liet de mouw in de simulatie instorten (rek 466 %). **Kamran (R11/R12, #8/#10):** korte nauwe jas tot de knie (wijd 1,35 → 1,12), smalle donkere broek eronder (0,024 → 0,010), doekgordel, **kleine tulband (5 slagen, 8 cm) om een donker kalotje** dat 3,6 cm boven uitsteekt (slot Kap), zachte laarsjes (22 cm); Blender-kleur donker meekraprood (Met #8: korte rode jas). **Hovseps arakhchi (R5):** 18 gestikte banen (bol tussen diepe groeven, 2,6 mm), die over de platte top als waaier doorlopen naar een stiksteek-ring; onderaan een geborduurde band van 1,3 cm, iets dikker met een groef erboven: **nieuw slot `Rand`** (UV: u langs de band in m, v 0..1 dwars, zoals M_EW_Borduur). **Hoofddoeken (R3):** kap stijf (buigen 0,5, kruin blijft dicht), cape soepel en zwaarder (0,22, massa 0,16) via een vertexgroep (`STOF_DOEK` buig_groep/bending_max) en na de simulatie de panden licht gestreken (`cape_strijken`): de panden vallen langs schouders en borst, geen kartonnen kraag of frommel. **Ahmed:** slot `Bont` is nu een platte mouwband van contrasterende zijde (2,2 mm i.p.v. een bontrol van 11 mm). | nog niet in het spel; trekplooien in Workbench zwak zichtbaar (in het spel met stofnormaal te toetsen); de sjerp staat nu duidelijker buiten de romp (oogt als dikke wikkel); doeken van voren nog wat breed op de schouders; Kamran en Jalal delen snit en tulbandvorm (verschil zit in lengte/wijdte, broek, laarsjes en kleur) |

**Proeven die niet werkten:** cape 205 i.p.v. 240 graden samen met de zachte cape: de panden kropen omhoog en stonden als
vleugels (Golnar, zoom 1,24 → 1,32 m). Cape 205 met de oude stijfheid viel wel, maar stijf; 240 met zacht viel het best.
**Stap- en buktest** (`stap_test.py`, Jalal, Kamran, Hovsep, Ahmed, Yadgar): broek blijft onder tuniek/jas, geen nieuwe
doorsteken; Kamrans korte rok laat bij bukken de broek zien (zo bedoeld).
**Mahrokh `--stof --proef`:** MANTEL **46748** punten (gelijk aan v09: dit pad gebruikt het patroon niet).

**Eigen score v10 (Blender, alleen de punten die ik aanraakte):**
- **R1 silhouet: 2 in Blender** (zijaanzicht: geen buik meer, romp volgt het lijf tot de sjerp; in het spel te toetsen).
- **R2 plooien: 1** (bulten weg, trekplooien aanwezig maar zacht; rok en sjerp ongewijzigd goed).
- **R3 dikte: 1-2** (doekpanden vallen nu als doek; jassen nog één laag wol).
- **R5 hoofddeksel: 2 in Blender** (Kamran tulband om kalotje, arakhchi met stiksels en band, doeken zonder frommel).
- **R11 verschil: 1-2** (Kamran rood, kort, smal, laarsjes vs. Hovsep bruin, lang, open, arakhchi; Kamran/Jalal nog verwant).
- **R12 plek/tijd: 2 in Blender** (Kamran volgens #8/#10, arakhchi #11, geen bontrand zonder bron).
- **R13 pasvorm: 2 in Blender** (romp op het lijf, Mahrokhs mouw nauw en taps).

**Lessen (ronde 8):**
- Als een kledingstuk bloest, eerst het **botslichaam** meten: de vorm van de bronkleding (hoodie met buikzak) zat erin.
- Platleggen ná de simulatie (straal vanaf de as, overmaat schalen, Taubin) is stabiel; een smaller patroon niet.
- Bij een hoofddoek stijfheid per gebied (vertexgroep): kap stijf voor een dichte kruin, cape zacht voor de val. Twee
  wijzigingen tegelijk (vorm én stijfheid) gaf een slechtere uitkomst dan elk apart: varianten naast elkaar draaien.

## v10 in het spel (2026-12-04) — `v10_bewijs.jpg`, `v10_groep_voeten.jpg`
Ronde 8 + kleuren (Kamran meekraprood, Jalal indigo, Ahmed rode zijden mouwband, Hovseps arakhchi met geborduurde rand).
Close-ups: Yadgar nu wel in beeld; Salim en Jalal mislukt (camera in een muur/hun mantel). Looptest Hovsep (lopen, bukken),
Kamran (drinken), Jalal (lopen, bukken). Groepsfoto op 10 m van links: Jalal, Ahmed, Salim, Kamran, Hovsep, Yadgar, Golnar,
Mahrokh; voeten in drie beelden. Salim en Jalal staan wel scherp op de groepsfoto en in de looptest (Jalal).

## v11 (ronde 9, 2026-12-04, ew-kleding) — `v11_blender.jpg`
Werk op `docs/moodboards/bewoners/OORDEEL_v10.md`: verbetering 3 (vorm) en het geometrie-/vertexkleurdeel van 2
(stofband). Materialen en kleuren in Unreal niet aangeraakt (hoofdsessie). Rijen in `v11_blender.jpg`: voor, zij,
achter, hoofden schuin, romp schuin (Workbench, materiaalkleur), dan **slijtage** (materiaal + vertexkleur zoals
M_EW_Weefsel) heel en onderkant, en stap/bukken (Jalal, Kamran, Hovsep, Ahmed, Yadgar).

| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v11 (Blender) | **Sjerpen plat (R3):** de sjerp lag op een ellips van het lichaam + 2,7 cm (daardoor een "worst" die los van de jas stond). Nu meet `_ondergrond` per hoek en per cm hoogte wat er onder ligt (romp van de tuniek + rok, plooitoppen dragen) en ligt de band daar 3 mm op; lagen 2,2 mm (was 4,5), plooien 1,5 mm (was 3,2), rand 2 mm (was 2,5): max ~1 cm boven de stof. De knoop ligt plat óp de sjerp (diepte 1 cm i.p.v. 1,9, zelfde hoogte). Ook de **riem** (Hovsep) en het touw liggen nu op de stof (+4 mm i.p.v. +3,1 cm). **Vrouwendoek (R5/R12, #13):** `cape_snijden`: ná de simulatie de cape bijgesneden tot een gevallen vierkante doek: achter lang (26 cm), opzij kort (11 cm: niet breed over de schouders), voorpanden 18 cm; nieuwe zoom langs zichzelf gestreken. `cape_aanleggen`: wat > 1,2 cm van de mantel afstaat houdt 35 % van die afstand (valt zacht langs het lijf). **Mahrokh krijgt een lint** om de doek op de kruin (`doekband`, slot Borduur, UV als M_EW_Borduur); Golnar had er al een. Geen doorsteek over de mantel (cape_op_mantel duwt 12-13 punten 9 mm uit). **Romp Kamran en Hovsep (R1/R13/R2):** `romp_plat` strakker (k 0,04/0,05 boven de sjerp, 0,25/0,30 bij de borst, vrij 6-7 mm), okselwig mee met de romp (`oksel`), trekplooien 8 mm (was 4,5); gem. 10-11 mm ingetrokken (was 5,8). **Tulbanden (R11):** Salim laag en breed (5 slagen, 7,8 cm, bol 2,2 cm) met losse staart van 21 cm; Jalal klein en strak (5 slagen, 6,8 cm); Yadgar middelmaat (9,5 cm); Kamran klein (4 slagen, 5,5 cm) met het donkere kalotje 6 cm boven de rand; Ahmed blijft hoog. **Slijtage (R9):** geen losse spatten meer (vlekruis weg, ruis 0,88-1,1 i.p.v. 0,75-1,2); één doorlopende stofband langs de onderste zoom (vol tot 9 cm, uitlopend tot ~15 cm, mouwranden niet meer meegeteld), knievlak ~13 cm, schoenen: neus, hiel en schacht tot ~10 cm vol (uitlopend tot 16 cm); schouders en bovenrug sterker verbleekt. Ahmed vuil 0,25 → 0,10. | nog niet in het spel; Kamran van voren nog iets hoekig bij de schouder (T-snit; het lichaam als extra grens greep nergens: het botslichaam ligt al binnen lijf + 1 cm); de doek omlijst het gezicht nog als een kap (kap zelf ongewijzigd, alleen cape/lint); stofband in Workbench wat vlekkerig door de plooien van de rok; trekplooien in Workbench zichtbaar maar zacht |

**Proeven die niet werkten:** doek met kortere cape (15-17 cm) en/of bredere opening (open_hals 9 cm, ovaal 66-68 graden):
de cape verfrommelde in de hals, bij open_hals 9 cm + ovaal 66 scheurde de naad (naadgat 104 m). Alleen
`cape_aanleggen` (zonder snijden) veranderde weinig: de breedte zit in de lengte van de cape opzij, niet in de afstand.
**Stap- en buktest** (`stap_test.py`, Jalal, Kamran, Hovsep, Ahmed, Yadgar): broek blijft onder tuniek/jas, sjerp en
knoop volgen, geen nieuwe doorsteken gezien.
**Mahrokh `--stof --proef`:** MANTEL **46748** punten (gelijk: de platte sjerp heeft evenveel punten).

**Eigen score v11 (Blender, alleen de punten die ik aanraakte):**
- **R1 silhouet: 2 in Blender** (Kamran/Hovsep smaller, sjerp geen ring meer om de taille).
- **R2 plooien: 1** (trekplooien 8 mm, in Workbench zichtbaar maar nog zacht; in het middaglicht te toetsen).
- **R3 dikte: 2 in Blender** (sjerp/riem plat op de stof met dunne rand; doek dun en kort opzij).
- **R5 hoofddeksel: 1-2** (doeken met lint en zonder schoudertent; gezichtsrand leest nog wat als kap).
- **R9 slijtage: 1-2** (doorlopende band, knie en laarzen; in het spel hangt het af van het Leer-materiaal).
- **R11 verschil: 2 in Blender** (vijf tulbanden nu duidelijk anders van vorm).
- **R12 plek/tijd: 1-2** (doek richting #13 chahar-qad met lint; kapvorm nog niet helemaal).
- **R13 pasvorm: 1-2** (Kamran/Hovsep strakker; Kamrans schouder nog wat hoekig).

**Lessen (ronde 9):**
- Een sjerp moet je op de **stof eronder** leggen (gemeten per hoek), niet op het lichaam + een vaste marge.
- Breedte van een doek over de schouders zit in de **lengte van de cape opzij**: na de simulatie bijsnijden in de
  patroonmaat (UV) werkt; een korter patroon simuleren verfrommelt.

## v11 in het spel (2026-12-04) — `v11_close.jpg`, `v11_groep.jpg`
Nieuwe vaste bewijsset (`Tools/Scripts/bewijs/bewoners_bewijs.sh`, met `ew.Opstellen`): alle acht op een rij;
boven per bewoner een close-up op 2,6 m, onder de voeten/zoom op 1 m (van links Mahrokh, Golnar, Yadgar, Hovsep, Kamran,
Salim, Ahmed, Jalal). `v11_groep.jpg`: groepsfoto op 10 m (van links Jalal ... Mahrokh) en eronder een loop-/draaitest:
ze draaien om en lopen naar de camera. Stof: damast op Ahmeds kaftan (zichtbaar op 1 m), gebroken wit, verbleking
zonder roze.

## v12 (ronde 10, 2026-12-04, ew-kleding) — `v12_blender.jpg`
Werk op `docs/moodboards/bewoners/OORDEEL_v11.md`: verbetering 2 (doek zonder kap, sjerpen plat, romp Yadgar/Mahrokh)
en het geometriedeel van 3 (zoom zonder trapjes, stofband op 1 m). Materialen in Unreal niet aangeraakt. Rijen zoals
v11: voor, zij, achter, hoofd schuin, romp schuin (Workbench), slijtage heel en onderkant, stap/bukken (vijf).

| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v12 (Blender) | **Vrouwendoek zonder kap (R5/R12, #13):** nieuw `doek_open` ná de simulatie: van de kap blijft een doek óp de kruin over. Snijlijn per richting om het hoofd: voor tot 96 graden ligt de rand 4 mm onder de band (voorhoofd, haarlijn en slapen vrij), van 96 tot 122 graden zakt hij áchter het oor langs naar de hals; onder de hals blijft alleen de cape achter 98 graden (achterkant schouders en rug: geen kraag, geen voorpanden, wangen/kin/hals vrij). Nieuwe rand langs zichzelf gestreken (dun, geen trapjes); zijpanden en de doek boven de band naar het hoofd (35 % / 40 % van de overmaat, top 60 % omlaag: geen doos of kam op het hoofd). Band/lint lager voor (1,606 m, was 1,632 in de eerste proef; achter 1,505); Mahrokhs lint 1,6 cm, Golnars band 2,6 cm. Geen doorsteek: cape_op_mantel duwt 5-11 punten 9 mm uit. **Sjerpen Yadgar/Mahrokh (R3):** zij hadden de standaardsjerp (7,5 cm, grote knoop); nu 6,2/6,0 cm en de knoop van Jalal. **Romp (R1/R13):** Yadgar `romp_plat` als Kamran (gem. 10 mm ingetrokken, was 5,4) + nieuw `schouder_rond` (rond het schoudergewricht overmaat x 0,2, 4,9 mm gem.: geen T-hoek); Mahrokh krijgt nu ook `romp_plat` (gem. 16 mm naar het lijf, taille zichtbaar). **Zoom (R2):** nieuw `zoom_fijn` ná de valsimulatie: onderste 20 cm Taubin-gestreken (zoomrand langs zichzelf) en één keer onderverdeeld (vakjes ~1,2 cm, rok 8400 -> 12900 vlakken); borduurband, voorband en Salims strepen gaan mee via het oude vlaknummer (`kolom`). **Stofband (R9):** zoom en schoenen minstens vuil 0,65 (Ahmed < 0,2 blijft schoon), onderste 3 cm donkerder (gradient naar de rand); Golnar stof gem. 0,16 -> 0,25, Mahrokh 0,13 -> 0,25, Hovsep 0,29 -> 0,38. | nog niet in het spel; van voren vallen de doekpanden achter de oren nog als smalle stroken langs de hals (leest minder als kap, maar nog wat als sluier); kleine punt bovenop de doek (einde kruinnaad); cape achter wat frommelig in het midden; onder de sjerp achter steken bij de mannen nog stukjes mantel door (al zo in v11, Workbench); Golnars sjerp nog 7,5 cm (niet gevraagd); "lichtzigzag" bij Golnar kan ook de stofnormaal in Unreal zijn |

**Proeven die niet werkten:** band voor op 1,632 m met de doekrand eronder: de band lag bovenop het hoofd en de doek
stond als een hoge doos boven het voorhoofd. Zonder naar-het-hoofd-trekken stonden de zijpanden als tent 3-4 cm van
het hoofd (van voren weer een kaplijst).
**Stap- en buktest** (Jalal, Kamran, Hovsep, Ahmed, Yadgar): geen fouten, broek blijft onder tuniek/jas, sjerp en knoop
volgen; de fijnere zoom volgt de benen zonder nieuwe doorsteken.
**Mahrokh `--stof --proef`:** MANTEL **55982** punten (was 46748: de zoom is onderverdeeld).

**Eigen score v12 (Blender, alleen de punten die ik aanraakte):**
- **R1 silhouet: 2 in Blender** (Mahrokh met taille, Yadgar smaller).
- **R2 plooien: 1-2** (zoom zonder vakjes-trapjes; in het spel te toetsen bij Hovsep/Golnar).
- **R3 dikte: 2 in Blender** (sjerpen Yadgar/Mahrokh plat en smal; doekrand dun, geen kraag).
- **R5 hoofddeksel: 1-2** (doek op de kruin met band, gezicht/oren vrij; panden langs de hals nog sluierachtig).
- **R9 slijtage: 1-2** (doorlopende, donkerder band; op 1 m in het spel te toetsen, hangt ook af van Leer/Weefsel).
- **R12 plek/tijd: 1-2** (dichter bij #13; nog geen echte vierkante punten/slippen zichtbaar).
- **R13 pasvorm: 2 in Blender** (Yadgar schouder rond, romp op het lijf; Mahrokh niet meer vol).

**Lessen (ronde 10):**
- Een kap omvormen tot een doek kan ná de simulatie: snijden per richting om het hoofd (hoek vanaf voor) en dan de
  rest naar het hoofd trekken; de band bepaalt waar de voorrand mag liggen.
- Grove zoomvakjes geven zowel trapjes als een vlekkerige stofband: na de val strijken en onderverdelen, en
  vlakgegevens (band/strepen) meenemen via het oude vlaknummer.

## v12 in het spel (2026-12-04) — `v12_close.jpg`, `v12_groep.jpg`, `v12_zij.jpg`
Volledige vaste bewijsset (`Tools/Scripts/bewijs/bewoners_bewijs.sh`): close-up + zoom/voeten (close), groepsfoto 10 m +
draai/looptest (groep), en per bewoner zij, achter en bukken (zij; volgorde Mahrokh..Jalal). Achteraanzicht via de camera
achter de bewoner (een tweede draai met `ew.Opstellen` hield het spel niet vast). Gezien: vrouwendoek op de kruin met band,
gezicht open; bukken zonder doorsteek bij alle acht. **Fout:** zwart gat in Golnars zoom, klein donker plekje bij Mahrokh
(sinds `zoom_fijn`); in de close-ups staan Yadgar en Ahmed soms met de rug naar de camera.

## v13 (ronde 11, 2026-12-04, ew-kleding) — `v13_blender.jpg`
Werk op `docs/moodboards/bewoners/OORDEEL_v12.md`. Rijen: voor, achter, hoofd schuin, hoofd achter, rug, onderkant
(Workbench, materiaal + slijtage als vertexkleur), grote stap (zij) en bukken (schuin) voor alle acht (van links
Mahrokh, Golnar, Yadgar, Hovsep, Kamran, Salim, Ahmed, Jalal). Materialen in Unreal niet aangeraakt.

| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v13 (Blender) | **Fouten (R3/R2):** het zwarte gat (Golnar) en het donkere blokje (Mahrokh) waren **dichtgeklapte plooien** in de gevallen rok (buurvlakken met tegengestelde normaal; met 4 mm dikte een binnenstebuiten vouw), door `zoom_fijn` (Taubin + onderverdelen met `smooth` 0,6) nog verergerd: 712 knikvlakken bij beide vrouwen. Nieuw `_ontvouw`: zulke plekken + 2 ringen buren strijken tot ze open zijn (712 -> 34 bij de vrouwen, 471-721 -> 2-10 bij de mannen; ook op de romp na `romp_plat`). `zoom_fijn` onderverdeelt nu zonder `smooth` en maakt van de 120 vijfhoeken op de grens driehoeken (geen niet-vlakke n-gons in de FBX); de strijkovergang loopt zachter uit (geen knik in de plooien op 20 cm). **Sjerpvlekken (R9/R3):** geen stof maar **mantel die door de onderste slag stak** (ook in rust, al sinds v11). `sjerp_onder` (vóór het samenvoegen) en `sjerp_na` (erna, alle lagen) leggen mantel/hemd/broek tot 4-5 mm onder de binnenste slag, gemeten als kleinste straal van de band over -1,5..+2,4 cm hoogte (de mantelvlakken zijn tot 2,6 cm hoog en spanden over een inham tussen twee slagen). Stof op romp/sjerp max 0,15. **Vrouwendoek (R12/R5, nieuw #14/#15):** Met-folio's 1970.301.6 en .12 (Tabriz ca. 1525): kleine witte doek op de kruin die tot nek/schouders valt, geen lap, geen koord. `doek_open` snijdt achter op 1,32 m (bovenkant schouderbladen, zachte punt in het midden) en opzij op 1,40 m (op de schouder); doek dichter op de schedel (`k_top` 0,95, `k_zij` 0,10); lint 9 mm (Mahrokh, was 16) en 11 mm (Golnar, was 26). **Golnar (R1/R13):** `romp_plat` en nauwe mouw zoals Mahrokh; lijfje met armsgat (was T-pand tot over de bovenarm) en gladde snijrand. **Mannenruggen (R1/R13/R2):** `romp_plat` met `rug` 0,6 (achter 40 % minder overmaat tot de schouderbladen), rugplooien x1,4 (waaier van het midden van de sjerp naar de schouderbladen), `schouder_rond` voor alle mannen (behalve Hovsep: daar stak het hemd dan door de hals). **Tulbanden (R5):** elke slag een rond profiel met naar binnen gerolde randen (`groef` 4 mm, 15 punten dwars i.p.v. 9) en 1,5 x sterker kantelend: schaduwgroeven tussen de slagen en duidelijk kruisende schuine banden. **Stofband (R9):** één effen band zonder ruis, vol tot 8 cm, zacht uit tot ~12 cm, sterkte minstens 0,85 (Ahmed blijft licht); zoompunten alleen waar de normaal duidelijk omlaag wijst en in een ketting (>= 6 binnen 3 cm): losse plooiknikken gaven vlekken tot de knie; knievlak alleen bij korte jassen. | nog niet in het spel; vrouwendoek is achter nog een hoge, rechte koker van kruin tot nek (leest minder als keffiyeh, nog niet zo rond als op #14); nog ~34 knikvlakken per vrouwenrok (kleiner, niet in de zoom); Hovsep heeft nog een trapje bij de halsrand achter en kleine deuken onder de riem; "zigzag"/lichtstrepen pas in het spel te toetsen |

**Proeven die niet werkten:** de sjerpcontrole alleen per punt op dezelfde hoogte (eerst ook 0,8-2,4 cm hoger): de
mantelpunten lagen eronder, maar de grote vlakken ertussen staken nog door een inham van de band. De rug smaller maken
tot 6 cm boven de schouderbladen: het hemd stak dan bij de hals door de mantel.
**Stap- en buktest** (`stap_test.py`, alle acht): geen been of laars door rok/jas, broek onder tuniek, sjerp en knoop
volgen. **Sjerpcontrole** (stralen van achter, midden rug): geen mantel meer vóór de band (Kamran was 2 van 10 hoogtes);
`sjerp_na` legt per persoon 300-1600 punten alsnog onder de band.
**Mahrokh `--stof` (ook `--proef`):** MANTEL **38040** punten (zelfde code van v12 vandaag: 38028; het getal 55982 in
v12 hierboven klopt niet met een nieuwe run).

**Lessen (ronde 11):**
- Een zwart gat in de stof is vaak een dichtgeklapte plooi (180 graden), geen ontbrekend vlak: tel buurvlakken met
  tegengestelde normaal en strijk die plekken open vóór je onderverdeelt.
- Bij een laag óp een andere laag (sjerp op mantel) niet alleen de punten controleren: de vlakken van de onderste laag
  moeten onder de laagste plek van de bovenste laag over hun hele hoogte blijven.

## v13 in het spel (2026-12-04) — `v13_close.jpg`, `v13_groep.jpg`, `v13_zij.jpg`
Ronde 11 + stof (leer fijnere korrel, hemden gekreukt katoen, zijde matter). Gat in Golnars zoom en blokje bij Mahrokh weg;
geen donkere vlekken meer op de sjerpen. Vrouwendoek korter, van achteren nog een hoge koker.

## v14 (ronde 12, 2026-12-04, ew-kleding) — `v14_blender.jpg`
Werk op `docs/moodboards/bewoners/OORDEEL_v13.md`, beoordeeld van achter en dichtbij. Rijen als v13: voor, achter,
hoofd schuin, hoofd achter, rug, onderkant, grote stap (zij), bukken (schuin); van links Mahrokh, Golnar, Yadgar,
Hovsep, Kamran, Salim, Ahmed, Jalal. Materialen in Unreal niet aangeraakt.

| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v14 (Blender) | **Vrouwendoek (R5/R12, #14/#15):** oorzaak koker: het gezichtsmodel eindigt op 1,593 m, de gevallen kap stond tot 1,655 m met rechte wanden. Nieuw `doek_schedel` (na `doek_open`): elk punt op schedel + 8 mm, boven het achterhoofd (1,50 m) langs een straal uit het midden van het hoofd (ronde koepel, geen platte top), eronder een omhullende die hoogstens 0,4 m/m naar binnen gaat (valt zacht naar de nek, niet de holte in), 18 % van de oude plooi blijft (max 6 mm), voorrand plat op het haar. Doek eindigt nu in de nek (`rug_z` 1,405/1,445, was schouderbladen); band lager (voor 1,570 op de haarlijn, achter 1,492; was 1,606 = boven de schedeltop). Vóór het oor vrij (ruimte voor haarlokken). **Tulbanden (R5):** Kamran, Jalal, Salim, Yadgar: `schuin` (2,4-3 cm): elke slag kantelt om en om links/rechts (wissel achter, waar de kanteling 0 is) — opeenvolgende slagen kruisen voor én achter als een X; profiel als dakpannen (onderrand 3,5-4 mm naar buiten, bovenhelft 5-6 mm eronder) i.p.v. ronde rollen met groef. Ahmed ongewijzigd. **Dikte (R3):** rok/jas 4 -> 2,5 mm; randvlakken van de dikte (mantel, rok, lijfje) vlak belicht: scherpe dunne rand i.p.v. ronde rolrand; hemdboord 4 cm hoog (was 6,5), bovenkant 3 mm om de hals zelf, onderaan naar het botslichaam. **Ruggen (R1/R13/R2):** Kamran, Jalal, Yadgar: rug x0,35 (was 0,6), `rug_vrij` 5 mm, rugplooien x2,2 (waaier schouderbladen -> sjerp), nieuw `taille` (zijnaad tot lichaam + 4 mm tussen sjerp en borst), `schouder_rond` k 0,10 / straal 14 cm (was 0,2 / 12); Jalal krijgt dezelfde `plat` als Kamran (had de standaard). Mahrokh rug x0,55. **Stof (R9):** zoomband loopt altijd helemaal rond (per 5 graden ook het laagste punt van de mantelstof; Salim 177 -> 665 zoompunten, Kamran 387 -> 820), Salim `stofband` 12 cm (reiziger); laarzen één zachte gradient van de zool omhoog (geen plateau, geen fijne ruis); **sjerpvlekken Kamran/Jalal waren de broekband** (broek tot 1,01 m, in een andere kleur door de sjerp): broek eindigt nu 3 cm onder de sjerp. | nog niet in het spel; vrouwendoek grof net (~400 punten) en vrij glad (leest als kapje, haar nog niet getoetst); wit puntje van het hemd op de schoudernaden achter (al in v13); tulband Kamran zit laag op de wenkbrauwen (zoals v13); taille alleen via de botser (`taille` greep niet: "0 begrensd door het lichaam") |

**Stap- en buktest** (`stap_test.py`, alle acht): geen been of laars door rok/jas, sjerp en knoop volgen; broek
(korter) blijft onder de tuniek.
**Mahrokh `--stof --proef`:** MANTEL **38040** punten (gelijk aan v13).

**Lessen (ronde 12):**
- Meet eerst de schedel: de doek stond 6 cm boven het hoofd omdat de band (en de kap) op een te hoge kruin waren
  afgesteld. Een vorm op het hoofd leggen kan beter met een omhullende (hoogstens zoveel naar binnen per cm) dan met
  vaste stralen: dan valt de stof zacht naar de nek in plaats van recht (koker) of de holte in.
- "Vlekken op de sjerp" kunnen een andere laag zijn die erdoor steekt (hier de broekband): kijk naar de kleur.

## v14 in het spel (2026-12-04) — `v14_close.jpg`, `v14_groep.jpg`, `v14_zij.jpg`
Ronde 12 + stof (wol/linnen zachter reliëf, zijde matter) + testpose (rustpose, losse voorwerpen verborgen; in de
groepsfoto nog niet gelukt). Vrouwendoek nu klein en rond op het hoofd; tulbanden met gekruiste slagen; ruggen smaller.

## v15 (ronde 13, 2026-12-04, ew-kleding) — `v15_blender.jpg`
Werk op `docs/moodboards/bewoners/OORDEEL_v14.md` (niet af, vier keer gelijk). Rijen: voor, achter, hoofd schuin,
hoofd achter, rug, onderkant (Workbench, materiaal + slijtage als vertexkleur), grote stap (zij), bukken (schuin);
van links Mahrokh, Golnar, Yadgar, Hovsep, Kamran, Salim, Ahmed, Jalal. Materialen in Unreal niet aangeraakt.

| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v15 (Blender) | **Vrouwendoek (R5/R12, #14):** nieuw `doek_vallend` (P `vallend`): de doek wordt na de oude stappen opnieuw opgebouwd als één lap linnen. Per richting een meridiaan vanaf de kruin: boven het achterhoofd 1,1-1,4 cm los over de schedel (haar eronder), eronder valt hij bijna recht naar de nek (hoogstens 0,32 m/m naar binnen, onderaan iets uitwaaiend). Rand: voor op 1,578 m (voorhaar zichtbaar), opzij boven het oor (1,54 m, **vóór het oor vrij voor lokken**), tussen 110 en 132 graden steil achter het oor langs omlaag, achter in een zachte punt tot de nek (1,37 m; Golnar 1,36). Onregelmatige plooien die groeien waar de stof van de schedel loskomt (2 cm), fijne rimpels erboven, golvende zoom (plooiruggen hangen lager), voorrand iets omgeslagen. **Geen band meer** (Mahrokh verliest slot Borduur op de hoofddoek, Golnar het sjerplint). **Tulbanden (R5):** `kruis_top` (Kamran, Jalal, Salim, Ahmed): ook de bovenste slagen kantelen volop (bij 4-5 slagen kruiste maar één slag), dakpanrand 5 mm, tuck 7-8 mm; Kamran 5,5 -> 6,6 cm hoog, Jalal 6,8 -> 7,6, Salim minder bol (2,2 -> 0,8 cm) en hoger (9,2 cm, geen schotel), Ahmed schuine slagen (3,2 cm) i.p.v. gladde koker. **Ruggen (R1/R13/R2):** `romp_plat` nieuw `rug_lijf=False` (rug volgt het lichaam niet meer: dat gaf schouderbladen en ruggengraat), `rug_glad` (strijken tot boven de schouderbladen) en `rug_drapeer`: gedrapeerde rugplooien (onregelmatig, ontstaan bij de sjerp, lopen naar boven uit, plus schuine trekplooien schouderblad -> zij) i.p.v. de waaier die als spieren las; Kamran/Jalal/Yadgar rug 0,35 -> 0,45, vrij 5 -> 9 mm, plooien 1,8 cm; Salim/Ahmed ook (1,4 cm); Hovsep ongewijzigd (referentie). Mahrokh rug 0,55 -> 0,40. Golnar: `schouder_rond` en nauwere bovenarm (0,85 -> 0,76), lijfje 4 mm op de tuniek (was 7). **Witte puntjes (R13):** nieuw `hemd_onder`: hemdpunten naast de mantel gaan 4,8 mm onder het mantelvlak (22-50 punten per man, op de schoudernaden). **Manchetten (R3):** 2,2 cm onder de mouw uit (was 4), buiten de mouw naar de pols zelf (lichaam + 3 mm, kleine plooitjes), rand omgeslagen. **Zolen (R6):** zool 5 mm (was 8, `ZOOL_H`); de lichte rand was **stof op de zool** (slijtage max op de zoolrand), niet het materiaal: zool nu donker (stof x 0,25), gradient begint erboven, vlekkerig. **Slijtage (R9):** `stof_vlek` (Kamran, Jalal, Salim): stofband met wisselende hoogte (65-135 %) en sterkte (plekken), knieën als vlek, spatten op de schenen (voorkant, naar boven minder); Salim stofband 12 -> 17 cm; donkere mantels (Golnar, Yadgar) sterker verbleekte schouders. | nog niet in het spel; doek zonder haar leest van voren nog als kort kapsel (met de lokken toetsen); Salims stof op crème valt in Workbench nauwelijks op (in Unreal toetsen, anders Stofkleur per persoon); stap/buk-foto's tonen alleen het onderlijf |

**Stap- en buktest** (`stap_test.py`, alle acht): geen been of laars door rok/jas, sjerp en knoop volgen.
**Mahrokh `--stof` (export):** MANTEL **38040** punten (gelijk aan v13/v14).

**Lessen (ronde 13):**
- Een lichte zoolrand kan slijtage zijn, geen materiaal: kijk eerst naar de vertexkleur (stof was maximaal op de zool).
- Een kunstmatige waaier van plooien vanuit één punt leest als spieren; stofplooien ontstaan waar de stof
  samengetrokken wordt (sjerp) en lopen onregelmatig uit.
- Een doek die tegen de schedel wordt gelegd blijft een kapje; een lap die van de kruin valt met plooien die groeien
  waar hij loskomt, leest als stof.

## v15 in het spel (2026-12-04) — `v15_close.jpg`, `v15_groep.jpg`, `v15_zij.jpg`
Ronde 13. Tulbanden met gekruiste slagen (ook Ahmed en Salim), donkere zool, ruggen met plooien. Proef met Ada's korte
krullende haar onder de vrouwendoek mislukt: het haar steekt overal door de doek en verbergt hem; haar weer uit
(`HAAR_AAN = False`). Zonder haar leest de vrouwendoek van voren als klein kapje op de kruin. Looptest per bewoner
(zijwaarts lopen) gaf lege beelden; weggehaald, de groepsloop blijft.

## Open na v15 (bewoners gestopt op 2026-12-04, zie `docs/moodboards/bewoners/OORDEEL_v15.md`)
Haalbaar later: looptest per persoon op 3-5 m en lage voetfoto (testopstelling); groep met lege handen (grijze dingen
naast de handen in de rustpose); lokken voor het oor als geometrie onder de vrouwendoek (Ada's krullende haar steekt door
de doek); Kamrans tulband hoger; dunne manchetten en zachte kraag; Ahmed zonder glansvlek; kreukels in linnen; slijtage per
persoon (Ahmed schoon, Salim stoffig, verbleekte schouders); rugplooien Yadgar/Ahmed/Jalal.
Begrensd door de basislichamen (Taro/Ada): vierkante schouders en bolle bovenarm (R1, R13).
