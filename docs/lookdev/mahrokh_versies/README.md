# Mahrokh in tien versies (gestart 2026-12-03)

Tweede onderwerp na het paard en de serai (wens gebruiker: één ding af in ~10 versies; V17 zonder antwoord → advies B).
Elke versie: zelfde camera's in het spel (bij de poort van De Drie Lantaarns, 9.00 uur, heel en dichtbij), grootste
zwakte kiezen, verbeteren, foto.

**Conceptbeeld** (eigen opdracht, SDXL, geen bestaande kunst; `Tools/Concept/concept_beeld.py mahrokh`, seeds 1535-1538,
`docs/design/karavaanland/concept/mahrokh_sdxl_vier.jpg`). Gekozen richting: seed 1535 (links): rode mantel met
geborduurde band, witte sjerp, wijde witte broek, witte hoofddoek. Kleding volgt het onderzoek
(`docs/research/karavaanland/HUIZEN_RANGEN_KLEDING.md` [B1][B2]); het beeld is alleen voorbeeld.

**Plan ❓ (kan per ronde veranderen):** eigen uiterlijk "Mahrokh" (kopie van de Ada-blueprint) → hoofddoek → mantel met
korte bovenmouwen → broek en schoenen → sjerp met sleutelbos → stofdetail (borduurband, normal map) → kleur en
verwering → beweging van de stof → haar/gezicht (48 jaar) → slotronde.

| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v01 | startpunt: conceptbeeld + Mahrokh in het spel (algemeen vrouwenmodel Ada, moderne roze blouse en grijze broek, kort haar) | alles: moderne kleding, geen hoofddoek, geen eigen uiterlijk |
| v02 | eigen uiterlijk "Mahrokh" (BP_Mahrokh = kopie van BP_Ada); **mantel** uit Blender (`Tools/Blender/kleding/mahrokh_kleding.py`): bovenstuk uit de vorm van Ada's blouse (lichaam zelf is bijgesneden), rok tot de enkel, zelfde MetaHuman-skelet; broek weg. Import: `Tools/Unreal/mahrokh_kleding.py` | mantel beweegt mee; kleur te zalmroze (moet meekraprood), knopen en naden van de blouse nog zichtbaar, trapje bij de taille, geen hoofddoek |

**Les (v02):** Blender maakt van de FBX-knoop "root" het armature-object. Zonder echte root-bot, of met schaal op de
Armature-knoop, kregen de botten in Unreal schaal 100; de kleding volgt het lichaam (leader pose) en kromp tot een
draadje. Oplossing: root-bot toevoegen, getallen in cm, armature-object op 0,01 bij de export (exporter doet x100),
importschaal 1, oude mesh eerst verwijderen. Controle: `bot_vergelijk` (zelfde plek, draaiing en schaal 1 als het lichaam).
| v03 | **witte hoofddoek** (vorm uit Ada's gezicht per hoogte en richting, gladgestreken, ovale opening, valt over de schouders; onderdeel Legs, haar uit), **witte sjerp** om de taille (dekt het trapje), knopen van de blouse weg (eilandjes < 5 cm), naden gladgestreken, mantel dieper rood | lijkt nu op de 16e eeuw; maar de mantel is in de zon nog zalmrood, de sjerp te breed en stijf, de schouderkraag van de doek is een harde rand met een gaatje, en het gezicht is nog Ada's jonge gezicht (Mahrokh is 48) |
| v04 | mantel dieper rood (0,10/0,012/0,010), linnen minder fel, sjerp 7,5 cm (was 12,5) en strakker, zoom van de hoofddoek voor en achter 6 cm langer dan opzij en iets naar buiten, 3 cm ruimte boven de schouders | rustiger en meer als stof; in de felle zon blijft de mantel lichtrood (zelfde als de doeken in de serai: belichting); een rond plekje op de schouder (mantel steekt door de doek), rafelige rand van de gezichtsopening |
| v05 | bovenstuk van de mantel uitgespaard onder de hoofddoek (z > 1,29 m, \|x\| < 0,22), doek ruimer bij hals/schouders (+2,2 cm) en ook gevormd naar het onderste stuk van het gezichtsmodel, hele doek nog 4x gladgestreken (vouw opzij weg), randpunten van de gezichtsopening precies op een ovaal | geen doorsteken meer, nette opening; zwakte nu: stof ziet eruit als glad plastic (geen weefsel, geen borduurband zoals op het conceptbeeld) |
| v06 | nieuwe stofmaterialen: `M_EW_Weefsel` (zachte kleurvlekken + fijn weefsel als normal dat op afstand vervaagt, geen flikkeren) en `M_EW_Borduur` (goudgele randen met ruitjes); **geborduurde band** van 11 cm boven de zoom van de rok; eerste camera verder weg (hele figuur) | band geeft de mantel karakter; zwakte nu: mouwen en voorkant kaal (op het conceptbeeld lopen de banden ook langs de mouwranden en de voorkant), het weefsel is van dichtbij nauwelijks te zien |

**Les (v06):** zet `material_index` in Blender pas nadat de materialen aan de mesh hangen; daarvoor zet `to_mesh` alles op 0.
| v07 | **borduurranden aan beide mouwen** (6 cm, buis langs de onderarm net boven het mouweinde) en een **voorband** van onder de hoofddoek tot de zoomband (over bovenstuk en rok); gewichten van het dichtstbijzijnde mantelpunt (`kopieer_gewichten`) | lijkt nu echt op het conceptbeeld; zwakte: de sjerp is een kale witte ring (geen knoop, geen sleutelbos, terwijl de sleutels bij haar verhaal horen), mouwranden wat dik |
| v08 | **knoop in de sjerp** met twee slippen (5,5 en 4,5 cm breed, tot 0,62 m), **ijzeren sleutelbos** aan de rechterheup (ring + 4 sleutels; ze beheert de sleutels van de serai), nieuw materiaal MI_Mahrokh_IJzer | sjerp leeft; sleutelbos valt in de vaste camera's buiten beeld (rechts); nog niet gezien: hoe de rok en de slippen bewegen als ze loopt |
| v09 | **looptest** (opname zonder bewegingsonscherpte, `ew.Record`, zijaanzicht terwijl ze om 12.00 naar haar eetplek loopt; `v09.jpg`: boven voor, onder na): rok volgt onderaan de benen sterker (max 78 % i.p.v. 55 %), eigen botten van de blouse omgezet naar botten van het lichaam | kuit komt niet meer achter de rok uit, rok zwaait mee, mantel blijft heel; zwakte: grijze moderne sneakers van Ada onder de rok, gezicht nog Ada (jong) |

**Les (v09):** een "vleugel" bij de schouder in de opname was bewegingsonscherpte van de zwaaiende arm; voor
kledingtests opnemen met `r.MotionBlurQuality 0`. Eerst in Blender een loophouding testen (`pose_test`) scheelt een import.
| v10 | **leren schoenen** (Ada's platte schoenen met donker leermateriaal i.p.v. grijs sneakerdoek, override in BP_Mahrokh), slotfoto's (sleutelbos aan de heup zichtbaar) | **Mahrokh af in tien versies** (`v01_v10.jpg`). Rest voor later: gezicht is nog Ada's (jong; Mahrokh is 48: eigen MetaHuman-gezicht nodig), mouwranden wat dik, stof zonder echte natuurkunde (rok en slippen volgen de botten, geen Chaos Cloth) |

**Nuttig voor de volgende bewoners:** `Tools/Blender/kleding/mahrokh_kleding.py` (vorm uit MetaHuman-kleding, rok,
sjerp, hoofddoek op maat van het gezicht, borduurranden, `kopieer_gewichten`, export met de schaalregel) en
`Tools/Unreal/mahrokh_kleding.py` (import, materialen M_EW_Weefsel/M_EW_Borduur, blueprint en uiterlijk). Een tweede
bewoner kan dezelfde stappen met andere maten en kleuren gebruiken.

## Na de speeltest (2026-12-03): stofsimulatie
De gebruiker vond de kleding "met klei gevormd, niet als textiel". Nieuwe aanpak (`-- --stof`): de rok wordt als wijde
klokrok gemaakt (zoom 1,8x), de taille zit vast en **Blenders stofsimulatie** (gratis, cloth) laat hem 120 beelden vallen
langs een glad hulplichaam om de benen; daarna wordt de vorm vastgezet. Net fijner (120 x 70), wol: stijf in het vlak,
soepel in het buigen. Borduurbanden worden vóór het vallen vastgelegd en vouwen mee.

| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v11 | **rok met stofsimulatie** (`v11_stof_blender.jpg`: links oud, rechts nieuw; `v11_stof.jpg` in het spel) | rok valt nu in echte plooien; hoofddoek en bovenstuk nog glad en dik |

**Lessen (stof):** de broek van de MetaHuman als botser duwde de rok omhoog tot de taille (losse stukken/normalen):
een gesloten gladde buis om de benen werkt. Zelfbotsing en een te zachte stof (12) gaven kreukels en een rok die
opkroop; 60/60/30 met buigen 0,4 hangt goed.
| v12 | **hoofddoek met stofsimulatie**: hoofd vast (boven 1,43 m), kap eerst 35 % wijder en dan laten vallen over een glad hulplichaam om romp en schouders, met zelfbotsing; mantel onder de kap verder uitgespaard (`v12_stof_blender.jpg`, `v12_stof.jpg`) | kap valt zacht met plooien over de schouders; **open:** één plekje opzij op de schouder waar de stof binnenstebuiten klapt (straaltest: binnenkant zichtbaar op z ~1,30), bovenstuk van de mantel nog glad/dik |

**Proef bovenstuk met stof (2026-12-03, mislukt, uit):** de blouse van de MetaHuman bestaat uit losse panden; eerst
samengevoegd (4308 punten), dan laten vallen tegen buizen om de armen: de mouwen verfrommelden tot stompjes en de romp
kreukelde. Te onregelmatig net voor stof. **Betere aanpak (later):** het bovenstuk als echte patroonstukken
(voorpand, achterpand, mouwen als nette rechthoekige netten) die Blender met naden (sewing springs) om het lichaam
trekt, zoals kleding echt gemaakt wordt. Vlag `-- --stof-boven` bewaard voor die proef.

**Proef 2: genaaide T-tuniek (2026-12-03, mislukt, uit; vlag `-- --tuniek`):** voor- en achterpand als regelmatig net
(1,2 cm) in T-vorm, 2,5 cm voor/achter de blouse en de armen, 130 naden met sewing springs, 90 beelden laten vallen
(`proef_tuniek_mislukt.jpg`). Uitkomst: gerafeld en opgekreukeld, de zoom kroop omhoog. Vermoedelijke oorzaken: de
panden starten te dicht bij/in de hulplichamen van de armen (stof wordt bij de start weggeschoten), te weinig naden
(alleen randpunten die voor en achter op dezelfde rasterplek liggen) en samenvoegen na afloop.
**Volgende poging (later):** panden plat en vrij op 10-15 cm van het lichaam starten, naden langs de hele omtrek
(randen paarsgewijs langs de lengte), eerst 30 beelden alleen naaien zonder zwaartekracht, dan pas laten vallen;
hulplichamen dunner. Tot dan blijft het bovenstuk de gladde schil (v12).

**Proef 3: genaaid bovenstuk uit patroonstukken (2026-12-03, gelukt in Blender; vlag `-- --patroon`, nog niet in het
spel):** `Tools/Blender/kleding/patroon.py`: voor- en achterpand 60 x 62 cm, mouwen 44 x 32 cm, oksel-gussets 9 cm,
halsgat 17 x 10 cm, wol, net 2,2 cm, gebogen gestart 10-12 cm van het lichaam (rustvorm = plat patroon), één glad
botslichaam (blouse + armen, 3 mm naar binnen), 25 beelden naaien zonder zwaartekracht + 95 vallen, geen pinnen,
taille-koord (krimp 22 %) onder de sjerp. Uitkomst: naden dicht (grootste gat 0,40 cm), 0 punten in het lichaam, zoom
op 0,85 m en stil. Mouwranden en voorband zijn nu vlakken van het patroon zelf (geen losse buizen). Bouw:
`blender -b --factory-startup -P Tools/Blender/kleding/mahrokh_kleding.py -- --wie mahrokh --stof --patroon`.
Lessen: zie `docs/research/kleding/KLEDING_BLENDER.md` §10 (gusset nodig, netlijnen door naadeinden, rustvorm-sleutel).

| v13 | **genaaide tuniek** (`patroon.py`, door de agent ew-kleding): voor- en achterpand, mouwen en okselstukken als patroon, eerst naaien zonder zwaartekracht, dan laten vallen op een gesloten botslichaam; botten gecontroleerd (schaal 1). `v13_patroon_blender.jpg` (Blender), `v13_patroon.jpg` (spel) | ziet eruit als textiel: mouwen, plooien, halslijn, stof bolt boven de sjerp; nog: hoofddoek bij de schouders rafelig/korter, wol wat stijf, looptest (gewichten) nog niet gedaan |
| v13 (looptest) | `v13_lopen.jpg`: tuniek en mouwen bewegen mee bij het lopen (zonder bewegingsonscherpte), niets scheurt of steekt erdoor, rok zwaait mee | goed; open: hoofddoek bij de schouders, wol wat stijf |

**Ronde 2 (2026-12-03, ew-kleding): hoofddoek als patroon (`-- --patroon`, nog niet in het spel).** Kap + schoudercape,
genaaid en gevallen (`patroon.hoofddoek_patroon`): kap = rechthoek 64 x 26,5 cm, bovenrand en achterrand met zichzelf
gespiegeld genaaid (naad over de kruin en midden achter, hoeken boven-achter 9 cm afgerond), ovale gezichtsopening
(haarlijn 1,565 m tot onder de lip 1,405 m, kin bedekt) met de rand + één rij vastgespeld; cape = cirkelsegment van
240 graden, 22 cm, achter genaaid, binnenboog aan de onderrand van de kap; fijn linnen, net 1,6 cm. Eén gesloten
botslichaam: hoofd/hals + lijf + de gevallen tuniek 3 cm naar binnen dik. Uitkomst: naden 0,29/0,03/0,48 cm, 0 punten
in het hoofd, 1 onder de tuniek, zoom stil (laatste 20 beelden +0,0 cm). Gewichten en export ongewijzigd (onderdeel Legs).
| v14 (Blender) | **hoofddoek genaaid** (kap + cape), nette ovale gezichtsopening, cape valt in brede plooien over schouders en borst (`kleding2_mahrokh_*.png` in de scratchpad; foto in het spel door de hoofdsessie) | klein puntje voorop de kruinnaad (voorhoofd); wol van de tuniek nog wat stijf/glad; looptest met de nieuwe doek nog doen |

**Lessen (hoofddoek):**
- **Open schil als botser = haken:** met de tuniek zelf als botser schoof de cape onder de halsrand (rek 650 %). Eén
  gesloten botslichaam (voxel-vereniging van hoofd, lijf en de tuniek met 3 cm dikte naar binnen) lost dat op.
- **Cape isometrisch starten:** een cirkelsegment precies opgerold tot kegel (straal x hoek/360, helling = wortel(1 - k²)),
  buiten de kap en vrij boven de schouders; de naad trekt hem omlaag. Samengedrukt gestart (proef 2) verfrommelde hij,
  een hele cirkel plat gestart stond als een stijve kraag.
- **Bogen met een poolnet:** een recht net op een boog gaf een zoom met tandjes; `Kledingstuk.paneel_pool` legt de
  bogen en zijranden exact.
- **Gezichtsopening vastspelden** op een ovaal om het gezicht (+2 cm), en het ovaal tot de haarlijn (niet tot de
  kruin: dan hing de bovenrand in de lucht en klapte om). De kap boven het ovaal start als koepel, niet als koker.
- **Massa per punt:** 0,18 (net 1,6 cm) verfrommelde, 0,06 met buigen 1,2 stond als karton; 0,12 / buigen 0,7 hangt.
