# Beslissingen

| Datum | Beslissing | Reden |
|---|---|---|
| 2026-10-30 | Project op `E:\Projects\Tijdbreuk` | D: is vol; C: wordt gedeeld met het systeem en de engine |
| 2026-10-30 | Git + LFS als contextgeheugen (CLAUDE.md, STATUS, SESSION_LOG) | De terminal sluit met Unreal; context mag niet verloren gaan |
| 2026-10-30 | C++-project (niet alleen Blueprint) | Eigen kernsystemen (causaliteit, tijdperken) en prestaties |
| 2026-10-30 | Software Lumen als basis, DLSS/TSR, doel 1440p@60 | RTX 2070 SUPER, 8 GB VRAM |
| 2026-10-30 | MetaHuman voor mensen, Megascans voor natuur/oppervlakken, Blender voor kits/kleding/props | Realistische kwaliteit haalbaar maken |
| 2026-10-30 | Verticale slice vóór uitbreiding | Beheersbare scope voor AAA-kwaliteit |
| 2026-10-30 | Setting: Zwolle + Hattem aan de IJssel, 1535 ↔ 2026 | Keuze gebruiker; IJssel als grens Habsburg/Gelre, sterke ankergebouwen in beide tijden |
| 2026-10-30 | Hoofdpersoon: de Reiziger; derde persoon; fantasy-gevecht | Keuze gebruiker |
| 2026-10-30 | 1535 = realistisch fundament + fantasy-laag (magie, skills, architectuur) | Keuze gebruiker |
| 2026-10-30 | Private GitHub-repo als back-up | Keuze gebruiker; let op: gratis LFS-opslag op GitHub is beperkt (1 GB) |
| 2026-10-30 | Titel **Exoworld**; alles hernoemd (map, project, module, C++-prefix `EW`) | Keuze gebruiker; hernoemen vóór de eerste build is het goedkoopst |
| 2026-10-30 | Hoofdpersoon Jeremy: man, 23, reiziger uit de omgeving van Zwolle | Keuze gebruiker |
| 2026-10-30 | Magie werkt in beide tijdperken; NPC-reacties verschillen per tijdperk (Getuigensysteem) | Keuze gebruiker; wordt een systeem in plaats van gescripte reacties |
| 2026-10-30 | Project verhuisd naar `OneDrive\Documenten\oefenen games\ExoWorld` (het Third Person-project van de gebruiker); `E:\Projects\Exoworld` vervalt | De gebruiker werkt al in dat project (level, MCP-koppeling) en koos hier zelf voor, ondanks het risico op OneDrive-vergrendelingen |
| 2026-10-30 | `r.RayTracing=False`, Software Lumen met mesh-SDF's (het template had hardware-RT aan) | Prestatiebudget RTX 2070 SUPER; hardware-RT pas na meting |
| 2026-10-30 | Modules `ExoworldCore/Gameplay/World/Editor` naast de template-module `ExoWorld` | Volgens de roadmap; template-code blijft in `ExoWorld` tot die naar Gameplay verhuist. Core hangt van niets af, Editor alleen in de editor |
| 2026-10-30 | Renderingprofielen als data (cvar-lijsten in `DefaultGame.ini`), console `ew.RenderProfile` | Zonder rebuild bij te stellen na metingen; game-build start met `DoelPC` |
| 2026-10-30 | `AEWCharacter` in ExoworldGameplay (template-personage overgezet), ASC op het personage, geen replicatie | Single-player; ExoWorld hangt al van Gameplay af, dus Gameplay kan niet van het template erven. Het template-personage gaat terug naar de oorspronkelijke staat |
| 2026-10-30 | Save/Load: toestand per actor via SaveGame-velden, actor-ID = actornaam, laden opent de kaart opnieuw | Werkt met World Partition-streaming (actors halen zelf hun toestand op) en herstelt ook verdwenen actors; wereldfeiten zijn de haak voor het causaliteitssysteem |
| 2026-10-30 | Motion Matching via de GASP-AnimBP (gemigreerd, niet in git) + BPI op ons personage; snelheden van GASP overgenomen | Complete, geteste MM-opzet zonder AnimGraph-werk; eigen snelheden zouden de voeten laten glijden. Speler is tijdelijk de UEFN-mannequin tot MetaHuman/retarget |
| 2026-10-31 | M2-gebied: Hattem **met de hele ommuurde binnenstad** + de IJsselkant (heide -> beek/watermolen -> enk/boerderijen -> stad -> Hoenwaard/dijk -> IJssel), ~2×1 km | Keuze gebruiker ("ik wil ook centrum Hattem"). De stad op ware schaal; het landschap eromheen ingekort (in werkelijkheid ~3 km van heide tot rivier), zodat het speelbaar en binnen het budget blijft |
| 2026-10-31 | Binnenstad in lagen: eerst alle straten, muren, poorten en torens als blokmodel, dan detail op Dijkpoort, Markt en kerk (M2-shot), daarna de overige panden via de modulaire kit | Een hele stad op AAA-niveau in één keer is te veel; zo is de stad meteen compleet en groeit de kwaliteit per straat |
| 2026-10-31 | Landschap op **echte hoogtes zonder inkorting**: AHN4 (PDOK) 1 m, RD 200000–202540 × 497699–499732 (2,5 × 2 km), Z = NAP, oorsprong = midden binnenstad (RD 201330, 498760), X = oost, Y = zuid | Van heide tot IJssel past in werkelijkheid in 2,5 km; echte hoogtes zijn authentieker dan een ingekort landschap. Moderne werken (kanaal 1829, jachthaven, sportbaan) worden in het script weggehaald, zodat het herhaalbaar is |
| 2026-10-31 | Landschap: componenten van 127 quads (20 × 16), Z-schaal 25 (±64 m, stap 0,2 cm), World Partition-grid 4 componenten | Past exact op 2541 × 2033 hoekpunten; hoge hoogteprecisie voor vlak polderland |
| 2026-10-31 | GitHub alleen voor context (code, Config, docs, Tools-scripts, kleine voorbeelden); `Content/` en `.blend` niet meer in git (1605 bestanden uit de index, lokaal bewaard) | Voorstel gebruiker: de gratis LFS-ruimte (1 GB, al 274 MB) raakt anders snel vol door modellen en texturen. Bijna alle assets komen uit scripts en zijn opnieuw te maken; OneDrive is de back-up van de projectmap |

## 2026-11-01 — Begroeiing: Landscape Grass + Procedural Vegetation Editor
- Gras, bloemen, varens en onkruid via **Landscape Grass** uit het landschapsmateriaal, niet via PCG-graphs: ons
  landschap heeft geen geschilderde lagen maar een berekend masker; het materiaal kent de gewichten al, en Unreal plant
  het gras alleen rond de camera (nodig voor de prestaties).
- Bomen/hagen: **Procedural Vegetation Editor** (keuze gebruiker), niet Megascans; bodembegroeiing uit Poly Haven (CC0).
- Grotere losse dingen (hagen, keien, rommel rond huizen): regels in Python of PCG, nog te kiezen per onderdeel.


## 2026-11-07 — Markt 1535 en NPC-populatie
- **Markt zonder pomp en waaggebouw:** de waag van Hattem is van 1621 en de stenen stadspompen zijn 18e-eeuws
  (`docs/research/MARKT_1535.md`). In 1535 daarom een **waterput met windas** en een **waagbalk in de open lucht**.
  Groente: kool, rapen, uien (geen oranje peen).
- **NPC's onthouden hun plek** in `UEWPopulationSubsystem` (GameInstance), niet in de actor: bij het uitladen van een
  World Partition-cel bewaart het plek/stop/speltijd; bij terugkomen loopt de NPC verder of staat hij al bij zijn stop.
  In de save als `NPCs` (save-versie 5; oudere saves blijven leesbaar).
- **Water centraal** in `UEWWaterSubsystem`: een keer zoeken + per geladen/ontladen cel bijwerken, i.p.v. dat elk
  personage de wereld afzoekt.

## 2026-11-16 — Dialoog-v0: eenvoudig, data-gedreven via JSON (fase 6 vervangt/breidt uit)
- **Waarom nu al iets:** de Dijkpoort (roadmap "Dijkpoort vervolg (c)") heeft een poortwachter, tolgaarder en plakkaat
  nodig die iets zeggen of te lezen geven. Het echte dialoogsysteem (keuzes, bomen, stemmen) staat pas in fase 6.
- **Keuze:** klein en data-gedreven: `Config/EWGesprekken.json` met per profiel naam, prompttekst, groet-instellingen en
  lijsten `greet`/`talk` met regels (`if_fact`/`if_value`/`set_fact` op de wereldfeiten van `UEWSaveSubsystem`);
  plus `readables` voor teksten (plakkaat). Code: `FEWConversationData` (lezen + regelkeuze), `UEWTalkComponent`
  (default subobject "Talk" op `AEWCharacter`, maakt zelf de interactie aan als het profiel bestaat), `AEWReadable`
  (leespaneel), `UEWSubtitleSubsystem` (ondertitels). Widgets in C++ opgebouwd, zoals de interactie-prompt.
- **Niet gekozen:** DataTables/DataAssets (Content staat niet in git; JSON in `Config/` wel, en is met de hand en per
  script te schrijven) en een dialoog-plugin (te vroeg; past pas bij het ontwerp van fase 6).
- **Fase 6** vervangt dit of neemt het op: de profielnamen en de feitvoorwaarden blijven bruikbaar als invoer. Teksten zijn
  nu `FText::FromString` (niet vertaalbaar); bij packaging moet `EWGesprekken.json` mee gestaged worden (nog regelen).

## 2026-11-18 — Huizen half-modulair: bouwset (kit) + instanties, muren en daken blijven per huis
- **Vraag gebruiker:** "huizen modulair maken zodat je beter kan focussen op de details? ... ieder huis een eigen
  bestand?" Prioriteit van de gebruiker: **hoog realisme**.
- **Keuze:** terugkerende onderdelen (kozijnen met glas-in-lood, luiken, deuren; later korbelen, schoorstenen,
  dakkapellen, muurankers ...) worden één keer heel gedetailleerd gemaakt in een bouwset
  (`Tools/Blender/generators/kit_houses_1535.py` -> `Art/Blender/Era1500/Architecture/Kit_Huizen_1535.blend`, elk onderdeel
  een eigen asset `SM_Kit_*`, 3-5 varianten). Muren, vakwerk en daken blijven per huis gegenereerd (eigen maat,
  doorzakking, scheefstand). `hattem_houses.py` zet bij kit-huizen geen eigen kozijnen/deuren meer neer maar schrijft per
  huis een plaatsingslijst (`Art/Terrain/Hattem_1535/huizen_kit.json`), waarbij elke plek de vervorming van het huis volgt
  (positie + draaiing uit het vervormingsveld). In Unreal: `AEWModularBuilding` (ExoworldWorld) met per onderdeel een
  InstancedStaticMeshComponent, vastgemaakt aan het huis-actor.
- **Eén bestand per huis?** Niet nodig: in Unreal is elk huis al een eigen asset (`SM_Huis_*`), de .blend is alleen
  scriptuitvoer. De winst zit in hergebruik: één kozijn in het geheugen, honderden keren getoond -> meer detail per
  onderdeel voor hetzelfde budget (nu 472 MB aan unieke huismeshes).
- **Niet gekozen:** Packed Level Actors (eerst voorgesteld): een eigen actor met lijsten past beter bij onze
  scriptgedreven opzet (zelfde patroon als `AEWScatterCell`, lijsten opslaan, componenten bij het bouwen/BeginPlay maken)
  en vraagt geen level-asset per huis. Ook niet: alles in Blender samenvoegen (geen geheugenwinst).
- **Proef eerst** op vakwerkhuizen met leem (005835, 005886, 005829, 005939); pas daarna alle huizen.
  Bekend nadeel: de verwering (vertexkleur, ouderdom per huis) is per onderdeel gelijk -> later per instantie
  (PerInstanceCustomData) als het opvalt.

## 2026-11-21 — Wandeltempo NPC's ~140 cm/s
NPC's wandelden op de wandelsnelheid van de speler (200 cm/s = 7,2 km/u, passen van 1 m). Gemeten met `ew.NPCGait`: bij
~140 cm/s is de pas het natuurlijkst (1,6 stappen/s, ~86 cm) en glijden de voeten het minst; onder ~120 worden de passen
korter en sneller. Standaard `ew.NPCWalkScale` 0,7 met +-7 % per NPC; de speler houdt 200 (gameplay). Gevolg: NPC's komen
~30 % later op hun stop aan.

## 2026-11-23 — Markt elke werkdag, kramers en kopers op vaste plekken
Geen bron gevonden voor de marktdag(en) van Hattem in 1535 (`docs/research/MARKT_1535.md`); de Markt is daarom elke
werkdag open (6.45-17 uur), op zondag niet (kramers naar de kerk). Kramers staan achter de tafel waar de kraam dat toelaat
(A, C, schragentafel), anders ernaast (B: achterkleed te dicht op de tafel; Open: rek erachter). Kopers wisselen om de
25-50 min van kraam en staan nooit met twee op één plek; marktbezoeken na 17 uur blijven op de open plek midden op de Markt.
Als er bronnen over de weekmarkt opduiken: `Days` van de stop "Verkopen" in `market_people` (setup_npcs.py) aanpassen.
| 2026-11-24 | Landschap op Nanite met displacement (3D-grond); DoelPC `r.Nanite.DicingRate` 4 -> 8 | Gebruiker wil 3D-grond zoals de baksteen; tessellatie op het landschap kost bij 4 +2,8 ms op de Markt, bij 8 +1,1 ms met keien die nog rond en 3D zijn. Verfijnpunt: kosten omlaag zodat 4 terug kan |
| 2026-11-24 | NPC-gevoelens: ontwerp van de gebruiker (mood grumpy-chuffed, energy flat-buzzing, needs, factoren, dopamine 1/7 bij herhaling, 2x bij iets origineels) als basis; Freud als taal voor gedrag, rekenmodel modern (Russell, Schultz/Berridge) | Onderzoek `docs/research/GEVOELENS_NPC.md`; de getallen in een DataAsset zodat ze bij te stellen zijn. Gebruiker akkoord met alle voorstellen (2026-11-24): extra factoren warmte, veiligheid, aanzien; plicht/geloof als Über-Ich-gewicht; need altijd gevuld, dopamine alleen stemming/joy; 1/7 geleidelijk met herstel; geen nieuwheidsbonus bij angst; routine geeft wat calm; aparte namen AxisEnergy/NeedEnergy |
| 2026-11-25 | **Nacht mag donker zijn; een fakkel in de hand is een must** (keuze regennacht: optie a) | Gebruiker: "het mag donker zijn maar wel met fakkel in hand om echt goed door de nacht te bewegen dus een fakkel is een must". Geen kunstmatige nachtgloed; wel een draagbare fakkel voor de speler (en later NPC's die 's nachts buiten lopen). Roadmappunt "Fakkel in de hand" |
| 2026-11-25 | **Prestatie: voorlopig is alles vanaf 30 fps goed** (keuze 60 fps vs kwaliteit: geen kwaliteit inleveren) | Gebruiker: "fps maakt nu niet uit zolang het niet onder de 30 is". Geen grovere schaduwen of lagere resolutie voor 60 fps; 60 fps op 1440p blijft het einddoel voor later (optimaliseren in een latere fase). Meten blijft: onder 30 fps is een fout |
| 2026-11-25 | **Belichting: fotorealistisch** | Gebruiker: "belichting foto realistisch". Echte lichtsterktes (zon ~100.000 lux, vuur/kaars in fysieke eenheden), vaste/camera-achtige belichting, geen gestileerde look of kunstmatig opgehelderde nachten. Past bij de huidige opzet (EV 14,6 overdag, nacht = maan + vuur) |
| 2026-11-25 | **NPC's maken uiteindelijk zelf hun zinnen, zoals een AI** | Gebruiker: "ik wil uiteindelijk dat npc's zelf zinnen kunnen maken net als een ai". De vaste zinnen in Config/EWGevoelensZinnen.json zijn een tussenstap. Doel: zinnen gegenereerd door een taalmodel uit persoonlijkheid, gevoelens, activiteit, plek, tijd en wereldfeiten (Getuigensysteem). Eerst onderzoek (lokaal model vs. cloud, VRAM naast het spel, vertraging, kosten, offline, 1535-taal, veiligheid); hoort bij het dialoogsysteem (fase 6) |
| 2026-11-30 | **Verhaal en tweede regio:** Hattem als begin, daarna het karavaanland (Shekaf), beide 1535 <-> 2026; breuk door een experiment in 2026; breukastrolabium (geen tijddolk); schurk Ruben Westerink, jeugdvriendin Laleh Rostami, sterrenkundige Behruz Esfahani | Gebruiker akkoord. Werk aan Hattem blijft bruikbaar; bekende titels alleen als inspiratie, eigen invulling. Zie `docs/design/KRACHTEN_EN_REGIO.md` |
| 2026-11-30 | **Karavaanland: alle dieren uit de Bijbel in het spel**, plus wapens, werk, economie, vermaak, huizen, rangen en kleding van rond 1500; exacte geschiedenis is niet overal nodig | Gebruiker: "moeten sowieso in het spel"; "er zit ook een beetje fantasy in". Afwijkingen wel als fantasy markeren |
| 2026-11-30 | **Jeremy krijgt een beeldschone vaste metgezel uit de streek van Shekaf**; films en actrices alleen als algemene inspiratie, geen gelijkenis van een echte persoon | Keuze gebruiker (metgezel); eigen gezicht en eigen verhaal houden haar origineel. De naam en romantiek zijn later gekozen (zie hieronder); de uitwerking is een voorstel: `docs/design/METGEZEL.md` |
| 2026-11-30 | **Metgezel heet Talora; romantiek met Jeremy: ja.** Ze verleidt mannen met charme en sensualiteit om haar zin te krijgen, maar is oprecht tegen Jeremy. **MetaHuman-editor** voor haar, later ook voor NPC's en Jeremy; zo nodig een editor zoeken en downloaden mag | Keuze gebruiker. Niet-expliciet en met een andere route naast charme (uitwerking Claude): `docs/design/METGEZEL.md` |
| 2026-11-30 | **De school is de Latijnse school** (van Hattem) | Keuze gebruiker (advies verhaalschrijver) |
| 2026-11-30 | **Overnemen:** starten binnen **15 m** (was 10); van de ene overgenomen persoon naar de volgende springen kan; werkt in het hele spel; een overgenomen bewaker kan andere bewakers aanvallen. **Dieren overnemen kan niet** | Keuze gebruiker: "zo kan ik de bewakers elkaar laten aanvallen". Of er een tijdslimiet/afstand tijdens het overnemen geldt: nog te bevestigen |
| 2026-11-30 | **Intimiteit voorlopig tot een kus** (meer later, binnen wat AI-hulpmiddelen mogen maken) · **einde 4 blijft** · **huidige namen blijven** (ook Mirza Taleb) · Engelse naam van de breuk: **Heaven's Wounds** | Keuzes gebruiker bij de open vragen van het verhaal |
| 2026-11-30 | **Leesronde door kenners** vóór inspreken, en **stemmen met AI** zo menselijk mogelijk | Keuze gebruiker. Volgens de regel "Betaalde tools" gaat een betaalde stemdienst naar de Betaalde-tools-maand; tot dan gratis/lokale stemmen als placeholder |
| 2026-11-30 | **Naam blijft Talora** (niet Tolara/Tarola) · **overnemen met een energiemeter**; door oefenen kun je langer overnemen · **Jeremy krijgt het gezicht van de gebruiker** (eigen foto's, toestemming gegeven) | Keuzes gebruiker |
| 2026-11-30 | **Talora = gezicht B5** (`MHC_Talora_B5`) · **gegevens van Jeremy's gemaakte gezicht mogen naar de Epic-clouddienst** (rig + huidtexturen; de foto's zelf niet) | Keuzes gebruiker |
| 2026-11-30 | **Jeremy J2 = goede eerste versie** ("lijkt redelijk op mij"), verder verfijnen; **zijfoto's mogen opnieuw bekeken worden** (via Claude; niet naar Epic, git of OneDrive) · **Talora = B9** · **MetaHuman-kwaliteit: Hoog als dat haalbaar is, anders Medium** · Talora's glimlach is goed | Keuzes gebruiker. Hoog is wat fps betreft haalbaar: met Talora Hoog naast de speler 45-47 fps (ondergrens 30). VRAM is krap (6,8 GB, hele pc; doel ~6,5): opnieuw meten met Jeremy Hoog + Talora Hoog, Medium blijft de terugval |
| 2026-11-30 | **Jeremy J3 lijkt nog niet genoeg**: eerst verder verfijnen, nog niet riggen · **Nacht:** akkoord op open vragen en wat nodig is, zonder te wachten; na een crash zelf opnieuw starten | Gebruiker slaapt. Claude houdt aan: alleen dit project, geen aankopen, niets van de gebruiker verwijderen, foto's niet naar Epic of git, grote wijzigingen op een kopie. Geldt voor deze nacht |
| 2026-12-01 | **Jeremy = J7** en hij lijkt genoeg: riggen mag (alleen het gemaakte gezicht naar Epic, geen foto's) · **Talora: B11 vervangt B5**, kaak is goed · **slagboom is goed** (open of dicht aan het begin niet gekozen: blijft open) · zes testsaves mogen weg · **kerk van binnen** met inrichting, priester en NPC's die er bidden en praten | Keuzes en wens gebruiker. Het akkoord voor de nacht van 2026-11-30 is voorbij |
| 2026-12-01 | **Jeremy is het standaarduiterlijk van de speler** (was Taro) | Keuze gebruiker. NPC's houden hun eigen uiterlijk |
| 2026-12-01 | **Kerkvoorstel akkoord** (priester, korte mis met knielen, pratende kerkgangers, geen rijen banken) en **subtiele hints** over tijd terugdraaien en de verhaallijn in de kerk | Keuze en wens gebruiker. Voorstel voor de hints: `docs/design/verhaal/KERK_HINTS.md`; niet in het geloof zelf |
| 2026-12-01 | **De nieuwe kerk mag echt in Hattem** | Keuze gebruiker na de proef met `ew.KerkProef`. Eerst een back-up |
| 2026-12-01 | **Roadmap overzichtelijker, met een duidelijk moment voor de andere streken, steden en culturen** | Wens gebruiker. Uitwerking Claude, **volgorde akkoord (gebruiker, 2026-12-01)**: 11 blokken; een klein eerste stuk karavaanland wordt blok 2 (was na M7), de hele stad Shekaf blok 9 en nieuwe streken blok 10 (nog te kiezen). Alle oude punten staan in `ROADMAP_DETAILS.md` |
| 2026-12-01 | **Gewenste streek: Perzisch, met bandieten** (dat is het karavaanland, blok 2) | Gebruiker: "streek van prins of persia, met de bandieten van lego indiana jones". Alleen inspiratie voor genre en sfeer; eigen streek, rovers, uiterlijk, plekken en voorwerpen, niets nagemaakt. Zie `docs/design/KRACHTEN_EN_REGIO.md` §3 |
| 2026-12-01 | **Iedereen met een rol krijgt een complete achtergrond**, gebaseerd op onderzoek naar wat een mens vormt | Wens gebruiker. Formulier, niveaus en het voorbeeld van Ilyas zijn een voorstel ❓: `docs/design/ACHTERGROND_PERSONAGES.md` |
| 2026-12-01 | **Schrijversagent `ew-writer`** herziet het script met kennis van cultuur, geschiedenis, **politiek** (later toegevoegd door de gebruiker), wetenschap, sciencefiction, sociologie en psychologie | Wens gebruiker. Onderzoek: `docs/research/VERHAAL_SCHRIJVEN.md`. Uitwerking Claude: de nieuwe versie komt in `SCRIPT_V2.md` en wordt pas het echte script na akkoord van de gebruiker |
| 2026-12-01 | **De hoofdpersoon heet Hamani** (eerst Jeremy) | Gebruiker. Waar in oudere besluiten Jeremy staat, is dat nu Hamani. Bestandsnamen en de uiterlijkcode `JeremyTest` veranderen niet (opgeslagen spellen). Herkomst van de naam: open ❓ |
| 2026-12-01 | **Dagelijkse blog op social media (zoals TikTok) over het spel**, met een stem; mag niet ten koste gaan van het spel | Gebruiker: account maken, beeld verzamelen en beheren mag. Uitwerking Claude ❓: Claude maakt de video's, de gebruiker maakt het account en plaatst (regels van TikTok); Hamani niet in beeld zonder apart akkoord. Zie `docs/SOCIAL_MEDIA.md` |
| 2026-12-02 | **Tijd in het venster: B.** Ook Laleh beleeft bij het venster meer tijd; op de opname blijven het 41 seconden. Haar tekst wordt veel korter (~200 woorden) | Gebruiker (vraag 1). Advies uit `HERZIENING_SCRIPT.md` §7 |
| 2026-12-02 | **Hamani mag naar de gedachten van reisgenoten luisteren, maar het kost vertrouwen** (tenzij met toestemming) | Gebruiker (vraag 2), afwijkend van het advies. Uitwerking Claude ❓: Talora's vaste grens (VERHAALLIJN §3.7, HQ12) blijft gelden tot de gebruiker anders zegt; bij anderen telt luisteren zonder toestemming mee in de band |
| 2026-12-02 | **Rubens aanbod aan Talora komt op papier**, ze leest het pas 's ochtends met Sepideh | Gebruiker (vraag 3) |
| 2026-12-02 | **Overnemen kan overal, behalve op een paar belangrijke momenten; nooit bij Talora** | Gebruiker (vraag 4) |
| 2026-12-02 | **Nieuwe schrijfstijl (SCRIPT_V2) en het achtergrondformulier met Ilyas zijn goed** | Gebruiker (vraag 5 en 6). SCRIPT.md blijft canon tot akte 4, 5 en de epiloog ook herzien zijn |
| 2026-12-02 | **Blog: Hamani mag in beeld; inhoud = de roadmap** (wat is er vandaag gebouwd, wat zijn de volgende stappen); Nederlands; een realistischere lokale AI-stem zoeken | Gebruiker (vraag 7-9) |
| 2026-12-02 | **Plaatsnamen worden fictief** (lijkend op het origineel) | Gebruiker (vraag 10). Geldt zeker voor de blog; of ook het spel zelf hernoemd wordt is nog open ❓ |
| 2026-12-02 | **Jasper en de pastoor zijn goed; niet iedereen hoeft op zondag naar de kerk** | Gebruiker (vraag 11). De pastoor krijgt een zelf verzonnen kerkelijke naam (vraag 12) |
| 2026-12-02 | **Terugdraaien met de ring: tot 30 seconden** (was ~8 s) | Gebruiker (vraag 13). In SCRIPT en SCRIPT_V2 staat nog "acht tellen" (S-HQ13-4, Omid in HQ16): de schrijver past dat aan bij akte 4. Grote keuzes en vertrouwensmomenten draaien nog steeds nooit terug |
| 2026-12-02 | **Talora's grens blijft:** nooit luisteren, influisteren of overnemen zonder haar toestemming | Gebruiker; geldt naast de regel dat luisteren bij andere reisgenoten vertrouwen kost |
| 2026-12-02 | **Plaatsnamen worden fictief, in de blog én in het spel** (lijkend op het origineel) | Gebruiker. Namenlijst eerst voorleggen; daarna in script, quests, spelteksten en docs |
| 2026-12-02 | **Namen:** Hadem (Hattem), Zwaldor (Zwolle), Devendrecht (Deventer), Meesdorp (Kampen), Zandkuil (Zandkamp), Sint-Klearstkerk (Sint-Andreaskerk) | Gebruiker. Aangepast in verhaal, ontwerp, spelteksten en blog; onderzoek, roadmap en code houden de echte namen (zie WORLD.md). Rivieren, streken en Münster nog open |
| 2026-12-02 | **Ielse** (IJssel), **Velaarde** (Veluwe), **Geldrik** (Gelre), **Over-Ielse** (Overijssel); **Münster blijft** | Gebruiker ("allemaal goed"; Münster is echte geschiedenis) |
| 2026-12-02 | **Overnemen op afstand:** de verbinding wordt zwakker naarmate de ander verder weg is; **voorlopig geen tijdslimiet** | Gebruiker (start blijft binnen 15 m) |
| 2026-12-02 | **Verbeterrondes:** na 3-4 afgeronde punten, hooguit 5 verbeterpunten per ronde | Gebruiker (eerder ❓) |
| 2026-12-02 | **Blogaccount: exoworld.devlog** | Gebruiker; de gebruiker maakt het account zelf aan |
| 2026-12-02 | **Langetermijndoel: 100+ uur hoofdverhaal; kaarten van Nederland, Perzië, Afrika en Azië van 83-175 km² elk; reizen en snel reizen via breuken bij havens** | Gebruiker (vragen/IDEEEN.md). Richting voor de lange termijn, zie blok 10; hoe de ankers werken is vraag V6 |
| 2026-12-02 | **V1: de herziene versie wordt het echte script.** `SCRIPT_V2.md` is nu `SCRIPT.md`; de oude versie staat in `docs/design/verhaal/archief/SCRIPT_V1_2026-12-01.md` | Gebruiker ("ik vind het goed klinken wat ik lees") |
| 2026-12-02 | **V2:** alleen toekijken bij de oefening in HQ06 telt **niet** als "eerlijk over een overname" (er wordt niets bijgehouden) | Gebruiker (advies gevolgd) |
| 2026-12-02 | **V3:** Hamani houdt in HQ05 **geen** briefje met de oude tekst van het bord | Gebruiker (advies gevolgd) |
| 2026-12-02 | **V4:** Talora's keuze (1535 of 2026) hangt alleen af van ZQ19. **Nieuw idee:** na het einde kun je via een easter egg nog steeds tussen beide werelden reizen | Gebruiker; uitwerking ❓ (roadmap blok 10) |
| 2026-12-02 | **V5: stem voor de blog = Chatterbox** (proefzin 3 klonk het best, "nog net niet helemaal menselijk") | Gebruiker; instellingen verbeteren vóór de eerste openbare video |
| 2026-12-02 | **V6: snel reizen via vaste ankerpunten** die je eerst moet vinden en openen; Hamani maakt zelf geen nieuwe | Gebruiker (advies gevolgd) |
| 2026-12-02 | **V7: kerkkleding later**, samen met de eerste 1535-kleding van de andere NPC's (blok 2.6/6.2) | Gebruiker (A) |
| 2026-12-02 | **V8: karavaanland loopt omhoog: hoe hoger, hoe rijker de mensen; beneden de rovers en een ruiger landschap met meer duinen** | Gebruiker; plan gebied 1 wordt herzien |
| 2026-12-02 | **V9:** achtergronden bewoners akkoord; Jalal = buurman van Maryam (ZQ02); gebied 1 = De Drie Lantaarns (K) en de waterplaats (W); **later meer vrouwen toevoegen** | Gebruiker ("hierop alles ja") |
| 2026-12-02 | **V10: proefmuziek klinkt 8-bit en synthesizerachtig; muziek moet organisch.** Nieuwe agent `ew-componist` (film- en gamemuziek, culturen, klassiek en rock; opbouw per scène); twee routes vergelijken: ACE-Step beter ingesteld (volle model, meer stappen) en MIDI met opnames van echte instrumenten (vrije licentie) | Gebruiker |
| 2026-12-02 | **V11: beste proefstukken = `ace_sft_a_thema_hamani_72` en `ace_turbo_a_thema_hamani_1535`** (route A, AI). Bij veel instrumenten raakt de AI de samenhang kwijt en "verzint opnieuw". Verder: minder instrumenten, vaste opbouw, de favorieten als voorbeeld voor de stijl | Gebruiker |
| 2026-12-03 | **V14: ik mag zelf gratis modellen van internet downloaden en aanpassen voor het spel.** Werkwijze: alleen modellen met een duidelijke vrije licentie (CC0 of CC-BY, naam in de credits) die zonder account te downloaden zijn; geen licenties aanvaarden die een login van de gebruiker vragen; bron en licentie per model in `docs/research/karavaanland/DIEREN_BRONNEN.md` | Gebruiker |
| 2026-12-03 | **V15: het paard (`horse+blendfile.zip`) is gratis gedownload, er zat geen licentie bij.** Zonder licentie geldt wettelijk "alle rechten voorbehouden": het paard is voorlopig een **werkmodel** (prototype); vóór het uitbrengen (blok 11) de bron terugvinden en toestemming/licentie regelen, of vervangen door een paard met vrije licentie. De scripts (spelskelet, vachten, animaties) werken ook voor een ander paardmodel | Gebruiker; ❓ bron terugvinden |
| 2026-12-03 | **Werkwijze "tien versies": één onderwerp in tien rondes afmaken in plaats van veel dingen half.** Elke ronde: foto vanuit vaste camerastandpunten, het grootste zwakke punt kiezen, verbeteren, weer foto naast de vorige (`docs/lookdev/<onderwerp>_versies/v01..v10`). Pas na v10 (of als het af is) naar het volgende onderwerp. Eerste onderwerp: **het paard** (wens "zo echt mogelijk") | Gebruiker (IDEEEN, "zoals met Talora") |
| 2026-12-03 | **V18: het karavaanland krijgt een grote stad** (groter dan Hattem, maar **geen megastad**: die wordt de andere plek, Shekaf in blok 9), met rijke en arme wijken, groot badhuis, veel soorten huizen; ook dorpen rijk gevuld. Het gebied wordt groter en gaat open (geen kom meer) | Gebruiker: "ook dorpen kunnen rijk gevuld zijn, maak er dan een mega stad van", daarna: "dit word een grote stad maar niet mega". Snelheid bewaken: World Partition-cellen, HLOD, instanced huizen/kits, NPC-detail per afstand ❓ |
| 2026-12-04 | **Nieuwe werkwijze:** vóór elk onderwerp een moodboard (echte referenties, alleen links in git) en een rubric (8-12 meetbare punten); als het af lijkt, beoordeelt agent `ew-regisseur` streng (eerst moodboard, dan werk); "af" = elk punt ≥1 en ≥80 % een 2; munten per gehaald punt, te besteden in `werkwijze/winkel/` | Gebruiker (IDEEEN 2026-12-04). Tien versies blijven, nu met maatstaf vooraf en strenge beoordeling achteraf |
| 2026-12-08 | **Studio van bestanden (`studio/`):** de gebruiker is klant en belegger, Claude Code de maker. Afdelingen PLANNING > SPELREGIE > ONTWERP > BOUW > CONTROLE > SPEELTEST > REGISSEUR > OPLEVERING; bij tegenspraak wint OPDRACHT > SPELREGIE > REGISSEUR > CONTROLE > SPEELTEST > PLANNING > ONTWERP > BOUW. Eén actieve order; de werklijst van STATUS is de wachtrij. Wat er nu gebeurt staat in `studio/PLANNING.md`, niet meer in ROADMAP ("kerk NU") of STATUS ("bezig: karavaanland") | Klant (studio-opdracht 2026-12-08). Nieuwste wens wint |
| 2026-12-08 | **Af = elk rubricpunt een 2** (vervangt "≥ 80 % een 2" van 2026-12-04). Geen maximum aantal versies (vervangt "tien versies" van 2026-12-03); elke 5 versies vergelijken met 5 terug, niet beter = terug naar de beste en andere aanpak; na 2 andere aanpakken zonder vooruitgang GEBLOKKEERD + vraag. Regisseur = altijd een verse subagent zonder versie-README of eigen scores van de maker. Niveau A/B/C bepaalt de omvang van de rubric, niet de strengheid | Klant. Lost de botsing op tussen "tien versies" / "niet blijven hangen" en "diepte boven breedte" (2026-12-05): diepte wint |
| 2026-12-08 | **HQ01 eerder dan in de roadmap:** order 002 = HQ01 van begin tot eind speelbaar met simpele vormen + automatische missietest. Daarna kiest PLANNING steeds wat de speler in de eerste 10 minuten het meest merkt; geen onderwerp heeft vaste voorrang | Klant |
| 2026-12-08 | **Gereedschap alleen na test** (`studio/GEREEDSCHAP.md`, status WERKT/KAPOT/ONBEKEND; `Check-Gereedschap.ps1`). comfy.py gekozen boven `Tools/Concept/concept_beeld.py`. Pixal3D past waarschijnlijk niet in 8 GB: dieren en mensen eerst via sketchfab.py of een gratis Hugging Face-demo | Klant + test 2026-12-08 |
| 2026-12-08 | **Verbruik bijhouden** (`studio/KOSTEN.md`): tokens uit de lokale logs (`verbruik.py`), weekpercentage via de statusregel (`statusregel.py`, aangezet in de lokale instellingen). 80 % = alleen de actieve order, 95 % = opslaan, committen, stoppen | Klant |
| 2026-12-08 | **STATUS ingekort** tot ≤ 40 regels; de oude STATUS staat ongewijzigd in `docs/archief/STATUS_tot_2026-12-08.md`. CLAUDE.md begint bij `studio/PLANNING.md`; "nog geen remote" hersteld (origin = GitHub) | Klant |
| 2026-12-08 | **V20: buitenmuur karavanserai naar ~8 m** (A). Rubric M11/M12 blijft ongewijzigd. Raakt muurpad, trap, poort en torens; gebouwd als v19h (`DZ = 1.3` in `karavanserai.py`), nalopen bij hervatten van order 001 | Klant (V20) |
| 2026-12-08 | **Eerst speelbaar: order 002 (HQ01) ACTIEF, order 001 (muren) GEPAUZEERD** na v19h. Nieuwe status GEPAUZEERD: de klant kiest voorrang, niets is geblokkeerd; alleen de klant pauzeert of hervat. De bon zegt waar hij staat en wat bij hervatten eerst komt | Klant |
| 2026-12-08 | **Keuring met 2-3 regisseurs:** twee verse, onafhankelijke regisseurs met dezelfde input; per punt gelijk = die score, anders beslist een derde verse regisseur alleen over die punten. Per punt ook beter/gelijk/slechter tegen de vorige gekeurde versie. **Stopregel:** na 3 keurrondes zonder "af" beslist de maker: geen "beter" in de laatste 2 vergelijkingen op de open punten = af (open punten met prioriteit naar `docs/VERFIJNEN.md`), wel vooruitgang = hooguit 2 rondes extra. Rubric wijzigen blijft een vraag. OPDRACHT punt 3 aangepast; oude teksten in `docs/archief/` | Klant (review: één LLM-keurder scoort hetzelfde werk wisselend) |
| 2026-12-08 | **Minder context bij het opstarten:** SESSION_LOG tot en met 2026-11-30 naar `docs/archief/SESSION_LOG_tot_2026-11.md`; "Verfijnen — doorlopend" naar `docs/VERFIJNEN.md`; opstarten = PLANNING, actieve order, STATUS, `git log --oneline -10`, alleen de bovenste SESSION_LOG-entry; ROADMAP_DETAILS alleen met grep. CLAUDE.md < 150 regels | Klant |
| 2026-12-08 | **Munten en winkel vervallen** (vervangt de munten van 2026-12-04). `werkwijze/winkel/` naar `docs/archief/winkel/`; munten uit WERKWIJZE en `ew-regisseur` | Klant: onderzoek toont dat beloningen geen meetbaar effect hebben op het werk van een AI |
| 2026-12-08 | **Project verhuisd uit OneDrive naar `C:\Projects\ExoWorld`** (robocopy, zonder DerivedDataCache; 29.182 bestanden / 33.717.152.218 bytes, bron = doel). Oude pad vervangen in CLAUDE.md, Tools/**/*.py, Tools/**/*.sh (fotoscripts, anders kapot) en Tools/README.md; .mcp.json, .claude/settings, *.bat, *.ps1 en Config/*.ini bevatten het pad niet. Archief en SESSION_LOG ongemoeid. De OneDrive-kopie blijft staan; alleen de klant verwijdert hem | Klant: OneDrive vergrendelt bestanden en kan Unreal-bestanden beschadigen of oude terugzetten |
| 2026-12-08 | **Back-up = datum-snapshots op `E:\Backup\ExoWorld`** (`Tools/Scripts/Backup-Exoworld.ps1`): Content/, Art/, Saved/Moodboards/; ongewijzigde bestanden als hardlink naar de vorige snapshot, laatste 8 bewaard, geen /MIR; terugzettest met `-Test`. Gekozen boven een bare Git-repo met LFS: elke snapshot is een gewone map (terugzetten = kopiëren), geen tweede git-opslag van 30 GB, en alleen gewijzigde bestanden kosten ruimte. Na elke werkdag, Unreal dicht | Klant (keuze aan de maker) |
