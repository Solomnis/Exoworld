# Sessielogboek

Nieuwste bovenaan. Per sessie: wat er gedaan is, wat er geleerd is en waar we gebleven zijn.

---

## 2026-12-08 (avond, loop) — Order 001 v19g
- V20 (muurhoogte) nog zonder antwoord, dus eerst het losse punt: hoeken uitslijten. "Hoek extra cam 1/11" bleek de
  badhuishoek. `badhuis.py` `hoeken_rond` (bevel 12 cm + uitgesleten + afgebrokkeld), export, headless import, `muur_foto2.sh`.
- Les: Workbench-render recht op de hoek toont slijtage niet; kijk langs de muur (silhouet) of meet de inzet per hoogte.

---

## 2026-12-08 (avond) — Studio v1 (branch `studio-v1`)
- Op verzoek van de klant: Exoworld ingericht als studio van bestanden in `studio/` (afdelingen, orders 001 muren v19
  en 002 HQ01, wachtrij met alle werklijstpunten + "stemmen: VoxCPM2 blind vergelijken met Chatterbox").
- Gereedschap getest (`studio/GEREEDSCHAP.md`): Unreal MCP (69 toolsets), build, Run-Tests (4/4), Blender, sketchfab,
  freesound, ImageMagick, gh, Chatterbox (nl-zin offline) WERKT; Blender MCP, HF-demo, Notion ONBEKEND; Pixal3D KAPOT
  (ontbreekt). Nieuw: `Check-Gereedschap.ps1`, `verbruik.py`, `statusregel.py` (statusregel aangezet, lokaal).
- Af = elk rubricpunt een 2 (80 %-regel weg), STATUS ingekort (oude in `docs/archief/`), CLAUDE.md en ROADMAP bijgewerkt.
- Geleerd: `setup_karavaan_licht.py` zette de leemtint van `setup_muur_material.py` terug (nu gelijk); de basiskleur
  van de leem zat al bijna op 1,0, lichter op beeld kan alleen via de belichting.

## 2026-12-08 — Werklijst, muren v18d (verwering)
- Afspraak met de gebruiker: werklijst bovenaan STATUS, één punt tegelijk (▶ NU); kerk-hints 1 en 4 na muren v18,
  hints 3/6 → blok 4 (4.4), hint 5 + questkoppeling → blok 5 (5.5).
- **Muren v18d:** regensporen waren sinds v07 bijna onzichtbaar omdat `ObjectPositionWS` het midden van de bounds is (niet
  het draaipunt); nu vanaf `ActorPositionWS`. Kroonwas, spatzone, geen sporen binnen, rafelige pleisterplekken.
- Geleerd: (1) een masker eerst als kleur tonen (debugbeeld spat/kroon/spoor) — drie gokrondes (ruis, max(), Lumen)
  waren mis; (2) ObjectBounds gaf in de Custom-node onbruikbare waarden, ActorPosition + ObjectPosition wel;
  (3) een instantie-override (Strepen 0 voor een test) blijft staan na het opnieuw maken van M_EW_Muur: altijd terugzetten;
  (4) commentaar na een dict-regel slokt de rest van de regel op (KeyError MI_K_Rollaag).
- Unreal headless: `UnrealEditor-Cmd ... -run=pythonscript -script=<windows-pad>` (POSIX-pad laadt niet).
- **Muren v18e:** torentop naar Rayen (#11): 16 brede ronde kongere, borstwering 0,95 m met schietgaten. Nieuwe
  bewijsset `muur_foto3.sh` (figuur tegen de buitenmuur): muur ~6,7 m, moodboard ~8 m → werklijst punt 10.
- **Muren v18f:** keien in groepjes, schuine waterlijst muurplint, leemvulling toren-muur (torens gedraaid). Les:
  `world()` in setup_karavaan_map spiegelt plan-y; eerste poging zette de vullingen als vinnen in de lucht.
- **Regisseur muren v18:** niet af (2× een 2); regensporen als dunne draden, keienvoet bijna weg → werklijst 11 (v19).
- **Kerk-hint 1 (klokkentouw):** `church_furniture.klokkentouw()` (3 strengen hennep, 2 knopen, rafels boven de tweede
  knoop, gesplitst stuk, uitgeplozen staart, donker waar de handen trekken) + gladde stukken tot het gewelf (16,4 m) +
  touwgat; geplaatst door `setup_church_koster.py` (u -20,8 v -0,6). Koster: "Het klokkentouw? Rustig meegeven...".
  Foto's `docs/lookdev/kerk_hints/touw_a/b.jpg` (a: hoekig en zwart, strengen als kettingschakels bij de knoop).
- **Kerk-hint 4 (zonnestreep):** eerst gemeten waar de zon om 10-16 uur valt (`zon_a.jpg`, van boven `zon_b`): om 12:00
  een vlek oostelijk van de derde pijler. Streep eerst onder een zerk (zerken 4 mm boven de botsing), dan onder de
  plavuizen (zichtbaar ~6 mm boven de botsing) en zwart op rood onzichtbaar; nu licht, 8 mm boven de botsing, ~30 cm
  naast het licht (`streep_e.jpg`). Twee editorruns hingen op "Waiting for ZenServer": runs bewaken en na 3 min opnieuw.
- Ook vandaag (op verzoek): Unreal MCP + All Toolsets + Live Coding via MCP, `Start-Exoworld.bat`; Sketchfab en
  Freesound (zoeken/downloaden met licentiecheck); ComfyUI + SDXL op E: (17 s per beeld, alleen met Unreal dicht);
  Notion-MCP toegevoegd (gebruiker moet nog inloggen).
- Geleerd: **headless (`-run=pythonscript`) heeft de kerk geen botsing** (sporen gaan door muren; ook `-ExecutePythonScript`
  te vroeg en sluit dan af). Wel goed: `UnrealEditor.exe <map> -ExecCmds="ew.After 60 py <wrapper.py>"` met
  `quit_editor()` in de wrapper (zie docstring setup_church_koster.py). Één run hing op "Waiting for ZenServer": opnieuw.

## 2026-12-07 — Lichtstudie karavaanland v06-v13: af
- Elf beoordelingen door de regisseur; v13 af (9×2/11, 29 munten). Per ronde de grootste zwakte, vaste fotoset van 20
  opnames, metingen met `meet4.sh`, perf per versie (89-92 fps).
- Geleerd: (1) eerst de oorzaak zoeken met aan/uit-proeven (AO/GI/schaduw/nevel/unlit, LOD, Nanite) i.p.v. aan knoppen
  draaien: de "rechte lijn" was een rechte rug, de zaagtand en de vlekken zaten in het grondmateriaal, de strepen in de
  textuur zelf; (2) materiaal boven licht: de kamers werden warm en licht door een eigen binnenleem, niet door lampen;
  (3) één vaste lampkleur kan middag en avond niet tegelijk goed krijgen: laat kleur/sterkte met de zonshoogte meelopen;
  (4) `ue_run.sh`-eindtekst moet uniek zijn (anders loopt het volgende script te vroeg).
- Gebleven: open lijst licht in Verfijnen; volgende = muren v16.

## 2026-11-30 — Sessie 46: ontwerp krachten en tweede regio
- Ideeën van de gebruiker uitgewerkt in `docs/design/KRACHTEN_EN_REGIO.md`; roadmap fase 6 (krachten) en 11 (regio)
  aangevuld. Alleen documenten; geen code of kaart gewijzigd. Historische punten zijn nog niet met bronnen gecontroleerd.
- Inspiratie = soort kracht, spelmechaniek en sfeer; eigen voorwerpen, personages, verhaal en levels.
- Verhaalidee van de gebruiker + uitwerking toegevoegd (§5 van het ontwerp); wacht op akkoord.
  Wel gekozen: de schurk wil de dood van zijn jeugdvriendin ongedaan maken.
- **Later akkoord:** optie B, 1535 <-> 2026, astrolabium, verhaal en namen. Agents gestart voor onderzoek; daarna een
  schrijver voor verhaallijn/quests/script. Verder de roadmap op volgorde.

- Drie van de vier onderzoeken binnen en op hoofdlijnen nagelopen. Dierentabellen nageteld (150 vermeldingen). Water
  afgestemd: bergbron = stad, qanat = velden. "Zandteller" werd "Kiezelloper" (leek te veel op tijdzand). Drie
  economiepunten in de code bevestigd en op de roadmap gezet. Bronnen met [Z]/[F] zijn nog niet volledig gelezen.
- Wapens ook binnen: 108 soorten nageteld, 7 fantasyvoorwerpen (geen dolk); [S]-bronnen nog nakijken. Schrijver gestart.
- Wens gebruiker: mooie metgezel uit de streek -> `docs/design/METGEZEL.md`. Schoonheidsidealen en films als
  inspiratie (alleen zoeksamenvattingen), geen gelijkenis van echte actrices. Opdracht van de schrijver uitgebreid.
- Gebruiker koos: naam Talora, romantiek ja, charme (oprecht tegen Jeremy), MetaHuman-editor. Les: de plugin staat er,
  maar zonder `MetaHumanCharacter/Content/Optional` (Core Data) ontbreken o.a. huidkleur en presets.
- MetaHuman: Core Data binnen. Les: een SceneCapture2D in de editorwereld gaf alleen witte beelden (ook met fysieke
  belichting); de MCP-viewportopname werkt wel. Bounds van een MetaHuman-actor tellen de onzichtbare driving actor mee
  (hoofd via het bot FACIAL_C_FacialRoot). Gezichten mengen via get/set_face_model_coefficients (1397 getallen) +
  commit_face_state werkt. Git Bash zet /Game-paden om: MSYS_NO_PATHCONV=1. `py @pad` werkt alleen bij het opstarten.
- Haar/wenkbrauwen: `setup_metahuman_wardrobe.py` zet ze in de slots (gecontroleerd: GroomComponents met de juiste
  groom). Ze verschijnen **soms wel, soms niet** in de MCP-viewportopname (eerst dacht ik "nooit", daarna "pas
  als de binding in de cache staat": allebei fout). Zie het open punt op de roadmap. Voor de preview-pijplijn: `assemble_for_preview` (ScriptName van RunCharacterEditorPipelineForPreview).
  Les: een opruimcommando via EWCommands.txt na een mislukte stap kan later alsnog draaien en het werk weghalen.
- **Editor gecrasht door geheugen** (16 GB, "wisselbestand te klein") met 4 MetaHumans + grooms tegelijk in beeld en
  rond de 15 eerder bekeken characters in het geheugen. Regel: **één MetaHuman tegelijk** neerzetten/fotograferen en
  daarna opruimen; editor af en toe herstarten. Gebruiker koos Talora **B**, jeugdiger en vriendelijker (B1-B6 gemaakt;
  `docs/lookdev/talora_v2_jeugdiger.jpg`). Een gezicht naar de zon toe oogt veel vriendelijker dan met een halve
  schaduw: portretten nu altijd met de zon van voren. Na remove_object_to_edit blijven geen actors achter (nagekeken).
- Talora B5 gerigd en gebouwd; `setup_player_metahuman.py` werkt nu voor elk character (`--char`, `--out`), het
  portretscript ook voor gebouwde blueprints. Les: het haar leek kapot, maar dat kwam door de opname: een MetaHuman niet
  achteraf draaien in de editor, en LODSync op `forced_lod 0` zetten voor portretten. `--quality high` geeft losse haren
  in plaats van de ruwe haarlijn van Medium (prestaties nog niet gemeten). Na de High-build was het geheugen krap.
- Talora in Hattem getest en gemeten. Nieuw: `setup_appearance_add.py` voegt een uiterlijk toe zonder de rest opnieuw te
  maken (het link-script maakt alle rigs opnieuw). Kopie van het speler-blueprint: `Saved/Backup` (niet in git).
- Les: na het aanpassen van het speler-blueprint staan BP_EW_NPC en geplaatste NPC's als "niet opgeslagen" (ze erven de
  lijst); nagekeken, hun eigen keuze bleef gelijk en niet opslaan is goed. `ew.TestWalk` werkt niet op L_Proving_Flat
  (wacht op een landschap). Start Run-PerfBaseline.ps1 vanuit PowerShell: Git Bash verandert het kaartpad.
- Bewegingstest Talora: rennen goed, mond beweegt niet zichtbaar. Les: de logregel "praat ... (mond via jaw_open)"
  bewijst niet dat de morph bestaat. Bij de Dijkpoort komt `ew.TestWalk` niet de stad in en staat de speler soms niet op
  de verwachte plek; waarschijnlijk de tolcontrole (niet bevestigd). Voor looptests een route zonder tol kiezen.
- Mond van Talora: geteld met `get_all_morph_target_names` en `get_num_verts`. `setup_player_metahuman.py` kan nu
  `--rig --blendshapes` (oude rig gaat eerst weg, anders lijkt de aanvraag meteen klaar). Les: een geslaagde rig zegt
  niets over de build; die laat gezichts-LOD's weg en daarmee de morphs. Kopie van Talora met de oude rig:
  `Saved/Backup/MHC_Talora_B5_2026-11-30_alleen_joints.uasset` (120 MB, niet in git). Het opslaan na de rig duurt
  nog even: pas doorgaan als het bestand op schijf is bijgewerkt.
- **Mond van Talora opgelost met RigLogic** (C++-build in 50 s). Les: ABP_Face van een geoptimaliseerde build doet alleen
  Copy Pose From Mesh, RigLogic zit in de nabewerking en leest curves; een eigen AnimInstance moet `CopyPose.PreUpdate`
  zelf aanroepen. Met een vaste mondstand (`ew.TalkMouthHold`) zijn opnames vergelijkbaar, los van het praatritme.
- Glimlach voor RigLogic-gezichten (`SetSmile`, `ew.Glimlach`); `ew.Praat cam` richt zich nu op het head-bot (de vaste
  hoogte sneed Talora's mond af). Goede portretplek: `ew.TestWalk 5205 -12600 87 0.1 walk noshot`, 13 uur, dan `cam`.
- Prestatie na de mond/glimlach-code: 55 -> 54 (neutraal) -> 53 fps (praat + glimlach), elk één meting.
- `ew.TestMetgezel` + vijf metingen met twee personages. Les: een uiterlijk van een niet-speler laadt asynchroon; met een
  vaste wachttijd van 5 s praatte Talora in de meting niet, terwijl het log "praat" meldde. Wachten tot het uiterlijk er
  is, en pas melden wat echt gezet is. Twee losse metingen verschillen al ~2 fps.
- **Filmpjes zonder ffmpeg:** spel starten met `-benchmark -fps=30` (vast tempo), `r.DumpingMovie <aantal>` slaat dan elk
  beeld op (MovieFrame*.png), `Tools/Blender/frames_to_mp4.py` maakt er een mp4 van. `talora_rennen.mp4` (v1) is niet
  bruikbaar: de camera stond achter een muur; gebruik v2. Les: eerst één proefbeeld vanaf een nieuwe cameraplek bekijken.
- Knipperen voor RigLogic-gezichten, in `NativeUpdateAnimation` van `UEWFaceAnimInstance` (geen extra component-tick).
  Het gezicht wordt nu meteen bij het kiezen van het uiterlijk ingesteld, niet pas bij het eerste praten.
- **Gezicht passend maken op een portret.** Les 1: de nummers van `get_face_landmarks` verschillen per character (controle
  zat er tot 31 mm naast); lees alle gezichten via één vast model (coëfficiënten zetten zonder commit; het bestand bleef
  gelijk, hash nagekeken). Les 2: eerst een geval met bekend antwoord narekenen (B5). Les 3: `--base` in
  `setup_metahuman_mix.py` bepaalt ook de huid. Les 4: `py "<script>" --optie "<pad met spaties>"` heeft aanhalingstekens
  nodig. Doelpunten: `docs/design/img/talora_sheet_punten.json` (ogen/mond gemeten, neus en kin met de hand).
- **Jeremy J1 afgekeurd.** Les: een lagere afwijking op ~16 punten is nog geen gelijkenis; presets mixen kan de ogen en
  neus juist verder weg brengen. Altijd zelf naar het portret kijken. `face_fit.py` stopt nu als de controle > 1 mm afwijkt.
- **Jeremy J2 met verplaatste 3D-punten.** Volgorde: (1) hetzelfde gezicht op het vaste model en op het character zelf
  uitlezen (`face_points3d.py`), (2) `face_map.py` koppelt de nummers (schaal 1,14: zijn hoofd is groter; punt 14 heeft
  geen tegenhanger) en een tekening nakijken, (3) `face_sculpt.py --dry`, (4) echt. De eerste poging zonder schaal vond
  niets en stopte zonder iets te bewaren. Na een verse editorstart was het haar weer te zien (nu drie keer).
- Haarkleur per script (`setup_metahuman_haircolor.py`, melanine/roodheid via de preview-collectie, daarna
  `on_edit_preview_collection`, en met `--check` teruglezen). Kopie van vóór de kleur:
  `Saved/Backup/MHC_Jeremy_J2_voor_haarkleur.uasset` (lokaal/OneDrive).
- Winkelfout opgelost: de verkoper krijgt het geld van de speler; het log toont de beurs voor en na. Getest op de Markt
  (`ew.TestWalk 3500 1500 0 1 walk noshot`, 10 uur) met een eigen save `WinkelTest`; `Quick.sav` bleef gelijk.
- Talora B10 met `face_sculpt.py`. Les: staat het hoofd op het voorbeeld iets gedraaid, maak de doelpunten dan eerst
  links/rechts gelijk, anders wordt het gezicht scheef. 1.110 filmbeelden (1,75 GB) verwijderd met toestemming.
- Jeremy J3: profiel met `face_depth.py` op een kopie (J2 ongewijzigd, SHA1 gecontroleerd). Les: een zijfoto eerst met
  schaal en kanteling op de 3D-punten leggen (met ooghoek en mondhoek erbij), anders wordt een gekanteld hoofd als een
  andere kin gemeten. Foto, meting en gezichtspunten blijven buiten git en de projectmap.
- Talora B11: wenkbrauwvorm gekozen met de miniaturen uit de Core Data. Les: een teruggelezen waarde bewijst niet dat je
  hem ziet: melanine en helderheid van de wenkbrauwen stonden goed, maar de portretten bleven lichtbruin.
- Jeremy J4 (haar, wenkbrauwen, stoppels, huid). Les: leg het portret op ooghoogte naast het voorbeeld en kijk naar het
  hele hoofd. De meetpunten klopten redelijk, maar haarlijn, kaak, wenkbrauwen en een open mond bepaalden de gelijkenis.
  `metahuman_portraits.py --sun 8` geeft zachter licht (standaard 30, ongewijzigd); vergelijk alleen met hetzelfde licht.
- Jeremy J5. Les: controleer of een meetpunt op de foto **dezelfde plek** is als op het model. Punt 4 was op de foto de
  onderrand van de onderlip, op het model het midden: daardoor werd de lip te dik. Geldt ook voor andere personages.
  Les: van dichtbij lijken delen die verder naar achteren liggen (kaak, oren) smaller; maak de kaak daarom niet zomaar smal.
- Het `face_depth.py`-commando voor J5 liep twee keer (oorzaak onbekend); de controle "bestaat al" voorkwam dubbel werk.
  De editor was om 22:20 netjes gesloten (hoofdvenster eerst dicht, geen crash) en is opnieuw gestart.
- Te lichte wenkbrauwen opgelost (editor): haardikte 0,01 -> 0,02, niet de kleur. Les: verander één ding tegelijk in
  hetzelfde beeld; melanine, helderheid en verfkleur hielpen niet, dikte meteen. `unreal.ObjectIterator(GroomComponent)`
  vindt de haaronderdelen van een MetaHuman-preview (de gewone actorlijst niet).
- Jeremy J6: ander kapsel en lichtere huid; foto vóór en na haardikte 0,02 met hetzelfde personage en licht.
- Talora B11T (kopie van B11): rig + huidtexturen bij Epic (108 s) en build Hoog. SHA1 van 451 bestaande MetaHuman-
  bestanden voor/na het bouwen: 0 gewijzigd, 87 nieuw. Back-up speler-blueprint: `Saved/Backup/..._voor_B11T.uasset`.
  Nieuw: `EyebrowWidth` per uiterlijk en `ew.WenkbrauwDikte`. Getest in het spel met 0,011 / 0,016 / 0,02.
  Les: beoordeel een MetaHuman in de build in het spel; de editorportretten (andere belichting) zijn strenger.
  Alleen onze code zet kaarten (cards) aan bij NPC's met een dagritme; bij de speler niet.
- TaloraTest: 0,016 vast (alle zes uiterlijken voor/na teruggelezen: alleen deze veranderde), gezicht getest, twee
  metingen direct na elkaar met dezelfde opstelling (rapporten 2306 en 2309 in `docs/perf/`).
- TaloraTest: handen op 0/0 (`--only`; alleen haar retargeter veranderde, waarden gelijk aan B5 en Ada). Het script meldt
  bij 0/0 "0 aangepast" terwijl het wel opslaat: logregel verduidelijkt. Twee filmpjes; de 450 losse beelden van deze
  opname zijn opgeruimd (vooraf stonden er 0). Les: een donkere vlek op kleding eerst over meerdere beelden bekijken:
  dit was een schaduwrand, geen gat in de kleding.
- Talora B11 naast de sheet (ooghoeken gelijk gezet) en in zon/schaduw. Les: beoordeel huidskleur nooit in maar één
  belichting; in de schaduw leek een huid die in de zon klopt veel te donker.
- Jeremy J7: twee wenkbrauwvormen vergeleken (Thick: netter, te rond; Dense: te zwaar). Thick behouden als keuze naast J6.
- Gezichten in de schaduw (nacht 30-11 op 1-12): bestaande local exposure alleen overdag bijgesteld. Les: test een
  belichtingswijziging ook binnen en 's nachts, en bewijs "geen verschil" in een sessie met een controle die wel
  verschil geeft; losse nachtfoto's uit verschillende runs waren niet vergelijkbaar.
- VRAM uitgezocht (2026-12-01): nieuw `analyze_rhi_memory.py`; Nanite-voorraad 384 MB. Les: meet eerst hoeveel de pc
  zonder spel gebruikt (~1,5 GB) en schrijf alleen het bewezen deel toe aan een wijziging.
  **Correctie:** een 128 MB kleinere voorraad is geen 128 MB minder voor het spel. Meet `GPUMem/LocalUsedMB` in de CSV
  (alleen het spel); 512 -> 256 MB scheelt ~80-125 MB. Popping in echte tijd meten, niet met `-benchmark -fps=30`. Les: kijk eerst
  waarom een grote textuur zo is opgeslagen (`landlat_4096` is bewust ongecomprimeerd).
- Gezichtsbelichting ook bij schemering en regen bekeken; NPC's met `ew.CamNPC` (hoogte 75 = hoofd, 5 = romp). Les:
  een NPC beweegt door, ook als de tijd stilstaat; twee foto's na elkaar zijn dan geen eerlijke vergelijking.
- Slagboom (2026-12-01): back-up van mesh, blend en export in `Saved/Backup/slagboom_2026-12-01/`. Nieuw:
  `ew.TestMetgezel ... loop` (12 s rechtdoor als niet-speler) om reacties op een lopende NPC te testen.
- **Opslagfout:** na `LoadFromSlot` laadt World Partition de oude wereld uit met RemovedFromWorld; `UnregisterSaveable`
  schreef dan de oude stand over de geladen stand (bewezen met een tijdelijke log: 52 -> 14 bytes). Nu niet meer voor
  de wereld waaruit geladen wordt; een latere gewone kaartwissel bewaart zijn standen nog wel. Les: verander bij een
  laadtest de stand na het opslaan, anders valt deze fout niet op. Test in beide richtingen.
- Slagboom, vervolg: nieuwe testcommando's `ew.TestE` (precies de E-toets, met wat er in beeld is) en `ew.DeurInfo`. Les:
  `ew.TestInteract` en eigen commando's slaan de zichtlijn over; test E altijd ook echt. **Les (crash):** een actor in
  World Partition wordt uitgeladen zonder vernietigd te worden: stop timers in EndPlay, controleer `GetWorld()` en
  gebruik `AddUniqueDynamic` in BeginPlay; test elke nieuwe actor met "toestand veranderen, ver weg, terugkomen".
  De cellen laden rond de camera (`ew.Cam`), niet alleen rond de speler: zet de camera dus ook op de nieuwe plek.
- Alle timers en `BeginPlay`-koppelingen nagelopen. Reproductie van dubbele koppelingen: met `ew.Cam` meerdere keren
  snel heen en weer (3-12 s) tussen Dijkpoort en Dorppoort, daarna `Ensure condition failed` tellen in het log. Les: een
  ensure wordt per plek maar een keer gemeld, dus 2 meldingen is geen 2 gevallen. Regel: koppel in `BeginPlay` altijd
  met `AddUniqueDynamic`; in een lambda is een geldige weak pointer niet genoeg, controleer ook `GetWorld()`.
- Deuren en laden: `ew.DeurInfo` toont nu ook NPC-teller, "door NPC geopend", plek en yaw. Test: `ew.TestMetgezel` bij een
  huisdeur (5470,-7329), opslaan, metgezel weg (controle: deur dicht), laden. Testsaves `DeurNPC` en `DeurSpeler`.
  Les: controleer of de situatie die je test echt voorkwam (0 NPC's uitgeladen = niets bewezen over uitladen). Les: sla
  bij een stand ook de reden op als die bepaalt wat er daarna gebeurt.
- Slagboom met echte kerkgangers getest (zondag, normaal tempo, ~8 min per run). Les: alleen "de boom ging open" is niet
  genoeg; volg ook of elke NPC doorloopt. Een vastgelopen boer leek door de boom te komen; een controlerun met de boom
  open liet zien dat hij ook dan tegen het waakhuis vastloopt.
- Boer vast bij het waakhuis: back-up in `Saved/Backup/waakhuis_2026-12-01/`; alleen het model opgeslagen (de drie
  geplaatste waakhuizen werden na de import als gewijzigd gemarkeerd, niet opgeslagen: plek en stand waren gelijk).
  Les: houd de camera gelijk in een voor/na-test: buiten beeld (detail 3) kan een NPC anders bewegen. Les: een log
  "open voor een NPC" zegt niet of hij op tijd open is; foto's lieten zien dat de balk door de boer zwaaide.
- Open slagboom Dorppoort: geen wijziging nodig. Les: beoordeel waar iets boven de grond ligt met een camera recht van
  boven (`ew.Cam x y z -90 0 60 show`); op een schuine foto lijkt het verschoven.
- Navmesh-hoogte uitgezocht (alleen gelezen). Les: controleer waar een maat vandaan komt: de deur van 185 cm waarvoor ik
  waarschuwde, was een schaalmodel en geen deur in de huizen.
- Nieuw `analyze_npc_routes.py` (gecontroleerd met bekende logs: boer 15x en 0x) en beginmeting van de NPC-routes.
  Les: tel ook om hoeveel NPC's het gaat, want één vastzittende NPC geeft elke ~9 s een regel.
- Routemeting herhaald met dezelfde instellingen: dezelfde drie NPC's lopen vast, omwegen schommelen (6/2, 2/1). Les:
  herhaal eerst een ongewijzigde meting; zo zie je wat toeval is en wat een vaste fout.
- Vastloopplekken gefotografeerd vlak na het vertrek (`ew.Time 11.968 1` / `16.968 1`, camera op 3-5 m: detail 0, dus geen
  noodverplaatsing). Les: een meting van ver weg verbergt dit; de noodverplaatsing helpt NPC's buiten beeld, niet als je
  erbij staat. De foto's lieten ook overlappende kerkgangers zien, wat uit de tellingen niet bleek.
- Tuinhekje: back-up (mesh, blend, export, actor) in `Saved/Backup/tuinhekje_2026-12-01/`; alleen mesh en een actor
  opgeslagen. Les: reken de plek van een vastgelopen NPC om naar het stelsel van het voorwerp; dat wees precies de stijl
  aan (mijn eerste idee, de horde, klopte niet: die had geen botsing). Les: iets uit de navmesh halen maakt een route
  mogelijk, maar stuurt NPC's ook recht op wat nog wel botst. Test een doorgang altijd in beide richtingen.
- **Naam hoofdpersoon: Jeremy wordt Hamani** (gebruiker). Aangepast in verhaal, ontwerpen, onderzoek, roadmap, CLAUDE.md en
  schrijversagent (1.042 plekken in 19 bestanden, nagerekend: alleen de naam veranderde). Daarna in WORLD.md de oude uitleg
  bij de naam (Jeremias) vervangen. Dit logboek, oude besluiten en oude regels in STATUS/ROADMAP_DETAILS houden Jeremy. Modellen,
  bestandsnamen en de uiterlijkcode `JeremyTest` (staat mogelijk in opgeslagen spellen) blijven gelijk.
- **Dagelijkse blog** (gebruiker): regels van TikTok onderzocht, `Tools/Social/make_clip.py` en een proefvideo van 27 s.
  Nog niets online gezet en geen account gemaakt; zie `docs/SOCIAL_MEDIA.md`.
- **Blok 1.3:** `church_furniture.py` maakt vijf voorwerpen voor de kerk; eerst op de testkaart, daarna in Hattem. Linnen, messing, gele
  vlek en zitten opgelost; dag gelijk, nacht ongeveer 1 fps verschil. Een testopdracht met een onveilig
  verwijderpatroon werd tegengehouden; die stap is uit de testscripts gehaald (er is niets verwijderd).
- **Blok 1.3 klaar:** zondagsdienst met inrichting goed (16/17 op hun plek, niemand stil bij de kerk aan het eind). Blok 1.4
  begonnen: profielen van koster Jasper en de pastoor (voorstel) en een plan in zes stappen.
- Blok 1.4 a/b: zondagsmis op normaal tempo. De eerdere zondagstests (tempo 1) misten dat mensen in het gewone spel te laat
  kwamen. Kortere routes, `RouteGoal`, activiteit "Mis" en nieuwe schema's; de dorpelingen zijn nog niet opgelost. Mijn
  aannames over een ontbrekende straat (metselaar) en alleen de buitenste brug (dorpelingen) klopten niet.
- De gebruiker beantwoordt de open vragen over verhaal en blog op 2026-12-02 's avonds.
- **Blok 1.2 klaar:** kerkgangers binnen, zeven zondagstests. Zweven na het laden en klem staan bij de kerkdeur opgelost. Een
  eerste vergelijking met het kerkhof (3 tegen 27/29) was fout omdat twee soorten meldingen door elkaar liepen; overgeteld.
- **Schrijversagent** `ew-writer` (wens gebruiker, met politiek als zevende kennisgebied), onderzoek `VERHAAL_SCHRIJVEN.md`
  en `check_story_script.py`. HQ01-HQ15 en 11 zijquests herschreven in `SCRIPT_V2.md`. De agent stopte bij de zijquests
  door de gebruikslimiet; zijn wijzigingen zijn nagekeken (alleen de bedoelde scènes), zijn verslag moet nog bij.
- Onderzoek "wat vormt een mens" (wens gebruiker) en een achtergrondformulier met Ilyas als voorbeeld. Per bron staat of
  hij helemaal, deels, alleen als abstract of niet gelezen is. Pagina's die toegang weigerden zijn niet omzeild.
- Gebruiker: volgorde van de roadmap akkoord; gewenste streek = Perzisch met bandieten. Dat is blok 2 (karavaanland), dus
  blok 10 blijft open. Vastgelegd wat we wel en niet overnemen (alleen genre en sfeer); onze rovers kregen in 2.10 een
  grotere rol.
- Kerk vast in Hattem: back-up `Saved/Backup/kerk_hattem_2026-12-01/` (kerk-actor en kaart). Het script deed eerst niets:
  een f-string met dezelfde aanhalingstekens binnenin werkt op de pc (nieuwere Python) maar niet in Unreal (3.11). Les:
  Unreal-scripts ook controleren met `Engine/Binaries/ThirdParty/Python3/Win64/python.exe`, en als er geen logregels komen
  eerst naar `LogPython: Error` zoeken voordat je een opdracht opnieuw stuurt. Metingen: `docs/perf/2026-12-01_1601_L_Hattem_1535_DoelPC.md` (buiten)
  en `docs/perf/2026-12-01_1604_L_Hattem_1535_DoelPC.md` (binnen).
- Roadmap herzien (wens gebruiker): `ROADMAP.md` is nu een kort overzicht met 11 blokken; de oude tekst staat ongewijzigd
  in `ROADMAP_DETAILS.md` (nagekeken: 3469 regels gelijk, 225 open en 335 klaar). Het karavaanland stond in fase 11 (na
  M7) en is nu blok 2. Verwijzingen naar oude regelnummers of fases in verslagen horen bij Details.
- Kerk in Hattem zonder kopie: `ew.KerkProef` (`EWChurchTest.cpp`) wisselt de kerk alleen tijdens het spelen. De eerste
  build mislukte; het spel draaide daarna met de oude code en beide foto's lieten dus de oude kerk zien (niet gebruikt).
  Les: na een mislukte build niet testen, en eerst in het log kijken of het commando echt heeft gewerkt.
- Metingen `docs/perf/2026-12-01_1514` (oud buiten), `_1517` (nieuw buiten), `_1520` (nieuw binnen), `_1523` (nieuw
  buiten, herhaling) en `_1527` (oud buiten, herhaling). Tussen metingen eerst wachten tot Unreal dicht is (de vorige
  sloot nog af); nooit afsluiten als het daarna nog draait.
- Kerkdeuren: test met zes NPC's tegelijk vond meteen een blokkade die met een NPC niet te zien was. Oplossing met
  instellingen die standaard het oude gedrag houden. Les: een deur die naar binnen draait moet open zijn voordat iemand
  in de draairuimte is. `ew.DeurInfo` toont nu ook de echte stand. Testsave `KerkDeurTest` na de test verwijderd.
- Het testkaartscript maakte de kaart (in het geheugen) leeg voordat het merkte dat een deur ontbrak; nu eerst alles
  controleren. De export was mislukt door `\\$b` in Bash (letterlijk `$b`): in Bash gewone schuine strepen gebruiken.
- Kerkvloer: zerken als losse vormen met eigen toevalsgetallen (buitenkant blijft gelijk); botsing blijft de vlakke
  vloer. Reliëf van 1-3 mm in dezelfde kleur is in het spel bijna niet te zien. Les: tekens hebben ook een kleurverschil
  nodig. Andere bestaande materialen van Era1500: 0 veranderd.
- Kalk binnen: eerst naar de textuur zelf gekeken (dat had meteen gemoeten). Eigen textuur; v1 leek op linnen door rechte
  kruisende streken, v2 heeft gebogen streken. Alle andere bestaande materialen van Era1500 zijn vergeleken: 0 veranderd.
- Trapjes boven vensters: een steekkap hield op terwijl hij nog hoger was dan de ton. Geen gat, dus de stralentest zag
  niets. `check_steps` vindt de fout bij een vaste diepte (`--test-oude-fout`) en niet meer in de nieuwe versie.
- Gewelven: de kap is een hoogtefunctie met overal dezelfde spitse doorsnede, zodat vooraf per venster te berekenen is
  of het vrij blijft. Steekkappen eerst met kartelrand (raster); nu worden driehoeken precies op de rand gesplitst
  (halveren). De buitenvergelijking liet zien dat de noordwestkant veranderd was (0,2 -> 53): de uiteinden van de kappen
  kwamen waarschijnlijk door de westmuur; na het afkappen weer 0,17. Les: na elke stap binnen ook buiten vergelijken.
- Kalk binnen: eerste verklaring (verwering) was niet de hele oorzaak; zonder verwering bleven de vlekken. Alle bestaande
  materialen van Era1500 zijn vergeleken: 0 veranderd.
- Holle kerk in Unreal: dezelfde looproutes en muurtests als bij de eerste proefkerk (afwijking minder dan 1 cm).
  Nieuwe bestanden in Content: alleen `SM_Kerk_Hattem_Hol` (Shared/Debug) en `L_Test_Kerk_Hol`.
- Holle kerk: eigen script dat `hattem_church.build()` gebruikt en alleen in het eigen proces onderdelen vervangt; de
  toevalsgetallen worden in dezelfde volgorde gebruikt, zodat de buitenkant gelijk blijft. De stralentest vond een gat
  boven het dak van de zijbeuk (koor is breder dan het hoge schip). Een balk in de doorgang koor-zuidkapel (oude plint,
  met botsing) zag ik pas op de foto; daarna een obstakeltest gemaakt die hem eerst vond, en de plint hersteld. Les: een
  stralentest vindt gaten, maar geen voorwerpen in de weg; altijd ook zelf kijken.
- Jeremy's haar (0,03) is ook in de schaduw overdag goed (zelfde plek en uur als de eerste foto).
- Jeremy's haardikte 0,03 opgeslagen: na een herstart is bij alle uiterlijken alleen `HairWidth` van JeremyTest anders en
  zijn alle 38 NPC's gelijk. Back-up `Saved/Backup/haardikte_2026-12-01/`. In het geheugen stonden daarna 38 NPC's en
  `BP_EW_NPC` (erft de lijst) als "niet opgeslagen"; nagekeken dat `BP_EW_NPC` op schijf gelijk was aan de back-up en
  afgesloten zonder opslaan. Fps: `docs/perf/2026-12-01_1050` (0,01) en `_1053` (0,03). De schaduwfoto mislukte
  (camera te dicht bij de deur). Les: 190 s was te kort voor een test van 115 s plus laden.
- Gebruiker akkoord met het kerkvoorstel en wil subtiele verhaalhints in de kerk: `docs/design/verhaal/KERK_HINTS.md`,
  getoetst aan de tijdregels in VERHAALLIJN §3 (geen voorspelling, geen déjà vu bij NPC's, de kerk is geen anker).
- Tick 10:21: het spel draaide al sinds 10:05 (niet door Claude gestart, waarschijnlijk speelt de gebruiker). Niet
  gesloten, niets gebouwd; de haartest is uitgesteld. In plaats daarvan onderzoek naar de mis (Dlabačová, Nederlandse
  teksten 14e-16e eeuw). Les: lees eerst waar een bron over gaat; het proefschrift over kerkelijke kleding bleek over
  1830-1965 te gaan.
- Kerkproef in Unreal: de eerste spelertest was ongeldig. `WaitForGround` zoekt van bovenaf alleen landschap, dus op
  een kaart zonder landschap bleef de speler 100 m hoog hangen. `ew.TestRoute` heeft nu `hier` (lopen vanaf de huidige
  plek); het gedrag in het spel is niet veranderd. Daarna stopte hij bij punt 14, precies 70 cm voor het doel: daar
  stond de test-NPC (nagekeken met `ew.NPCInfo`), geen muur. Les: bereken vooraf waar iemand hoort te stoppen.
- Jeremy's haar: pas na de wissel van het standaarduiterlijk goed van achteren in de zon bekeken. Les: een uiterlijk
  altijd ook met de gewone spelcamera, van achteren en in de zon bekijken vóór een advies.
- Jeremy als standaard: `BP_EW_NPC` is een kind van `BP_ThirdPersonCharacter`. Alleen de ouder veranderen kan alle 25
  Taro-NPC's veranderen (0 was gelijk aan de ouder en hoefde niet opgeslagen te zijn). Daarom eerst de ouder en daarna het kind
  op de oude waarde zetten, herstarten en alle NPC's vergelijken. Daarna stonden 38 actors als "niet opgeslagen";
  gecontroleerd dat het precies de 38 NPC's waren en afgesloten zonder opslaan (op schijf alleen de twee blueprints
  veranderd). Back-up: `Saved/Backup/standaard_jeremy_2026-12-01/`. `setup_player_metahuman_link.py` stopt nu als er
  uiterlijken zouden verdwijnen (alleen gecompileerd, niet uitgevoerd).
- Kerkproef: les: test ook het geval dat moet mislukken (deur dicht). Zonder die test leek 10/10 goed, terwijl er gaten
  in de muren zaten. De aangehaalde passages over Hattem zijn in de brontekst nagekeken.
- Meting Taro/Jeremy/Talora: `docs/perf/2026-12-01_0811`, `_0814` en `_0817` (in die volgorde). De eerste poging was
  ongeldig: vanuit Git Bash werd het kaartpad `C:/Program Files/Git/Game/...`. Les: `Run-PerfBaseline.ps1` echt altijd
  rechtstreeks vanuit PowerShell starten.
- Kerkonderzoek begonnen (een hulpagent las drie pagina's): gewelven en doopvont staan in de monumentenlijst van 1917;
  de bronnen spreken elkaar tegen over de plek van de Maria- en Annakapel.
- Jeremy J7T: rig + huidtexturen bij Epic (103 s, alleen gegevens van het gemaakte gezicht, geen foto's) en build Hoog.
  SHA1 van 1202 bestaande bestanden: na het bouwen 0 gewijzigd, 97 nieuw; na `setup_appearance_add.py` is daarvan
  alleen `BP_ThirdPersonCharacter` anders. Back-up: `Saved/Backup/jeremy_J7T_2026-12-01/`. Beelden alleen lokaal.
- Keuzes van de gebruiker: zie DECISIONS 2026-12-01. Zes eigen testsaves van de nacht verwijderd (akkoord gebruiker):
  `WinkelTest`, `SlagboomTest`, `SlagboomTest2`, `DeurTest`, `DeurNPC`, `DeurSpeler`; `Quick.sav` gelijk.
- Kerkplekken op aankomst verdeeld: de eerste `--check` stopte zelf (capsule- en muurtest zagen niets), een herhaling in
  dezelfde editor slaagde. Vermoeden: het kerkhof was nog niet geladen. Les: de zelftest heeft fout opslaan voorkomen.
- Kerkplekken: back-up van de 22 NPC-actors in `Saved/Backup/kerkplekken_2026-12-01/` (nieuwe versie in `..._nieuw/`,
  zelfde mappen). Voor de eerlijke vergelijking zijn de oude bestanden met de editor dicht tijdelijk teruggezet
  (`trap ... EXIT` zet ze altijd terug) en daarna met `cmp` gecontroleerd. Les: meet de oude situatie voor je iets
  aanpast; zonder die meting leken alle vastlopers nieuw. Les: een script met `--check` en een zelftest (grafkruis,
  kerkmuur) voorkwam plekken buiten het hek en te smalle doorgangen.
- Les: een achtergrondtaak liep na opnieuw inloggen nog door en stoorde de nieuwe opname (B5 en B6 op één plek). Eerst
  kijken of de oude taak klaar is, dan pas opnieuw beginnen.
- Verhaal klaar (5 bestanden in `docs/design/verhaal/`), door de agent met scripts gecontroleerd, door mij op hoofdlijnen
  nagelopen (aantallen, intimiteit, einde 4, originaliteit). Gelijkenis met Quantum Break / Life is Strange / Farah benoemd.

## 2026-11-28 — Sessie 45 (vervolg 36): feedbackblok 26-11 afgerond, zinnenbank, kasteel, handen
- Huizen van binnen + automatische controles afgesloten (licht 6 restmeldingen = geen lek; smidse bewust open).
- Bonenrek voller; weergang-treden bij de Molentoren (`setup_wall_steps.py`); hoftrap E2 nagelopen.
- Handen: ontspannen vingerkromming in `bvh_to_fbx.py` (`curl_fingers`), alle Kimodo-bewegingen opnieuw geretarget.
- Zinnenbank: alle 11 gevoelens x 29 beroepen 3 zinnen met de hand (1021 + 33 drost).
- Kasteel: brug over de kasteelgracht (op de hoogte van het plein), kasteelvolk (wacht, drost, krijgsknecht).
- Bomen op de pleinen (12, `build_stad_bomen`), alleen die categorie in scatter.json gezet.
- Lessen: Blender 5 heeft gelaagde acties (f-curves via de channelbag); `setup_kimodo_retarget.py --force` zonder
  `--only` botst op mappen met dezelfde bestandsnamen (gebaar_zucht_v1); `hattem_bridges.py --only` overschrijft het
  hele .blend; scatter.json was ouder dan de invoer (volledige herberekening verschuift alles); ew.WalkTest-teleport
  faalt als de capsule in de vloer zou komen (z te laag) -> dan staat de speler nog op de oude plek.

## 2026-11-28 — Sessie 45 (vervolg 35): verfijnronde (geld, smid-rekwisieten, honger/kou, kopen, schuurdeurtje, licht)
- ew.Geld negatief; AltProps (pook/tang); EWPlayerNeeds; gekochte waar in de hand; schuurdeurtjes als AEWDoor;
  Lumen Skylight Leaking 0,05.
- Les: een zwart binnenbeeld kan van de camera komen (tegen de speler/een balk), niet van het licht: eerst kijken wat er
  in beeld is voor je aan belichting/Lumen draait (r.Lumen.ScreenProbeGather.ScreenTraces leek te helpen, bleek ruis).

## 2026-11-27 — Sessie 45 (vervolg 34): tolcontrole Dijkpoort (feedback 26-11 (7))
- `AEWTollCheck`: niet betaald + wacht aanwezig -> terug naar het hof met een roep van de wacht.

## 2026-11-27 — Sessie 45 (vervolg 33): praten met alle NPC's (feedback 26-11 (40))
- 27 gespreksprofielen; les: `"import json" not in text` als controle faalt als er al een import in een functie staat.

## 2026-11-27 — Sessie 45 (vervolg 32): mond beweegt bij praten (feedback 26-11 (34))
- Morph-gebaseerde mondbeweging bij ondertitels; `ew.Praat`, `ew.TalkMouth`, `ew.CamNPC ... [hoogte]`.
- Les: `OverrideCurveValue` werkt pas na de evaluatie (RigLogic draait ervoor) -> morphs via SetMorphTarget; `ew.Cam`
  verbergt de speler (ook later met `show`): eerst zichtbaar maken.

## 2026-11-27 — Sessie 45 (vervolg 31): haard gebruiken, pot met porties (feedback 26-11 (25)(27))
- `AEWHearth` + `ew.Haard`; NPC's eten uit de pot; bijvullen per dag.

## 2026-11-27 — Sessie 45 (vervolg 30): zitten op banken/krukken (feedback 26-11 (11)(24))
- 602 AEWSeat-zitplekken via setup_hattem_deco.py; oogaanpassing sneller (3,5).

## 2026-11-27 — Sessie 45 (vervolg 29): smid-werklus (feedback 26-11 (38))
- Kimodo: blaasbalg, vuur oprakelen, afkoelen, wegleggen (12 varianten, 4 gekozen); smid wisselt tussen 5 lussen.
- Pijplijn ter herinnering: kimodo_make.py --all --only ... (GPU, ~9 min per 3 varianten) -> bvh_to_fbx.py ->
  setup_kimodo_retarget.py --only ... -> preview_motion.py voor de keuze.

## 2026-11-27 — Sessie 45 (vervolg 28): bussen gedetailleerd (feedback 26-11 (48))
- `bus()` v2 met `_loft` (ringen -> buis); beide bolwerken opnieuw gegenereerd en geïmporteerd.

## 2026-11-27 — Sessie 45 (vervolg 27): trappen voorpoort (feedback 26-11 (6)(8))
- Leuningen aan de open kant van de hoftrappen; looptests omhoog in orde.
- Les: een trap van 0,9 m met een capsule van 0,84 m heeft geen ruimte voor iets dat botst (pijlers, leuning).

## 2026-11-27 — Sessie 45 (vervolg 26): hekje bolwerk open/dicht (feedback 4)
- Hekje uit de oprit-mesh als los AEWDoor-blad; plek via dijkpoort_hof.json.
- Les: een `str.replace` die een commentaar midden in een regel zet, slikt de rest van de regel (KeyError pas in Blender).

## 2026-11-27 — Sessie 45 (vervolg 25): staldeuren open/dicht (feedback 13)
- Bouwset-vleugel StalHelft; pakhuizen krijgen twee AEWDoor-vleugels (585 deuren). Volledige huizen-run + export +
  import duurde ~1,5 uur (achtergrond).

## 2026-11-27 — Sessie 45 (vervolg 24): licht binnen (feedback 10/11)
- Overdag lagere belichtingsgrens (`ew.ExposureMinEVDag` -3), zonnestralen in de mist zachter (`ew.SunFogScatter` 0,3)
  en fijner mistraster (`r.VolumetricFog.GridSizeZ=128`).
- Geleerd: zwart binnen was wél na te doen met de spelercamera (niet met een ew.Cam-cut na laden); de witte "wolk"
  binnen was volumetrische mist (A/B met r.VolumetricFog 0), niet de muren of Lumen.

## 2026-11-27 — Sessie 45 (vervolg 23): deur (12) van binnen, glas doorzichtig (7)
- (12) van binnen met de deur open/dicht: in orde; `ew.TestInteract` kiest het dichtstbijzijnde punt.
- (7) glas-in-lood Masked + eigen dither ("Doorzicht" 0,5): van binnen naar buiten kijken kan.
- Geleerd: `MaterialExpressionDitherTemporalAA` bestaat niet in Python -> Custom-node met SvPosition en
  View.StateFrameIndexMod8; na een materiaalwijziging op duizenden Nanite-meshes eerst lang laten compileren (PIE-shots
  blijven anders uit: HighResShot wacht/faalt stil).

## 2026-11-27 — Sessie 45 (vervolg 22): handen vrouwen (feedback 14)
- Ada-retargeter zonder "handen naar bron" (FK); `setup_metahuman_hands.py` per retargeter (`PER_RTG`, `--only`, `--ada`).
- Geleerd: handen absoluut op de bronplek zetten werkt alleen bij gelijke maten; bij een kleiner lichaam liever FK
  (dan blijft de hand t.o.v. het eigen lichaam goed, ook bij de mond).

## 2026-11-27 — Sessie 45 (vervolg 21): bus bedienbaar (feedback 2)
- `AEWCannon` + `setup_cannons.py` + `gen_kanonschot.py`: afvuren (flits, knal, rook, NPC roept) en laden.
- Geleerd: geen Niagara-rook nodig voor een kort effect: doorschijnende bollen met Fresnel+DepthFade en een
  dynamische opacity lijken genoeg op kruitrook; geluid kan synthetisch (numpy -> wav -> AssetImportTask).

## 2026-11-27 — Sessie 45 (vervolg 20): waakhuis/trappenhuis bolwerk (feedback 1)
- Dak-UCX te laag (1,75 m boven de vloer) en te weinig hoofdruimte onderaan de keldertrap -> beide opgelost; huisje in,
  kelder in en terug getest. `ew.Trace` toegevoegd.
- Geleerd: de capsule is 1,92 m hoog (42/96), niet 1,8 m: hoofdruimte altijd >= 2,0 m ontwerpen; `ew.WalkTest` teleporteert
  pas betrouwbaar als de speler al in de buurt is (eerst een WalkTest naar de plek); de actorpositie is het midden van de
  capsule (voeten = Z - 96).

## 2026-11-27 — Sessie 45 (vervolg 19): kopen op de markt (feedback 15)
- `UEWShopComponent` + `Config/EWWinkels.json`: 7 kramers verkopen elk één waar voor stuivers; [E] Kopen tijdens
  "Verkopen"; 7 `DA_Item_*` via `Tools/Unreal/setup_market_items.py`; startbeurs 10 stuivers; `ew.Koop`, `ew.Geld`.
- Geleerd: een component die je in BeginPlay van de eigenaar aanmaakt krijgt zelf geen BeginPlay/tick meer (zelf
  aanroepen); een `UEWItemDefinition` zonder `PreferredSlots` past nergens ("niets meer dragen"); in PIE heten NPC's
  `BP_EW_NPC_C_UAID_...`, het label `EWNPC_<rol>` alleen in de editor -> zoek op `SpeakerName`.

---

## 2026-11-27 — Sessie 45 (vervolg 18): feedbackpunten H en M
- Rondgang op spelerhoogte (`Tools/Unreal/tour.py`, 40 punten, `ew.Cam ... vrij`, `ew.ShotLoaded`), basis
  docs/tour/2026-11-27_basis.jpg. Twee "vondsten" bleken tourpunten in muren (kasteelhal, dubbele scheidingsmuur).
- Weg door de gracht bij de Dijkpoort (1): NWB-Geldersedijk naast de brug weg, verbinding brug -> dijk.
- Vakwerk: deur-/vensteropeningen ook in de vulling (19, 41/42); baksteen bij huizen met binnenkant dwars door de muur
  (43); open deur = vast kozijn + draaiend blad (bouwset `_Kozijn`/`_Blad`) (14, 16); kist/bedstee niet voor achterdeuren
  (13). Bijeffect: binnen nu daglicht, Lumen-vlekken weg (17, 18).
- Poortdoorgang: wachtnis/trapdeur met boogrand en achterplaat (12). Water: trog Dijkpoort had glas-in-lood (9), put-
  water lag onder het landschap (23), MI_Pekel leest nu als water; ketel gevuld (26). Kerktoren minder/kleinere
  steigergaten (46); waakhuis-schoor uit het raam (2); gate_surrounds draaide niet meer (materiaallijst).
- Lessen: eerst 2-3 meldingen van een controle/rondgang in beeld bevestigen; bij een nieuw materiaal in een generator
  ook de materiaallijst en de export-json nakijken; hulpscripts met QUIT_EDITOR niet vóór een import in dezelfde run.

## 2026-11-27 — Sessie 45 (vervolg 17): controle hoogtekaart (d)
- `Tools/Terrain/audit_heightmap.py`: 60 lange smalle verhogingen/verlagingen buiten stad en water. Gekoppeld aan
  NWB-straatnamen: oude dijken (Geldersedijk, Schellerdijk, Kerkhofdijk/Dijkstoelpad = K1-K3) blijven; moderne
  weglichamen (Hoenwaardseweg = feedback 50, Jaagpad, Hertog Willempad, Koeweg, Stralsund) platgemaakt in
  build_hattem_heightmap.py stap 3c; landschap via update_hattem_heights.py (57.946 hoekpunten), scatter opnieuw.

## 2026-11-27 — Sessie 45 (vervolg 16): controle voorwerpen/botsing
- `Tools/Unreal/audit_props.py`: per mesh botst hij met de speler (Pawn) + heeft hij botsingsvormen (agg_geom zoals
  import_assets.py; v1 las de verkeerde eigenschap en meldde 509 meshes). Na filters: alleen deurbladen + 1 tafel.
- Deurbladen met botsing geprobeerd (EWModularBuilding): avondtest 17-19.30 uur -> 11x "zit vast" tegen 1x zonder;
  met de deur op 92 graden nog 5x. Blad staat niet in de navmesh en alle voordeuren staan open -> standaard uit
  (`ew.KitDoorCollision`), 92 graden open gehouden.
- Feedback 21/36/47: botsingsvormen dekten wasgoed en hoefstal niet; (47) was de poortvoet dwars door de doorgang.
- Testgereedschap: `ew.ShotLoaded` (wacht op World Partition; opnames ver van de speler misten gebouwen, en
  `GEngine->Exec` ving de editorviewport) en `ew.WalkTest x y z yaw s label` (speler loopt rechtuit, logt afstand).

## 2026-11-26 — Sessie 45 (vervolg 15): controle lichtlek
- `Tools/Unreal/audit_light.py`: per huis punten binnen (alleen als een lijn omhoog het eigen dak raakt en 7 van 8
  horizontale lijnen het eigen huis), 120 zonrichtingen per punt; ontsnapte lijnen ingedeeld naar dak / gevel / bij een
  raam of deur (uit huizen_kit.json). Leerpunt: zonder insluit-test telden tuinen en straten onder overkragende gevels
  als "binnen" (77 -> 18 huizen na de strengere test).
- Gevonden en opgelost: lichtspleet langs scheve kozijnen (feedback 20) -> kozijn op halve hoogte verankerd aan het
  vervormingsveld + 12 cm ruimer.
- De "16 huizen" bleken schijnlekken: de controle nam de kozijnhoogte verkeerd (ankerpunt onderaan, alleen bij deuren
  meegeteld) -> lijnen door bovenlichten telden als muurlek. Ik had eerst op basis van de getallen een oorzaak geraden
  (zoldering stopte 25 cm voor de gevel; wel verbeterd, maar niet de oorzaak) - pas camera op het lekpunt liet het zien.
  Leerpunt: bij elk controlerapport eerst 2-3 meldingen in beeld bevestigen voordat er gerepareerd wordt.
- Nu 4 huizen met 1-3 lijnen (kier dak/muur bij trapgevels).

## 2026-11-26 — Sessie 45 (vervolg 14): controle stadsmuur
- Na de speelronde van de gebruiker (52 screenshots) afgesproken: eigen automatische controles + rondgang op spelerhoogte;
  speelrondes van de gebruiker zijn steekproeven, de loop wacht er niet op.
- `Tools/Unreal/audit_wall.py`: lijnen dwars door de muur om de 0,2 m op 1 en 3 m hoogte, poorten/torens/kasteel
  overgeslagen -> docs/audit/muur_<datum>.md. Leerpunt: World Partition-actors hebben pas na ~120 beelden botsing; eerst
  meten gaf schijnkieren.
- Oorzaak van de spleten: buurstukken met andere helling draaien om hun midden (wig tot 0,85 m). `build_hattem_walls.py`:
  hoogtes op de naden als gladde ketting (max 0,8 graden sprong), uiteinden vrij met zachte trek naar hoek/torenvloer,
  5 cm overlap. 23 -> 0 kieren; feedback (15)/(49) nagefotografeerd: dicht. Prijs: treden 0,4-0,6 m in de weergang op
  3 plekken (roadmap L).

## 2026-11-26 — Sessie 45 (vervolg 13): proef NPC-taalmodel
- Gebruiker gaf toestemming om llama-server (llama.cpp) te draaien. Proef met Fietje 2,7B, Qwen3 1,7B en 4B op de CPU:
  2-2,5 s per zin, maar het Nederlands is te zwak (opdracht herhalen, uit de rol vallen, onzin). Ook met voorbeeldzinnen
  en een filter blijft ~1 op 4 zinnen goed. Uitslag in `docs/research/NPC_TAALMODEL.md`; keuze aan de gebruiker.
- Keuze gebruiker: zinnenbank met Qwen3 4B. 28 beroepen + algemeen x 11 gevoelens, ~2500 kandidaten, 388 met de hand
  gekozen in `Config/EWZinnenBank.json`; spel kiest eerst eigen beroep (PIE-test Hattem werkt).
- Verfijnronde: gedachtenlogboek ook voor kou/eenzaam/verveeld (1x per speldag per NPC), met NPC-namen. Wintertest:
  bijna iedereen eenzaam en de buitenwerkers koud -> onderling praten en warmte buiten zijn de grootste wensen.
- Warmte buiten: vuurkorf achter elke poortwacht, voetstoof naast elke kramer (tag EW_Warmte); wintertest koud 30 -> 16.
  Zinnenbank + Visvrouw (404 zinnen).
- Praatjes tussen NPC's (stap 1): A zegt iets naar gevoel/beroep, B antwoordt naar stemming (17 antwoorden, Qwen3 4B
  + nagekeken), gezelschap omhoog; ~10 per 3 speluren.
- **Les:** met voorbeeldzinnen in de opdracht nam Qwen3 4B die vaak letterlijk over; die kopieën niet in de bank zetten.
- Alle huizen van binnen (koude schouw voor onbewoonde), NPC-fakkels 's nachts, ew.CamFollow, situatiezinnen.
- **Les:** een vaste camera is ongeschikt voor lopende NPC's (eruit of ertegenaan): meelopende camera.
- **Les:** afstandsregels (fakkel aan binnen 50 m) meten vanaf de camera, niet vanaf het lijf van de speler.
- Verfijnronde: eetlus, zucht, broodkraam toont voorraad, prijzen/oogsttijd, omzet bakker, koude start (NPC's meteen
  op hun plek bij een nieuw spel).
- **Les:** in versnelde dagtests (600x) komen verre lopers nooit aan; "maalt niet" was een testartefact. Eerst kijken
  wáár een NPC is (`ew.NPCInfo <naam>`) voor je de keten verdenkt.
- **Les:** een NPC binnen een gebouw neerzetten duwt hem het dak op; na TeleportTo de hoogte controleren.
- **Les:** een warmtebron "links van de wacht" verdween in de muur van het poortgebouw: achter de wacht (stadskant) is
  bij poorten de veilige kant; altijd met een opname controleren.
- **Les:** een klein model als eigen keurmeester is te mild; de laatste keuze met de hand doen.
- **Les:** voorbeeldzinnen in de opdracht maken kleine modellen eentonig (alles met "gij"); ze kopiëren de vorm, niet de toon.

## 2026-11-26 — Sessie 45 (vervolg 12): voorwerpen, routes, gebaren (in /loop, nacht)
- Brood/stuivers/kopen/eten/loon + gedachtenlogboek; Kopen als keuze, "bakt_zelf"; weeksim om bij te sturen.
- Stratengraaf + A*-routes (aan); noodgrepen tegen vastlopen; weduwe stond na het opstaan nog in de bedstee.
- Gebaren: 6 Kimodo-clips; lang gezocht waarom ze niet zichtbaar waren.
- **Les:** na `SetAnimSingle(false)` (single node -> AnimBP) is er een NIEUWE AnimInstance: altijd opnieuw ophalen
  voordat je een montage speelt (anders speelt hij op een weggegooid exemplaar en zie je niets of de A-houding).
- **Les:** `AActor::WasRecentlyRendered` werkt niet voor NPC's (eigen mesh verborgen, MetaHuman-lijf aangehangen):
  `UEWAppearanceComponent::WasRecentlyRendered` gebruiken (IsSeen).
- **Les:** routepunten bij het opstarten zijn "onbereikbaar" zolang de navmesh rond de NPC er nog niet is: niet overslaan
  als de NPC zelf niet op de navmesh staat.
- **Les:** ZenServer kan de editor bij het opstarten laten hangen: UnrealEditor + zenserver stoppen en opnieuw.

## 2026-11-26 — Sessie 45 (vervolg 11): bewoners slapen in de bedstee (in /loop)
- Alle 16 bewoners met een bedstee gaan er 's avonds in (seat ApproachOffset, thuis-stops door de voordeur, binnenmeubilair
  zonder navmesh-invloed, nieuwe pogingen + buiten beeld verplaatsen).
- **Les:** Kimodo-FBX: Unreal gebruikt het eerste beeld als referentiehouding; een clip die liggend/gebukt begint komt dan
  rechtop uit de IK-retarget (Pelvis Motion-op werkte wél, het verschil was nul). Meten met AnimPoseExtensions
  (bekken/hoofd-hoogte) i.p.v. alleen kijken; `ResizeNumberOfFrames` past alleen de lengte aan, botsporen zelf herschrijven.
- **Les:** `setup_npcs.py` zonder `--map hattem` draait op de testkaart (L_Proving_Flat).
- **Les:** EWExec splitst argumenten op spaties (opnamenamen met spatie: underscore gebruiken).

## 2026-11-25 — Sessie 45 (vervolg 10): MotionBricks, bedstee, navmesh door deuren (in /loop)
- MotionBricks (gebruiker downloadde de code): C:/ExoTools/motionbricks, `Tools/Animation/motionbricks_make.py`; GR00T WBC
  is voor robots. **Les:** zip-downloads van GitHub bevatten geen LFS-bestanden (ONNX = verwijzing): `git lfs pull --include`.
- **Les:** `ew.NavCheck` (ProjectPointToNavigation + FindPathToLocationSynchronously vanaf de speler) laat een los
  navmesh-eiland binnen zien ("GEDEELTELIJK"); `ew.TestWalk` door de deur bewees dat de collision wel open was ->
  NavLinkProxy per deur. Testcamera's op een NPC in een klein huis staan vaak in een muur of in de bedstee: liever een
  vaste camera uit de huiscoördinaten (yaw van het huis = -yaw_deg (+180 als front < 0), Blender-y gespiegeld).
- **Les:** twee keer een engine-crash in de render-code (RenderTargetPool / Renderer worker) tijdens een testrun; herhaling
  zonder probleem. Niet in onze code.

## 2026-11-25 — Sessie 45 (vervolg 9): bewoners en holle huizen (in /loop)
- Bewonersregister `build_hattem_bewoners.py`; **les:** panden in huizen_v2.json "weggelaten" en huizen die een poortdoorgang
  blokkeren (setup_hattem_blockout.py blocks_gate) bestaan niet in de kaart: overslaan (weduwe en twee poortwachters
  woonden eerst in zo'n huis; setup_hattem_kit.py meldde "huis-actor ... niet gevonden").
- **Les:** PowerShell maakt van `--only 014392,006260` een lijst getallen (voorloopnul weg): aanhalingstekens.
- **Les:** een deelbouw van hattem_houses.py voegt huizen_kit.json/huizen_deco.json samen (veilig); zonder --out wordt het
  echte .blend overschreven.

## 2026-11-25 — Sessie 45 (vervolg 8): fakkel in de hand (in /loop)
- Keuzes gebruiker vastgelegd (DECISIONS): nacht donker + fakkel, >= 30 fps, fotorealistisch, NPC-zinnen via taalmodel;
  nieuwe wensen in de roadmap (huizen, behoeftes met voorwerpen, eigen routes, non-verbaal gedrag, economie,
  NPC-gesprekken, gedachtenlogboek).
- Fakkel: zie STATUS. **Les:** M_EW_Vlam kleurt op de UV-hoogte van het draaiprofiel: een kleinere/lagere vlam maken door
  het profiel op de oorspronkelijke hoogte op te bouwen en daarna te verschuiven/schalen (UV blijft).
- **Les:** UEWFlickerLightComponent zet zichzelf in zijn tick zichtbaar: om hem uit te zetten ook de tick uit.
- **Les:** componenten met dezelfde naam opnieuw maken gaf een hapering van 13 ms ("waiting for resource cleanup"): één
  keer maken en zichtbaarheid wisselen.
- **Les:** de gewone hand-IK (interacties) zwakt af tot 35 % als het doel > 55 cm van de animatiehand ligt; voor
  vasthouden `SetHandHoldIK`.
- **Les (alweer):** Edit faalt als het bestand alleen via een script/Bash is aangepast; eerst Read. Twee keer draaide een
  editorrun daardoor zonder de wijziging.

## 2026-11-25 — Sessie 45 (vervolg 6-7): animaties groep A, G, H (in /loop)
- `ew.CamNPC <naam> [afstand] [hoek] [fov]` (EWDailyRoutineComponent.cpp): camera schuin voor de NPC, speler ernaast
  (WP/LOD), tot 8 hoeken met lijncontrole (andere pawns genegeerd). Opnames: `HighResShot 1` twee keer 1,5 s na elkaar,
  contactblad met `magick montage ... -tile 4x3`.
- **Les:** build + game-run in één opdracht past niet in 10 minuten; game-runs met opnames op de achtergrond draaien.
- **Les:** eerste lijncontrole zette de camera voor elk klein obstakel (paal, andere NPC) -> close-ups; meerdere hoeken
  proberen en pawns negeren.

## 2026-11-25 — Sessie 45 (vervolg 5): animaties herzien, stap 1 inventaris (in /loop)
- Bronnen gevonden met: `find Content -iname "*.uasset"` op animatiemappen (tellen per map), grep op `/Game/...` in
  `Tools/Unreal/*.py` en `TEXT("/Game/...")` in `Source/` (C++-standaarden: crouch-overgangen, knoppen, ladder, zwemmen, stoel).
- Verslag `docs/reviews/2026-11-25_animaties.md`.

## 2026-11-25 — Sessie 45 (vervolg 4): gevoelens stap 5, punt afgesloten (in /loop)
- Weeksim: `ew.NPCFeelSim 168` en `ew.NPCFeelSim 168 * 0 vast`; per NPC een regel "N keer anders dan gepland: A->B xN".
  Verslag `docs/reviews/2026-11-25_gevoelens_test.md`.
- **Les:** identieke uitkomsten na een codewijziging = de wijziging werkt niet op die NPC: zo bleek de persoonlijkheid
  niet aan te komen. Controle met een editorscript dat de opgeslagen kaart leest (`-EWExec="py <pad zonder spaties>"`;
  met extra aanhalingstekens rond het pad kwam het commando leeg aan en bleef de editor openstaan).
- **Les:** waarden die `set_editor_property` op een component van een net geplaatste NPC zet, kunnen bij opslaan
  verdwijnen (getallen wel, tekst niet); data per NPC liever in een Config-bestand op naam.

## 2026-11-25 — Sessie 45 (vervolg 3): gevoelens stap 4, tempo en zinnen (in /loop)
- `AEWCharacter::CalculateMaxSpeed` x `UEWFeelingsComponent::GetWalkSpeedScale()` (component één keer opgezocht).
- Zinnen in `Config/EWGevoelensZinnen.json` (kwadranten + noden); `setup_npcs.py` zet `speaker_name` (naam met spaties).
- **Les:** `HighResShot` neemt geen UI op; voor ondertitels `shot showui` (Saved/Screenshots/WindowsEditor/ScreenShotNNNNN.png).
- **Les:** in UE 5.8 is de sleutel van `FJsonObject::Values` geen FString meer: `FString(Pair.Key)`.
- **Let op:** `ew.NPCBark Smid` pakte de Smidsknecht (naamdeel); exacte naam gebruiken als dat uitmaakt.

## 2026-11-25 — Sessie 45 (vervolg 2): gevoelens stap 3, keuze in de vrije tijd (in /loop)
- Test: `-ExecCmds="ew.After 15 ew.Time 18.5 30,ew.After 150 ew.NPCWhy,ew.After 155 quit"`, grep `kiest|[EW] keuze`.
- Drie rondes bijgesteld: (1) openbare plekken waren allemaal "origineel" (2x dopamine): smid naar een andere herberg,
  knecht 's avonds naar de kerk -> startgeheugen voor openbare plekken; (2) de geplande herberg scoorde 0,08 alleen door
  de afstand (tempo 30: 150 m = 1 speluur lopen) -> afstand relatief t.o.v. de geplande stop; (3) Markt om 17 uur gekozen
  -> openingstijden.
- **Les:** Edit faalt als het bestand alleen via een script is aangepast ("not read yet"); het build-commando in dezelfde
  beurt draaide toen zonder de wijziging. Na een mislukte Edit niet blind verder testen.
- **Les:** de kaart start op dag 135 (mei): om 19 uur is het dan licht, dus "donker" werkte in deze test niet.

## 2026-11-25 — Sessie 45 (vervolg): ew.NPCFeelSim, tussendoor eten (in /loop)
- `ew.NPCFeelSim 120` (alle NPC's, samenvatting) en `ew.NPCFeelSim 72 Marktvrouw 2` (verloop per 2 uur); zonder `keep`
  gaat de echte toestand terug. Start bij de huidige speltijd (eerst `ew.Time 5 0`).
- Eerste sim: gemiddelde mood 0,20-0,64; oorzaak fullness 0 bij wie geen eetstop heeft. Tussendoor eten (bImplicitMeals)
  -> 0,49-0,70. "Brood" ook in het startgeheugen (anders telde het eerste brood als origineel: wonder +0,3).
- **Les:** kramers "slapen" vanaf de marktsluiting (~17 uur): het avondvak moet ook dan gelden.
- **Les:** een verkeerde verklaring (klok teruggezet) eerst met een gerichte sim controleren voor je verder bouwt.

## 2026-11-25 — Sessie 45: gevoelens NPC's stap 2, UEWFeelingsComponent (in /loop)
- Nieuw: `Source/ExoworldGameplay/{Public,Private}/EWFeelingsComponent.*`, tests `Private/Tests/EWFeelingsTests.cpp`
  (`Run-Tests.ps1 -Filter Exoworld.Feelings`), save-versie 6 (`FEWSavedNPC::Feelings`, gevuld in
  `UEWDailyRoutineComponent::CaptureRecord`), `setup_npcs.py` zet component "Feelings" op BP_EW_NPC
  (`-EWExec="py @Tools/Unreal/setup_npcs.py --map hattem --quit"`).
- Speltest: `-ExecCmds="ew.After 15 ew.Time 5 120,ew.After 105 ew.NPCFeel,..."` (1 speluur = 30 s), log grep `[EW] gevoel`.
  Eerste run: om 23 uur bijna iedereen grumpy (honger gem. 0,08: maar 13 van 35 dagritmes hebben een eetstop) ->
  Thuis = ook ontbijt/avondeten (+0,3), Eten +0,6; NewDecay 0,0025/u (het onderzoek schreef "per uur" maar bedoelde een
  saaie week 0,8 -> 0,4). Tweede run: overdag 0,36-0,70, om 23 uur mediaan 0,26 (moe + honger voor het slapen).
  ew.Save/ew.Load midden in de run: waarden na laden gelijk.
- **Les:** tempo 600 (1 speluur = 6 s) is onbruikbaar voor gevoelens: NPC's komen nooit aan (onderweg = geen activiteit).
  Ook bij 120 is 12-19 van 35 onderweg; voor tunen een simulatiecommando (verfijnpunt).
- **Les:** onbekende activiteitsnamen (Deel, Mest, Tol ...) stonden niet in het ontwerp; `DefaultActivity` = licht werk.
  Alle namen: grep de tuples in setup_npcs.py.
- Actorlabels (`EWNPC_Smid`) zijn in `-game` met de editor-binaries leesbaar (`GetActorLabel`, WITH_EDITOR).

## 2026-11-25 — Sessie 44 (vervolg 9): regenkringen in plassen, mislukt en hersteld (in /loop)
- Pakketfuncties uitgelezen met een editorscript (FunctionInput/Output/texturen): AnimatedPuddleNormalMapMF en
  WetMaterialWithSlidingDropsMF hebben geen ingangen.
- Kringen in MF_EW_Nat -> in het spel 62x "Failed to compile" (M_EW_Surface + alle instanties, landschap = schaakbord), in
  de editorlog niets. **Les:** na elke wijziging aan MF_EW_Nat een spelrun en "Failed to compile" tellen; de editorbouw
  zelf meldt het niet. Teruggedraaid (git stash -> patch in Tools/Unreal/wip/), materialen opnieuw: 0 fouten.

## 2026-11-25 — Sessie 44 (vervolg 8): dijken 1535 (in /loop)
- Verschilkaart oud/nieuw (hillshade + rood/blauw) voor elke hoogtekaartwijziging: liet zien dat het jaagpad weghalen ook
  de kanaalopvulling lager maakt (de rug diende als rand voor inpaint) en dat het hof voor de Dijkpoort binnen de strook
  viel (DIKE_KEEP 45 -> 62 m). Controle "objecten in veranderd gebied" (blockout farms/props/houses) = 0 voor de editor.
- De OSM-lijn van het jaagpad lag 25-120 m van onze kanaalas (CANAL): het jaagpad was dus nog niet weg; de lijn uit het
  onderzoek was alleen begin/eind (recht), de echte lijn uit Overpass gebruikt.

## 2026-11-25 — Sessie 44 (vervolg 6): dijken onderzocht, plassen op paden (in /loop)
- Hoogtekaart van de IJsselkant als reliëfkaart + OSM (Overpass) over RD gelegd (RD<->WGS84 met de benaderingsformule,
  geen pyproj): Geldersedijk (NW, op de dijk een weg met moderne rotonde) en Kerkhofdijk/Dijkstoelpad (ZO) zijn
  historische dijken; Roseboomspoor = opgeheven spoor; rug NO door de uiterwaard nog onbekend. Onderzoek naar de
  ontwerper-agent (DIJKEN_1535.md).
- **Les:** een camera "op een pad" uit het padmasker kwam binnen een boerderij (erf/deel telt als pad): zo de regenfout
  gevonden. **Les:** Overpass geeft soms 502 (vol); niet blijven proberen.

## 2026-11-25 — Sessie 44 (vervolg 5): verfijnronde 5 (in /loop)
- A/B met `Run-ABTest.ps1 -Time "10 0,ew.Weekday maandag"` (extra commando via de komma in -Time) en eigen p99-analyse van
  de CSV (GameThreadTime per stuk; stukken knippen op FrameTime > 45 ms).
- Graantextuur: korrels als ellipsoïde stempels (12 richtingen) met np.maximum in een wrap-raster; ~6 s voor 2048 px.

## 2026-11-25 — Sessie 44 (vervolg 4): PCG-regels af, schaapskooi (in /loop)
- Plek gezocht met een script (landmask2 R = heide > 0,75 gemiddeld over 25 m, max-min hoogte < 1 m, 18-90 m van een
  pad, > 150 m van een erf): RD 200442, 497947. Controle: 0 verspreide planten binnen de kooi.
- `hattem_farm.py schaapskooi()` zet de globale EAVE tijdelijk op 1,4 (wall_x/gable/roof lezen die).
- Camera's: `ew.Cam -91243 80411 814 -3 20 60`, `-90485 82714 765 0 -40 60`, `-89581 76868 1392 -8 80 60`.

## 2026-11-25 — Sessie 44 (vervolg 3): gebouwen v2 afgesloten (in /loop)
- Controle in het spel (5 standen: straat Dijkpoort `5205 -10200 628 -5 -90 70`, zijgevels `5205 -9000 646 5 0/180 55`,
  Markt `6500 1500 711 -2 200 75`, daklijn `5205 -7500 1800 -15 -90 70`; grond = r16 + 1,7 m): v2-wensen al gedaan in v3.
- Muurankers als rij; huismeshes ongewijzigd (geen rng), dus alleen `setup_hattem_kit.py` (20079 onderdelen).
- **Les:** `huizen_kit.json` vergelijken met git (per soort tellen, rest gelijk?) laat bijwerkingen zien: roet-hash op
  `len(c.kit)` verschoof in 29 huizen.

## 2026-11-25 — Sessie 44 (vervolg 2): rekwisieten v2 d, aardewerk (in /loop)
- `organic_1535.pot(rng, prof, ...)` -> {'buiten','binnen','glazuur'}; `_orient()` draait vlakken op meerderheid (radiaal/z).
- **Les:** strepen op aardewerk kwamen niet van de ribbels in de vorm (1,2 -> 0,4 -> 0,12 mm, geen verschil) maar van de
  textuur (T_Aardewerk_H: 60 ringen per 0,5 m). Eerst kijken of een patroon met de vorm meeschaalt voor je de vorm aanpast.
- Nieuw `Tools/Unreal/reimport_gen_textures.py <naam>`: alleen de gegenereerde texturen van één materiaal opnieuw
  importeren (setup_building_materials.py bouwt de master + alle instanties opnieuw).
- Opname aardewerkkraam (westrij): `ew.Cam 4400 -1930 737 -35 180 50` en `ew.Cam 3960 -1930 742 -35 0 50`.

## 2026-11-25 — Sessie 44 (vervolg): rekwisieten v2 c, inhoud (in /loop)
- Varianten SM_Prop_KarHooi / ZakOpen / KuipWater (props_1535.py: `kar(name, hooi)`, `kuip(name, water)`, `zak_open()`).
- **Let op:** `build_hattem_gehuchten.py` opnieuw draaien geeft nu 25 i.p.v. 23 erven (hoogtekaart is sinds de IJsseloever
  veranderd); niet gedaan. gehuchten.json eenmalig bijgewerkt (12 x SM_Prop_Kar -> KarHooi, verder ongewijzigd) en daarna
  alleen `build_hattem_blockout.py`; gecontroleerd: huizen/erven gelijk, rekwisieten alleen op naam anders.
- **Les:** een lathe-schijf vanuit het midden heeft v = constant -> radiale strepen; vlakke vlakken met "box"-UV toevoegen.
  Een lathe met profiel naar buiten op gelijke hoogte wijst omlaag: `bmesh.ops.reverse_faces`.
- **Les:** commentaar achter de laatste regel van een dict zette de sluitaccolade in het commentaar (SyntaxError in de
  editor, alleen zichtbaar in de backup-log): na een scriptwijziging `python -m py_compile` draaien.
- Camerastanden: kar met hooi `ew.Cam -47316 -1875 838 -22 146 55`, open zak `ew.Cam -47962 -2060 777 -40 144 55`, kuip
  smidse `ew.Cam 6028 -9140 647 -40 -145 55` (grondhoogte uit heightmap r16 + 1,5-2,2 m).

## 2026-11-25 — Sessie 44: verfijnronde 4 (in /loop)
- Vorige sessie stopte op de weeklimiet midden in de ronde (C++ en scripts geschreven, niet gebouwd); nu gebouwd en getest.
- Kramers: `AltAnimations`/`AltSeconds` per stop; wissel = AnimBP terug + `PlaySlotAnimationAsDynamicMontage` (0,5 s
  blend), daarna weer single node. Log (Verbose): `-LogCmds="LogExoworld Verbose"`, regel "wisselt naar".
- Keien: zachtere hoogtekaart (`_dispsoft_2k`, magick blur 0x4) in setup_landscape_material.py.
- Opnieuw: build -> editor `setup_landscape_material.py;QUIT_EDITOR` -> los editor `setup_npcs.py --map hattem --quit`.

## 2026-11-24 — Sessie 43 (vervolg 8): verwering op rekwisieten opgelost (in /loop)
- Debug: M_EW_DebugVC (onverlicht, emissive = VertexColor) tijdelijk op kar en huis (overrides opgeslagen met
  `actor.modify()`, daarna weer weg): vertexkleuren komen goed aan. Conclusie: de verwering zelf is voor gevels subtiel.
- `Tools/Unreal/setup_prop_materials.py`: MI_EikenProp/MI_EikenbalkProp (Verwering_Vuil 3); props_1535.py PROP_MAT.
  Keten: Blender props -> Export -> editor `setup_prop_materials.py;import_assets.py --filter SM_Prop_`.
- **Les:** `set_material` op een WP-actor via Python zonder `modify()` wordt niet opgeslagen; mijn eerste "geen override"-
  controle was dus wel juist, maar de debugtest werkte pas met `modify()`.
- **Les:** na een editorstap kan in de eerste spelrun het Nanite-landschap ontbreken (meshes nog niet klaar): belichting
  anders, dus opnames herhalen voor je conclusies trekt.

## 2026-11-24 — Sessie 43 (vervolg 7): rekwisieten v2 (in /loop, autonoom)
- Grond v2 afgerond (sporen bij regen bekeken). Rekwisieten v2 opgedeeld; a = kar v2 klaar.
- b gebruikssporen: vertexkleur 'Verwering' in `props_1535.py`; in het spel geen effect, ook niet met R = 1 (test via
  `EW_VUIL_TEST=1` bij het genereren). Controles: FBX en teruggeëxporteerde Unreal-mesh bevatten de kleur; MI_Eikenbalk
  GebruikVerwering aan; geen override; PS-instructies 404 (verwering) tegen 291 (ijzer). Oorzaak nog onbekend -> H-punt.
- Teruggeëxporteerd uit Unreal met `unreal.AssetExportTask` + `unreal.Exporter.run_asset_export_task` en in Blender
  gelezen: handig om te zien wat er echt in een Unreal-mesh zit.

## 2026-11-24 — Sessie 43 (vervolg 6): IJsseloever (in /loop)
- `build_hattem_heightmap.py`: IJssel-vorm vervagen (22 m) + band van 5 m rond de rand gladstrijken.
- **Les:** afstand tot de rand = `where(mask, edt(mask), edt(~mask))`; met `minimum(...)` is de afstand buiten de rivier 0 en
  verandert de hele kaart (eerste poging: 611.710 pixels).
- **Les:** alle editorstappen in één sessie -> GPU-hang tijdens het Nanite-bouwen; los na elkaar draaien.
- Een donkere wig op de oever om 11 uur direct na het laden was een tijdelijke schaduwfout (om 15 uur weg, niet in unlit).

## 2026-11-24 — Sessie 43 (vervolg 5): verfijnronde 3 (in /loop)
- Gouden uur: `ew.GoldenHourK` (zon < 15 graden warmer, SetUseTemperature/SetTemperature).
- Plas: specular 0,25, ruwheid 0,12, dither-rand in HLSL (`Parameters.SvPosition`, `View.StateFrameIndexMod8`).
- Nacht: fakkels 2100 K (`setup_hattem_lights.py --quit` opnieuw; 32 lichten + 25 palen), middentonen 40 % nachtfilter.
- **Les:** `unreal.MaterialExpressionDitherTemporalAA` bestaat niet in Python; zelf in een Custom-knoop.

## 2026-11-24 — Sessie 43 (vervolg 4): visuele review e, pop-in (in /loop)
- `ew.TestWalk x y yaw s run noshot`: yaw 90 = +Y (naar de Markt vanaf de Dijkpoortstraat), -90 = naar de Dijkpoort.
- `list_actors_near.py` vindt blokmodel-rekwisieten op label zonder "SM_Prop_" (kar = "Kar").
- Roadmappunt "Uit de visuele review" (a-e + 3D-grond) helemaal af.

## 2026-11-24 — Sessie 43 (vervolg 3): visuele review d, schemering (in /loop)
- Opnames Markt `ew.Cam 6500 1500 800 -4 200 75` (west, ooghoogte), `ew.Day 290` + `ew.Time 16.5..18.67`, en dag 135.
- **Les:** `ew.TimeInfo` direct na `ew.Time` logt nog de oude stand; een halve seconde later loggen.
- Schemeringscorrectie in `ApplyPostProcess` (cvars `ew.TwilightSaturation`, `ew.TwilightDemagenta`), A/B live in één run.

## 2026-11-24 — Sessie 43 (vervolg 2): visuele review c2, straatvuil (in /loop)
- Gebruiker startte `/loop ga verder` (zelf door de roadmap; punten voor de gebruiker naar STATUS "Wacht op de gebruiker").
- `build_hattem_straatvuil.py`: goot-pixels (landmask3 A + keien, |lat| < 0,35 m) in rastercellen van 3,5 m, terug naar de
  hartlijn en gedraaid langs de straat (gradiënt van landlat); Markt, putten (blockout props SM_Erf_Putwip + waterput),
  mesthopen, deeldeuren (FARM_SIZES, lokaal -X).
- Opnieuw: `python Tools/Textures/make_decals.py` -> `python Tools/Terrain/build_hattem_straatvuil.py` -> editor
  `-EWExec="py @Tools/Unreal/setup_decals.py;py @Tools/Unreal/setup_hattem_straatvuil.py;QUIT_EDITOR"`.
- **Les:** eerste opnames lieten niets zien: camera op z 700 hangt op de Markt maar 0,9 m boven de grond. Grondhoogte uit de
  hoogtekaart (r16) halen en recht van boven fotograferen (`ew.Cam x y grond+300 -89 0 60`).
- **Les:** bij droog weer alleen de diepste 35 % van een plas leest als een steentje; nu 60 %.

## 2026-11-24 — Sessie 43 (vervolg): verfijnronde 2
- Gebruiker akkoord met alle voorstellen voor het gevoelensysteem (DECISIONS, roadmap).
- H 3D-grond-kosten: per-cluster-uitschakelen helpt niet; kosten volgen de grond dichtbij in beeld. Geaccepteerd bij
  DicingRate 8 (Markt +1,3, weiland +0,8 ms). Nieuw L-punt: tessellatie alleen waar het telt.
- L zondag-kopers: koopstops alleen op werkdagen (setup_npcs.py, `-EWExec="py @Tools/Unreal/setup_npcs.py --map hattem
  --quit"`). Getest met `ew.Weekday zondag|maandag`, `ew.Time 10 0` en tellen van "-> Kopen" in de log.
- Nagekeken: nacht bij de Dijkpoort (niet meer zwart/roze in de straat), goot van bovenaf (nog niet duidelijk).
- **Les:** camerastanden uit eerdere sessies staan in de transcript-jsonl (grep `ew.Cam`); 16900 7300 = de werf, niet
  de Dijkpoort; de Dijkpoortstraat ligt op x 5205, y -9500..-12600 (grond ~3-4 m).

## 2026-11-24 — Sessie 43: roadmap (gevoelens, animaties), 3D-grond
- Roadmap (gebruiker): **Gevoelens voor NPC's** (needs/mood/energy/factoren, dopamine 1/7 bij herhaling, 2x bij iets
  origineels, Freud) en **Animaties herzien** (groot project) bovenaan fase 3; **3D-grond** bij de visuele review.
- Onderzoek (agent): `docs/research/GEVOELENS_NPC.md` (Freud per begrip + Russell, Panksepp, Schultz/Berridge, Berlyne,
  SDT; formules, dopaminecurve, valkuilen, 4 extra factoren, een dag van smid/marktvrouw/koster).
- 3D-grond: `SetLandscapeNanite(bool)` in ExoworldEditor (bEnableNanite is protected -> reflectie + PostEditChangeProperty,
  dan `ULandscapeSubsystem::BuildNanite(ForceRebuild)`; ~3 min voor 21 proxies). Materiaal: hoogte per laag in cm, gemengd
  met dezelfde maskers, sporen/goot verdiept (SPOOR_HOOGTE), uitgang `saturate(0,68 + H/14)`.
- **Les:** displacement op een landschap is in lokale eenheden: Z-schaal 25 -> pieken van meters. Grootte delen door 25.
- **Les:** `r.Nanite.Tessellation 0/1` werkt live (FGlobalComponentRecreateRenderStateContext): handig voor A/B in één run.
- Metingen Markt (`Run-ABTest.ps1 -Cam "5500 1200 700 -8 -90 75"`): +5,1 ms (alle lagen), +3 ms (4 lagen, uitlopen 24/10),
  uitlopen 48/16 gelijk; DicingRate 4/6/8: +2,8/+1,7/+1,1 ms. DoelPC -> DicingRate 8.
- Opnieuw maken: editor `setup_landscape_material.py` (zet ook Nanite aan, ~6 min), opslaan, sluiten.

## 2026-11-23 — Sessie 42 (vervolg 2): visuele review c1, middengoot
- `build_hattem_groundmask3.py`: kanaal A = goot toegestaan (straten binnen de muur, d < 1,5 m van de hartlijn, niet op de
  Markt (r 42 + 4 m), 14-20 m bij de poorten, kerkhof/open ruimtes; maal keien). Opnieuw: `python Tools/Terrain/
  build_hattem_groundmask3.py` -> editor `setup_landscape_material.py` (opslaan, sluiten).
- Materiaal: SPOOR_CODE rekent ook de goot (kg = M3.a * keien * vervaging 40-120 m), kleur/normal/ruwheid/plassen.
- **Les:** de eerste versie (zonder masker) tekende de goot op elke hartlijn, ook de NWB-lijnen dwars over de Markt.
  Dichtbij de Dijkpoort zie je bewust niets (20 m zonder goot). Opnames van bovenaf (`ew.Cam x y 1300 -50 ...`) zijn het
  snelst om een materiaaleffect te vinden.
- **Les:** de editor sluit soms niet op de eerste `taskkill` (zonder /F); een tweede na ~20 s werkt.

## 2026-11-23 — Sessie 42 (vervolg): visuele review opnieuw (a: horizon, b: keien in de zon)
- Roadmap "Uit de visuele review" opnieuw bekeken op de plekken van `docs/reviews/2026-11-06_visueel.md` (zelfde
  `ew.TestWalk`-commando's) en opgedeeld in a-e; kleding hoort bij "Kledingpakket 1500".
- a. Blauwe band aan de horizon: **les:** `viewmode unlit` maakt het verschil tussen 'iets blauws' en 'niets' (zwart =
  geen geometrie). De 20 LandscapeStreamingProxy's laadden alleen binnen het WP-laadbereik (geen HLOD's): voorbij ~500 m
  een gat tot de horizonring. Nu `is_spatially_loaded = False` (stap in `setup_hattem_horizon.py`). Kosten: GPU +0,2 ms,
  geheugen 7,6 GB. Ook: geen NPC meer in de zweefstand.
- b. Keien in de zon: texture normaal; de belichting stelt in smalle straten af op de schaduw. `Tint_Keien` (landschaps-
  materiaal, editor apart `setup_landscape_material.py`, opslaan, sluiten) en local exposure als cvar (`ew.LocalExposureHighlight`
  0,5 / `ew.LocalExposureShadow` 0,7). **Les:** een nachtopname 3 s na het wisselen leek veel donkerder: dat was tijd/fakkel;
  vijf opnames in wisselende volgorde waren gelijk.
- **Les:** 'Failed to build grass maps for 314/320 landscape components' bij `setup_landscape_material.py` in een editor die
  net opstart; in het spel staat het gras er gewoon (wordt bij het spelen opnieuw gemaakt).

## 2026-11-23 — Sessie 42: NPC's goedkoper, stap 3 (mannequin speelt alleen de werklus)
- `ew.NPCAnimSingle` (standaard 1): staand bezig met een werklus -> na 0,6 s schakelt de mannequin naar single node
  (`PlayAnimation(lus, loop)` + `SetPosition` = montagepositie modulo de lengte). Terug (vertrek, cvar uit): `SetAnimationMode
  (AnimationBlueprint)` maakt een nieuwe AnimBP, de lus gaat zonder inblenden op dezelfde tijd verder en blendt bij vertrek
  in 0,4 s uit. Zweefstand: StopActivity zet eerst de AnimBP terug. Controle via RefreshAnimSingle in de routinetick (~1 s).
- Meting Markt (`Run-ABTest.ps1 -Cam "5500 1200 700 -8 -90 75" -Time "9.5 0" -Seconds 12`, 8 opwarmstukken, laatste met
  ew.NPCInfo, dan nieuw/oud/nieuw/oud): Animation 2,86/3,95/2,98/4,06 ms (csv_segments.py `--gt 8`), GT 11,7/12,8/11,9/13,0;
  frame gelijk (17,2-17,4, GPU-begrensd). 17 NPC's "alleen lus 1".
- Werf-opnames (ew_cams_werf-camera's, opnames na 240 s, daarna `ew.Time 12.5 0`): metselaar en timmerman bewegen, het
  MetaHuman-lichaam volgt (retarget leest de pose van de mannequin, ook in single node); vertrek zonder verspringen.

## 2026-11-23 — Sessie 41 (vervolg 3): NPC's goedkoper, stap 2 (beweging en zweefstand)
- `ew.NPCCost` uitgebreid (32 mannequin, 64 lichaam, 128 CharacterMovement, 256 actor-tick), csv_segments.py `--gt N`
  (grootste Exclusive/GameThread-posten). Markt, één run: mannequin uit -> Animation 4,7 -> 1,5 ms; CharacterMovement uit
  -2,6 ms; lichaam uit -0,5..-1,2; actor-tick uit ~-0,3. **Let op:** op de Markt is de GPU de rem; GT bevat dan EventWait.
- `ew.NPCMoveSleep`: staand bezig -> CharacterMovement-tick uit (StopMovementImmediately), wakker in MoveToActiveStop,
  StopActivity, TeleportTo, LeaveOffWorld; zweefstand -> ook mannequin + lichaam stil (`SetAnimFrozen`).
- **Les:** eerste A/B zonder effect: de cvar werkte pas bij een nieuwe activiteit (oud = nog steeds slapend) en na 70 s
  liepen 14 NPC's nog vanaf de Markt naar hun plek. Nu een cvar-callback (`RefreshMoveSleep`) en 8 opwarmstukken van 12 s:
  `-Variants "w1=...|...|w8=...|nieuw=ew.NPCMoveSleep 1|oud=ew.NPCMoveSleep 0|..."`.
- Resultaat (nieuw/oud/nieuw/oud): CharacterMovement 1,49/2,58/1,47/2,31 ms; GT zonder wachten ~7,2/9,4/7,4/8,3 ms;
  frame gelijk (18,4-18,5, GPU-begrensd). ew.NPCInfo na 120 s: 18 slapend aan het werk, 5 zweefstand, 12 lopend.
  Opnames op de Markt: de kramer beweegt gewoon.

## 2026-11-23 — Sessie 41 (vervolg 2): verfijnronde 1
- Teller stond op 3: verfijnronde, H-punten eerst.
- Werf: zaag uit SM_Erf_Zaagbok (erf_1535.py -> export -> import), losse Prop_Schop uit LAYOUT["werf"].
- Naadloze lussen: nieuw `Tools/Animation/make_loop.py` (BVH; houdingsverschil over alle gewrichten op i en j en 2 beelden
  ervoor/erna, langere lus licht voorkeur, 10 beelden slerp-overvloeien naar de beelden vóór i). zagen_02L 102..229 (4,27 s),
  schoffelen_02L 106..213 (3,6 s), mortel_02L 71..226 (5,2 s); knippunt 1,0-1,4 graden, naad 0,02-0,03 graden.
  Keten: bvh_to_fbx -> setup_kimodo_retarget --only ...L -> kimodo_grip (zagen standaard, schoffelen/mortel --hand both --wrist 0).
- Metselaar: plek aan de lange kant van de mortelbak (0,75 m), Erf_Mortelbak zonder navmesh-invloed. Bleef toch 54 cm te
  vroeg staan. **Les:** `MoveToLocation(..., bStopOnOverlap=true)` telt de capsulestraal (~34 cm) op bij de aankomststraal
  (20 cm): daarom stopten alle werk- en marktplekken ~50 cm te vroeg. Nu voor precieze plekken (< 60 cm, laatste stuk,
  geen bank) zonder overlap-stop: metselaar 14 cm, kramers 16-38 cm, timmerman 46 cm (was 69; zaagbok in de weg).
- **Les:** werf-NPC's verschijnen bij het laden op de Markt en lopen ~3 min naar de werf: opnames pas na ~220 s (ew.NPCInfo
  laat zien waar ze zijn).
- Gezien: de mortelbeweging zelf is rechtop met de handen naast elkaar (schop dwars); nieuw verfijnpunt.

## 2026-11-23 — Sessie 41 (vervolg): NPC's goedkoper (gezicht, kleding, haar op afstand)
- Roadmap "NPC's goedkoper op de game thread". Nieuw meetcommando `ew.NPCCost <masker>|list` (EWAppearanceComponent.cpp).
  `list`: een NPC-uiterlijk = Body (retarget-AnimBP + 'Cinematic'-nabewerking), Face (Face_AnimBP + RigLogic-nabewerking),
  Torso en Feet (geen AnimBP, alleen een nabewerking die de pose kopieert), Legs (leader = Body), 6 grooms (alleen Hair
  met Niagara-simulatie), LODSync. Alles behalve Body tikte elke frame, ook uit beeld (Body: 0,25 s).
- Meting Markt per onderdeel (één run): sim uit GT -0,8/GPU -0,4; haar weg -2,3/-1,7; gezichtsnabewerking uit -2,0/-0,5;
  gezicht+kleding stil -4,9/-1,0; alles -6,0/-2,2 ms (ruis tussen twee basisstukken ~1,3 ms GT).
- Oplossing (`CollectExtras`/`ApplyBodyDetail`, cvar `ew.NPCBodyLOD`, direct actief via een cvar-callback): vanaf
  animatiedetail 1 (> 12 m) gezicht zonder nabewerking in hetzelfde ritme + interpolatie als het lichaam (tick na het
  lichaam), romp/voeten leader = lichaam zonder nabewerking, Niagara van het haar gedeactiveerd; detail 3 (uit beeld) ook
  grooms onzichtbaar en stil. Detail 0 zet alles terug. Alleen NPC's met dagritme.
- Resultaat (nieuw/oud/nieuw/oud): GT 14,28/17,94/15,04/16,94, GPU 15,71/16,86/15,90/16,88, frame 17,28/18,82/17,55/18,52 ms.
  Ingezoomd op NPC's op 15-30 m: geen verschil.
- **Les:** de Niagara-tick zelf schakelen geeft een ensure (`IsSolo() == IsComponentTickEnabled()`): alleen
  Activate/Deactivate. **Les:** de GPU-basis op de Markt was in de vorige run 18,5 ms en nu 15,7: tussen runs is het
  ruis; alleen A/B binnen één run vergelijken. csv_segments.py toont nu ook game thread (GT) en render thread (RT).

## 2026-11-23 — Sessie 41: gehuchten en losse erven buiten de muur
- Roadmap "Meer huizen en gehuchten buiten het centrum" opgedeeld in a-e (plekken en regels: `docs/research/GEHUCHTEN_1535.md`).
- a. `hattem_farm.py`: keuterijen SM_Boerderij_D (13 x 7,5) en E (10,5 x 6,8), smallere deeldeur (2,6/2,2 m, deur 2,9 m hoog),
  geen ingebouwde hooiberg; losse SM_Boerderij_Hooiberg. Gecontroleerd met `render_collection.py`.
- b. Nieuw `Tools/Terrain/build_hattem_gehuchten.py`: kandidaten op een 3 m-raster per plek, score (afstand tot de weg ~14 m,
  boven de natte laagte), toetsing van de voetprint (+3 m: verloop < 0,8-0,9 m, >= 12 m van water, niet op weg/stad/open
  ruimte/poort/brug), afstand tot andere hoofdhuizen per plek (18-40 m), deeldeuren naar de weg +-25 graden. Zandkamp 40
  vast (RD 200716,9; 498926,3). 23 erven; Steeg weggelaten (geen weg op onze kaart).
  **Lessen:** (1) de pad-strook rond een boerderij (gevelstrook in de landmask) telde als weg: het pad van Zandkamp eindigde
  bij een oude boerderij -> 5 m rond de oude boerderijen uit het wegenmasker. (2) Een minimumgrootte voor wegstukken van 1500
  px haalde het enige weggetje bij de Nieuwstadpoort (91 px) weg -> 80 px. (3) Eigen erfpaden komen na de landmask in het
  wegenmasker en verschoven de erven bij een tweede run -> eigen erfpaden eruit, behalve de laatste 5 m (aansluiting);
  nu geven twee runs hetzelfde bestand.
- Landmask: erfpaden (rafelig karrenspoor, `erf_paths`), gehucht-erven geven geen enk-kern (`cores_from`); scatter: straal
  per rekwisiet (hooiberg). blockout: `--farms-only`, gehucht-erven iets lager op de laagste hoek, tags `EWGehucht`;
  lichten: geen lantaarnpaal bij gehucht-erven. build_hattem_blockout.py leest gehuchten.json mee.
- c. 150 erfstukken (putwip, moestuinbedden, houtstapel, kippenren, waslijn, mesthoop, hakblok, ton, losse hooiberg) + de
  vaste boerderijset; de 4 oude boerderijen kregen ook put/moestuin/houtstapel. Unreal: 6 modellen geïmporteerd, 27
  boerderijen, 212 rekwisieten, landschapsmateriaal + grass maps, scatter 9767 instanties.
- d. `gehucht_npcs()` in setup_npcs.py, 6 bewoners (35 NPC's totaal). Eigen tussenpunten per stop via opties["via"]
  (Dorppoort), zodat erf-stops niet via de stad lopen. Droog getest met een nep-`unreal`.
- In het spel (maandag 7.9 uur, tijd stil): Zandkamp 40 met de boerin schoffelend in de moestuin, Het Dorp, Duister,
  Gaedsberg, Nieuwstad. Vel `docs/lookdev/gehuchten_spel.jpg`.
- Meting Markt (`Run-ABTest.ps1 -Cam "5500 1200 700 -8 -90 75" -Time "9.5 0"`, `ew.NPCHideTag EWGehucht 0/1/0/1`, helder):
  GPU 18,83/18,36/18,56/18,09 ms -> gehuchten ~0,3-0,7 ms, waarvan ~0,3 Niagara (haar van NPC's ver weg). Vanochtend gaf dezelfde
  camera 16,0 ms; tussen runs kan dit tot ~7 fps schelen -> verfijnpunt.

## 2026-11-23 — Sessie 40 (vervolg 5): schoffelen en mortel mengen
- Kimodo: schoffelen 3 varianten (65 s), mortel 3 varianten (169 s). Gekozen met strips + meting (handafstand constant =
  steel, ritme, handhoogte): schoffelen_02 (55 +- 6 cm, 0,62 Hz), mortel_00 eerst (34 cm, 1,25 Hz) maar in het spel stond
  hij rechtop te scheppen op heuphoogte -> mortel_02 (buigt naar de lage bak, handen tot 59 cm).
- Nieuw: SM_Prop_Schoffel (props_1535.py, zelfde opbouw als de schop), HELD["Schoffelen"] (hand_l -> hand_r, -65 cm),
  `kimodo_grip.py --hand both --wrist 0` (twee vuisten, pols ongemoeid).
- **Les:** bij gereedschap in twee handen klapte de schop naar achteren als de rechterhand onder de linker kwam ->
  UEWHeldPropComponent: voorwerp aan de onderste hand, wissel met marge (Up.Z +-0,15, `bSwapHands`).
- **Les:** de tuinvrouw schoffelde buiten de heg. `show Navigation` vanuit de lucht: de moestuin was een navmesh-eiland,
  het open hekje sloot de opening af -> Erf_Hekje `can_ever_affect_navigation = False`; werkplek 1,3 m verder naar binnen.
- Vel `docs/lookdev/kimodo_werk_spel.jpg`. Verbeterpunten naar "Verfijnen — doorlopend" (losse schop op de werf, schept
  naast de bak, metingen in preview_motion.py, 52 cm naast de plek); teller 1.

## 2026-11-23 — Sessie 40 (vervolg 4): afspraak verfijnen
- Gebruiker: na elk afgerond stuk benoemen wat beter kan en dat in de roadmap zetten, zodat alles steeds verfijnd wordt;
  vraag of dat een te korte lus geeft. Afspraak: 1-3 punten per afgerond punt naar de nieuwe sectie "Verfijnen —
  doorlopend" (met prioriteit), verfijnronde na elke 3-4 afgeronde roadmappunten of meteen bij iets storends. In
  CLAUDE.md en de roadmap gezet, gevuld met de punten van vandaag (zagen, Kimodo-keten, Markt).

## 2026-11-23 — Sessie 40 (vervolg 3): eerste Kimodo-animatie, de timmerman zaagt
- Token stond eerst in de projectmap (`.cache/huggingface/Hugging Face Token.txt`, niet gecommit) -> verplaatst naar
  `~/.cache/huggingface/token`, `.cache/` in .gitignore.
- **Les:** transformers 5.1 laadt de LoRA van het mntp-model zelf mee; `caching_allocator_warmup` struikelt dan over 4-bit
  ("`weight` is not an nn.Module") -> uitgeschakeld in kimodo_make.py. De melding "lora ... MISSING" komt van die eerste
  poging; LLM2Vec laadt de adapter daarna goed via PEFT. Tekstmodel 4-bit: 5,7 GB, laden 81 s; 3 varianten van 8 s in 67 s.
- Analyse (npz): heup stil op 1,0 m, rechterhand 0,82-1,05 m, ritme 0,6-0,75 Hz, slag 14-29 cm. `preview_motion.py`
  (Blender-strip opzij/voren met balk) -> zagen_02 (voet achter, zaaghouding).
- In het spel 1: zaag hing omlaag. Oorzaak: open Kimodo-handen, polsknik 69-104 graden (gem. 91); het voorwerp volgt
  pols -> knokkels. `kimodo_grip.py`: hand in het verlengde van de onderarm + vuist (rekenfuncties make_smith_anim.py).
- In het spel 2: blad wees naar achteren -> in SM_Prop_Handzaag het blad naar +Y. In het spel 3: goed (vel
  `docs/lookdev/kimodo_zagen_spel.jpg`). **Les:** bij een voorwerp langs de onderarm wijst +Y naar voren, niet -Y.

## 2026-11-23 — Sessie 40 (vervolg 2): Kimodo installeren, pijplijn naar Unreal
- Kimodo in `C:/ExoTools/kimodo` (git clone nv-tlabs/kimodo, `uv venv --python 3.11`, torch cu126, `-e .[soma]`).
  **Les:** setup.py bouwt MotionCorrection met CMake -> `uv pip install cmake` in de venv en de venv-Scripts op PATH.
- Tekstmodel = LLM2Vec op **gated** meta-llama/Meta-Llama-3-8B-Instruct (bf16 16 GB, past niet). `kimodo_make.py` laadt het
  in 4-bit NF4 op de GPU (bitsandbytes 0.50, fp16, `.to()` uitgeschakeld). Nog niet getest: wacht op het HF-token.
- Kimodo-SOMA heeft de Motifect-botnamen + `Root`. Voorbeeld (oud 30-gewrichtsformaat, alleen globale rotaties) via
  `global_rots_to_local_rots` + `save_motion_bvh(standard_tpose=True)` naar BVH -> `bvh_to_fbx.py` -> `setup_kimodo_retarget.py`.
- **Les:** Blender in meters + FBX_SCALE_ALL gaf in Unreal schaal 100 op elk bot; de retargeter zette de heup op -78 m.
  Scène in cm (unit scale 0,01), BVH op ware grootte, FBX_SCALE_UNITS -> schaal 1, heup 79-123 cm.

## 2026-11-23 — Sessie 40 (vervolg): onderzoek zelf animaties maken
- Gebruiker vroeg welke weg er is om zelf animaties te maken en in te bouwen (gratis, erkende programma's mogen).
- Uitkomst in `docs/research/ANIMATIES_MAKEN.md`: Kimodo (NVIDIA; SOMA-SEED/RP-gewichten commercieel toegestaan; < 3 GB VRAM
  met de tekst-encoder op de CPU), MetaHuman Animator Markerless Motion Capture (gratis plugin voor UE 5.8, video ->
  beweging; gebruiker moet filmen en de plugin van Fab toevoegen), bestaand rekenwerk (smid/wacht). HY-Motion 1.0 valt af:
  de licentie geldt niet in de EU (en vraagt 24-26 GB VRAM). Cascadeur gratis = niet commercieel.
- Roadmap: nieuw punt "Eigen animaties maken" met vier stappen.

## 2026-11-23 — Sessie 40: Markt mooier (meer mensen)
- Gebruiker: "ga verder" -> roadmap "Markt mooier" (rest: vooral meer mensen).
- Gevonden: alle marktbezoekers liepen naar één punt (`markt`), de Marktvrouw stond niet bij een kraam, om 7.30 was alleen
  de boer er.
- `Tools/Unreal/market_layout.py` (nieuw, zonder `unreal`): STALLS/waren uit `setup_hattem_market.py` verhuisd, plus
  maten per kraammodel, `VENDORS`, `vendor_spots()` en `customer_slots()`. `setup_hattem_market.py --no-import` daarna
  gedraaid: 177 stukken, gelijk aan de vorige keer.
- `setup_npcs.py` `market_people()`: 7 kramers (Marktvrouw nu fruitkraam) met stop "Verkopen" 6.45-17 op werkdagen en een
  kijkpunt in het gangpad; marktgangers Huisvrouw, Knecht, Weduwe; elke stop "Markt" vóór 17 uur wordt een reeks "Kopen"-stops
  (25-50 min, vaste pseudo-toeval via crc32, bezetting per plek bijgehouden; 75 % voorkeur voor kramen met een kramer).
  Animaties: kramers armen over elkaar/praten/knikken/uitleggen, kopers oppakken van de tafel/praten/knikken/wijzen.
  Nieuwe NPC's verschijnen op hun eigen plek (geen 1,5 m-raster meer dat de zuid-rij in liep) en krijgen tag `EWMarktExtra`.
- Droogtest zonder Unreal (nep-`unreal`, `hattem_npcs()`): 29 NPC's; per uur 7 kramers, 1-7 kopers, niemand binnen 70 cm
  van een ander.
- In het spel (maandag 9.30, tijd stil): kramers achter hun tafel/naast hun kraam, kopers voor de tafels; ze stoppen 50-75 cm
  van het exacte punt (navmesh rond de tafel), oogt goed. Vel `docs/lookdev/markt_mensen_spel.jpg`.
- C++: `ew.NPCHideTag <tag> [1|0]` (EWDailyRoutineComponent.cpp) verbergt en stopt NPC's met een tag voor A/B.
  **Les:** eerst zette "0" álle component-ticks aan, ook die NPC's bewust uit hebben (camera-rig, klimmen, praten): de
  eerste meting (+5,3 ms) was daardoor te hoog. Nu alleen terugzetten wat het commando zelf uitzette (tag `EWSlept`).
- Meting (`Run-ABTest.ps1 -Cam "5500 1200 700 -8 -90 75" -Time "9.5 0" -Seconds 12`, met/zonder/met/zonder): frame
  16,69/15,64/16,38/15,38 ms, game thread 15,06/10,17/14,02/9,27, GPU 15,2/14,3/15,0/14,0. Verschil zit in animatie (+2,4),
  EndOfFrameUpdates (+0,9), TickActors (+0,5), CharacterMovement (+0,4); 15 ticks per NPC (6 groom).
- Geprobeerd en teruggedraaid: stilstaande NPC's vanaf 4 m op animatiedetail 1 (`ew.NPCLODStill`): animatie 4,95 -> 4,86 en
  4,32 -> 4,33 ms, dus geen effect. -> roadmappunt "NPC's goedkoper op de game thread".

## 2026-11-22 — Sessie 39 (vervolg): NPC-animatie op afstand vloeiender
- Gebruiker: "ga verder" -> roadmap "NPC-animatie op afstand vloeiender".
- Poging 1, URO van de engine (LOD-map met vaste frameskip + `MaxEvalRateForInterpolation` 5): geen verschil. Oorzaak in
  SkinnedMeshComponent.cpp (AnimUpdateRateTick): alleen zichtbare componenten tellen; onze mannequin is onzichtbaar (het
  MetaHuman-lichaam leest zijn pose) -> pad 'niet gerenderd' = `BaseNonRenderedUpdateRate` 4 zonder interpolatie.
- Poging 2, **externe aansturing** (`EnableExternalTickRateControl`, `EnableExternalEvaluationRateLimiting`,
  `EnableExternalInterpolation`; per frame `EnableExternalUpdate`, `SetExternalDeltaTime`, `SetExternalInterpolationAlpha`):
  elke N frames een update met de opgetelde tijd, daartussen alfa 1/(N-p) (zelfde schema als URO trail mode: de engine
  evalueert dan in de cache en schuift de getoonde pose ernaartoe). Lichaam en mannequin in dezelfde fase.
- `ew.NPCGait` meldt nu "pose bevroren %" (voet in componentruimte gelijk aan de vorige meting) en "extern".
- Metingen (`-ExecCmds="ew.After 22 ew.Time 7.5 30,ew.After 24 ew.TestWalk 3500 1500 0 9 walk noshot,ew.After 34 ew.Cam 4500
  1500 4000 -89 0 100,..."`, detail forceren met `ew.NPCLODNear`/`ew.NPCLODFar`): oud detail 1: glijden 152-221 cm/s, 70-90 %
  bevroren; nieuw detail 1: 18-30 cm/s, 0 %; nieuw detail 2: 25 cm/s; volle detail 20-51. Let op bij het forceren: met
  `ew.NPCLODFar 0` blijft detail 2 staan, ook als Near groot is (eerst Far groot zetten, anders wordt niets opnieuw toegepast).
- A/B prestatie: `Run-ABTest.ps1 -Cam "3500 1500 700 -8 0 75" -Time "7.5 30" -Seconds 12` met varianten
  `ew.NPCAnimInterp 0|1;ew.NPCLOD 0;ew.After 0.4 ew.NPCLOD 1` (oud/nieuw/oud/nieuw): game thread 11,10/11,07/10,77/10,76 ms,
  `AnimationParallelEvaluation/TotalTaskTime` 8,57/7,40/7,69/6,21 ms, GPU gelijk.

---

## 2026-11-22 — Sessie 39: Biodiversiteit afgemaakt
- Gebruiker: "ga verder". Ongecommit werk van de vorige sessie gevonden (knotwilg-generator, vlier/wilg-bladeren, scatter,
  heide-tint, onderzoek WINKELS_1535.md). In Unreal stonden al: knotwilgmeshes, SK/SM_Vlier_A/B en de scatter (08:46).
- **Gevonden:** scatter.json was van vóór de jeneverbes-code (script later aangepast) -> 0 jeneverbessen. Opnieuw: 7110
  stuks (342 jeneverbes, de rest gelijk), `setup_hattem_scatter.py`: 164 cellen, 0 ontbrekende meshes.
- Landschapsmateriaal opnieuw (Tint_HeideVer, jeneverbes-gras 0,02/m2). In het spel: heide van ver nu paarsbruin.
- **Knotwilgstam = dambord:** log "MI_Schors missing usage flag InstancedStaticMeshes! Default Material will be used" ->
  `used_with_instanced_static_meshes` op M_EW_Surface (ook in setup_building_materials.py). Les: bij een dambord in het
  spel eerst het log op `usage flag` doorzoeken; de editor zet die vlag zelf, het losse spel niet.
- **Kop als paddenstoel:** profiel herschreven (HEAD_SWELL 0,85 m, HEAD_F 1,32, plat bovenvlak HEAD_TOP 0,26; knobbels kleiner).
  Snel bekeken met `render_collection.py ... 4.5`, daarna in het spel (voor/na `docs/lookdev/knotwilg_voor_na.jpg`).
- Camera's: heide `ew.Cam -69706 93193 820 -6 22 70`, knotwilgrij `ew.Cam -51100 74300 600 -4 -18 70`, stam dichtbij
  `ew.Cam -50238 74636 560 -10 0 60`, vlier `ew.Cam -48871 -1543 790 -8 18 70`, heide wijd `ew.Cam -73206 90193 1400 -8 27 75`.
- Les: `-EWExec="py \"pad met spaties\""` breekt; zet een hulpscript in `Saved/` en gebruik `py @Saved/x.py`.

---

## 2026-11-21 — Sessie 38 (vervolg 5): v3 nagelopen, NPC-loopanimatie gemeten
- Gebruiker: "ga door". "Alle modellen v3": alle stappen klaar; vinkjes Poorten v4 en 3d (3D-baksteen) bijgezet. Volgens de
  volgorde van de gebruiker (12-11) daarna de NPC-punten -> "NPC-loopanimatie" (wachtte sinds 11-06 op een oordeel).
- Nieuw `ew.NPCGait [naam|speler] [s]`: volgt een NPC, telt stappen (teken van (voet_l - voet_r) langs de looprichting),
  paslengte, gemiddelde snelheid, stilvallen, en het glijden van de standvoet (de langzaamste voet, over de echte tijd tussen
  botstanden). Eerste versie van de glijmeting deelde door de vaste timerstap en nam de laagste voet -> onzin (130-300 cm/s).
- Uitkomst: geen trippelen meer (NPC = speler: 200 cm/s, 2,0/s, 100 cm). A/B met `ew.NPCWalkScale` (NPC-LOD uit): 140 cm/s
  het natuurlijkst; standaard 0,7 met +-7 % per NPC (hash van de naam). Met LOD aan: detail 1-3 geeft hoge glijwaarden, want de
  mesh tikt op 30/15/4 Hz zonder interpolatie (voet schuift met de capsule mee) -> nieuw roadmappunt.
- Testopzet: `-ExecCmds="ew.After 22 ew.Time 7.5 30,ew.After 24 ew.TestWalk 3500 1500 0 9 walk noshot,ew.After 25 ew.NPCGait
  speler 7,ew.After 34 ew.NPCGait,..."` (om 7.30 lopen bijna alle NPC's naar hun werk).

---

## 2026-11-21 — Sessie 38 (vervolg 4): uit het water komen
- Gebruiker: "ga verder" -> roadmap "Uit het water komen bij steile oevers".
- Hoogtekaart geanalyseerd (driehoekshelling zoals het landschap ze maakt, per pixel twee driehoeken): op de testplek
  (RD 201519, 498985) een wand van 1,1 m tussen de bodem van de Voorgang-Streng (gegraven, -0,1) en de vlakke AHN-bodem
  van de Voorgang (+1,06; beide in het watermasker, dus het oeverprofiel van de gegraven geul sloeg hem over). Langs
  IJssel/Voorgang ~200 randjes > 44 graden. -> stap 4f `limit_bank_slope` (alleen ophogen, 0,5 per m, binnen 5 m van de
  waterlijn en onder water; kades/sluizen (+10 m)/Dijkpoort uitgesloten). Ook losse gaten van 1 pixel (-1 m) in het land
  zijn nu dicht. Watermasker ongewijzigd; water.json: IJssel -10 m2, binnengracht -3 m2.
- Eerste speltest: alle drie de routes nog VAST, al in het water. Met `ew.WaterDebug 1`: de zwemmer bleef op ~119 cm diepte
  hangen. Oorzaak in de code: de voeten van een zwemmer hangen ~130 cm diep, zwemmen stopte pas onder 115 cm -> de
  vliegende capsule schuurt over de oplopende bodem. Nu: stoppen als de voeten de bodem raken (`WaterGroundGap` uit de
  bestaande grondtrace in UpdateWater, `SwimGroundContact` 10 cm), zwemmen pas vanaf 150 cm.
- Tweede test: route 3 (begint op de bodem in 2,4 m water) schakelde elke frame tussen zwemmen en lopen en liep over de
  bodem. -> bodemcontact telt alleen ondieper dan `SwimStartDepth`. Derde test: alle drie klaar:
  `ew.TestRoute 18900 -23700 18900 -23100 18900 -22500 18900 -21900 18900 -21300 walk` (Streng, +2,44 m),
  `44971 -47181 44586 -47640 44200 -48100 43814 -48560 43429 -49019` (Voorgang-IJssel), `89089 -55541 89245 -56120 89400
  -56700 89555 -57280 89711 -57859` (IJssel: zwemmen stopt op 135 cm, voeten op de bodem).
- Les: in Git Bash wordt `/Game/...` als kaartargument omgezet naar `C:/Program Files/Git/Game/...` (verkeerde kaart, geen
  fout). Gebruik `MSYS_NO_PATHCONV=1`. Build.bat werkt niet vanuit Git Bash (spatie in het pad) -> via PowerShell.

---

## 2026-11-21 — Sessie 38 (vervolg 3): zwemanimatie
- Gebruiker: "ga verder" -> roadmap "Zwemanimatie verfijnen".
- Gevonden: de benen (ApplySwimLegs) lazen de zwemanimatie op `SwimClock`, een klok sinds de start van het spel; de armen
  (slot-montage) begonnen bij het te water gaan -> nooit in de maat. Nu `AEWCharacter::GetSwimAnimationTime()` (positie
  van de dynamische montage modulo de lengte) voor de benen.
- Testplek gezocht met een script over heightmap + water_mask (oever met >1,8 m diep water binnen 10 m, geen brug/sluis):
  Streng bij RD (201523, 498981), richting 105 graden. Route: `ew.TestRoute 19340 -22100 19185 -22680 19029 -23259 18874
  -23839 18719 -24418 ...`. Zijaanzicht: `ew.Cam 19357 -23968 140 -8 165 55 show` (nieuw: `show` laat de speler zien).
- Les: in PowerShell tijden met `ToString("F1", InvariantCulture)` schrijven: "42,0" brak de komma-lijst van -ExecCmds
  (slomo bleef aan, de route liep vast).
- Van achteren leek het lichaam rechtop te hangen. Volle houding uit de animatie (`ew.SwimFullBody`) gaf weinig verschil;
  probe in de editor (`Saved/ew_swim_probe.py`, ketting root..head): de animatie hangt zelf maar ~45 graden voorover.
  A/B van opzij: extra kanteling 0/30/45, daarna 15/20/10 met verlaging. 15 graden en 30 cm lager gekozen; de verlaging
  zit in het bekken (een lagere capsule raakte de bodem van de 1,7 m diepe gracht: "VAST").
- Slagtempo volgt de snelheid, sprintknop = 260 cm/s, deinen +-2,5 cm in de fase van de slag.
- Gezien: bij het terugwaden kwam de speler een 42-graden-oever niet op -> roadmap.

## 2026-11-21 — Sessie 38 (vervolg 2): lichtbollen in de toren
- Gebruiker: "ga verder" -> roadmap "Toren: belichting". A/B in de Knoekertstoren met `ew.Cam` (zelfde camera, 10 uur):
  normaal / `r.VolumetricFog 0` / `ShowFlag.Bloom 0`. Bloom uit = geen lichtbollen; volumetrische mist uit = blauwe waas
  binnen (gewone hoogtemist wordt niet door muren tegengehouden), dus mist blijft aan.
- Oorzaak: de PostProcessVolume liet bloom op de engine-standaard (0,675, drempel -1); in een donkere toren zet de
  histogram-belichting het beeld hoog en bloeien de zonnige deur en sleuven tot grote bollen. Bij 0,3 verscheen ook een
  lensflare-cirkel. Nieuwe cvars `ew.BloomIntensity` (0,2), `ew.BloomThreshold` (-1), `ew.LensFlare` (0) in ApplyExposure.
  A/B 0,675 / 0,3 / 0,15 in de toren en op de Markt (overdag geen verschil; 's nachts op de Markt te donker om fakkels te
  beoordelen -> gebruiker kijkt).
- Controle met de trap-route (`shots`): geen bollen meer. Wel: het haar van Taro glinstert wit in het donker -> roadmap.

## 2026-11-21 — Sessie 38 (vervolg): rond over de weergang
- Gebruiker: "wat is het volgende punt" -> "Weergang rond lopen" -> "ga verder".
- **Eerst op papier** (scratchpad-script over walls.json): geen kieren/opstapjes tussen muurstukken of bij hoeken; bij de
  Bolwerkstoren lag de weergang +0,57 / -0,24 m naast de torenvloer (pitch van steile stukken begrensd op 10 graden).
  -> `build_hattem_walls.py`: de stukken naast een toren hellen naar de vloer, de vloer schuift binnen het bereik waarin
  beide stukken <= 10 graden blijven. **Gevonden:** walls.json was sinds de open ruimtes (OPEN_FILL) verouderd: bij
  Waterpoort-Verkentoren nu tot 1 m hoger. Kringloop walls <-> hoogtekaart (deurpaden) na twee rondes stabiel (3 mm).
- Leuning van het trapgat stond 27 cm van het looppad tussen de weergangdeuren -> trapgat alleen ten zuiden van
  y = -1,25 (`ST_HOLE_Y`), rechte leuning daar; hoofdruimte blijft >= 1,92 m.
- `Tools/Scripts/weergang_routes.py`: per muurdeel tussen poorten een `ew.TestRoute` (deur -> trap -> naar het ene eind
  -> terug door de torens naar het andere eind) + `--check` (voethoogte per punt tegen walls.json).
- Eerste test: 2 van 6 delen helemaal. **Gevonden:** steiger van de werf stond 5 m voor de deur van de Bourgondische toren
  (-> 6 m langs de muur, setup_hattem_erven.py); huis 005863 stond 25 cm voor de Nyentoren-deur (-> vrije strook voor
  torendeuren in hattem_houses.py: 005863 ingekort, 008252 bij de Vryentoren valt weg; `remove_dropped_houses.py`);
  eindpunten bij de Dijkpoort te dicht bij de poort (marge 3 m).
- Tweede test: 5 van 6. **Gevonden:** bij s 850 liep de ring 3,3 m langs het midden van de grote SW-toren van het
  kasteel (straal 7) en daarna over de westmuur van het kasteel. -> stadsmuur onderbroken van s 834 tot 872
  (`castle_cuts`), eindpijlers tegen het kasteel. Het stuk Slotpoort -> kasteel heeft nu geen toegang (roadmap).
- Een run crashte bij de eindopname (D3D12-assert textuur 0 x 0, venster waarschijnlijk geminimaliseerd); een run hing op
  "Waiting for ZenServer" (zenserver gestopt, opnieuw). Derde test: alle 6 delen van eind tot eind, alle punten op hoogte.
- Bijwerking: alle 244 huizen opnieuw geimporteerd (de export schrijft alle FBX opnieuw, ~50 min editor).

## 2026-11-21 — Sessie 38: torentrap naar de weergang, torendeuren
- Gebruiker: "ga verder". Roadmap: punt "kasteel v2 / Hoenwaardsche hoektorentjes" afgevinkt (al klaar als v3); "Trap/ladder
  naar de weergang" opgedeeld (torentrap, torendeuren, weergang rond lopen, later ladders en kasteel).
- **Torentrap** (`hattem_walls.py`): `SM_Toren_Trap` (eiken treden, bomen, binnenleuning, stijlen; UCX per trede voor de
  voet-IK) + `SM_Toren_Trap_Helling` (onzichtbare helling door de neuzen + wand langs de binnenrand). Balklaag 5,2 m
  (`plank_floor_stair`) met gebogen trapgat, raveelbalken en leuning, collision in convexe ringstukken. Gekozen: trap langs
  de muur i.p.v. `AEWLadder`, want de ladder kan alleen van onderaf bestegen worden (niet terug naar beneden).
  Eerst in Blender bekeken met doorsnede-renders (camera-clip als snijvlak, scratchpad-script).
- `setup_hattem_walls.py`: `place_tower_stair()` per toren (treden negeren Pawn, helling InvisibleWall + verborgen).
- **`ew.TestRoute`** (EWCharacter.cpp): loopt langs een lijst punten, logt per punt de voethoogte en "VAST" na 4 s zonder
  voortgang. **Les:** `BugItGo` zet de speler in ghost (vliegen zonder botsing): de eerste run "liep" door muren op vaste
  hoogte. Daarna `walk` erachter.
- **Gevonden:** Knoekertstoren-deur half ingegraven (maaiveld +1,0 m), Bolwerkstoren 1,1 m drop, landschap door de
  klinkervloer in een paar torens -> stap 4e in `build_hattem_heightmap.py` (paden voor de deur, vloer vrij).
- Test (Knoekertstoren, -game): deur -> trap +5,0 m -> westdeur -> 10 m over de weergang, nergens vast.
  `docs/lookdev/torentrap_spel.jpg`. Niet opnieuw gedaan: scatter (469 hoekpunten veranderd, alleen bij de deuren).

## 2026-11-20 — Sessie 37 (vervolg 3): ruimte op C:, smid bij het aambeeld
- Gebruiker vroeg C: op te ruimen zonder apps te verplaatsen (C: had 39,6 GB vrij). Gedaan: NVIDIA DXCache gewist (20 GB);
  Epic VaultCache (57 GB) en Clipchamp LocalState (23 GB) naar `E:\Verplaatst_van_C` met junctions. De Unreal-DDC (27 GB)
  ging eerst mee, maar E: blijkt een 5400-toeren-HDD: het spel wachtte 2+ min op de DDC bij afsluiten en twee editorruns
  crashten bij QUIT (assert StaticMeshCompiler `AsyncTask->IsIdle()`, na het opslaan). Met toestemming teruggezet naar C:
  (CrashReportClient hield één bestand vast). C: nu ~166 GB vrij. Ook: een losstaand editorproces zonder venster gestopt.
- **Smid vindt geen pad** opgelost (roadmap): Markt-punt lag op Kraam_C; NPC's stopten ~1,5 m voor elke stop
  (AcceptRadius 120 + capsule) -> 20 cm voor stops met kijkpunt (`accept` per stop, kraan 150); aambeeld weg van de
  hoefstal en `can_ever_affect_navigation` uit. Eerst geprobeerd: alleen spiegelen (bleef 1,6 m ernaast). Vijf runs editor
  + spel, laatste opname `docs/lookdev/smid_aambeeld_spel.jpg`.

## 2026-11-20 — Sessie 37 (vervolg 2): NPC-routines open ruimtes
- Gebruiker: "ga verder" -> roadmap "NPC-routines open ruimtes".
- **C++ (weekdagen):** `UEWTimeWeatherSubsystem::GetWeekday()` (0 = zondag; 1535 juliaans: 1 jan = vrijdag, dag 135 =
  15 mei = zaterdag), `WeekdayName`, weekdag in `Describe()`, commando `ew.Weekday [zondag|0-6]` (springt binnen de week).
  `FEWRoutineStop::Days` (bitmasker, 0 = elke dag) + `RunsOn`; `FindStopForHour(Hour, Weekday)` kiest alleen stops die
  vandaag gelden (vóór de eerste: de laatste van gisteren). Gebouwd met UBT, ging in één keer goed.
- **setup_npcs.py `open_space_npcs()`:** metselaar, timmerman, poortwachter Waterpoort, tuinvrouw, varkenshoeder,
  buurvrouw (20 NPC's). Stops kunnen nu een extra dict meegeven (days/anim/look/held). Animaties met wat er is: bukken
  (`AS_MF_pick_up_object_floor`), veeg-animatie met de schop (`HELD["Scheppen"]`, -75 cm), smidsslag op de zaagbok,
  wijzen/armen over elkaar/klappen/juichen. Waterpoort in `GUARDED` (setup_hattem_gates.py): de wacht opent/sluit hem.
- **Fouten vóór Unreal gevonden met een droogtest** (nep-`unreal`, `hattem_npcs()` uitvoeren): de putwip-oorsprong is
  de wippaal, de put ligt 2,6 m verder (lokaal -X); de drie praters stonden op één plek; de timmerman stond in de
  lengterichting van de 3,2 m lange zaagbok; voerplek lag ín het varkenskot (ren x -0,5..3,5 m).
- **Getest in `-game`:** zaterdag 10.06 uur: alle zes aangekomen (kraan, stenen, balken, drie praters bij de put). Zondag
  14.12 uur: stops wisselen goed (`-> Schieten (stop 9)`), smidsknecht klapt bij de doelen, maar de schutters waren na
  6 min nog ~160 m onderweg (vanaf de werf, ~400 m). -> zondag direct van de kerk naar de doelen, om 12.30.
  Hertest (zondag 12.36 uur, klok stil): na 5 min alle vier aangekomen (twee schutters, twee toeschouwers).
- **Gevonden (al ouder):** de smid vindt in elke run van vandaag geen pad naar zijn aambeeld (5391, -9129) en blijft op de
  Markt. Roadmappunt toegevoegd.
- Opnames: `docs/lookdev/npc_open_ruimtes_spel.jpg`.

## 2026-11-20 — Sessie 37 (vervolg): erfregel
- Gebruiker: "ga verder" -> roadmap "Erfregel". Bestond al: 33 tuinen bij open zijgevels (hattem_houses.py, in de huismesh)
  en voorgevel-aankleding (dress()). Nieuw: `Tools/Terrain/build_hattem_erven.py` voor zij-/achtergevels en achtererven,
  op huizen_v2.json (box, gaps, flip, tuinen) + huizen_kit.json (deuren/ramen per gevel) + NWB-straten.
- **Gevonden (debug met tellers per afwijsreden):** eerste run 11 gevels: vaste kansen + 5 posities en 3 m straatafstand
  overal. -> straatafstand per soort weg (stegen/voetpaden 1,3 m, wallen 2,0 m, straten 2,6 m), 1-2 dingen per vrije gevel
  met posities om de 0,5 m. Toen 188 regentonnen (vulden alles op) -> regenton eigen kans 35 %. Achtererven liepen over
  straten (88 huizen hebben ook achter een straat) -> erf ingekort tot de straat; 40 m2 haalden smalle huizen nooit -> 24 m2.
- Resultaat: 101 gevels, 15 erven, 4 putten, 120 stukken; in het spel bekeken (houtstapels, tonnen, kippenren, putwip,
  waslijn). Erven in landmask vertrapt gras. GPU 15,19 ms, 60 fps (`docs/perf/2026-11-20_1746_*.md`).
- Volgende: NPC-routines open ruimtes.

## 2026-11-20 — Sessie 37: open ruimtes (werf, hof, varkenshof, wal, schuttersdoelen)
- Gebruiker: "ga verder" -> roadmap "Open ruimtes invullen" (ontwerp `docs/research/OPEN_RUIMTES_1535.md`).
- **Terrein:** de kuilen bij de Dorppoort waren al weg (`KEEP_AHN_MOAT = False`). Nieuw `OPEN_FILL` in
  build_hattem_heightmap.py: geul + kuil achter de Waterpoort binnen de muurring opnieuw ingevuld, alleen vanuit grond binnen
  de ring (2555 m2, gemiddeld 4,0 -> 4,9 m). Onder huizen alleen 006797 sterk veranderd (staat niet in de kaart).
- **Vormen:** `OPEN_SPACES` + `OPEN_PATHS` in build_hattem_blockout.py (blockout.json: alleen toevoegingen). Plattegrond met
  6 m-walgang en hellingen gecontroleerd met een eigen kaartscript (scratchpad).
- **Maskers:** werf eerst 35-75 % modder -> las in het spel als gras -> nu vooral pad met modder in vlekken; varkenshof modder;
  boomgaard/wal/moestuin gras; moestuin = akkerkanaal met bedrichting (masker 2); banen: strook van 3 m half pad (kort gras);
  groundmask3: geen keien/sporen in de open ruimtes.
- **Modellen (agents):** `erf_1535.py` (27 SM_Erf_, 0 fouten; daken planken want riet wil >= 45 graden) en `doelen_1535.py`
  (10 SM_Doelen_). Doelheuvel las in het spel als een donkere houtstapel -> 35-70 % van de plaggen helemaal gras.
- **Appelboom:** soort Appel in make_leaves.py / twigs_1535.py / setup_trees_pve.py (achteraan in de lijsten, zodat de zaadjes
  van de andere soorten gelijk blijven). Eerste versie ~8 m en ijl als een berk -> minder topgroei, zwaardere zijtakken, dichter
  blad, in de scatter schaal 0,62-0,78. Scatter `tuin`: rijen van 5,6 x 5 m met `keep_free` rond put/bijen/kippen/bank.
- **Plaatsing:** `setup_hattem_erven.py` (89 stukken). **Fout gevonden:** de props_1535-stukken kregen label `Prop_*` en werden
  niet opgeruimd (dubbel na een tweede run) -> nu `Erf_Prop_*`; telling via World Partition-descs: 89, geen dubbele.
- **Les:** `update_hattem_heights.py;setup_landscape_material.py;...` in één editorsessie gaf 2x een GPU-crash
  (DXGI_ERROR_DEVICE_HUNG) in setup_landscape_material; de crashmelder **herstart de editor met dezelfde opdracht**
  (`-RespawnedInstance`), waardoor er even twee editors tegelijk liepen. Elk script in een eigen editorsessie ging goed;
  CrashReportClientEditor na een crash meteen stoppen.
- Meting: GPU 15,13 ms mediaan, 60 fps, 1% low 53 (`docs/perf/2026-11-20_1712_*.md`). Vel `docs/lookdev/open_ruimtes_spel.jpg`.
- Volgende: roadmap "Erfregel" (toegevoegd als rest van dit punt), daarna NPC-routines open ruimtes.

## 2026-11-20 — Sessie 36: set dressing klaar, houtstapel v2
- Gebruiker: "ga verder" -> de open run van roadmap 6.
- Editor via WMI: `setup_decals.py;setup_hattem_deco.py`: 237 actors + 3135 instanties, 161 overgeslagen (geen grond/te
  steil), 1096 oude weg, 0 meshes ontbreken. 5 huizen niet in de kaart (bekend: 005832, 006062, 006080, 006797, 006858).
- `Saved/ew_cams_deco.py` struikelde over de instantie-houders (`HuisDeco_*` zijn ook AEWModularBuilding) -> filter op
  StaticMeshActor. De camerastanden van de eerste run klopten nog (actors staan op dezelfde plek).
- Opnames (`-game` + `ew.Cam` + `HighResShot`): onkruid (gras, paardenbloem) en modder bij de deur nu zichtbaar.
- **Houtstapel v2 (afwijking, in de roadmap):** blokken waren grijze zeskanten. Nu `log_block()` in kit_houses_1535.py:
  schors (`MI_Schors`, jolcham_oak_bark_01 via een nieuwe sleutel `dir` in sources.json) op de bolle kant, splijtvlakken
  MI_Eikenbalk, kopse kanten `MI_Kopshout` met UV per blok (hart -> midden van een atlascel, straal -> 0,2 m).
  `Kit.add(recalc=False)`: de stukken zijn open per materiaal, de richting komt uit de opbouw (zie sessie 34).
  Atlas `Tools/Textures/gen_kopshout.py` (2x2 schijven: onregelmatige jaarringen, krimpscheuren, hart, vergrijzing per cel).
  Hakblok (props_1535.py) met schors en kopshout-bovenvlak.
- **Gevonden:** eerste versie zalmroze in het spel; een tint van 0,66 gaf maar 5-9 % verschil (belichting compenseert) ->
  de kleur in de textuur zelf donkerder/bruiner gemaakt en de tint minder blauw.
- Meting: GPU 15,07 ms mediaan (was 15,16), 60 fps, 1% low 53 (`docs/perf/2026-11-20_0934_*.md`).
- Vel `docs/lookdev/set_dressing_spel.jpg`. Volgende: roadmap 7 (detail naar de hoofdgebouwen).
- **Stap 7 opgedeeld (7a-7d) na opnames:** camera's bij de herberg vielen in de daken (dichte bebouwing; later met de
  lijntest in de editor). De Markt bleek een kaal plein van ~45 x 55 m met kramen alleen in een strook aan de westkant
  (plattegrond `Saved/markt_kaart.png` uit blockout.json, script in de scratchpad).
- **7a Markt:** 19 kramen (vier rijen), `SM_Markt_Kleed`/`_Kleed_Groente` (kleed met hoopjes kool, rapen, uien),
  modder-decals uit de bouwset via `asset_path("Kit_...")` met schaal, zonder botsing/schaduw, tweede kar. Kleed eerst
  MI_Linnen -> wit papier op de keien -> `MI_Kleed` (grauw). Maaiveld op de Markt ~5,3 m: `ew.Cam` op z 420 zat onder
  de grond, 700 = ooghoogte. Opname recht van boven: `ew.Cam x y 4500 -89 0 85` (beeld boven = oost).
- Meting startplek GPU 15,10 ms / 60 fps; op de Markt 54 fps, GPU 15,84 ms, 1% low 26 (camera springt na 25 s; eerste
  meting met deze camera). Vel `docs/lookdev/markt_7a_spel.jpg`. Volgende: 7b herberg.
- **7b herberg:** dress() krijgt een blok voor de rol herberg (vanaf de hoek het verst van de deur: tonnen, tafel,
  drinkbak + paal); nieuwe bouwset-onderdelen `SM_Kit_Drinkbak` (water = MI_Lood) en `SM_Kit_Paal_Ring` (torus_bm).
  Camera's: `Saved/ew_cams_herberg.py` rekent vanaf de drinkbak (9 m de straat over = in het huis aan de overkant).
- **Gevonden (opnames):** (1) een kar pal voor de herbergdeur = de kar van de smidse (HOUSE_PROPS -W/2-1,5 = herbergkant)
  -> +W/2; twee oude blokmodel-tonnen dubbel -> weg; `setup_hattem_blockout.py --props-only` (daarna setup_hattem_market.py
  --no-import, die ruimt de 21 oude blokmodel-kramen op). (2) een bank pal voor de deur = NPC-bank uit setup_npcs.py
  (+-(W/2-1,3), deur op +3,17) -> banken aan de tafel, positie uit huizen_deco.json, decoratiebanken weg. (3) proef om
  19.30: een zittende NPC zweefde op tafelhoogte (capsule tegen de tafel) -> tafel zonder botsing (instantie); twee NPC's
  bleven staan in de zijsteeg: het doel van eten/drinken was het midden van het huis -> punt 0,9 m voor de tafel.
  (4) buitenste bank keek van de tafel af -> 180 graden gedraaid. Nu zitten drie NPC's aan de tafel te drinken.
- **7c hoofdroute:** `main_street(h)`: voorgevelpunt < 8 m van de lijn Dijkpoort -> Markt -> kerk, of in het Markt-vak en
  naar het midden gekeerd. Hogere drempels voor luifel/uithangbord/stoep (zelfde aantal rng-trekkingen) en x1,7 voor
  ton/hout/bank in dress(). huizen_kit.json: 10 huizen anders, rest gelijk (vergeleken). Export 245 huizen 16,5 min;
  import 245 + 20 ongewijzigd, 0 mislukt; bouwset 19.429, deco 254 actors. Opnames langs de route; geen meting (13
  stukken erbij). Les: een opname van een straat van 8 m breed met `ew.Cam` valt snel in een gevel; neem punten op de
  routelijn zelf.
- **Feedback gebruiker:** "markt ziet er goed uit, mag wel diverser"; "het water gedruip onder de ramen ziet er overal
  het zelfde uit"; later meer diversiteit aan spullen/materialen bij huizen -> roadmap 7a2, 7a3, backlog.
- **7a3 regenstrepen v2:** atlas 8 cellen (4096 x 1024), `build_decal(..., cells)`, `regen_pick()` (hash, geen c.rng ->
  huismodellen gelijk, geen huizenexport nodig: alleen bouwset-export + `hattem_houses.py` voor huizen_kit.json ->
  editor `setup_decals.py;import_assets.py --filter SM_Kit_Decal_Regen;setup_hattem_kit.py`). 18.591 onderdelen.
- **7a2 Markt diverser:** acht nieuwe modellen en zes kramen anders ingericht (zie roadmap). Drie rondes op beeld:
  appels -> deels geelgroen + steeltje, kippen MI_Riet-bruin, kruidenbossen als 9 stengels met blad, klompen opnieuw
  gevormd (uv-bol vervormd: spitse opgewipte neus, hoge hiel, platte zool, opening MI_Pekel). Klompen eerst gecontroleerd
  met een Blender Workbench-render van één collectie (UCX_ verbergen), dat is sneller dan een Unreal-ronde.
- Eén `-game`-run crashte met DXGI_ERROR_DEVICE_REMOVED vlak na het laden (net na nieuwe materialen); opnieuw gestart ging
  het goed. Niet verder uitgezocht.
- Les: heredocs met veel Python-quotes braken in Git Bash ("unexpected EOF"); patchscripts met de Write-tool in de
  scratchpad zetten.
- **7d kerkhof:** onderzoek (WebSearch): skeletten aan noord- en zuidkant van de kerk in Hattem, houten tekens buiten,
  zerken in de kerk, kerkhofmuren pas ~1600 -> vlechthek. Vorm met een afstandscheck (>= 2,25 m van elk huis; eerste
  versies raakten 3 huizen; de kerk ligt verder oost dan ik van de kaart aflas: altijd uit de footprint rekenen).
  Maskers alleen rond de kerk veranderd (pixelvergelijking: landmask 4338 px, landmask3 3635 px, landmask2 0).
  Assets eerst in Blender bekeken (`render_collection.py` met schaal): vlechthek te open -> 15 rijen; in het spel:
  grafheuvels leken keien -> lager, kleinere kluiten, MI_Graf donkerder. Stenen kruizen kwamen er eerst niet uit
  (voorwaarde te streng) -> vaste band. Droge test van de planning zonder Unreal (unittest.mock voor `unreal`).
  GPU 15,14 ms, 60 fps (`docs/perf/2026-11-20_1331_*.md`).
- Volgende: stap 7 is af; volgende open punt: "Stap 3 naar 60 fps los" of stap 8 (keuze gebruiker).
- **Fps stap 3d:** loopmeting 53-55 fps, dynres vast op 58 %; GPU-uitsplitsing (`r.GPUCsvStatsEnabled 1`):
  NaniteVisBuffer 3,2 ms bovenaan. A/B binnen één run met nieuw `Run-ABTest.ps1` (markering `t.MaxFPS 20`) en
  `csv_segments.py` (knipt op EVENTS; volledige kopregel onderaan het CSV bij `csvprofile start`; `-File` geeft geen
  string-arrays door -> varianten met `|`; CSV van `csvprofile` landt in <project>/Saved/Profiling/CSV).
  DicingRate 4 + MaxPixelsPerEdge 2 ingevoerd (geen zichtbaar verschil, ook recht voor een muur). Render thread wacht
  6,5 ms op occlusieresultaten; zonder occlusiequeries +1,75 ms GPU. Haarfysica (StableRodsSystem op 2 Taro-NPC's,
  gevonden met `fx.Niagara.DumpComponents`) maar 0,1-0,25 ms. Lopend nu 57 fps; rest is een keuze voor de gebruiker.

---

## 2026-11-19 — Sessie 35: decals v2 (roet, vochtrand, herstelplekken)
- Gebruiker: "ga verder" -> roadmap 4b.
- **Vochtrand in de shader** (afwijking, in de roadmap gezet): VERWERING_KLEUR in `setup_building_materials.py` krijgt een
  lijn waar het vuil-kanaal R (lineair) ~0,6 is, gerafeld met de ruis; eronder 30 % donkerder en natter, erboven een
  zoutrand (Ns-strepen). Regenstrepen komen niet boven 0,45, dus geen valse lijnen; daken hebben R*0,3. Parameter
  `Verwering_Vocht` (standaard 0; baksteen/kalk 1, leem/tufsteen 0,8, zandsteen 0,7). M_EW_Surface 290 PS-instructies.
  De "Failed to compile" van M_EW_Surface tijdens het script zijn tussentijds (nagerekend met `Saved/ew_check.py`).
- **Roet/herstel als vlakjes:** `make_decals.py` -> `roet_atlas.png`, `herstel_atlas.png`; `kit_houses_1535.py`
  `SM_Kit_Decal_Roet_A..D`, `_Herstel_A..D` (83 onderdelen); `hattem_houses.py`: `door()` (begane grond) en `window()`
  (bakstenen, ~30 %) zetten kandidaten in `c.herstel`; `resolve_herstel` laat alleen die toe die geen opening in dezelfde
  gevel raken en onder de goot blijven. 161 roet, 459 herstel; regenstrepen gelijk (4135) = huizen verder ongewijzigd.
- **Gevonden:** eerste opnames lieten bijna niets zien. Crop: losse bakstenen staken door het roetvlak (Nanite-
  displacement + gevelvervorming > 1,5 cm). Oplossing: WPO in M_EW_MeshDecal = normalize(camera - punt) * 6 cm (beeld-
  positie blijft gelijk). `CameraVectorWS` in de WPO compileerde niet (grijs standaardmateriaal, 0 PS-instructies); met
  CameraPositionWS - WorldPosition wel. Ook de regenstrepen op baksteen zijn nu duidelijk.
- Herstelplekken: lichter/roder viel weg tegen de bonte baksteen (een vermenigvuldiger maakt de stenen niet gelijker) ->
  donkerder en roder (x1,0/0,76/0,68).
- Camera's bij decals: `Saved/ew_cams.py` (editor) rekent uit huizen_kit.json + huis-actor een camerastand uit.
- Meting: GPU 15,00 ms (was 14,94), 60 fps, 1% low 43 (`docs/perf/2026-11-19_1658_*.md`). Vel `docs/lookdev/decals_v2_spel.jpg`.
- Volgende: roadmap 4c (trim sheet), 6 (set dressing).
- **4c (begonnen):** zandsteen-trim-sheet `gen_trim_steen.py` (numpy, uit worn_rock_natural_01; indeling in sources.json
  rol ZandsteenTrim: strips/joints), `trim_uv` in hattem_houses.py (U langs de balk in m met vaste verschuiving uit de plek,
  V over het hele vlak in de best passende strook), MI_ZandsteenTrim met Module = 2 m. Bouwset-json bleef gelijk.
  De import van 245 huizen werd na 51 door Claude Code gestopt (geheugendruk, editor mee dicht).
- Variabele CLAUDE_CODE_DISABLE_BG_SHELL_PRESSURE_REAP staat als gebruikersvariabele, maar deze sessie startte zonder;
  daarom Unreal via WMI (`Invoke-CimMethod Win32_Process Create`) los van de shell gestart: import 194 + 71 ongewijzigd, 0
  mislukt (de editor bleef na QUIT_EDITOR nog lang hangen).
- **Gevonden:** blokkerige onderrand op de dorpels = verkeerde strook. Unreal keert bij FBX de V om als 1 - v in de ruwe
  UV (hier meters); met TegelY 2 m schuift dat een half blad. Opgelost met parameter `VerschuifV` (0,5 op
  MI_ZandsteenTrim) in de shift-knoop van M_EW_Surface, zonder de huizen opnieuw te importeren. Les: bij een trim sheet met UV in
  meters de V-omkering van de FBX-import meenemen. Zoutrand v2: 0,3 i.p.v. 0,55 en breder/zachter.
- Meting: GPU 15,58 en 15,16 ms (twee runs; was 15,00) -> binnen de ruis (`docs/perf/2026-11-19_2348/2350_*.md`).
- Volgende: roadmap 6 (set dressing rond de huizen).
- **Set dressing (roadmap 6, begonnen 2026-11-20):** dress() in hattem_houses.py (eigen random.Random per keuze; een
  lineaire hash koppelde opeenvolgende keuzes: alleen gras, nooit houtstapel B), `huizen_deco.json`, `setup_hattem_deco.py`
  (lijntest; stukken > 0,5 m van het huisnulpunt vallen weg: 70 van 1194). Brandnetels zijn nooit geïmporteerd ->
  GrassMedium01/Dandelion01/Celandine01; die meshes zijn maar ~14 cm hoog -> plukjes van 2-3 op schaal 1,2-2.
  Eerste run: ton/bank/hout goed op de grond; modder te zwak. Tweede run hing op "Waiting for ZenServer" (geheugendruk);
  mijn wachtlus (550 s) startte intussen de opnames al -> twee editors tegelijk. Les: wachten op het proces, niet op tijd.

---

## 2026-11-19 — Sessie 34: kerkfouten uit BugIt
- Gebruiker: "check bugit, er zitten fouten in de kerk model, ga daarna verder met de roadmap".
- BugIt-bestanden: `Saved/BugIt/WindowsEditor/_00000*.txt` (plek + draaiing) en `Saved/BugIt/WindowsEditor.png` (alleen de
  laatste opname). Twee plekken bij de kerk: 7416 3905 622 (zuidportaal) en 6334 958 624 (vensters en steunberen).
- **Oorzaak 1:** dagkanten (vensters, portalen) waren onzichtbaar: `hattem_walls.Part.add` doet `recalc_face_normals`; op de
  losse, open dagkant-stroken die `absorb` na de boolean per materiaal afsplitst, gokt dat de richting -> omgekeerd -> in
  Unreal weggefilterd (doorkijk de kerk in, zwart). Oplossing `Part.add(recalc=False)` vanuit `absorb` (hattem_church; de
  watermolen gebruikt dezelfde functie). Poorten gebruiken het boolean-object direct en hadden dit niet.
- **Oorzaak 2:** steunbeer-afdekking was een wig (naar achteren nul dik, 3 cm overstek) -> van opzij een losse schuine
  plank. Nu een even dikke dekplaat; de onderste trap is achter de bovenste vlak (liep eerst tot de muur schuin door).
- **Les / gereedschap:** in Blender met Workbench + `show_backface_culling` renderen toont wat Unreal wegfiltert (Cycles
  tekent achterkanten gewoon). Raycast vanuit de camera vond het vlak bij een pixel.
- Kerk en watermolen opnieuw gebouwd, geëxporteerd, geïmporteerd (0 mislukt); in het spel op de BugIt-plekken bekeken.
- **Decals v1 (roadmap 4a):** regenstrepen onder de dorpels als vlakjes in de bouwset (`SM_Kit_Decal_Regen_A..D`, 1 x 1 m,
  nulpunt boven, schaal = breedte/lengte, 1,5 cm voor de gevel; variant uit het huis-id, geen rng -> huizen bit-gelijk).
  4135 plaatsingen, 18.608 onderdelen totaal. Texture `make_decals.py` (numpy/scipy), materiaal `setup_decals.py`.
- **Gevonden (veel rondes):** (1) Deferred Decal gaf eerst "Failed to compile" (tussentijds, blend nog Opaque); daarna
  compileerde het (363 instructies) maar niets was te zien, ook geen projectie-DecalActor of losse mesh-decal-actor ->
  overgestapt op Modulate (onverlicht). (2) Een uitgang "RGBA" van de texture-knoop bestaat niet: los "RGB" en "A"
  aansluiten. (3) Vooral: de texture was te zwak (onder de bovenste 4 cm gemiddeld < 0,16 dekking); sterker gemaakt
  (gemiddeld 0,35-0,5 in de bovenste 30 cm). Diagnose met tijdelijke shadercode (UV als kleur, alfa als kleur, vaste
  waarde) via `Saved/ew_check.py`; witte testmaterialen lieten zien dat de vlakjes goed staan.
- Proefobjecten `EW_DecalTest_*` weer uit de kaart (setup_decals.py ruimt ze op).
- Meting: GPU 14,94 ms (was 14,83), 60 fps, 1% low 45 (`docs/perf/2026-11-19_1034_*.md`).
- Volgende: roadmap 4b/4c/6.

---

## 2026-11-19 — Sessie 33: bouwset ronde 2 en shaders v2 in het spel
- Vervolg van sessie 32 (export was klaar; de wachttaak werd door Claude Code gestopt wegens geheugendruk).
- Unreal los gestart (Start-Process zonder wachten, aparte wachter): import bouwset 71 / 6 ongewijzigd / 0 mislukt, huizen
  245 / 20 / 0; `setup_hattem_kit.py`: 240 huizen, 14.556 onderdelen, 0 meshes ontbreken (5 huizen niet in de kaart, bekend).
- `setup_building_materials.py` apart: klaar. 19 meldingen "Failed to compile ... missing input 1 (UV)" bij
  M_EW_GlasInLood zijn tussentijds (vorige goede run had er 14; nu meer knopen); in het spel klopt het glas.
- Opnames: `docs/lookdev/bouwset_v2_shaders_v2_spel.jpg`. Een oude dakcamera (cams4 #2, z 1505) staat nu tegen een dak;
  nieuwe overzichtscamera's: `-12600 -9300 2600 -30 -10 55` en `-14600 -2600 1900 -28 80 55`.
- Meting (vaste camera bij 005824): GPU mediaan 14,83 ms, 61 fps, 1% low 48 (`docs/perf/2026-11-19_0841_*.md`).
- **Les:** in PowerShell zijn variabelen hoofdletterongevoelig (`$S` overschreef `$s` in de opnamelus).
- `CLAUDE_CODE_DISABLE_BG_SHELL_PRESSURE_REAP=1` als gebruikersvariabele gezet (gebruiker); werkt vanaf een nieuwe sessie.
- Volgende: roadmap stap 4-6 huizen (trim sheet, decals, set dressing).

---

## 2026-11-19 — Sessie 32: 3D voor tufsteen, zandsteen, pannen en leien
- Gebruiker: eerst 3D voor tufsteen/zandsteen/pannen, dan de volgende bouwset-onderdelen, dan shaders verbeteren, dan
  het volgende roadmappunt.
- Hoogtekaarten: fotoscans hebben al een Poly Haven-disp (roof_09, worn_rock_natural_01, roof_slates_02); verdeling
  (min/gemiddeld/sd): pannen 0/0,50/0,20, zandsteen 0/0,64/0,13, leien 0,04/0,49/0,13, tufsteen 0/0,82/0,24 -> Midden.
- M_EW_Surface: displacement = 0,85 + (H - DiepteMidden) * Diepte * masker (Custom-knoop met VertexNormalWS).
- **Gevonden:** (1) een golvend wit lint langs een dakrand in een opname van bovenaf. Eerst gedacht: de zijkant van het
  pannenpakket -> DiepteMinNz 0,3 en daarna 0,45 hielp niet. Test met baksteen op Diepte 0: rand recht -> het is de
  bakstenen gevel van het buurhuis. DiepteMaxNz 0,4 (alleen verticale muurvlakken) houdt bovenvlakken plat; het
  silhouet van de gevelrand blijft van bovenaf licht golven (uitstekende stenen; vanaf de straat onzichtbaar).
  (2) Zwevende camera's (BugItGo z 900 + ew.Cam) zijn nodig voor daken in smalle straten.
- Meting (zelfde plek als sessie 31): GPU mediaan 14,95 ms, 60 fps, 1% low 47 (`docs/perf/2026-11-19_0022_*.md`).
- Volgende: bouwset-onderdelen (korbelen, schoorstenen, dakkapellen, muurankers, luifels).

---

## 2026-11-18 — Sessie 31: bouwset op alle huizen, 3D-baksteen (Nanite-displacement)
- Gebruiker: "mooi ... je mag ook verder" + bakstenen "meer 3d ... alsof iedere steen een eigen mesh is".
- **Alle huizen:** `KIT_HOUSES = {"all"}`; build 177 s, 9302 onderdelen; export 245, import 242 (+23 ongewijzigd);
  `setup_hattem_kit.py`: 240 huizen, 9083 instanties. 5 huizen hebben geen actor in de kaart (nooit geplaatst).
  Bakstenen huizen gecontroleerd in Blender (kozijnen in de uitsparing, natuurstenen dorpels, luiken).
- **3D-baksteen:** `make_displacement.py` (ImageMagick) -> `T_Baksteen_*_Disp`; M_EW_Surface: Hoogte (grijs, geen
  blokcompressie) + Diepte (standaard 0 = plat), tessellation, 1,6 cm, center 0,85, fade; Diepte 2 voor baksteen.
- **Gevonden:** (1) `unreal.MaterialProperty` heeft geen MP_DISPLACEMENT (UMETA(Hidden)); `cast`/constructor werken niet ->
  C++ `ConnectMaterialDisplacement` (ExoworldEditor). (2) Het materialenscript liep eerst halverwege vast; editor meteen
  gestopt vóór `setup_hattem_kit.py` alle vuile pakketten opsloeg (M_EW_Surface op schijf bleef de oude). Les: materialen
  apart draaien. (3) 70 meldingen "Custom missing input" bij het opbouwen zijn tussentijds (stonden ook in de goede run).
  (4) Diepte 1 (voeg 1,4 cm) was in het spel nauwelijks te zien; test met Diepte 8 bewees dat het werkt; gekozen 2.
- **Meting** (L_Hattem_1535, 1440p DoelPC, vaste camera bij 005824): GPU mediaan 14,81 ms (aan) / 14,87 ms (uit).
- Claude Code stopte een wachtscript wegens geheugendruk (Unreal 7+ GB tijdens de import); niets mis met het script.
- Volgende: gebruiker beoordeelt; 3D voor tufsteen/zandsteen/pannen; volgende bouwset-onderdelen.

---

## 2026-11-18 — Sessie 30: huizen half-modulair (bouwset), proef op 4 vakwerkhuizen
- Gebruiker: fps voor later; "huizen modulair ... ieder huis een eigen bestand?"; "hoge realisme het belangrijkst".
  Keuze en redenen in DECISIONS.md (bouwset + instanties, muren/daken per huis; geen bestand per huis nodig).
- **`kit_houses_1535.py`** -> `Art/Blender/Era1500/Architecture/Kit/Kit_Huizen_1535.blend`, 60 onderdelen `SM_Kit_*`:
  kozijnen als verstek-loft van een profiel (sponning, fases), middenstijl/kalf, toognagels, duimen; glas-in-lood met
  losse ruitjes (9,5 x 13,5 cm, tot 1,2 graad scheef) en loodstrips als geometrie, brugstaven; luiken (breed -> `_Half`);
  deuren L/R met V-naden, hengsels, spijkerrijen, ring, sleutelschild, drempel. Hout MI_Eikenbalk (nerf langs het stuk).
- **Glas-truc:** M_EW_GlasInLood tekent lood uit de UV's; kit-glas heeft alle UV's op (0,0636; 0) = midden van een ruit,
  dus geen getekend lood (het lood is geometrie) en de kaarsgloed blijft. **Nieuw `MI_Lood`** (gen_materials_1535.py
  `lead`, setup_building_materials.py): dof blauwgrijs met witte uitslag (MI_IJzer roestte).
- **Maten:** eerst vaste maten -> vensters te klein in de vakken. `EW_KIT_LOG=1 hattem_houses.py --kit -` logt alle
  gevraagde maten (4934); catalogus = basismaten waarmee elke vraag met hoogstens 15 % rek past (STRETCH); het huis
  plaatst met schaal (1, sy, sz). Kruis 10, klooster 10, tweelicht 9, enkel 5 maten; deuren 4.
- **`hattem_houses.py`:** `KIT_HOUSES`/`--kit`; window()/door() maken bij kit-huizen een plaatsing (matrix + schaal);
  finalize: de vervorming als functie `warp`, elke plaatsing volgt het veld (positie + assen); schrijft
  `Art/Terrain/Hattem_1535/huizen_kit.json`. Gewone huizen bit-gelijk nagerekend (005824, 006370).
- **Unreal:** `AEWModularBuilding` (ExoworldWorld, ISM per onderdeel, geen botsing, patroon AEWScatterCell),
  `Tools/Unreal/setup_hattem_kit.py` (HuisKit_<id> op de plek van Huis_<id>; Blender -> UE: y spiegelen, x100,
  `make_rot_from_xz`). Lookdev: `Tools/Blender/lookdev_kit.py`, `lookdev_houses.py --kit <kit.blend>`.
- **Gevonden:** (1) open luik van een breed licht hing voor het buurvenster -> tweedelig zoals de oude code.
  (2) import `--filter SM_Huis_` importeerde 242 huizen: hun FBX in Art/Export was nieuwer dan Unreal (oude export nooit
  geïmporteerd); nu gelijk met de bron. (3) 6 oude assets `SM_Kit_Luik_Klooster_*` (zonder _Half) zijn wees in Content.
- Proef in het spel (Hattem 10 uur): onderdelen op hun plek, glas weerspiegelt per ruitje anders. Huis-meshes 17-31 %
  minder driehoeken, bouwset 15 MB eenmalig.
- **Les:** opnames in smalle straten: camera op 2,5-4,5 m van de gevel met groothoek (fov 90), anders sta je in het buurhuis.
- Volgende: gebruiker beoordeelt; daarna alle huizen en de volgende onderdelen.

---

## 2026-11-18 — Sessie 29: watermolen v3 (stap 5 van 5)
- **Gevonden:** `hattem_watermill.py` v1 startte niet meer sinds kerk v3 (`bm_to_object` en `Group()` zonder Part zijn weg).
  Dat geldt ook voor 6 andere generators -> nieuw roadmappunt "Generators repareren na kerk v3" (volgende stap).
- **`hattem_watermill.py` v3** herschreven op `hattem_walls.Part` + `finish` en de helpers van de kerk (`Openings`,
  `cut_object`, `absorb`) en `organic_1535` (`hewn`, `pole`, `nail`, `rope`). Drie Parts: riet (raster 0,5 m, eigen
  vervorming: bulten tot 8 cm, golvende dakvoet, nok zakt 9 cm), muren (raster 1,1-1,2 m, golft 3 cm) en kleine stukken
  (hout, ijzer, keien, mortel; geen raster). Rad/goot/lager (y > 3,7 m) worden niet vervormd, zodat het rad rond blijft.
- Nieuwe materiaalslots: MI_Graszode (nok), MI_Eikenbalk (gehakt hout), MI_Tufsteen (veldkeien, molensteen),
  MI_Kalk (mortel), MI_IJzer, MI_Linnen (touw). Alle bestonden al in Unreal.
- **Lookdev:** `Tools/Blender/lookdev_mill.py -- --tag v1|v3` (camera's overzicht/rad/goot/erf/oost); v1 bewaard als
  `Saved/Lookdev/Molen/Hattem_Watermolen_v1.blend` (lokaal). Vellen `docs/lookdev/molen_v3_voor_na.jpg`, `molen_v3_spel.jpg`.
- **Gevonden en opgelost:** (1) veldkeien zagen eruit als losse scherven: punten van de convexe vorm lagen te diep in de
  muur -> 22 punten dicht bij de schil, drie rijen dicht op elkaar, mortelband (MI_Kalk) erachter. (2) roze vlekken door het
  riet: de muurtop lag bij de goot maar 3 cm onder het rietoppervlak -> schuine bovenkant van de romp 30-45 cm lager (midden
  in het pakket). (3) naad op de topgevel tussen muurdoos en gevelprisma -> één gesloten vijfhoekige romp. (4) schoren van de
  goot zweefden naast de schuine palen -> y van de schoor volgt de paal.
- Unreal: 1 geïmporteerd, 0 mislukt, 148.680 driehoeken. Opnames in `-game` (Hattem 10 uur) met `ew.Cam`.
- **Les:** `-EWExec` werkt alleen in de editor (plugin EWVegetationTools); in `-game` is het `-ExecCmds="a,b,c"` (komma's).
  Molen in Unreal: actor op (-95900, 94800), yaw -51; lokaal (lx, ly) -> UE (lx, -ly) x 100, dan draaien.
- **Generators gerepareerd na kerk v3:** `Tools/Blender/generators/church_kit_v1.py` = de v1-versie van `hattem_church.py`
  (git `8c597d8^`) zonder build; props, poorten, poortdelen, poortomgeving, gate_passage, Dijkpoort, voorpoort, bolwerk en
  boerderijen importeren daaruit (`import church_kit_v1 as hc`). Nieuw: `Tools/Scripts/regen_compare.py` (`blender -b
  --factory-startup -P Tools/Scripts/regen_compare.py -- <module> <testmap>`): build naar een testmap, vergelijkt per collectie
  objecten/hoekpunten/vlakken/coördinaat-vingerafdruk met de bestaande .blend. Alles gelijk, behalve de Dijkpoort (cm's): die
  .blend was al ouder dan de laatste wijziging aan `gate_passage.py`. Niets overschreven.
- **Les:** wie een gedeelde module (hattem_church) ombouwt, moet eerst `grep` doen op alle importeurs en die met
  `regen_compare.py` nalopen.
- Volgende: keuze gebruiker (60 fps stap 3, of v3 stap 2 modulaire kit).

---

## 2026-11-18 — Sessie 28: kerk v3 (stap 4 van 5)
- **`hattem_church.py` v3** gebruikt nu `hattem_walls.Part` + `finish` (zoals het kasteel): Bevel/Weighted Normal, vertexkleur
  'Verwering' (vuil onderaan, mos op dorpels en aan de noordkant, zwarte korst op tufsteen, leien met mosvlekken), een
  vloeiende vervorming (4,5 cm) en doorgezakte nokken (`ROOF_SAG`: schip 11 cm, toren 5, Mariakapel 6; lessenaarsdaken
  zakken tussen de spanten). Maten, draaipunt en de 6 grote UCX-vormen zijn gelijk aan v1 (nu 111 UCX met plintstukken).
- Nieuw: plint met waterlijst (open bij de deuren; de tufsteen torenplint blokkeerde in v1 het westportaal), gootlijst met
  klossen, schuine dagkanten (extra snijvorm), brugstaven, oculus, plankendeuren met hengsels/ring/drempel, tufblokken en
  steigergaten in de toren, galmborden, dakruiter (aanname), kruisen, haan, loden nokken.
- **Lookdev:** `Tools/Blender/lookdev_church.py -- --tag v1|v3` (5 vaste camera's); v1 bewaard als
  `Saved/Lookdev/Kerk/Hattem_Kerk_v1.blend` (lokaal). Vellen `docs/lookdev/kerk_v3_voor_na.jpg`, `kerk_v3_spel.jpg`.
- **Gevonden en opgelost:** (1) muren verdwenen na de boolean: de schuine dagkant overlapt de rechte snijvorm -> EXACT met
  `use_self`. (2) schaduwvegen op de bakstenen toren: lange dunne driehoeken rond de steigergaten, na de vervorming niet vlak
  -> snijraster in x, y en z (1,5 m). (3) 60k nul-vlakjes in zandsteen door het raster door maaswerk -> alleen baksteen/tuf/
  leien in drie richtingen, zandsteen alleen horizontaal (dagkanten moeten met de baksteen meebuigen), hout/ijzer/glas niet.
  De resterende nul-vlakjes (validator-waarschuwing) komen van de afschuining op kleine stukjes; Nanite laat ze vallen.
  (4) in het spel: een zandstenen zuiltje tussen de galmgaten lag in het muurvlak (lichte streep) -> weg.
- Unreal: 1 geïmporteerd, 0 mislukt, 356k driehoeken; opnames in `-game` met `ew.Cam` (Hattem 10 uur).
- Volgende: stap 5 watermolen v3.

---

## 2026-11-17 — Sessie 27: texture streaming (roadmap 3b)
- **Symptoom:** de bakstenen put op de Markt bleef in `-game` een roze/wazige vlek. `InvestigateTexture T_Baksteen_Groot_D`
  bij de put: gewenst 64x64 (mip 7), en de put stond niet bij de verwijzingen (alleen het plakkaat bij de Dijkpoort).
- **Uitgesloten:** UV-dichtheid van de mesh (100 = 1 UV per m, goed), materiaal, mesh die nog compileert, de cache van
  materiaal-textures (`r.Streaming.EnableTexturesSamplingStreamingCache` staat standaard uit).
- **Nieuw testcommando `ew.StreamDebug <meshnaam-deel> [refresh]`** (`EWTestCommands.cpp`): per component statisch/dynamisch,
  compileert, en welke textures (texelfactor) hij aanmeldt; `refresh` = `NotifyPrimitiveUpdated`. De put meldde de baksteen
  vanaf de eerste seconde wél, en met `refresh` werd hij meteen 256x256.
- **Oorzaak (engine, UE 5.8):** `FRenderAssetStreamingManager` zet per texture één keer per level `LevelIndexUsage` als de
  statische data van een level klaar is (StreamingManagerTexture.cpp); een texture die dan nog niet in de streamer zit (in een
  editor-build laden textures asynchroon), wordt overgeslagen. Statische verwijzingen van dat level tellen daarna nooit mee.
  Een eerste, gerichte controle (per component `GetAssetComponents`) liet zien dat het breed is: huizen misten 12-15 van
  28-32 textures, muren 9 van 12, ook het water. Die controle crashte wel: `GetAssetComponents` heeft een `check()` die faalt
  voor textures die nog in de wachtrij van de streamer staan.
- **Oplossing:** `Source/ExoworldCore/Private/EWStreamingAudit.cpp`: 6 s nadat een level zichtbaar is, worden zijn statische
  meshcomponenten opnieuw aangemeld (gaan als dynamisch verder), in stukjes van ~1 ms per beeld. Cvar `ew.StreamAudit`
  (1 = aan). Bij het laden van Hattem ~600 componenten in 12 cellen.
- **Gemeten** (loopmeting 1440p DoelPC, 4 runs om en om): uit 72,7 / 76,1 fps, aan 74,3 / 73,6 fps; game thread 10,5-11,1 ms
  in beide; streaming-pool ~10 MB voller (scherpere mips). Voor/na: `docs/lookdev/streaming_put_voor_na.jpg`.
- Ook: `FCoreDelegates::OnPostEngineInit` (deprecated) vervangen door `GetOnPostEngineInit()`.
- **Les:** wazig materiaal op één object terwijl andere objecten met dezelfde texture scherp zijn: `InvestigateTexture
  <naam>` en kijk of het object bij de verwijzingen staat; `ew.StreamDebug <mesh> refresh` bewijst of het aan de aanmelding ligt.
- **Les:** na een crash in `-game` blijft `CrashReportClientEditor.exe` de DLL vasthouden (link faalt, daarna "Incompatible
  or missing module" bij starten). Eerst dat proces sluiten.
- Volgende: stap 4 kerk v3.

---

## 2026-11-16 — Sessie 26: rekwisieten v3 (stap 3 van 5)
- **`Tools/Blender/generators/organic_1535.py`** (nieuw, gedeeld): `hewn` (gehakte balk/plank, MI_Eikenbalk-stroken),
  `pole` (ronde, kromme paal), `staves` (losse duigen: breedte +-15 %, ongelijke kop, kieren), `hoop` (scheve band),
  `board_disc` (bodem van planken), `rope` (getwijnd, ook gesloten ring), `wicker_wall` (vlechtwerk: rijen om en om
  voor/achter 16 staken, ovaal en scheef), `grid_surface`, `sweep_block` (steen langs een boog), `nail`. Zaad per asset.
- **`props_1535.py`:** SM_Prop_Ton (22 duigen, planken bodem/deksel in de kroos, 6 scheve hoepels, spon) en
  SM_Prop_Kuip (18 duigen, oren met gat voor de draagstok, planken bodem).
- **`market_1535.py`:** schragen/tafelbladen gehakt met ongelijke planken, kieren en spijkers boven de schragen (bovenkant
  blijft op TABLE_H +-4 mm); palen en latten krom (`stok`, `paal`); luifels bollen ongelijk (ruis op de doorhang). Put:
  schacht licht scheef en bollend met voetverbreding, bovenrand niet waterpas, 8 losse zandstenen randblokken met voegen,
  gehakte stijlen/voetplaten/korbelen met toognagels, windas met 22 windingen touw, duigen-emmer, dak van 7 ongelijke
  planken per kant met latten over de kieren en spijkers. Manden via `wicker_wall` + getwijnde rand/hengsel; haringvat
  uit duigen. Nieuw soort 'plat' (geen gladde shading: duigen leken kussentjes). Kraam_Open: kleed 14 mm boven het blad
  (spijkers staken erdoor). Nieuw materiaal `MI_EikenbalkGrijs` (setup_hattem_market.py).
- **Lookdev:** `Tools/Blender/lookdev_props.py -- --tag v2|v3` (camera's uit de omhullende); vel
  `docs/lookdev/rekwisieten_v3_voor_na.jpg`. Unreal: 21 + 15 geïmporteerd, 0 mislukt; 75 marktstukken opnieuw geplaatst.
  Tri's: put 18k, manden 12-17k, kramen 4-13k (Nanite).
- **Gevonden:** in `-game` bleef de bakstenen schacht een roze vlek. UV's gecontroleerd (ook in de FBX: goed);
  `r.TextureStreaming 0` maakt alles wazig (geen test), `r.Streaming.FullyLoadUsedTextures 1` geeft scherpe stenen ->
  texture streaming kiest de laagste mip voor deze nieuwe mesh. Opnames `rekwisieten_v3_spel.jpg` zijn met die
  instelling gemaakt. Op de roadmap gezet als 3b. **Les:** wazig/egaal materiaal op een nieuw asset eerst testen met
  `r.Streaming.FullyLoadUsedTextures 1` voordat je UV's gaat zoeken.
- Volgende: 3b texture streaming, daarna stap 4 kerk v3.

---

## 2026-11-16 — Sessie 25: bruggen en beschoeiing v3
- Roadmappunt "Bruggen, beschoeiing, rekwisieten, kerk en molen v3" opgedeeld in vijf stappen (bruggen, beschoeiing,
  rekwisieten, kerk, watermolen); stap 1 en 2 klaar.
- **`hattem_bridges.py` v3:** nieuwe helpers `hewn()` (gehakte balk, licht krom/taps/getordeerd, UV in één strook van
  `MI_Eikenbalk` zoals huizen v3), `pile()` (ronde paal, golvende straal, schuine kop), `nail()`. Houten bruggen: liggers
  per vak van juk tot juk die 2-4 cm doorzakken, dekplanken 20-26 cm met kieren en uitstekende einden, spijkers op de
  buitenste liggers, scheve palen, kesp met ijzeren beugels, leuningregels per vak (staanders hangen iets naar buiten),
  kettingschakels, kist met banden; rijsporen + mos langs de randen in de verwering. Collision blijft op de rechte deklijn
  (1 cm eronder). Sluis: zandstenen dekplaat in blokken van 0,8-1,2 m, borstwering zakt/gevels bollen een paar cm
  (`deform` + `cuts_x` in `finish`). Zaad per asset (`zlib.crc32` van de naam), dus herhaalbaar.
- **Beschoeiing:** drie varianten (`_4m`, `_4m_B` losgeraakte plank, `_4m_C` schoorpaal + minder verweerd);
  `build_hattem_bridges.py` wisselt ze af (`REVET_VARIANTS`, 20/20/20); bridges.json verder identiek (gecontroleerd).
- **Lookdev:** `Tools/Blender/lookdev_bridges.py -- --tag v2|v3` (vaste camera's per brug, effen kleur + ruis/nerf);
  vellen `docs/lookdev/bruggen_v3_voor_na.jpg` en in het spel `bruggen_v3_spel.jpg` (Dorppoort dek/zij, Dijkpoort, onder
  de brug). Eerste versie had de planken van beschoeiing en landhoofd plat (breedte/dikte verwisseld) -> op beeld gezien en
  hersteld.
- Unreal: `Export-BlenderAssets.ps1 -Path Art\Blender\Era1500\Architecture\Hattem_Bruggen.blend`, daarna editor met
  `-EWExec="py @Tools/Unreal/setup_hattem_walls.py --bridges-only --quit"`: 10 geïmporteerd, 0 mislukt, 7 bruggen +
  60 beschoeiing + 29 voorwerken geplaatst. Validator: SM_Sluis_Zuidoost heeft ~2500 bijna-nul-vlakjes in het zandsteen
  (sneden door de dekblokken), alleen een waarschuwing. Bekend (al ouder): sockets `Val.001/.002` bij Nieuwstad/Hoenwaard
  (Blender hernoemt dubbele `SOCKET_Val`).
- Volgende: stap 3, rekwisieten v3 (`props_1535.py`, `market_1535.py`).

---

## 2026-11-16 — Sessie 24: Dijkpoort vervolg (a) oprit, (b) bolwerk, (c) hofje + dialoog-v0, gras-maps
- **Oprit voorpoort -> brug** (roadmap Dijkpoort vervolg a): `DIJK_RAMP` in `build_hattem_heightmap.py` (stelsel van de
  Dijkpoort, x 11 -> 22,9, 4,38 -> 3,38 m NAP = 8,4 %; alleen de kern |y| <= 1,6 m op de helling, 43 pixels). Het
  bestrate dek en de keermuren zijn een mesh: `SM_Poort_Dijkpoort_Oprit` (tweede collectie in `dijkpoort_voorpoort.py`,
  `oprit()`): dek `MI_Straatkeien` 3 cm boven de helling, keermuren |y| 2,3..2,85 met zandstenen deklaag 0,6 m boven de
  weg en tufvoet, eindpijlers, bakstenen brughoofd tot onder het water; 18 UCX. Buiten de muren ligt het oude talud
  (geen grondwig tegen de muur). `build_hattem_bridges.py`: `Brug_Dijkpoort` begint aan de stadskant op de helling
  (dek 3,37 -> 2,45, ~5 %), nieuw outwork `Oprit_Dijkpoort` met `ramp` (x0, z0, x1, z1, brugeinde in het poortstelsel);
  schampstenen aan de stadskant van die brug vervallen (daar staan de eindpijlers). Nieuw materiaal `MI_Straatkeien`
  (`setup_gate_materials.py`, keientextuur van het landschap). Landmask: oprit + voorpoortdoorgang volledig pad.
- Unreal-keten (één run): `setup_gate_materials.py`, `import_assets.py --filter SM_Poort_Dijkpoort`,
  `update_hattem_heights.py` (43 punten), `setup_hattem_walls.py --bridges-only` (7 bruggen, 60 beschoeiing, 28 voorwerken).
  Daarna apart `setup_landscape_material.py`.
- **Tests in -game:** `ew.TestWalk 5021 -13597 86.9 12 walk` (oprit -> in de Dijkpoort-doorgang) en
  `ew.TestWalk 5097 -12199 -93.1 22 walk` (hof -> oprit -> brug -> 11 m het veld in), geen val of zwemmen.
  Een eerste test vanaf x 30 (midden op de brug) begon in het water: de teleport van TestWalk traceert op Visibility en
  vond het brugdek niet -> start voortaan op land. Opnames: `docs/lookdev/dijkpoort_oprit_spel.jpg`, `_blender.jpg`.
- **Riet door de keien:** niet het nieuwe masker zelf (`grass.Enable 0` liet het staan, `grass.FlushCache` haalde het
  weg). Oorzaak: het landschapsgras werd bij het laden gemaakt met een lage mip van het gestreamde masker (vaag: de
  grachtmodder liep over de smalle oprit) en bleef in de cache. Oplossing: maskers `never_stream` in
  `setup_landscape_material.py` (geldt voor de hele kaart), en nieuwe C++-functie
  `UEWEditorBlueprintLibrary::RebuildLandscapeGrassMaps()` (BuildGrassMaps ForceRebuild) die het script aan het eind aanroept.
  **Les:** gras dat na `grass.FlushCache` verdwijnt = cache/streaming, niet het masker.
- **Bolwerk (b):** ontwerp door een designer-agent: `docs/research/DIJKPOORT_BOLWERK_ONTWERP.md` (barbacane ✅ volgens
  Kouwenhoven; D-vorm Ø 10,8 m aan de oostkant naast de oprit, kelder met drie geschutnissen, open dek met bus, toegang
  via een hekje in de oostelijke keermuur). Generator door een techart-agent (`dijkpoort_bolwerk.py`).
- **Bolwerk in Unreal:** generator `dijkpoort_bolwerk.py` (techart-agent; 13.160 driehoeken in Blender, 46.960 na de
  Bevel in Unreal, 55 UCX), outwork `Bolwerk_Dijkpoort` (29 voorwerken). Het maaiveld stak de kelder in -> `DIJK_BOLWERK`
  in `build_hattem_heightmap.py` (39 pixels binnen de muren naar 1,93 m NAP). `setup_hattem_lights.py`: lantaarn in de
  kelder op `SOCKET_Lantaarn`, `only_when_dark = False` (kelder was overdag pikzwart). Test: `ew.TestWalk 5151 -13043 -3.1 8
  walk` (oprit -> hekje -> trap -> dek, eindigt op 5,34 m NAP; dek 5,28). Opnames `docs/lookdev/dijkpoort_bolwerk_spel.jpg`.
- **Hofje (c), dialoog-v0:** programmer-agent bouwde `UEWSubtitleSubsystem` (ondertitels, `ew.Say`), `AEWReadable` (leespaneel,
  `ew.TestRead`), `UEWTalkComponent` (default subobject `Talk` op AEWCharacter; profiel via `talk_profile`; groeten bij
  `greet_activity`, praten via E, draait de NPC even naar de speler; `ew.Talk <profiel>`, `ew.ReloadGesprekken`) en
  `Config/EWGesprekken.json` (Poortwachter_Dijkpoort, Tolgaarder_Dijkpoort, readable Plakkaat_Dijkpoort ⚠️ vrije navertelling).
  Hoofdsessie: `dijkpoort_voorpoort.py` zonder vaste deurvleugels (alleen duimen), toltafel met geldkist/weegschaal/register/
  kruk, `SM_Prop_Plakkaat_Dijkpoort` (eigen asset, draaipunt = papier) op de veldgevel van de Dijkpoort (x 3,97), plekken in
  `Art/Terrain/Hattem_1535/dijkpoort_hof.json`; `setup_hattem_gates.py` zet `EWGate_DijkpoortVoorpoort` (Spits-deuren,
  open +92 naar de hofkant, met wacht) en `EWRead_Plakkaat_Dijkpoort`; `setup_npcs.py`: wacht in het hof (kijkt naar de
  voorpoortboog), nieuwe NPC Tolgaarder (activiteit "Tol"), `TALK_PROFILES`. Test in -game: binnenlopen -> groet van de
  wacht, `ew.Talk Tolgaarder_Dijkpoort` (zet TolBetaald), `ew.Talk Poortwachter_Dijkpoort`, `ew.TestRead Plakkaat`,
  `ew.GateForce 1` -> voorpoortdeuren dicht (`ew.Gates`). Opnames `docs/lookdev/dijkpoort_hof_gameplay.jpg`.
  **Fout onderweg:** in `setup_npcs.py` overschreef een hulpfunctie `dijk` de bestaande variabele `dijk` (wandelplek pastoor).
- Ook gezien: `SM_Brug_Hoenwaard`/`_Nieuwstadpoort` melden bij import "sockets ontbreken: Val.002/Val.001" (dubbele
  socketnaam in Hattem_Bruggen.blend); geen gevolg nu, nog niet opgelost.

---

## 2026-11-15 — Sessie 23: Poorten v4 punt 5 (doorgang om te beleven) + Waterpoort trap en steiger
- **Dijkpoort-voorpoort met agents:** opdracht `docs/research/DIJKPOORT_VOORPOORT_OPDRACHT.md` (hoofdsessie, met
  gemeten terrein), tegelijk een designer-agent (review -> `DIJKPOORT_VOORPOORT_ONTWERP.md`: volgens Kouwenhoven 2019
  / Wikipedia had de voorpoort **twee ronde torens**; NW-muur met schietgaten) en een techart-agent (generator
  `Tools/Blender/generators/dijkpoort_voorpoort.py`, leest het hoogteraster uit bridges.json `Voorpoort_Dijkpoort` en
  de muuraansluiting uit walls.json). Het designadvies is midden in het bouwen aan de techart-agent doorgegeven.
  Eerste versie: trap 47 graden (capsule kan max ~45) -> teruggestuurd: nu twee trappen met bordessen (34,6 / 34,0 /
  32,8 graden), poortmuurweergang bereikbaar. Asset in hetzelfde stelsel als de Dijkpoort, geplaatst als outwork;
  keien via `build_hattem_groundmask3.py` (strook tot de brug + het hof), lantaarn in `setup_hattem_lights.py` LAMPS.
  Tests in -game: `ew.TestWalk 5027 -13497 86.9 14 walk` (brug -> stad) en `ew.TestWalk 5785 -11795 -93.1 7 walk`
  (oosttrap: eindigt op 10,0 m NAP = weergang 4,5 boven het hof).
- **Les (agents):** de techart-agent kende de code na de eerste ronde; een correctie via een vervolgbericht was
  sneller dan zelf aanpassen. Tussentijds: hoofdsessie deed terrein, grondmasker en Unreal-plaatsing.
- **Feedback gebruiker (BugIt):** (1) slagboom "beide onderdelen verkeerd georiënteerd": de boom stond schuin omhoog
  op een liggende as (ophaalboom) terwijl de rustpaal met gaffel over de weg stond -> draaiboom: staande pen, boom
  horizontaal op 1,15 m, open langs +X, tegengewicht op het korte eind. Bij 180 graden gedraaide slagbomen (waakhuis
  rechts: Hoenwaard, Dorppoort) wijst +X naar de stad -> paal op dx 7,2 i.p.v. 1,6 (anders lag de boom over de brug).
  (2) "bij traplopen loopt de speler niet menselijk omhoog": de watertrap had alleen trede-collision, de CLAUDE.md-regel
  (helling door de neuzen, InvisibleWall) was vergeten. Nu `SM_Poort_Waterpoort_Trap_Helling` (helling + wangen +
  steigerdek), `setup_hattem_walls.py` zet de trap op Pawn = Ignore en de helling op InvisibleWall, verborgen.
  `ew.TestWalk 23223 6309 -170.07 13 walk`: van de steiger tot boven in 13 s, voet op de trede halverwege. (3) riet
  door de treden: het pad over de trap is in de landmask nu 8 m breed (was 4).
- **Les:** een BugIt bewaart alleen de laatste afbeelding (`Saved/BugIt/WindowsEditor.png`); de posities van eerdere
  staan in `Saved/BugIt/WindowsEditor/_00000-backup-*.txt` -> met `ew.Cam` op die plek opnieuw opnemen.
- **Slotpoort** (stijl `zadeldak`): dak met `saddle_roof` op een losse `Group` met u = Y gebouwd en daarna X <-> Y
  gespiegeld (+ `reverse_faces`), topgevels opzij, wapensteen + vlaggenstok. **Fout gezien in de opname:** het
  opgetrokken valhek (6,8 m + 4,4 m lift = 11,2 m) stak door het dak (bij de sleuf x = 2,1 m is het dakvlak 9,7 m hoog).
  Korter optrekken kan niet (punten op 2,6 m) -> `portcullis: False` (Blender `GATES` en `GATE_MODELS`). **Les:** bij
  een ander dak altijd nagaan of het opgetrokken valhek eronder blijft (top = 4,4 + 6,8 m).
- **Dorppoort** (stijl `trapgevel`): `stepped_gable` alleen aan de stadszijde, veldzijde `corbel_frieze` + `battlements`,
  dak als hull: zadeldak vanaf de trapgevel, schild aan de veldkant (nok eindigt op xf - (hy + over)); bussengat.
- `-game` startte twee keer ~6 min traag (shaders/DDC na nieuwe assets); `WaitForExit` langer zetten of op de achtergrond.
- **Waterpoort smaller:** `GATES` in `hattem_gates_1535.py` kan per poort `pw`, `spring` en `portcullis` hebben (Waterpoort
  2,0 / 3,0 / geen sleuf). Deuren `SM_Poort_Deur_SpitsSmal_L/R` (`gate_parts_1535.py`), `setup_hattem_gates.py` kiest
  ze als `pw` < 3 in blockout.json staat (`GATE_MODELS` in `build_hattem_blockout.py`). `gate_passage.py`: vrije ruimte
  achter de deuren = pw/2 + 0,1, nisbreedte volgt uit de gewelfaanzet (`niche_size()`), consoles en ribben schalen mee.
- **Watertrap + steiger** (`SM_Poort_Waterpoort_Trap`): `build_hattem_bridges.py` `water_stair()` legt de as van 6 m
  voor de poort naar het dichtste punt van de Streng, zoekt de kruin (oever steiler dan 1:8 over 2 m) en zet per trede
  (0,42 m) de hoogste grond eronder + 6 cm, hoogstens 24 cm lager dan de vorige; schrijft `stair` in het outwork in
  bridges.json. `build_watertrap()` in `hattem_gates_1535.py` leest dat (dus eerst het bridges-script). 24 treden van
  4,38 naar 1,12 m NAP, steiger op 0,95 (Strengpeil + 0,45). Eerste kruin-regel ("0,3 m onder het pad") begon 20 m te
  vroeg op vlak land.
- **Pad:** `build_hattem_landmask.py` laat het Waterpoortpad over de trap lopen (las eerst naar het dichtste water, 2-3 m
  ernaast) -> landmask + scatter opnieuw, `setup_landscape_material.py` en `setup_hattem_scatter.py` elk in een eigen
  editorrun (`-ExecutePythonScript=<wrapper>`; sluit de editor zelf), daarvoor `setup_hattem_gates.py` +
  `setup_hattem_walls.py --no-import --bridges-only` in één run (94 oude weg, 7 bruggen + 60 beschoeiing + 28 voorwerken).
- Validator: `SM_Poort_Waterpoort` heeft ~1800 vlakjes met bijna nul oppervlak (dunne ribben + bevel); alleen een
  waarschuwing, in beeld niets te zien.
- Nieuwe module `Tools/Blender/generators/gate_passage.py`, gebruikt door `hattem_gates_1535.py` en
  `hattem_dijkpoort.py`: `build_passage()` zet gordelbogen + kruisribben (rib langs punten op het spitsboog-
  tongewelf, `vault_point()`), consoles, sluitstenen, trapdeur, nis met bank en schietgaten in de doorgang, en geeft
  de collision van de zijmuren terug (gesplitst rond de nissen; bank heeft een eigen blok).
- Ruimte: vanaf `door_x + 1,7` (de deurvleugels draaien de doorgang in en liggen dan van door_x tot ~door_x + 1,5 tegen
  de muur, gemeten met `ew.Gates`) tot `slot_x - 0,35`. Indeling per poort in `plan()`: >= 3,6 m deur + nis + 2
  schietgaten (Hoenwaard >= 6 m: tweede nis + extra schietgat), 2,4-3,6 m deur + nis (Slotpoort), korter alleen
  schietgaten (Waterpoort).
- Schietgat v1 (brede ondiepe kast) oogde als een lege nis -> v2: smalle hoge inham die overgaat in een sleuf van
  1 m diep met een donker vlak achterin. Van opzij zie je de sleuf nog weinig.
- Unreal: export (`Export-BlenderAssets.ps1 -Path ...Poorten/Dijkpoort.blend`), headless import
  (`UnrealEditor-Cmd ... -run=pythonscript -script="import_assets.py --filter SM_Poort_"`): 7 geimporteerd, 0 mislukt.
  De actors hoeven niet opnieuw geplaatst (zelfde assets). Opnames in `-game` met `ew.Cam`, `ew.Time 12 0`.
- **Tip camera in een poort:** actor-positie uit `ew.Gates`; vooruit (lokaal +X, naar het veld) = (cos(-yaw_deg),
  sin(-yaw_deg)) met yaw_deg uit blockout.json; lokale Blender +Y komt in Unreal op lokaal -Y (import spiegelt Y).
- Nieuwstadpoort stond niet in `ew.Gates` (5 poorten): zijn EWGate-actor zat waarschijnlijk in een niet-geladen
  WP-cel. Niet verder bekeken.

---

## 2026-11-14 — Sessie 22: prestatie stap 3 (loopmeting, logspam, GPU-A/B)
- **Loopmeting** in `-game` (1440p, Hattem 10 uur): `ew.After 18 ew.TestWalk 5205 -12600 87 22 run noshot` + `csvprofile`
  van 19 tot 40 s. Analyse met `Tools/Scripts/csv_hitches.py` (nieuw; trage vs. normale beelden per onderdeel).
- De eerste meting had "1% low 5 fps": dat was de HighResShot van `ew.TestWalk` zelf (1,9 s). Nieuw argument `noshot`.
- **Logspam:** 71.000 van de 74.000 logregels waren `Failed to find console variable 'DDCvar.*'` (8 namen, per AnimBP per
  beeld). In het Game Animation Sample levert de plugin DataDrivenCVars ze; die bestaat niet in UE 5.8. Nu geregistreerd in
  `Source/ExoworldCore/Private/EWGaspCVars.cpp` met waarde 0 (= wat de AnimBP al kreeg). Log nu 3.100 regels.
- **GPU-A/B** (vaste camera's, HighResShot per variant): zie `docs/perf/2026-11-13_noodstop_10fps.md` stap 3b. Alleen
  TSR 58% helpt; niets ingevoerd, keuze bij de gebruiker.
- **Les:** `sg.ShadowQuality 2` zet `r.Shadow.Virtual.ResolutionLodBiasDirectional` al op 0 (BaseScalability.ini);
  eerst de echte startwaarde in het log opzoeken (`Set CVar [[...]]`) voor je een "basis" aanneemt.
- **Les:** twee runs met dezelfde instellingen verschilden 51 vs 58 fps. Varianten alleen binnen één proces vergelijken
  (A-B-A met `ew.After`), en de eerste ~20 beelden na een teleport weglaten.
- **Poorten v3:** `Tools/Blender/generators/hattem_gates_1535.py` (vijf poorten in `Hattem_Poorten_1535.blend`, bouwstenen
  van `hattem_church.py`/`hattem_dijkpoort.py`; stijlen sassen/kantelen/trapgevel/zadeldak/weergang). `GATE_MODELS` in
  `build_hattem_blockout.py` heeft nu per poort model, yaw (loodrecht op het muursegment), half_width (gevel - 0,6 m),
  door_x, slot_x en optioneel `portcullis: False`. `setup_hattem_blockout.py --gates-only` vervangt alleen de
  poortgebouwen. Muur: `build_hattem_walls.py` -> nieuw hoekstuk `SM_Muur_Hoek_R21` -> `hattem_walls.py` -> export.
- **Fout gevonden:** `setup_hattem_gates.py` vond poort-actors in niet-geladen World Partition-cellen niet ("0 oude
  verwijderd") -> laadt nu eerst alle EWGate-descs. **Les:** elk opruim-script op een WP-kaart moet eerst laden.
- **Waterpoort:** een opgetrokken valhek (6,8 m) stak boven de 7,4 m hoge poort uit -> geen valhek (`portcullis: False`).
- **Kades en beschoeiing:** oorzaak "losse balken": een beschoeiing van 40 cm op een natuurlijk glooiende oever (talud
  1:2..1:3). Nu in `build_hattem_heightmap.py` per houten brug (`QUAY_SITES`, zelfde punten als `BRIDGES`) langs het
  kanaal binnen 15 m (+3 m uitloop): voor de waterlijn peil - 0,7, erachter 2,5 m vlak op peil + 0,75, dan 1:4 terug;
  toegepast **na** het gladstrijken van de oever. 1730 hoekpunten veranderd. `SM_Beschoeiing_4m` bovenkant 0,8 m,
  palen niet allemaal even hoog. `build_hattem_bridges.py`: beschoeiing op de waterlijn (peil + 0,1) en aansluitend op
  het landhoofd; `walk_out(quay=True)` zet het landhoofd op de kaderand (eerst stond het 0,9 m terug: hoek met losse grond).
- **Pad poort -> brug** (`build_hattem_landmask.py`): de ronde vlek van 18 m per poort is vervangen door een strook van
  4 m door de poort en over de brugeinden (`bridges.json`) heen; zonder brug naar het dichtstbijzijnde water.
- **NPC-test na de kortere bruggen:** `-game`, `ew.Time 6.55`, `ew.NPCInfo` elke 30 s, 9 min: de boer haalt beide
  tussenpunten (brughoofden) en de Markt. Tip: zoek de NPC op zijn UAID-achtervoegsel in het log.
- **Poorten v4 punt 4 (omgeving):** nieuwe generator `gate_surrounds_1535.py` (`SM_Poort_Waakhuis`, `_Slagboom`,
  `_Schampsteen`). `OUTWORKS` in `build_hattem_bridges.py` heeft nu per regel einde A/B, dx/dy, draaiing en
  monsterpunten; `flattest_site()` kiest per waakhuis de vlakste droge plek (eerste poging: half in de dijk bij
  Hoenwaard, maaiveld 1,0..2,1 m; nu hoogstens 0,4 m verschil). `setup_hattem_lights.py`: fakkelpalen weg, lantaarns
  op de haak van elk waakhuis/bolwerkhuisje, laadt eerst de WP-actors (99 oude weg). Keien: poortstrook in
  `build_hattem_groundmask3.py`, daarna `setup_landscape_material.py` in een eigen run (ging goed). Nieuw materiaal
  `MI_Graszode` (`setup_gate_materials.py`, leafy_grass, geen verwering) vóór de import draaien.
- **Les (Blender -> Unreal):** de import spiegelt Y in Unreal-coördinaten, maar omdat `world()` RD-y ook omdraait,
  komt lokaal Blender (x, y) in RD precies uit als een gewone draaiing over yaw_rd. Rekenen in RD dus zonder spiegelen.
- **Les:** `hattem_gates_1535.py --only X` bewaart een .blend met alleen X erin: daarna altijd zonder `--only` opnieuw.
- **Poorten v4 punt 3 (Nieuwstadpoort + bolwerk):** stijl `"hourd"` in `hattem_gates_1535.py` (hx 4,0 / hy 5,0 / top
  11,5): nok langs de muur, topgevels (in `walls`, zodat de vensters erin snijden), houten weergang, traptoren
  (stadszijde, -Y), hijsluik, vanen + wimpel (`MI_Laken_Rood`), hakesteen tot ~4,4 m, bussengat. `build_bolwerk()` ->
  `SM_Poort_Nieuwstad_Bolwerk` (oorsprong = veldeinde van de brug). Plaatsing: `build_hattem_bridges.py` schrijft
  `outworks` in `bridges.json`, `setup_hattem_walls.py` zet ze in `Muren/Voorwerken`. `GATE_MODELS` Nieuwstad:
  half_width 4,4, door_x -3,4, slot_x 2,7 -> blockout.json en walls.json opnieuw (128 stukken). Unreal in één run:
  import `SM_Poort_`, `--gates-only`, walls `--no-import`, gates: alles ok, 6 poorten. Opnames in `-game`.
- **Les:** `import build_hattem_bridges` in een los Python-commando voert het hele script uit (schrijft bridges.json);
  voor alleen `ground()` de hoogtekaart zelf lezen. Opnames aan de stadszijde van de Nieuwstadpoort lukken met
  `ew.Cam` slecht (huizen en rook staan dicht op de poort).
- **Poorten v4 (punt 1+2):** `hattem_gates_1535.py` `weather_and_finish()` (snedes in grote vlakken, vertexkleur
  'Verwering', Bevel + Weighted Normal), tufstenen voet, schampstenen, ongelijke kantelen; Hoenwaard: `sassen_tower()`,
  `hanging_turret()`, `machicolation()`, `niche_with_statue()`, `vane()`.
- **Fout gevonden en hersteld:** `setup_hattem_blockout.py --gates-only` wiste ook de AEWGate-actors (zelfde map
  Blockout/Poorten); `ew.Gates` vond niets meer. Nu ruimt het alleen StaticMeshActors op; `setup_hattem_gates.py`
  opnieuw gedraaid. **Les:** na elke plaatsingsrun `ew.Gates`/het laadlog controleren.
- **Les:** `setup_landscape_material.py` in dezelfde editor-run als water + scatter gaf `DXGI_ERROR_DEVICE_HUNG`; los
  gedraaid ging het goed. Zware Unreal-stappen elk in een eigen run.
- Bekend, niet nieuw: sockets van `SM_Toren_Rond_B/_C` ontbreken bij de import (namen met `.001` in Blender).
- `Config/DefaultEditor.ini` heeft een niet-gecommitte wijziging van de editor zelf (voorbeeldscène-profiel): bewust
  niet meegenomen.

## 2026-11-13 — Sessie 21: aangestampte aarde, smid hamert, ew.Cam, handen MetaHuman, zittend drinken, stadspoorten, poortwachters, prestatie
- **Aangestampte aarde** (`Tools/Textures/gen_ground_1535.py aarde`; zonder argument maakt het script keien én aarde):
  ruis voor de grondtoon, kluitjes en putjes, mestvlekken (bovenste 6% van een ruisveld, met rafelrand), grind (1500
  steentjes, deels onder de aarde) en 620 strohalmen (PIL, getekend op dubbele maat en negen keer verschoven, zodat
  ze over de tegelrand doorlopen). Eerste versie had opvallende zwarte mestvlekken: in een tegelbeeld van 3x2 zag je
  meteen het patroon -> zachter en kleiner. `sources.json` rol 'Pad' = `aangestampte_aarde` (tegel 3 m).
  `setup_landscape_material.py`: `PAD_EIGEN` -> scherpe menging met de gedraaide kopie, `Tint_Pad` 1,15.
- **Les:** een tegelbare textuur altijd als 3x2-tegelvel bekijken voor het importeren; losse opvallende vormen
  (vlekken, hoefafdrukken) verraden de herhaling, gelijkmatige korrel niet.
- **`ew.Cam`** (ExoworldCore, `EWTestCommands.cpp`): CameraActor + `SetViewTarget`, speler en aangehangen actors
  verborgen. Lost het oude probleem op dat `BugItGo` de camera achter de speler hangt (speler in beeld, of camera in een
  gevel). `HighResShot` vlak na elkaar: alleen ~1 op 2 komt door; `slomo 0.1` + één opname per seconde werkt goed.
- **Smid hamert:** `Tools/Unreal/make_smith_anim.py` maakt `/Game/Exoworld/Shared/Animations/Werk/AS_EW_Smid_Hameren`
  uit `M_Neutral_Stand_Idle_Loop` (AnimDataController `set_bone_track_keys`, via `get_editor_property("controller")`
  en `"data_model_interface"`). Eigen quaternion-rekenwerk; richtingen van het model gemeten (voor = tenen, rechts =
  rechterhand), tekens van buigen/draaien getest i.p.v. aangenomen. Slagpunt opgelost met 8 iteraties van de pols.
  Meetwaarden in `Saved/anim_smid.txt`. Het script overschrijft de animatie (niet weggooien: de NPC's in de kaarten
  verwijzen ernaar).
- **Hamerkop** (`props_1535.py`) stond langs de handpalm-as: bij een slag wees de kop opzij. Nu langs Y, baan op -Y
  (= richting van de knokkels). Opnieuw geëxporteerd en geïmporteerd (`import_assets.py --filter SM_Prop_Smidshamer`).
- **Gevonden:** op de mannequin (`setup_npcs.py --map proving --mannequin`) raakt de hamer het aambeeld en ligt de
  linkerhand erop; met Taro (MetaHuman) hangen beide handen 15-20 cm hoger. Oorzaak: de runtime-omzetting naar het
  MetaHuman-lichaam. Roadmappunt toegevoegd.
- **Handen MetaHuman opgelost:** in UE 5.8 maakt `add_default_ops()` alleen Pelvis Motion, FK Chains, Run IK Rig, Root
  Motion en Remap Curves; Run IK Rig krijgt dan doelen uit de FK-houding (doet niets). `setup_metahuman_hands.py` voegt
  `/Script/IKRig.IKRetargetBlendToSourceOp` toe, hangt hem onder Run IK Rig (`set_parent_op_by_name`, daarna
  `run_op_initial_setup`: dan staan de ketens LeftArm/RightArm/LeftLeg/RightLeg in de instellingen) en zet de armen op
  BlendToSource 1 en RotationAlpha 1. Gecontroleerd met opnames: hameren (hand op het aambeeld, hamer tot vlak boven het
  werkvlak), vegen, lopen en rennen van de speler: geen uitgerekte armen.
- **Les (opnames van lopende NPC's):** `ew.Time` springen zet NPC's direct op hun stop, en de klok loopt tijdens het
  laden (~18 s) al door; een NPC onderweg vastleggen lukt zo niet. Voor armen tijdens het lopen: `ew.TestWalk` met de
  speler (zelfde lichaam).
- **Kroes:** staand drinken (`AS_MF_drink_from_cup`) houdt de palm vlak voor de mond; een kroes van 8 cm past daar niet
  (zit in het gezicht, ook met 4,5 cm verschuiving via `PropOffset`, nu als 4e veld in `HELD`). Daarom **zittend drinken**:
  `measure_seated_anims.py` (bekken/voeten/handen t.o.v. de wortel -> `Saved/anim_zitten.txt`) liet zien dat de
  TavernAnims-drinkers op dezelfde zithoogte zitten (57 vs 55 cm) maar 17 cm verder achter de voeten. Nieuw:
  `UEWSitComponent::SetSeatedLoop(anim, shift)` (na het gaan zitten de zit-loop vervangen en de actor naar voren schuiven;
  opstaan rekent vanaf de gewone zitplek), `FEWRoutineStop.SeatedAnimation/SeatedForwardShift/SeatedPropSocket`.
  Testkaart: bank bij de drinkplek van de Testboer; zij-opname: zit op de bank, kroes rechts, rand bij de mond.
- **Stadspoorten:** `gate_parts_1535.py` (deurvleugels als planken met convexe omhullende per plank, de top volgt de
  spitsboog; binnenplanken worden hoger in de boog korter), `AEWGate` (ExoworldGameplay) met drie mesh-componenten;
  hun plek in de editor = dichte stand, open = deur om het eigen scharnier gedraaid / valhek omhoog.
  `setup_hattem_gates.py`: richting naar buiten = loodrecht op de muur, van het midden van de ring af (Dijkpoort: yaw uit
  blockout.json).
- **Les: Blender +Y = Unreal -Y.** De FBX-import spiegelt Y; de linkerdeur liep eerst van het scharnier naar buiten en
  draaide de stad in. Gevonden door `ew.Gates` de echte plek en maat (bounds) van elk deel te laten loggen. In de
  generator nu L langs -Y (Blender).
- **Les: tijdsprong en dagritme.** Direct na `ew.Time` staat het dagritme van een NPC nog een tel op de oude stop; de
  poort zag de wacht nog en ging dicht. Nu moet de wacht twee keer (1 s ertussen) gezien worden.
- **Poortwachters:** `AS_Spear_Idle` gemeten (`measure_seated_anims.py --anims ... --out`): benen 68 cm uit elkaar,
  bekken op 81 cm, handen 80 cm uit elkaar = gevechtshouding. Eigen houding `make_guard_anim.py` (laadt de functies van
  `make_smith_anim.py` met runpy, run_name "ew_lib"). Steel volgde eerst 14 graden achterover en het blad wees naar achteren
  (beide uit een zij-opname gecorrigeerd: `STEEL_VOOROVER`, blad naar +Y in Blender); voet van de steel met
  `PropOffset` -23 cm op de grond gezet (twee grondopnames). Testwacht op de testkaart bij (-1000, -1000).
- **Moestuin op straat:** `list_actors_near.py` (actors rond een punt, ook World Partition) vond geen los object: het
  hokje hoorde bij `SM_Huis_006290`. De tuincontrole keek alleen naar gebouwen ("omsloten" = 14/16 stralen raken een
  gebouw, en voor de poort is dat zo). Nu ook afstand tot de NWB-hartlijnen en de poorten; `huizen_v2.json` voor/na
  vergeleken: 3 huizen anders, alleen die geimporteerd. Speler loopt nu van de stad door de Dijkpoort.
- **Prestatie-noodstop** (gebruiker: "misschien 10 fps"): verslag `docs/perf/2026-11-13_noodstop_10fps.md`. Los 48-50 fps;
  in de editor GPU 35 ms en VRAM 7,3/8 GB -> Play nu als apart proces + `Speel Exoworld.bat`. Gereedschap: `pie_test.py
  --atfile` (getimede commando's; `py` splitst argumenten op spaties, ook binnen quotes), Unreal Insights zonder venster:
  `-trace=cpu,gpu,frame -statnamedevents -tracefile=...` en daarna `UnrealInsights.exe -OpenTraceFile=... -NoUI -AutoQuit
  -ExecOnAnalysisCompleteCmd="TimingInsights.ExportTimerStatistics <csv> -threads=GameThread -startTime=55 -endTime=65"`
  (de tijd telt vanaf de start van het programma; spelen begon rond 55 s).
- **Prestatie stap 1:** A/B-reeks (zie verslag): NPC-haar als kaarten (`SetUseCards`, alleen met dagritme), NPC-LOD
  12/30 m, MassGameplay/MassAI uit (`ExoWorld.uproject`; editor en Hattem laden zonder fouten). Los 54-55 fps, VRAM 5,2 GB.
  Wolken kosten ~3 ms GPU maar goedkopere instellingen (kwart resolutie, minder stappen, AO 256) gaven niets.
- **Les:** een editor op de achtergrond tekent 3 beelden per seconde (frametijd vast op 333 ms) — dat is geen meting.
- **Les:** NPC-MetaHumans op een gedwongen lagere LOD maakten het duurder (44 i.p.v. 48 fps, aan/uit met dezelfde build
  gemeten); teruggedraaid. Altijd A/B meten, ook als het "zeker" helpt.
- Unreal-runs: `setup_landscape_material.py`, `import_assets.py`/`make_smith_anim.py`/`setup_npcs.py` (proving en
  hattem), `setup_metahuman_hands.py`, `measure_seated_anims.py`, `import_assets.py --filter SM_Poort_`,
  `setup_hattem_gates.py`. Logs in de scratchpad van de sessie.

---

## 2026-11-12 — Sessie 20: Huizen v3 ronde 3, daarna muren/torens/kasteel v3
- **Keten van sessie 19 afgerond** (23:08): 9 importrondes van 28, 245 huizen, 0 mislukt. Opnames in het spel
  (`HighresScreenshot00499-503`): v3-balken, kalk/leem, ramen en deuren in de muur zien er goed uit; geen doorkijk.
- **Nieuwe volgorde van de gebruiker:** huizen -> muren -> torens -> kasteel -> NPC's (in de roadmap gezet).
- **Huizen ronde 3** (`hattem_houses.py`): `fieldstones` (bolle keien als convexe omhullende van 18 punten op een
  ellipsoïde, tegen de gemetselde voet), rietrol langs de dakvoet, `c.win_keep` (0,5-0,75) voor vensters in baksteen,
  `n_win` vensterassen in de voorgevel los van het aantal lisenen. Nieuwe keuzes via `rng3` (oude reeksen ongemoeid).
- **Lookdev ook voor muren/torens/kasteel:** `lookdev_houses.py --prefix SM_ --houses Muur_Recht_10,Toren_Rond`
  met de beelden veld, stad, kantelen, voet, hoog; materialen MI_Tufsteen en MI_Leien toegevoegd.
- **Muren/torens v3** (`hattem_walls.py`): `build_wall(..., seed)` + `organic()` (vervorming met venster sin^2 zodat de
  kopse kanten niet bewegen), `finish(..., cuts_x, mid_cut)`, `tower_deform`, regenstrepen in de verweringsfuncties.
  Varianten achteraan in de jobs-lijst gezet, zodat de plek van bestaande assets in het .blend gelijk blijft.
  10 m muur: 3,9k -> 8,4k driehoeken; toren 27k -> 32k.
- **Kasteel** (`hattem_castle.py`, hergebruikt Part/finish/revolve uit hattem_walls): deelgeometrie in een eigen
  assenstelsel bouwen en met `merge(p, q, M)` plaatsen. Ringmuren met de klok mee (buiten = links). 100k driehoeken,
  68 UCX. Bron: alleen 1404, de bijnaam, muren van 6-7 m en twee grote torens (omtrek in de bestrating van het
  Tinneplein) zijn overgeleverd; de rest is een keuze. Torens zijn massief (sleuven zijn donkere nissen).
- **NPC's:** `setup_npcs.py` van 4 naar 13 dorpelingen, `is_spatially_loaded = False` per NPC.
- **Water onbegaanbaar voor NPC's:** `UEWWaterNavComponent` (afgeleid van `UNavRelevantComponent`, eigen plek in de
  nav-octree via `bAttachToOwnersRoot = false`); `UEWWaterSubsystem::BuildNavBlocker` maakt dozen uit het masker (reeksen
  per rij, gelijke reeksen in opeenvolgende rijen samengevoegd). Gebouwd terwijl Blender exporteerde (editor dicht),
  speltest van 90 s: geen crash, blokkades aangemeld. `ExoworldWorld` hangt nu af van `NavigationSystem`.
- **Kalk met krimpscheuren:** `gen_trim_1535.py` `crack_mask` (Voronoi-randen via scipy cKDTree, coördinaten vervormd
  met ruis, alleen in vlekken); eerste poging met alleen ImageMagick (rand van gedrempelde ruis) gaf gladde krullen.
- **Werkwijze ketens:** per onderdeel een los PowerShell-script dat op de laatste regel ("klaar") van het vorige log
  wacht; zo draait er steeds maar één editor en kan Blender ondertussen doorwerken.
- **Uitkomst ketens:** huizen 265 assets (0 mislukt), muren 135 stukken/torens, kasteel op maaiveld 4,10 m, 13 NPC's,
  kalktextuur. 18 opnames bekeken: goed. Veldkeien en krimpscheuren vallen op de gekozen standpunten niet op.
- **Gevonden: boer en boerin vielen door de wereld.** Sinds `is_spatially_loaded = False` zijn NPC's altijd geladen,
  maar het landschap bij hun erf (500 m van de speler) niet; `WaitForGround` geeft na 30 s op en zet vallen weer aan
  (Z = -780 km na 4 minuten). Opgelost met een **zweefstand** in `UEWDailyRoutineComponent`: elke tick `FindGround`
  (nieuw in `AEWCharacter`, uit `TryPlaceOnGround` gehaald); geen grond -> `HoldWithoutGround`, onzichtbaar, in een
  rechte lijn met `OffWorldSpeed` (150 cm/s) naar het doel; weer grond -> landen (`WaitForGround(20000)`), naar het
  dichtstbijzijnde navmesh-punt (`SnapToNav`) en echt lopen. Loopt hij naar de rand van het geladen gebied (8 m verderop
  geen landschap), dan gaat hij meteen de zweefstand in (anders dwaalde hij langs de rand).
- **Gevonden: sinds het water onbegaanbaar is vonden ze de brug niet** (liepen 180 m langs de gracht naar het zuiden).
  De padzoeker ziet alleen de navmesh rond de NPC (30-100 m). Opgelost met **tussenpunten**: `FEWRoutineStop.Via`
  (brughoofd en punt binnen de poort), `GetTarget()` kiest tussenpunt of stop, tussenpunten die geen voortgang zijn
  worden overgeslagen. `setup_npcs.py` zet ze voor boer en boerin (Dorppoort). Test: boer erf -> brug -> poort ->
  Markt ("begint met Markt") en terug over beide tussenpunten.
- **Gevonden: de boerin zat opgesloten in haar boerderij** (stop = midden van het gebouw, navmesh-eilandje binnen).
  Erf-stops nu 16 m naar de stad toe (`erf`, `erf2`). Boer vertrekt om 6.30 uur (525 m lopen kost ~2,5 speluur).
  Laatste test: beide over de brug en door de poort; daarna gestopt door geheugentekort (geen fout van het spel).
- **NPC's zitten:** `AEWSeat` uitgebreid (BenchMesh, zitplekken per 60 cm, `TrySit`, `GetApproachPoint`),
  `FEWRoutineStop.bUseSeat` en `.LookAt`; in `Arrive()` eerst een vrije bank zoeken (`FindSeat`), ervoor gaan staan
  (`SeatGoal` als doel in `GetTarget`) en dan `TrySit`. Opstaan in `StopActivity` (geeft terug of hij zat; dan 1,5 s
  wachten met lopen). Nieuwe rekwisieten `SM_Prop_Bank` en `SM_Prop_Aambeeld` (`props_1535.py`), neergezet door
  `setup_npcs.py` (`FURNITURE`, `front()` = punt voor de voorgevel van een huis). Test: 2 van de 3 gasten gingen
  zitten, de derde strandde te ver van de bank en bleef staan. De bank staat ~1 m van de gevel (kan dichterbij).
  Camera-les: `BugItGo` in een smalle straat zet de camera in het hemd van de speler; van bovenaf (pitch -50 of -89
  vanaf 6-9 m hoogte) werkt wel.
- **Animaties van de gebruiker (Fab):** `TavernAnims` (48 stuks, UE5-mannequinskelet) compatibel gemaakt met
  `Tools/Unreal/setup_anim_packs.py`; dat script meet ook per animatie heuphoogte en handhoogte
  (`Saved/anim_houding.txt`), zo is zonder kijken te zien of iets staand (heup ~95) of zittend (~57) is.
  `setup_npcs.py`: `TAVERN_WORK` (waard `AS_Bartender2`, dienstmeid `AS_Bartender`), Markt = `AS_TalkAtTheBar3`.
  Motifect Daily Life/Emotes: 58 animaties met elk een eigen skelet (Hips/Spine1/LeftArm...), niet bruikbaar zonder
  retarget. `Tools/Unreal/inspect_anims.py` geeft het overzicht (skelet, lengte) -> `Saved/anim_overzicht.txt`.
- **Grond v2:** `gen_ground_1535.py` (keien: periodieke Voronoi met afgeronde hoeken via de afstand tot de twee
  dichtstbijzijnde celgrenzen, per kei kleur/hoogte/helling; ImageMagick voor omgevingsschaduw, vuil en uitvoer),
  `build_hattem_groundmask3.py` (hartlijnen uit het NWB bemonsterd per 25 cm, KD-boom, afstand met teken),
  `setup_landscape_material.py` (laag Keien, `PAD_RAND`, `PAD_KLEUR`, `SPOOR_*`: de dwarsrichting van de weg komt uit
  het verschil van de hartlijnkaart één texel verderop). Eerste opname: keien van twee maten door elkaar, door de
  anti-herhalingsmenging met een 1,6x grotere kopie -> voor Keien uitgezet.
- **Motifect retarget:** `setup_motifect_retarget.py`. De automatische herkenning (`apply_auto_generated_retarget_
  definition`) kent het skelet (Hips/Spine1/LeftArm...), `auto_align_all_bones(TARGET)` trekt de rusthouding gelijk,
  `IKRetargetBatchOperation.duplicate_and_retarget` met per animatie haar eigen mesh als bron. Les: een IK-rig
  weggooien waar een retargeter naar verwijst lukt niet (er kwam `IK_EW_Motifect1`), en het weggooien van de
  retargeter liet de editor 20 minuten hangen -> rig en retargeter hergebruiken (`--rebuild` alleen bewust).
  Houdingsmeting: `Saved/anim_houding_motifect.txt` (zittende animaties: heup 95, voeten 47 = onbruikbaar).
- **Rekwisiet in de hand:** `UEWHeldPropComponent` (StaticMeshComponent, tick na de animatie, absolute plek). De greep
  komt uit de botten (pols -> knokkel middelvinger, pink -> wijsvinger, duim voor de palmkant), dus geen gedoe met
  gespiegelde botassen en het werkt ook op het MetaHuman-lichaam ("Body" van het aangehangen uiterlijk).
- **Les (testkaart):** een animatie in Hattem van 8 m hoogte bekijken zegt niets; op `L_Proving_Flat` van dichtbij was
  meteen te zien dat de veger knielde. Oorzaak via een meting van `root`/`ik_foot_l` (z 96 en 104 in plaats van 0 en 9).
  `duplicate_and_retarget(..., target_path, use_source_path, include_referenced, overwrite_existing_files)` overschrijft
  bestaande animaties zonder ze weg te gooien; zoek-en-vervang in de naam is niet hoofdlettergevoelig
  (`talk_animate_hands` werd `talkate_hands`).
- **Les (Play in de editor is niet hetzelfde als -game):** mijn tests met `-game` waren goed, de gebruiker zag met
  Play zwevende NPC's. `Tools/Unreal/pie_test.py` start Play vanuit een script (`editor_request_begin_play`, daarna
  een slate-tick die na N seconden `ew.NPCInfo` draait en de editor sluit). Gebruik dit voor alles wat de gebruiker
  met Play test. Het log van de gebruiker (`Saved/Logs/ExoWorld.log`) liet de oorzaak direct zien ("geen grond").
- **Les:** patchscripts met `assert count == 1` zijn niet opnieuw te draaien als de vervanging de oude tekst als begin
  heeft (dubbele regels in de header); bij een halve patch eerst `git checkout` van de al gewijzigde bestanden.

## 2026-11-11 — Sessie 19: Huizen v3, ronde 1 (lookdev, balken, kalk, ramen in de muur)
- **Eerst afgemaakt:** de editorketen van sessie 18 (hoogtes, water, landschapsmateriaal, scatter, 23 huizen) als los
  PowerShell-proces (`Start-Process`, niet als achtergrondtaak van Claude Code: die werd bij weinig geheugen gestopt).
- **Lookdev (v3 stap 1):** `Tools/Blender/lookdev_houses.py` rendert huizen uit een huizen-.blend met Cycles (OptiX),
  vaste zon (40 graden, links voor), blauwe koepel, camera's driekwart/front/detail/dakvoet/achter/boven, texturen uit
  Art/Textures + verwering uit de vertexkleur (benadering van M_EW_Surface). ~10 s per beeld bij 40 samples.
  `Tools/Scripts/lookdev_compare.py` zet twee tags naast elkaar. Een v2-.blend maken: `git stash` van de generator.
- **Referentie:** designer-agent haalde 14 vrije foto's van Wikimedia Commons (`Art/Reference/Huizen_1535/`, niet in git)
  en schreef `docs/research/REFERENTIE_HUIZEN_1535.md` (observaties + top 10). Vrij leemvakwerk uit Oost-Nederland is
  er nauwelijks (foto's uit Westfalen/Nederrijn); Hattem zelf is mager.
- **Wat de 'voor'-opnames lieten zien:** kaarsrechte balken; de plankenscan lag dwars op liggende balken (naden door het
  hout); vlak oranje leem; kozijnen stonden 15 cm VOOR de bakstenen muur.
- **Texturen met ImageMagick** (`Tools/Textures/gen_trim_1535.py`; de gebruiker: "ImageMagick is de lokale image gen"):
  `eikenbalk` = 4 naadvrije plankstroken uit old_planks_02, elk met spiegelbeeld (rood kanaal van de normal omgedraaid),
  `kalk` = white_rough_plaster naar gebroken wit met vochtvlekken/regenstrepen uit ruis. Rollen in sources.json.
- **Generator (`hattem_houses.py`, v3):** `Part.timber` (lange eiken boxen en beams worden gehakte balken: krom, taps,
  getordeerd, UV met V langs de balk binnen één strook van 25 cm), toognagels, `MI_Kalk` voor 60% van de lemen vakken,
  `cut_openings` (snijdt per venster een gat in het buitenvlak van baksteen en zet dagkanten; kozijn `REC` 17 cm terug),
  één vervormingsveld per huis (1-3 cm, ouder = meer) en bulten in het riet, UV van de rietrand niet meer uitgerekt.
  Driehoeken per huis ~25k -> ~35-44k. Alle 245 huizen opnieuw gemaakt (291 s, 0 fouten).
- **Gevonden door de ramen terug te leggen:** lisenen in de topgevel liepen dwars over de vensters (zat achter de
  uitstekende kozijnen verstopt) -> onderbroken bij vensters.
- **Unreal:** `setup_building_materials.py` maakt `MI_Eikenbalk` en `MI_Kalk`; daarna alle huizen opnieuw importeren
  (`import_assets.py --filter SM_Huis_ --max 28`, herhalen tot 0). Stand: zie STATUS.
- **Higgsfield:** niet gebruikt (geen koppeling in de sessie, betaalde dienst); staat nu in de lijst van de
  betaalde-tools-maand in de roadmap.
- Les: patches met veel aanhalingstekens als .py-bestand schrijven (Write), niet in een bash-heredoc.
- **Ronde 2 (zelfde sessie):** gemiddelde kleur gemeten met `magick ... -resize 1x1!`: onze baksteen verzadiging 0,35,
  foto's van kloostermoppen 0,10-0,24. Nieuw palet per steen in `gen_materials_1535.py` (doffer roodbruin + 13% geelbruin,
  10% grijs verweerd, 7% paarsbruin) -> 0,24. Deuren in baksteen via dezelfde uitsparing als de vensters (`door(...,
  brick=True)`), brede luiken zonder middenstijl tweedelig, rietoverstek 0,5-0,8 m, `MI_Eikenbalk` grijzer getint.
- **Export duurt lang:** 245 huizen exporteren = 60 min (15 s per huis), importeren ~10 s per huis + opstarten. Daarom
  wijzigingen aan de generator eerst bundelen en op de vier proefhuizen in de lookdev beoordelen, dan pas één keten:
  generator -> export -> materialen -> import in delen -> opnames (`run_v3b.ps1` in de scratchpad van de sessie).
  De importlus van ronde 1 is na 28 huizen gestopt om ronde 2 mee te nemen.

## 2026-11-11 — Sessie 18: feedback 8-11 vervolg (brug, zweven, fundering)
- **Grond tegen de sluisbrug:** het landhoofd stond schuin op het 1 m-raster; de grond tot de gevel op dekhoogte + de
  AHN-dam binnen de gevel (3-5 m) gaf driehoekige punten door het metselwerk. `build_hattem_heightmap.py`: alleen de kern
  (`SLUICE_CORE_MARGIN` 1,5 m binnen de gevel) op dekhoogte, de rest binnen het metselwerk naar `SLUICE_HIDDEN_Z` (0 m NAP);
  meting langs de gevel met `sluice_prof`-script (scratch). In het spel gecontroleerd: gevel strak.
- **Zweven bij de brug:** `UEWWaterSubsystem` gebruikte de bounds; die van de IJssel/Streng (0,5) bedekken de stad en die
  van de gracht (1,7) de Streng bij de sluis -> 1,2 m boven het water zwemmen. Nu per watervlak een rastermasker (50 cm)
  uit de driehoeken van LOD 0 (`BuildMask`, log `[EW] water: ... masker`); maskeroppervlak = wateroppervlak (+0,1%).
  `setup_hattem_water.py` zet `allow_cpu_access` (voor een gecookte build). In het spel: speler staat in de Streng.
- **Meshes in elkaar (-429, 4440):** geen dubbele actors en geen kuil (editor-traces + hoogtekaart). Oorzaak gevonden met een
  Blender-reconstructie van de buurt (8 huizen op RD-plek, bovenaanzicht): de moestuin van **009387** (vlechtheg + bedden)
  lag tegen de voorgevel en stoep van 009385. De 'tweede kelderluik' was een moestuinbed. `plan_footprints`: tuinen buiten
  andere panden (`GARDEN_CLEAR` 0,1 m) en 3 m vrij voor hun voor-/zijdeur (`GARDEN_DOOR_CLEAR`); eerst 0,5 m geprobeerd ->
  tuinen 48 -> 16 (zijburen in rijen), met 0,1 m: 36. 23 huizen gewijzigd (19 tuin, 4 nog van de grachtwijziging).
  Hele huizen-.blend opnieuw gemaakt en geexporteerd (245, 0 fouten).
- **Doorvaart sluis:** onder de boog lagen nog aardhopen (AHN-dam) -> doorvaart voor/achter de drempel uitgegraven tot
  0,6 m onder het peil van die kant, met water (`SLUICE_PASS_OUT`, `CHANNEL_LEVEL`). water/landmask/scatter opnieuw gemaakt.
- **Nog NIET in Unreal** (editorketen gestopt door Claude Code wegens geheugentekort, vóór de eerste stap): doorvaart (r16,
  water) en de 23 huizen. Opnieuw draaien, elk een eigen editorrun: `update_hattem_heights.py --quit`, `setup_hattem_water.py
  --quit`, `setup_landscape_material.py;QUIT_EDITOR`, `setup_hattem_scatter.py --quit`, daarna
  `import_assets.py --filter SM_Huis_<id>` voor de 23 huizen in `git diff` van huizen_v2.json (lijst in STATUS).
- Les: de FBX-export van de huizen is niet bit-gelijk, dus importeer na een volledige export alleen de gewijzigde huizen
  met `--filter` (meerdere `py ...` achter elkaar in één `-EWExec="a;b;QUIT_EDITOR"`).
- Les: BugItGo-coördinaten in de feedback zijn de spelerspositie; de camera hangt er 3-4 m achter (traces vanaf dat punt
  raken alleen de grond).
- Volgende: lichtbollen op de armen in de toren; testscript klaar (`ew.Time 10`, BugItGo 19277 1507 620, met/zonder bloom,
  mannequin) -> vermoedelijk bloom van zonverlichte handen bij hoge belichting binnen.

## 2026-11-09 — Sessie 17: feedbackpunten 8-11 (gebruiker: "werk dat uit", met 13% weeklimiet)
- **Huizen in de gracht:** de kasteelgracht loopt door BAG-percelen van na 1535. `build_hattem_blockout.py` laat nu huizen
  weg waarvan de voetprint in het water (+4 m oever/talud) of onder 2,0 m NAP ligt -> 14 huizen rond het kasteel weg
  (257 in blockout.json; 240 geplaatst). Daarna in de editor: blockout, markt `--no-import`, lichten. Gecontroleerd in -game.
- **Planten op hellingen:** `align_to_surface` alleen nog voor Steentjes (`SURFACE_ALIGNED` in setup_landscape_material.py).
- **Spleet muurhoek:** hoekstukken per 1 graad (was 5: tot 2,5 graden fout) + rechte stukken 5 cm in het hoekstuk
  (`CORNER_STEP`, `CORNER_OVERLAP` in build_hattem_walls.py); 10 nieuwe SM_Muur_Hoek_*; walls opnieuw geplaatst.
- **Doorkijk aardewerk/put:** `revolve()` (market_1535.py) en `lathe()` (props_1535.py) deden `recalc_face_normals`, wat open
  schillen willekeurig omdraaide. Nu bepaalt de profielrichting de normaal (omhoog = buiten, omlaag = naar de as; lathe om
  x/y is gespiegeld -> faces omdraaien). Potten kregen een echte binnenwand + binnenbodem, kuip/kaarsschaal dicht.
  Meting met lijnen uit 26 richtingen per asset: props 62 -> 3 achterkanten (rest: onderkant, onzichtbaar).
- **Regen binnen:** naast 'overdekt' nu 'binnen' (dak boven de camera én 2,5 m rondom, of een muur ertussen) -> geen druppels.
- **Vast aan dakrand:** springen = optrekken of, als dat niet kan, loslaten; achteruit = loslaten (`TryClimbUp` geeft bool).
  Gebouwd, nog NIET in het spel getest.
- **Missing Project Settings:** de MetaHuman-assetrichtlijn eist ook `r.SkinCache.BlendUsingVertexColorForRecomputeTangents=2`
  en `SkeletalMesh.UseExperimentalChunking=1` (uitgelezen via `unreal.AssetGuideline`) -> in DefaultEngine.ini. Melding nog
  niet opnieuw bekeken in de editor.
- **Les:** de editor crashte (GPU-paginafout) tijdens setup_landscape_material.py -> in -game een dambord-landschap.
  Opnieuw draaien loste het op. Na een crash in een landschapsscript altijd even in -game kijken.
- **Open:** lichtplekken in de donkere toren zitten op de armen van het personage (niet de toren) -> uitzoeken.
  Niet gedaan (te groot voor deze sessie): zwemanimatie, zweven bij de brug, grond tegen de brug, meshes in elkaar bij
  de fundering, poorten/kasteel v2, beschoeiing.

## 2026-11-08 — Sessie 16: roadmap-aanvulling
- Gebruiker tevreden over de nieuwe huizen; vraagt een v3-ronde voor alle modellen (organischer, realistischer).
  Alleen in de roadmap gezet (feedbacksectie fase 2, na de open punten); er is nog niets aan gebouwd.

## 2026-11-08 — Sessie 15 (vervolg): feedback van de gebruiker (31 screenshots)
- Gebruiker vulde `Feedback/7-11-2026/` met screenshots; naam = uitleg. Verdeeld over 5 agents (huizen, muren/bruggen,
  ontwerp, programmer, materialen). Feedback-map niet in git (66 MB), wel de punten in de roadmap.
- Boom 1 fps: DynamicWind-shader rekent Time*WindSpeed, dus elke snelheidswijziging = sprong; wij zetten 4x/s een nieuwe
  snelheid met vlagen -> vaste snelheid per weertype, vlagen via amplitude op wereldtijd, elke frame.
- Onbereikbare huizen: floodfill op blockout.json (`Tools/Terrain/check_hattem_reach.py [--v2]`): 39 -> 8 (hofjes).
- Huizen v2.1 (258) opnieuw in delen geimporteerd (9 runs, ~5 min, vrij geheugen ~9 GB). Muren/bruggen: eigen
  plaatsingsscript `setup_hattem_walls.py`; `setup_hattem_blockout.py` slaat muur/torens over als SM_Muur_Recht_10 bestaat.
- Volgorde terrein na de grachtwijziging: update_hattem_heights -> setup_hattem_water -> setup_landscape_material ->
  setup_hattem_scatter (elk een eigen run, ~1-2 min). PlayerStart verzet met `move_hattem_playerstart.py`.
- Opnames: spawn (muur + toren), Dijkpoort-brug met ophaalvak, Dorppoort-brug, westmuur uit de lucht, straat.

## 2026-11-07 — Sessie 15: biodiversiteit, markt, code-review-fixes (met drie agents tegelijk)
- Drie agents parallel (general-purpose met de ew-rolbestanden): techart biodiversiteit, techart markt, programmer
  code-review top-10. Hoofdsessie: editor dicht, bouwen, scripts draaien, opnames, docs.
- C++ (programmer-agent, geschreven terwijl de editor open stond): in een keer gebouwd zonder fouten (49 s). Nieuw:
  `UEWWaterSubsystem`, `UEWPopulationSubsystem` (save v5), NPC-LOD, dagritme op `OnRequestFinished`, zon/maan in stapjes.
  Gevonden bug: geplaatste NPC's worden al in PostInitializeComponents bezeten; BeginPlay zette de ticks daarna weer aan.
- Editor opslaan van buitenaf: `ue_mcp.py cmd "py unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)"`,
  daarna `CloseMainWindow()`; sluiten ging netjes.
- Biodiversiteit: struikhei-import (`import_assets.py --filter SM_Veg_Struikhei`), landschapsmateriaal (16 grassoorten,
  nieuwe lagen Heide/Akker, `landmask2_4096.png`), scatter 7035 instanties. Enk: stroken met voren en akkerrand zichtbaar.
- Markt: `setup_hattem_market.py --quit` -> 14 materiaalinstanties, 14 meshes, 74 stukken; 21 oude actors weg (3 kramen +
  hun aardewerk). Opname vanaf het noorden: twee rijen kramen, put, waagbalk voor de kerk.
- Valkuil: `EditorStaticMeshLibrary.has_vertex_colors` gaf False voor alle bloemen, ook gekleurde; niet bruikbaar als test.
- Log: `MI_Vlam missing usage flag Nanite` -> in het spel standaardmateriaal op de vlam (roadmap).
- `landmask2_4096.png` en `scatter.json` in .gitignore (gegenereerd).
- Hei en jeneverbes wit in -game: vertexkleur werd als lineair gebruikt (sRGB) -> pow(VC, 2,2) in M_EW_FoliageVC
  (geldt voor alle 16 wilde soorten; weiland iets donkerder). De oude opmerking 'pow 2.2 maakt zwart' kwam van de
  zelfschaduw van de oude normalen. Diagnose met `viewmode unlit` + SubsurfaceColor-buffer en GeometryScript (vertexkleur).
- Git Bash + `-game /Game/...`: zet `MSYS_NO_PATHCONV=1`, anders wordt het kaartpad een Windows-pad en hangt het proces.
- NPC-test: aankomen/activiteit werkt. 'Na ew.Load op de spawnplek' was test-timing: `ew.After` telt echte tijd en
  LoadMap blokkeert ~18 s, dus NPCInfo kwam een frame na het laden. Zet tests >= 25 s na de load. Wel verbeterd: NPC
  teleporteert in BeginPlay al naar de bewaarde plek; naar de stop springen alleen na >= 600 spelseconden afwezigheid
  (de smid sprong 34 m en kwam op een dak). Hertest: marktvrouw/koster 'terug op zijn plek', smid 'loopt verder'.
- 3 i.p.v. 4 NPC's: de boer staat in een WP-cel ~500 m west (laadt pas in de buurt); dat was al zo (roadmap).
- Fakkel/lantaarn zonder Nanite (`props_1535.py`), opnieuw geexporteerd en geimporteerd; vlam weer geel in het spel.
- Tweede ronde (huizen v2): drie agents (huizen vorm, huizen materialen, boer-NPC); urenlimiet onderbrak ze, hervat met
  SendMessage zonder werkverlies. Afspraak verwering vooraf vastgelegd (vertexkleur `Verwering` RGBA), daardoor sloten
  generator en materiaal zonder aanpassing op elkaar aan.
- Import van 271 huizen (6,2 mln driehoeken) in een run: door Claude Code gestopt (geheugen bijna op). Daarom
  `import_assets.py --max N`; in delen van 20-30 per editorrun (~7 min, piek ~6,5 GB). `SM_Huis_015191` wordt elke run
  opnieuw geimporteerd (SHA-tag blijft niet staan?) -> nog uitzoeken.
- UE 5.8: `set_material_instance_static_switch_parameter_value` geeft ALTIJD False (bResult nooit gezet) -> nalezen
  met de getter.
- Eerste opname: hele noordelijke dakvlakken helgroen (mos x2,5 + 'naar boven'-term). Mos nu vlekkerig, max ~60%.
- Na `setup_hattem_blockout.py` altijd `setup_hattem_market.py --no-import` (anders staan de oude kramen terug).
- Boer-NPC: tick-cyclus bij alle personages (AddTickPrerequisiteActor vs bTickBeforeOwner, 73.540 meldingen) opgelost;
  lange paden met uitwijken en tijdelijk 100 m navmesh; erf <-> Markt getest.

## 2026-11-06 — Sessie 14: speler als MetaHuman
- Zonder MetaHuman Optional Content werken vaste lichaamstypen niet, maar het parametrische lichaam wel:
  `setup_player_metahuman.py --list` logt de maten, `--shape Naam=waarde,...` zet ze (komma's: EWExec splitst op `;`).
- Auto-rig (`--rig`, 23 s) en huidtexturen (`--textures`, ~70 s) via de Epic-clouddienst; inloggen ging vanzelf
  (persistente Epic-login). De basiskleur van de huid faalt zonder Optional Content (texture synthesis) -> gezicht wit.
- Valkuil: in een slate-tick-callback is `sys.argv` al van een later script -> argumenten bij de start kopiëren (`ARGS`).
  Daardoor bleef de editor eerder open (`--quit` werd niet gezien).
- `build_meta_human` geeft via Python een RuntimeError ("Cannot break link ..." in de gekopieerde control rigs), maar de
  assets komen er wel (BP_MHC_Speler, body/face meshes in `.../MetaHumans/Speler`).
- Koppeling: `setup_player_metahuman_link.py` maakt IK-rigs (auto retarget definition + FBIK), RTG_EW_UEFN_naar_MetaHuman
  (default ops, exacte ketenkoppeling) en via C++ `CreateRetargetAnimBlueprint` een AnimBP met alleen "Retarget Pose From
  Mesh" (Node is privé -> via reflectie). MH_Lichaam/MH_Gezicht onder Mesh; de mannequin is onzichtbaar maar tikt altijd.
- Opnames in -game op L_Proving_Flat (lopen/rennen met ew.TestWalk): lichaam volgt de animaties met eigen proporties.
  De eerste -game-start duurde >5 min (mesh-builds na de editor-build).
- ConvAI-plugin (door de gebruiker toegevoegd) weer verwijderd op verzoek; bewaard in `E:/System weer/_uit_project/ConvAI`.
- Vervolg: gebruiker leverde `E:/System weer` (MetaHumans-sample 5.7, MLDeformerSample, HyperAttributeManager, Voyager).
  MetaHumans Ada + Taro gekopieerd naar `Content/MetaHumans` (verwijzingen kloppen alleen op dat pad). Plugins RigLogic,
  HairStrands, LiveLink, LiveLinkControlRig, MetaHumanRuntime aangezet. Nieuw `UEWAppearanceComponent` (spawnt de
  MetaHuman-blueprint, Body onder Mesh + retarget-AnimBP, alles zonder collision, mannequin onzichtbaar maar altijd
  getikt) en `ew.Appearance`; de vaste componenten van de eerste versie zijn weer uit de blueprint. Ada en Taro delen
  hetzelfde skelet -> een AnimBP. CDO van de blueprint pas na het compileren vullen.
- Opname: Taro loopt met kleding en haar; Ada direct na het wisselen grijs/blokjes = shaders nog aan het compileren.
- Andere systemen beoordeeld (roadmap): ML Deformer pas bij de protagonist, HyperAttributeManager als naslag,
  Voyager mogelijk voor 2026. Code-review van ExoworldGameplay uitbesteed aan de programmer-agent.
- Tweede opname Ada: zwart silhouet zonder haar = 8K-texturen en grooms nog aan het bouwen (log: Building texture
  FaceCavity_MAIN 8192x8192); eenmalig, daarna in de DDC.
- Kerk: UCX per steunbeer (2 delen), traptrede en torenplint -> 55 convexe vormen (gecontroleerd via body_setup.agg_geom
  in een commandlet; editor-subsystems werken daar niet).
- Stambotsing: stamstraal gemeten met GeometryScript (copy_mesh_from_static_mesh + get_all_vertex_positions(dm, False)
  -> tuple (mesh, VectorList, bool), `.convert_vector_list_to_array()`), mediaan tussen 30 en 80 cm. Test met
  ew.TestWalk tegen een losse eik: stopt precies voor de stam; Taro legt een hand op de stam.
- Review-fixes: WaitForGround tracet herhaald en negeert niet-landschap (multi-trace stopte bij het eerste dak);
  water wordt opnieuw gezocht na FWorldDelegates::LevelAddedToWorld.
- Acties afgeschermd (review B1-B3) met `IsBusyWithAction()`; gecontroleerd met unit-tests (4/4) en in -game:
  bank (zitten/opstaan, voet max 17 cm), ladder op/af, oppakken, richel grijpen. Let op: overlappende ew.After-tests
  storen elkaar; klim-dieptes alleen met `ew.InteractDebug 1`. Pickup-namen hebben nu UAID's -> `ew.TestInteract EWPickup`.
- Prestatie met Taro (L_Proving_Flat, DoelPC, 1440p): 48 fps, GPU 19,1 ms, VRAM-piek 5,3 GB
  (`docs/perf/2026-11-06_1527_L_Proving_Flat_DoelPC.md`). Vergelijking met de mannequin is afgebroken: Claude Code
  stopte de run omdat het werkgeheugen bijna op was. Later opnieuw (editor van de gebruiker stond open): mannequin 52 fps,
  GPU 17,4 ms, GT 5,0 ms -> MetaHuman ~+1,7 ms GPU, ~+2,4 ms game thread (`docs/perf/2026-11-06_1649_...`).
- Variant_* opgeruimd: broncode weg (ging per ongeluk al mee in commit 9421a5c, git rm stond nog klaar), include-paden uit
  ExoWorld.Build.cs, content naar `E:/System weer/_uit_project/Variant_content`. Build ok; L_Proving_Flat en
  Lvl_ThirdPerson laden zonder fouten. AExoWorldCharacter blijft zolang de redirect bestaat.
- Review S1/S2/L1/C2: save-sleutel `<kaart>.<actor>` (versie 4; `bLegacyKeys` leest oude saves), IEWSaveable niet in BP
  (CannotImplementInterfaceInBlueprint + null-check), ladder weg -> MOVE_Falling + montage stop, stamina eerst begrensd.
  Test: 4 voorwerpen, kistje oppakken, ew.Save/ew.Load -> 3 voorwerpen, kistje in de inventaris (3/25 kg).
- Hagen: NWB `fow` 4 = rotonde, `bstCode` != RB = fietspad e.d.; hagen alleen langs rijbanen en 60 m vrij rond rotondes.
- Heidezand: `Tint_Zand` (0,78/0,78/0,82). Landschapsmateriaal draaien met EWExec "py ...setup_landscape_material.py;QUIT_EDITOR".
- Regen onder daken: trace omhoog vanaf de camera; log `[EW] regen: overdekt/open lucht` (LogEWTimeWeather, niet LogExoworld:
  die categorie bestaat niet in ExoworldWorld).
- IJsseloever: designer-agent vond dat de sprong uit onze CANAL-knip kwam; IJSSEL_BANK_FIX trekt de AHN-oever door.
  Volledige keten in 4 aparte editorruns (hoogtes, materiaal, water, begroeiing) zonder fouten.
- Vuurlicht: eerste versie (45 cd, kleur 1/0.52/0.22) gaf een egaal roze-wit plein onder het nachtfilter; 12 cd en
  verzadigd oranje (255,105,28) geeft lichtplekken. Kleur oogt nog rood (nachtfilter).
- Fakkelpaal SM_Prop_Fakkel (props_1535.py) + M_EW_Vlam/MI_Vlam (onbelicht, additief, UV.y: FBX keert V om -> 1-V =
  hoogte). Eerste vlam (sterkte 8) was wit overbelicht -> 2,5 en oranjer. Valkuil: Python-heredoc met "\n" in een
  shaderstring gaf echte regelovergangen -> syntaxfout; zulke bewerkingen met de Edit-tool doen.
- Nachtfilter: verzadiging/gain alleen op Shadows/Midtones (HighlightsMin 0,25) -> vlammen weer geel-oranje.
- Kaarslicht in vensters via M_EW_GlasInLood (MPC Daglicht, hash per 2,5 m-cel, KansVerlicht 0,35, sterkte 3).
  Valkuil: BugItGo midden in de stad kwam in een huis (zwart beeld) -> TestWalk door de Dijkpoort gebruiken.
- NPC v1: BP_EW_NPC als kind van BP_ThirdPersonCharacter (BlueprintFactory parent_class), Routine-component via
  SubobjectDataSubsystem, CDO auto_possess_ai + ai_controller_class. Navmesh: invokers (RegisterInvoker in de
  routine) + bGenerateNavigationOnlyAroundNavigationInvokers. De allereerste MoveTo faalt (navmesh nog niet klaar) ->
  opnieuw proberen elke 3 s. Valkuil: bash-heredoc met C++ brak op een aanhalingsteken -> bestanden met de Write-tool.
- Hattem-NPC's: eerste poging -> 2 NPC's op een dak (verschenen midden in hun huis) en de smid vond geen pad (doel 96 m
  weg, navmesh maar 30 m rond de invoker). Nu: verschijnen op de Markt, tussendoelen aan de rand van de navmesh, projectie 10 m.
- Activiteit-animaties: TMap<FName, TSoftObjectPtr> vanuit Python bleef leeg (stil) -> animatie per stop in de struct.
  Ook: does_asset_exist bij het opstarten soms False -> unreal.load_asset. BenchConversation3 is zittend (NPC zit in de lucht).
- Gebruiker vroeg agents voor review en onderzoek: 6 agents (code-review volledig, visuele QA met 4 -game-runs, roadmap-audit,
  groepsgedrag, gehuchten + Zandkamp 40 (= 8051 XD Hattem, binnen de kaart, RD 200717/498926), wilde-flora-generator).
- Fixes: zwembenen (graph overschreef de benen; nu uit de animatie na de graph), NPC-versnelling langs paden
  (NavMovementProperties via GetNavMovementProperties(); oude veld is deprecated/protected), modder mud_forest, ISM eerst
  vullen dan registreren (navmesh), vuurlicht 5 s-tick overdag en geen jitter met schaduw, lantaarns, wereldbaksteen,
  horizonring. M_EW_FoliageVC: Multiply float3 x VectorParameter compileerde niet (stil, standaardmateriaal = zwarte
  planten) -> custom nodes; SimpleGrassWind via Python ook vervangen door eigen wind; geen pow 2.2 op vertexkleur.

## 2026-11-04 — Sessie 13: tijd en weer, afsluitcrash, AI-team
- Gebruiker paste CLAUDE.md en ROADMAP.md aan op GitHub (rollen voor agents). Omgezet naar echte Claude Code-agents in
  `.claude/agents/` (ew-programmer, ew-techart, ew-qa, ew-designer); `.mcp.json` kan geen mappen per agent afschermen.
  Producer = hoofdsessie. Blender-kwaliteitsregels naar roadmap §6; schaal rechtgezet (Blender in m, export naar cm).
- **Afsluitcrash op L_Hattem_1535** (bestond sinds de verspreiding): `UDynamicWindSubsystem::PreDeinitialize` ruimt de
  windprovider op terwijl de ISKM-proxies van de bomen er een kale pointer naar houden en ook UObjects (skeletal mesh,
  skelet) lezen; het weghalen van primitives verwerkt de scene pas bij de volgende frame-update, die bij afsluiten niet
  komt. Fix in `AEWScatterCell::EndPlay`: componenten weg + `Scene->UpdateAllPrimitiveSceneInfos` via een render-commando.
  Valkuilen: (1) bij afsluiten ontlaadt World Partition de cellen eerst (reden RemovedFromWorld, `bIsTearingDown`), dus
  niet alleen op `Quit` testen; (2) bij een kaartwissel (ew.Load) faalt `FScene::Update` op `!RenderCommandPipe::IsReplaying`
  -> `UE::RenderCommandPipe::FSyncScope`; (3) diezelfde scope bij afsluiten gaf zelf een crash -> alleen als
  `!IsEngineExitRequested()`. Eindtest 4/4 schoon. Engine heeft geen PDB's: callstacks zijn naamloos, bisecten werkt.
- Tijd/weer-subsystem afgemaakt en gecommit. `windsysteem -1` was geen fout (= geen cvar-override). Opnames om 6:35, 12,
  bewolkt, regen, 19:47, 23, mist: nacht veel te licht -> `ew.ExposureMinEV` -1,5 (vergeleken -3/-1,5/0) + nachtzicht
  (verzadiging 0,4, blauwe zweem, tussen -4 en -12 graden zon). Gecontroleerd om 21, 23 en 2 uur.
- Tijd/weer in de save (versie 3, `FEWSavedClock`; ExoworldGameplay hangt nu af van ExoworldWorld).
- Regen: een tech-art-agent zocht uit dat Niagara via Python niet te bouwen is (geen API voor modules/user parameters) en
  schreef `setup_weather_assets.py` + aanpassingen aan `setup_building_materials.py`/`setup_landscape_material.py`
  (MF_EW_Nat in M_EW_Surface en het landschap) + een C++-voorstel, dat ik heb ingebouwd. Fout gevonden bij het draaien:
  `set_material_instance_scalar_parameter_value` vond de parameters niet vlak na het hercompileren -> direct
  `scalar_parameter_values` zetten. Opnames: regen-strepen zichtbaar, riet/schors donker en nat, lucht grijs; storm schuin.
- Meting met vaste camera in het weiland: droog 41 fps (GPU 22,6 ms, render thread 24,3 ms), regen 40 fps (+0,8 ms GPU).
  Niet vergelijkbaar met de 50 fps van sessie 12 (geen vaste camera) -> roadmappunt.
- Vervolg (zelfde dag, feedback gebruiker): (1) geen gras bij Play in de editor: de editor-scalability stond op Laag
  (grass.DensityScale 0, ScreenPercentage 50); ExoworldCore past nu DoelPC toe bij PIE. Controle-script
  `Tools/Unreal/check_pie_settings.py` (start PIE via LevelEditorSubsystem en logt cvars). (2) Console ook op F10; toetsen
  PageUp/PageDown/Home/End voor tijd en weer met melding in beeld. Valkuil: op het eerste frame gaven alle toetsen
  'net ingedrukt' -> eerste 2 s negeren. SendKeys/SetForegroundWindow vanuit dit proces komen niet in het spel aan.
  (3) Regenpakket van de gebruiker (E:/System weer/WeatherSystem) gekopieerd met hetzelfde /Game/WeatherSystem-pad;
  Niagara-regen (User.SpawnRateMultiplyer) rond de camera, x3 dichtheid; GeneralMPC.Humidity = natheid. Namen van
  parameters uit de .uasset-bytes gehaald (regex), zonder editor.
- Vervolg 2 (feedback gebruiker): gras groeide in de rivier (water = leeg masker = gras) en tot halverwege padranden.
  Masker: water = modder; grasgewicht pas vanaf 60% grasbodem; onkruid smalle strook. Grote valkuil: `import_texture` in
  setup_landscape_material.py sloeg bestaande texturen over, dus nieuwe maskers (ook die van 2 nov.?) kwamen nooit in Unreal;
  het masker wordt nu altijd opnieuw geimporteerd. Controle-opnames: speler met BugItGo op een padpixel/oeverpixel
  (let op: het masker is 4096x4096, de kaart 2541x2033 -> rijen en kolommen apart schalen). Regen: Niagara-druppels
  zijn licht en verdwijnen tegen een lichte lucht; verre laag donkerder (Dekking 0,45, Helderheid 0,22); Niagara 6 m hoger.
  Console ook op `/` (Slash).
- Vervolg 3: gebruiker keurde nacht/regen/gras/toetsen goed ("het werkt goed"). Water: tech-art-agent koos eigen
  watervlakken (Water-plugin is experimenteel, kost GPU, WaterBodies verdwijnen bij WP-ontladen), schreef
  build_hattem_water.py (gedraaid) en setup_hattem_water.py. Bij het draaien: `set_mesh_uvs_from_planar_projection` heet in
  Python `set_mesh_u_vs_from_planar_projection`; ComponentMask via Python gaf float4 -> Custom-node met float2; een al
  naar Substrate omgezet SLW-materiaal hergebruiken gaf een tweede SLW-node -> materiaal elke run vers. Ook: Niagara-regen
  kantelt nu met de wind (systeem bovenwinds). Opnames IJsseloever: helder ondiep water met rimpels; 47 fps aan de oever.
- Vervolg 4: ontwerper-agent zocht het water van 1535 uit (referentieboek §5.1, `docs/research/WATER_1535_VOORSTEL.md`).
  Ik heb build_hattem_heightmap.py uitgebreid (modern water weg, `CHANNELS` graven met bodemprofiel + oevers 1:2,
  `DAMS`, `water_seeds.json` met vaste peilen) en build_hattem_water.py leest die zaadpunten. Valkuil: dammen van 6 m
  in een gracht van 18 m lekten -> alles 1 waterlichaam; straal 13 m. Tech-art-agent schreef de C++-functie om hoogtes
  in het bestaande landschap te vervangen (Python kan het niet exact; LandscapeImportHeightmapFromRenderTarget afgewezen).
  Volgorde die werkte: heightmap -> update_hattem_heights.py -> landmask + scatter + water (Python) -> in een editorrun
  `py setup_landscape_material;py setup_hattem_water;py setup_hattem_scatter --quit`. Water in een verzonken gracht zie je
  van 30 m afstand niet (achter de oeverrand) -> opnames vanaf de rand.
- Vervolg 5: beek + molenkolk. Valkuilen: Python-klasse heet `GeometryScript_MeshEdits` (niet MeshBasicEdits);
  heights + materiaal + water + scatter in een editorrun gaf een GPU-crash (page fault) -> aparte runs; kolkoever in
  trapjes door vlakke bodem + pixelellips -> bodem laten oplopen naar de kade (`klev - 1 + 1.25*e`).
- Vervolg 6: molen naar de beek, oude watermeshes opgeruimd, waden. Valkuilen: (1) watercollision via GeometryScript-mesh
  werd niet gebouwd (trace raakte alleen landschap) en de responses eindigden op Block -> water zonder botsing, detectie via
  tag + bounds + peil; (2) `GetComponentsBoundingBox()` telt alleen colliderende componenten -> `(true)`; (3) de testwandeling
  stopte bij de Streng door een trede van 0,8 m aan de geulrand (oever begon op peil+0,25, bodem op peil-0,5) -> talud vanaf
  de bodemrand. Opstartregel met een absoluut scriptpad liep vast op quotes -> scripts in Tools/Unreal zetten.
- Vervolg 7: zwemmen v1 (MOVE_Flying + drijven, zwemanimaties uit de FreeAnimationLibrary op DefaultSlot). Encodingfout
  hersteld in EWCharacter.cpp en setup_hattem_water.py (PowerShell Get/Set-Content maakte van UTF-8 dubbel gecodeerde tekst).
- Content gemaakt door scripts (niet in git): `/Game/Exoworld/Shared/Materials/Water/*`, `/Game/Exoworld/Era1500/Water/Hattem/*`, `/Game/WeatherSystem/*` (Import-WeatherSystem.ps1), `/Game/Exoworld/Shared/Materials/Weer/*`, `/Game/Exoworld/Shared/VFX/Weer/*`,
  en M_EW_Surface/M_Landscape_Hattem opnieuw gebouwd (`setup_weather_assets.py --materials`).

---

## 2026-11-02 — Sessie 12: bomen en hagen met de Procedural Vegetation Editor
- Plugin `ProceduralVegetationEditor` + `DynamicWind` aangezet. De exporter van Epic (`PV::Export::ExportCollectionAsMesh`)
  zit privé in de editor-DLL -> eigen plugin `Plugins/EWVegetationTools` met een kopie (`Tools/Unreal/vendor_pv_export.py`,
  opnieuw draaien na een engine-update) en de commando's `ew.PVInfo <asset>`, `ew.PVExport <asset> <map> <naam>
  [static|skeletal] [bake] [Node.Pad=Waarde | @bestand]`, `ew.PVQuitWhenDone`. Graaf doorrekenen zoals de PVE-tests:
  `UPCGDefaultExecutionSource` + inspectie, data van de Export-node.
- Opstartoptie `-EWExec="cmd;cmd"` (ook `py @Tools/...`): `-ExecCmds` werkt niet in de editor en `-ExecutePythonScript`
  sluit de editor meteen na het script (asynchrone export werd afgebroken). De Unreal-MCP heeft geen console-tool.
- Valkuilen: (1) zonder `r.Nanite.Foliage=1` voegt de exporter alle bladeren samen: 1,08 GB per boom en 4 min; met: 6,7 MB,
  27 s. Na het aanzetten compileert de editor een tijd shaders. (2) Bij het opstarten is de asset-registry nog niet klaar:
  `wait_for_completion()`; `does_asset_exist` gaf toch onwaar -> bestaande PV-kopie hergebruiken. (3) De exporter maakt
  onderdelen `SKM_<takje>` naast de takjes; die moeten mee opgeslagen worden, anders geen bladeren na een herstart.
  (4) Direct na het openen tekent Nanite de boom als voxelblokjes (data nog niet gestreamd/gebouwd); na ~1 min goed.
- Soortdata: de JSON-groeidata van Epic (beuk, hazelaar, esp, esdoorn) hoort bij het verouderde preset-systeem en wordt
  niet geladen. Soorten dus zelf: groeiparameters per soort (`SPECIES_TREE` in `setup_trees_pve.py`), eigen bladeren,
  eigen schors.
- Bladeren: `Tools/Vegetation/make_leaves.py` tekent per soort een atlas (2x2) met vorm, nerven, kleur, normal en
  doorschijnendheid, plus de omtrek als rijen (JSON). Eerste versies: eik/meidoorn waren onderaan het breedst (vorm piekte
  op 28% van de lengte) en de berkenschors had ronde vlekken -> bijgesteld (lenticellen als liggende streepjes).
  `twigs_1535.py` (Blender) bouwt per soort 3 takjes met bladeren als echte geometrie langs die omtrek (zoals de takjes
  van Epic: geen alfa, sneller met Nanite), ~550-1650 vlakken. Materialen: kinderen van de PVE-voorbeeldmaterialen
  (master MA_Foliage_Trees; "Normal" = RG normal + B doorschijnendheid; VT-texturen).
- Schors (Poly Haven CC0, `download_ground_textures.py --schors`): eik jolcham_oak_bark_01, beuk japanese_hackberry_bark,
  hazelaar sakura_bark, meidoorn trident_maple_bark, berk afgeleid van sakura. Gebakken met de TrunkTextureSetup-node
  (Mode=TextureCreate + `BakeTextures()`, wel geexporteerd) -> T_Stam_<Soort>.
- Kijken: `Tools/Unreal/preview_trees.py` zet de bomen op een rij in L_Proving_Flat (niet opgeslagen), opnames met
  `python Tools/Scripts/ue_mcp.py shot x y z pitch yaw uit.png` (Git Bash: `MSYS_NO_PATHCONV=1` bij /Game-paden).
- Eerste eik: 10,6 m en te ijl -> hoger, dikkere stam, twijgen dichter op elkaar.
- Vorm bijstellen met proefreeksen (`setup_trees_pve.py --sweep`, `preview_trees.py --filter Test`). Uit de tooltips:
  grootte = groeicycli (node CreateConstant_0, standaard 45) x SegmentLength; `PlantTargetLength` doet weinig. Kroonbreedte:
  `BranchTargetLength` (5 m = smalle kroon; 0 = onbeperkt) en `BranchScale` (> 1 = uitwaaieren). Dichtheid: `LightRequirement`.
  Eik vastgelegd: O5 (65 cycli, onbeperkt, BranchScale 1,25, hoek 65; ~15 m hoog, ~14 m breed) voor A/B, O6 (licht 0,35) voor C.
  Berk met zwaartekracht 6 viel om (kale paal) -> terug naar 3,4.
- Nieuw commandokanaal: `python Tools/Scripts/ue_mcp.py cmd "<commando>"` schrijft Saved/EWCommands.txt; de plugin voert de
  regels elke seconde uit in de draaiende editor (ook `py "<pad>"`). Valkuil: `r.Nanite.Streaming.StreamingPoolSize 2048`
  laat de editor crashen (moet kleiner zijn dan de grootste GPU-allocatie, 2048 MB); 1536 veranderde niets.
- Voxelblokjes waren geen geheugenprobleem en ook geen wachttijd: een editor op de achtergrond rendert alleen bij een
  opname, en Nanite laadt pas detail tijdens het renderen. Na 15 opnames achter elkaar is alles scherp ->
  `ue_mcp.py shot` warmt nu standaard 15 beelden op.
- Ronde 3: beuk B5 (licht 0,15, BranchScale 1,1, 65 cycli, spacing 0,08) en B6 (licht 0,10, 70 cycli) = dichte kronen;
  berk R2 (zwaartekracht 3,4, 55 cycli, takken max 4 m) en R3 (hangender, Gravity-node 0,5). Vastgelegd in SPECIES_TREE en
  VARIANTS; beuk/berk-PV-kopieen eerst verwijderd zodat oude waarden (PlantTargetLength 30) niet blijven hangen.
  Eindresultaat: eik 15-18 m / ~14 m breed, beuk 15-16 m / 13-16 m, berk 14-15 m / 9-10 m, struiken ~2,8 m.
- Wind en prestaties (een hulpagent zocht DynamicWind uit in de engine-bron): geen windactor nodig, maar wind werkt
  alleen op een UInstancedSkinnedMeshComponent met `SetTransformProvider(UDynamicWindData)`; een SkeletalMeshActor beweegt
  niet. Nieuw `ew.TestTrees` (ExoworldWorld) in modi isk/skel/sm; `setup_trees_pve.py --static` maakt SM_-varianten.
  Metingen in `docs/perf/2026-11-02_bomen_samenvatting.md`. Valkuil: de perf-runs schrijven geen Saved/Logs; daarom
  elke modus ook met een losse -game-opname gecontroleerd. Windbeweging bewezen met twee opnames 1 s uit elkaar (verschilbeeld).
- Verspreiden: een hulpagent schreef `Tools/Terrain/build_hattem_scatter.py` (regels per categorie, uitsluitingen water/
  paden/gebouwen/muur, vaste seed, asserts, voorbeeldkaart) en vond een fout in `build_hattem_landmask.py`: PIL schaalt RGBA
  met voorvermenigvuldigde alfa, waardoor modder/zand/bosgrond alleen op paden stonden (0,03% i.p.v. 3,6/0,2/1,2%). Per kanaal
  geschaald; landschapsmateriaal opnieuw geladen (`setup_landscape_material.py`).
- `AEWScatterCell` (ExoworldWorld): lijsten mesh + transforms, bouwt transient ISKM (wind) / ISM in OnConstruction en BeginPlay.
  Valkuilen: (1) `spawn_actor_from_class` negeerde de plek (statische root) -> `set_actor_location` erna; alle 154 cellen
  stonden eerst op x = 38,9 km. (2) World Partition: `get_all_level_actors` ziet niet-geladen actors niet, dus de foute cellen
  bleven bestaan; met de editor dicht de 154 externe-actorbestanden (van 14:04) verwijderd, en het script laadt nu eerst alle
  EWScatter_-cellen via `WorldPartitionBlueprintLibrary.get_actor_descs/load_actors`. (3) ISKM `AddInstances` wil een
  AnimationIndices-array van dezelfde lengte.
- Opnames in het spel: erf met dichte meidoorn/hazelaar-haag en eik, bosrand bij de molen, open akkers ten oosten. Meting
  weiland: 50 fps (`docs/perf/2026-11-02_1410_..._verspreid.md`).

---

## 2026-11-01 — Sessie 11: kerk Sint-Andreas
- Gebruiker: de rasters zijn weg genoeg; de rest kan later bij het bouwen in Blender -> genoteerd in de roadmap, door naar
  de kernpanden.
- Onderzoek kerk (referentieboek §2, bronnen 24/25): basiliek (Spoel 1999), nok 24 m, toren 16,5 m tufsteen + ~8 m baksteen,
  zadeldak tot 1611, koor 3/8 (1504), Mariakapel rechtgesloten (noord), Annakapel 3/8 (zuid). De BAG-plattegrond bevestigt
  de kapelvormen. Plattegrond omgerekend naar de kerkas (-3,2 graden in RD); maaiveld onder de kerk is vlak (+-0,5 m).
- `gen_materials_1535.py`: Tufsteen (onregelmatige lagen, 3 m tegel), Leien (rijen van 14 cm, 2 m), Zandsteen (Bentheimer,
  2 m). Eerste versie tufsteen leek op hout (te fijne strepen) en zandsteen had felle roestvlekken: bijgesteld.
- `Tools/Blender/generators/hattem_church.py` -> `Art/Blender/Era1500/Architecture/Hattem_Kerk.blend` -> `SM_Kerk_Hattem`.
  Vensters/deuren: snijvormen (dagkanten krijgen MI_Zandsteen via Boolean EXACT met material_mode TRANSFER), glas-in-lood
  achterin, middenstijl + twee dunne spitsboogjes (arc_bar). Daken als convexe hull (schilddak boven de 3/8-sluiting).
  Snelle controle met Workbench-renders in Blender voordat het naar Unreal gaat (scratchpad-script render_church.py).
- Unreal: `setup_building_materials.py` maakt MI_Tufsteen/MI_Leien/MI_Zandsteen; `setup_hattem_blockout.py` plaatst
  `SM_Kerk_Hattem` (als die bestaat) i.p.v. de blokken; `setup_hattem_town.py` importeert ook `SM_Kerk_`. Gedraaid met
  `UnrealEditor.exe <uproject> -ExecutePythonScript=setup_hattem_town.py` (~2 min). Opnames in -game: toren west, zuidportaal,
  vanaf het noordoosten (eerst stond de camera in een huis/onder het maaiveld: posities nu uitgerekend vanuit de kerkas).
- Gebruiker: glas-in-lood (gebrandschilderd) voor de kerk(en) later -> roadmap.
- Dijkpoort: monumentenregister 20937 (PDF: tekst via de Read-tool, geen pypdf) + lijst 1915: valheksleuf en resten van
  de oude uitkraging; torentjes/bovendeel van Cuypers 1909. BAG-pand 6333 (bouwjaar 1400) is de poort zelf: stond als
  huis in de stad en de blokpoort stond 8 m te noordelijk. Nu: `GATE_MODELS` + `SKIP_PANDEN` in `build_hattem_blockout.py`,
  muurring met twee punten op de zijkanten van de poort, muur maar 3 m weggeknipt (valt binnen het poortgebouw).
- `hattem_dijkpoort.py` hergebruikt de bouwstenen van `hattem_church.py` (nu importeerbaar). Valkuil: overlappende
  snijvormen (doorgang + valheksleuf) -> de EXACT-boolean liet een achterwand staan; opgelost met `use_self`.
- Opnames: veldzijde, stadszijde, vanuit de lucht. `ew.TestWalk 5205 -12600 87 8 run` -> eindigt op Y -8655 (39 m, door).
- MotionBricks (NVIDIA, gebruiker): onderzocht en in de roadmap (fase 3) gezet: voor later, alleen als het beter is dan
  kant-en-klare mocap. De ZIP-download bevat alleen LFS-verwijzingen (134 bytes) i.p.v. de ONNX-modellen (~380 MB).
- Herberg + smidse als `role` in de huizengenerator (pand 6383/6379 vlak binnen de Dijkpoort). Python-patch met veel
  quotes via een bash-heredoc brak ("unexpected EOF"): zulke patches als .py in de scratchpad schrijven.
- Camera-opnames: de straat bij de poort is maar ~7 m breed; 9 m voor de gevel = in het huis aan de overkant (zwart beeld).
- Hoefstal stond eerst aan de kant van de herberg (uithangbord erin): verplaatst naar de andere kant. Alleen dat ene huis
  opnieuw geimporteerd (wrapper rond `import_assets.py --filter SM_Huis_006379`). Let op: de FBX-export is niet
  bit-gelijk, dus na een volledige huizen-export worden alle 271 huizen opnieuw geimporteerd (~1 min extra).
- Gebruiker -> roadmap: poortwachters (poorten 's nachts dicht), smidse betreedbaar, collision van de steunberen van de kerk.
- Boerderijen: `hattem_farm.py` (los hoes, 3 varianten). Eerste render: het strodak bedekte de kopgevels (schilddak i.p.v.
  wolfeind) en het uilenbord zweefde: hull-punten van de wolfeind-overstek weg, uilenbord naar de top van het wolfeind.
  Plekken: zandrug west van de stad (y ~498790, 5-6 m hoog), vlakheid getoetst op de AHN-hoogtekaart.
  De editor stond open (door de gebruiker gestart): niet gesloten. De gebruiker draaide `setup_hattem_town.py` zelf;
  opnames via een los -game-proces naast de open editor werken prima.
- Watermolen bij Molecaten (PDOK-locatieserver: straat Molecaten ~200183, 497791; kaartrand y = 497699). Dal in de
  AHN-hoogtes bij x ~200175. Eigen ontwerp met bovenslagrad. Fout gevonden in `saddle_roof` (kerk): het massieve
  dakprisma met gevel-overstek bedekte de topgevels -> nu twee dakvlakken met dikte. Kerk opnieuw gemaakt.
- Gebruiker: worden de huizen later realistischer? -> roadmappunt "Gebouwen realistischer (v2)" vóór M2.
- Rekwisieten v1 (`props_1535.py`, draaivormen via `lathe`). Kar stond eerst achterover (kantelhoek omgekeerd).
  Render-truc: collectie-instanties naast elkaar; bron-collecties loskoppelen i.p.v. hide_render (anders alles leeg).
  Markt: PDOK-locatieserver "Markt Hattem" (lijn 201383,498759 -> 201363,498740 -> 201378,498702), vrije ruimte op de
  BAG-percelen -> drie kramen rond (201372, 498757).
- De eerste `py ...`-poging van de gebruiker kwam niet aan (geen [EW]-regels na 11:41 UTC in ExoWorld.log): controleren
  in het log of de run er echt is ("[EW] 64 rekwisieten geplaatst"). Opnames: Markt, smidse, boerderij in orde.
  Gebruiker -> roadmap: kroegen/bars als ontmoetingsplek; rekwisieten realistischer (v2).
- Begroeiing: Poly Haven heeft geen eik/beuk/berk/meidoorn (wel gras, varens, brandnetel, stronken, keien; de dennen
  passen niet bij 1535). Engine heeft de experimentele Procedural Vegetation Editor met loofboom-presets (voorbeelden zijn
  SkeletalMesh + NaniteAssembly + DynamicWind). Gebruiker koos PVE en gaf toestemming de editor zelf te sluiten.
- `rock_moss_set_01` heeft geen ARM (alleen rough) -> downloadscript maakt er een. Poly Haven-normals zijn OpenGL:
  `flip_green_channel` bij import. Landscape Grass: masker moet met pin "RGBA" in de Custom-node (anders "swizzle 'a'
  out of bounds" en valt het hele landschap terug op het standaardmateriaal).
- `Run-PerfBaseline.ps1 -Extra "..."` voor een vaste cameraplek (ew.After + BugItGo).

---

## 2026-10-31 — Sessie 10: neergelegde voorwerpen opslaan
- `UEWSaveSubsystem::RegisterDynamic(Actor)` (vóór FinishSpawning): gespawnde IEWSaveable-actors doen niet mee met de
  toestand op naam (hun naam, bijv. EWPickup_0, is niet stabiel), maar gaan als `FEWSavedDynamicActor`
  (klasse, transform, SaveGame-data) in `UEWSaveGame::DynamicActors` (save-versie 2). Bij laden: volgende tick na
  PostLoadMap opnieuw spawnen (deferred), eerst `ReadActor` (dus OnStateLoaded vóór BeginPlay), dan FinishSpawning.
  Oppakken van een gespawnd voorwerp haalt het uit de lijst i.p.v. de naam aan RemovedActors toe te voegen.
- `AEWPickup`: `Item` is nu SaveGame, nieuw `bShapeFromItem` (SaveGame) + `ApplyItemShape()` (mesh/schaal uit de
  itemdefinitie, ook in OnStateLoaded).
- Nieuw: `ew.After <s> <commando...>` (ExoworldCore, FTSTicker: werkt ook na het opnieuw laden van de kaart; de
  timers van de wereld niet) en `ew.ListPickups`. Let op: de ticker telt echte tijd, en laden duurt ~15 s, dus
  wachttijden na een ew.Load ruim kiezen.
- Test 1: `ew.TestPutDown DA_Item_DebugBox, ew.After 7.5 ew.Save Test, ew.After 9 ew.Load Test, ew.After 16 ew.ListPickups`
  -> "1 gespawnd", na laden EWPickup_0 op dezelfde plek (onderkant op de vloer, 30x30x30 cm).
- Test 2: laden, `ew.TestInteract EWPickup_0` (hand 9 cm van het doel), opslaan in Test2, laden -> 4 voorwerpen
  (alleen de geplaatste), "0 gespawnd, 0 verwijderd", inventaris 3,0 kg (kistje zit erin).
- De Python-fouten bij het opstarten (unreal.AgentSkill / PythonTestRunner) komen uit experimentele engine-plugins,
  niet uit ons project.
- **Mijlpaal M1**: `Run-PerfBaseline.ps1` (DoelPC, 1440p): 65 fps, GPU 13,8 ms, GT 3,9 ms, 14,9% frames > 16,7 ms
  (M0: 71 fps, 12,9 / 2,6 ms, 1,3%). Verschil per stat vergeleken met de M0-CSV: 71 i.p.v. 37 actors, animatie
  +0,4 ms, actor-ticks +0,3 ms, GPU +0,8 ms. Conclusie in het rapport; M1 afgevinkt, door naar fase 2.
- **Fase 2, referentieboek v1** (`docs/research/REFERENTIEBOEK_1500.md`) via webonderzoek. Belangrijkste
  bijstellingen van WORLD.md: dopers in Hattem niet gevonden (wel Bergklooster bij Zwolle, maart 1534); de Peperbus
  was volgens de meeste bronnen al in 1463 klaar; de Dijkpoort-torentjes zijn van 1908. Bouwen: houten voorgevels
  tussen bakstenen zijmuren in de stad, los hoes/hallehuis (eiken gebint, leem, stro, veldkeien) op het land,
  riet/stro nog gewoon (Zwolle 1460s), glas-in-lood direct in kruiskozijnen. Landschap: 111.000 schapen op de
  Veluwe (1526), potstal/plaggen, enken, stuifzand, minder bos dan nu. Voorstel M2-gebied: IJsselkant van Hattem.
  Geen bron gevonden voor het metselverband -> roadmap-punt toegevoegd.
- Gebruiker: gebied goed, maar ook het **centrum van Hattem** erbij -> ~2×1 km, stad op ware schaal, landschap
  ingekort (DECISIONS). Bron gevonden: Hoefer, *De rekeningen der stad Hattem 1460–1487* (DBNL): zes poorten
  (o.a. de Hoenwaardsche poort naar het voorbeeld van de Sassenpoort), elf torennamen, een dubbele gracht,
  het kasteel in de zuidwesthoek, een tichelwerk, "groote stenen" van Windesheim, pannen en leien. Roadmap-punt
  toegevoegd: blokmodel van de hele binnenstad.
- Landschap: AHN4 DTM via PDOK-WCS (`dtm_05m`, met SCALEFACTOR 0.5 -> 1 m; de server geeft max. 4000 px per
  kant). Luchtfoto via PDOK-WMS `Actueel_orthoHR`. Hattem ligt op RD ~201330, 498760 (binnenstad ~370 × 250 m);
  van de Veluwerand tot de IJssel is het ~2,2 km, dus inkorten is niet nodig -> 2540 × 2032 m.
  `Tools/Terrain/build_hattem_heightmap.py`: gaten opvullen (piramide + gladstrijken), kanaal (polylijn 32 m breed),
  jachthaven en sportbaan weg, water houden via zaadpunten (lijst van grote "geen waarde"-vlakken), kribben weg met
  een closing op de rivier, stadsgracht = smalle stukken in een kader rond de stad. Valkuilen: de AHN-tif heeft
  een float-predictor (pip `imagecodecs` nodig); mijn eerste zaadpunten lagen naast het water.
- `UEWEditorBlueprintLibrary::CreateLandscapeFromRaw` (ALandscape::Import + ULandscapeSubsystem::ChangeGridSize,
  zoals de New Landscape-knop). `Tools/Unreal/setup_hattem_map.py` maakt de WP-kaart, het landschap, dageraadlicht
  (zon 6 graden boven de horizon in het noordoosten, EV100 ~9,9) en de PlayerStart; draait ook met
  `UnrealEditor.exe <uproject> -ExecutePythonScript=<script>` (klaar in ~70 s).
- `ew.After` stuurt commando's nu via de PlayerController (anders werken `ghost`, `BugItGo` en `HighResShot` niet).
  Screenshots van -game komen nu in `<project>/Saved/Screenshots/WindowsEditor`.
- Screenshots: reliëf, dijk en stadsverhoging zichtbaar, lange ochtendschaduwen. Nog geen water/materiaal.
- Ruwe data (`Art/Terrain/*_raw`, `.r16`, `.npy`) staat in .gitignore (opnieuw te maken); de PNG-hoogtekaart gaat via LFS.
- Blokmodel: BAG-panden via PDOK-WFS (`bag:pand`, 746 rond de binnenstad, met bouwjaar: 1 van 1200 = de kerk,
  2 uit de 15e, 15 uit de 16e, 45 uit de 17e eeuw). Muurring, poorten, torens en kasteel ingetekend op luchtfoto +
  BAG (`build_hattem_blockout.py` -> `blockout.json`); huizen = kleinste omsluitende rechthoek per pand.
  Kit `SM_Blockout_Box/Gable/Tower/Cone` (1 m, draaipunt onderaan) via `Tools/Blender/generators/blockout_kit.py`
  en de bestaande pipeline; `scale_refs.py` draait `build()` nu alleen als hoofdscript (was bij import).
- `-ExecutePythonScript` werkte niet toen de editor met een kaart als argument startte (geen [EW] in het log);
  de gebruiker heeft het script zelf gestart (Output Log, Cmd: `py "<script>"`). De MCP heeft geen vrije Python
  (alleen een sandbox), maar wel `CaptureViewport` (parameter `annotations` meegeven, anders een fout) voor opnames
  vanuit de editor.
- Gebruiker: de poorten waren dicht. Oorzaken: (1) muurstukken van 10 m die net buiten de "midden < 7,5 m"-regel
  vielen staken voor de doorgang -> de muur wordt nu exact rond elke poort weggeknipt (halve poortbreedte);
  8 huizen in een doorgang worden weggelaten; (2) het script had al stil gedraaid bij het opstarten
  (-ExecutePythonScript met kaartargument), en bij opnieuw draaien ruimde het alleen *geladen* WP-actors op ->
  1458 actors (2 blokmodellen). Nu laadt het script eerst alle StaticMeshActors via
  `WorldPartitionBlueprintLibrary.get_actor_descs/load_actors` en ruimt dan op -> 740 actors.
- In -game viel de speler door het landschap (pawn bestond voordat de WP-cel met het landschap geladen was).
  `AEWCharacter::WaitForGround`: zonder grond onder zich wacht hij met beweging uit (max. 30 s) en zet zich dan op
  de grond; `ew.TestWalk` zet de speler 100 m hoger neer en laat hem op het landschap zakken (niet op daken).
- Test `ew.TestWalk` door alle zes poorten (12 m buiten, 8 s rennen naar binnen): 23–28 m de stad in, allemaal door.
- Landschapsmateriaal: geen bodemtexturen in het project -> Poly Haven CC0 (leafy_grass, brown_mud_02, sand_01,
  forrest_ground_01, brown_mud_dry; 2K diff/nor_dx/arm) via `download_ground_textures.py`. Masker RGBA 4096
  (`build_hattem_landmask.py`): modder <14 m van water + vlekken in de uiterwaard (laag en <300 m van de IJssel),
  zand/bos op hoge grond (ruis), paden = straten binnen de muur (zonder huizen) + 19 NWB-wegen met een oude naam
  (Hoenwaardseweg, Hoopjesweg, Veen, Gaedsberghweg, Hessenweg, Molecaten, Kleine Veerweg...), poortaanlopen.
  `setup_landscape_material.py` bouwt `M_Landscape_Hattem` (LandscapeLayerCoords, gedeelde samplers).
- Crash in -game: `SetParentEditorOnly() may only be used to initialize...` (MaterialInstanceConstant.cpp:81) ->
  het materiaal was gewisseld terwijl de meeste landschapsdelen (WP streaming-proxies) niet geladen waren; hun
  materiaalinstanties op schijf hoorden nog bij het oude materiaal. Oplossing: eerst alle proxies laden
  (`WorldPartitionBlueprintLibrary.load_actors`), dan wisselen en alles opslaan.
- Eerste versie te geel/woestijnachtig van boven (de grastexture is bruin door blad) -> `Tint_Gras` (0.72, 1.12,
  0.62) en gras in de verte (50->300 m) naar de gemiddelde kleur. Screenshots: groene weide dichtbij, egaal ver weg.
- Bouwkit/huizen: brickbond-texturen van Poly Haven zijn modern halfsteens -> eigen generator
  (`Tools/Textures/gen_materials_1535.py`): staand verband (strek/kop om en om, koppen recht boven elkaar, kop-laag
  kwart steen verschoven), handgevormde randen (ruis), afgebrokkelde hoeken, verweerde kalkvoeg; riet (stengels
  nok->goot in gangen); holle pannen (S-profiel ook in de kleur). Straatkant per huis = topgevel waar 3 m ervoor
  geen ander huis staat (221x +, 57x -). Typen: 173 hout/riet, 34 hout/pannen, 52 trapgevel/pannen, 19 trapgevel/riet.
- Valkuil: `TextureSampleParameter2D` zonder standaardtexture -> `M_EW_Surface` compileert niet (alle instanties
  vallen terug op het raster, zonder duidelijke fout in het log). Oplossing: standaardtexture op elke parameter.
- Screenshots: straat met trapgevels, pannendaken, kruiskozijnen en luiken; luchtopname met 270 huizen.
- Gebruiker: twee huizen in de kerk (klopt: BAG 1621, tegen de kerk aangebouwd -> weggelaten), herhalend patroon
  op baksteen en grond zichtbaar, en nieuwe wensen (betreedbare huizen met inrichting die pas in de buurt wordt
  gemaakt, gilden/winkels/markten zoals in 1535, hetzelfde voor 2026) -> in de roadmap (fase 2, 3, 5).
- Tegen herhaling: zie roadmap. Valkuilen: (1) T_Ruis is als masker geïmporteerd en moet met SAMPLERTYPE_MASKS
  gelezen worden, anders compileren beide materialen niet (alles raster); (2) "Failed to compile" in het log bij het
  opstarten gaat over de oude versie: kijk naar opnames na het opnieuw bouwen; (3) Python-patch met "
" in een
  heredoc leverde echte regeleinden in strings op -> HLSL nu als lijst van regels met " ".join; (4) de normal map
  tekent het patroon nog na als alleen de kleur vervaagt -> ook het reliëf op afstand vlak maken.
- Gebruiker: "gebruik GitHub voornamelijk om je context te behouden en laat de modellen in Unreal" -> `Content/`,
  `Art/**/*.blend` en de hoogtekaart-PNG uit de index (`git rm --cached`, 1605 bestanden; lokaal bewaard) en in
  .gitignore. Al geüploade LFS-objecten (~274 MB) blijven in de geschiedenis staan.
- Overpass (OSM) reageerde traag/406; BAG via PDOK is beter (bouwjaren).
- Metselverband: staand verband voor 1535 (kruisverband in Amsterdam pas vanaf ~1550), voegen platvol/dagstreep,
  rode rivierklei. Bouwkit in de roadmap aangepast.

---

## 2026-10-31 — Sessie 9: oppakken, zitten en ladders
- Claude draait nu vanuit een los PowerShell-venster; de editor openen/sluiten kost geen context meer.
  De Unreal-MCP is vanuit deze sessie bereikbaar via HTTP (JSON-RPC: initialize -> tools/call `call_tool`).
- Animaties gemeten (`Tools/Unreal/measure_interaction_anims.py`, headless, ook met de editor open; gebruik
  `unreal.log_warning`, want `unreal.log` komt niet in de commandlet-uitvoer): AS_Sit_01..04 en
  BenchConversation3 zijn alleen zittend stilzitten (bekken 55-59 cm, root stil). Geen oppak-animatie aanwezig;
  AS_GraspLying is liggend. GASP Stand_to_Crouch: bekken 91 -> 43 cm in 0,6 s; Crouch_to_Stand terug in 0,5 s.
- `FEWInteractionAnimation`: StartTime/EndTime en FollowUp(+EndTime). De interactor bouwt dan zelf een
  dynamische montage uit segmenten (`MakeInteractionMontage`; `SetCompositeLength` i.p.v. het beschermde
  SequenceLength). Interactable: `bApproachFromAnySide`, `bReachWithBody`.
- Lichaamslaag: `ComputeReachLean` zoekt in stapjes van 2,5 graden (max 55) hoeveel de rug om spine_02 voorover
  moet tot de schouder binnen 0,9 x armlengte van het doel komt; alleen bij doelen onder de schouder.
- `AEWPickup`: handdoel = bovenkant van de bounds, animatie op hoogte boven de vloer (< 60 cm = bukken),
  voorwerp hangt na het contact 0,6 s aan hand_l/hand_r en verdwijnt dan.
- Testen zonder toetsen: `ew.TestInteract <deel van de actornaam>` (zet de speler 1,2 m ervoor + camera) en
  `ew.InteractDebug 1` (logt de afstand hand-doel en maakt een HighResShot). Standalone:
  `UnrealEditor.exe <uproject> /Game/Exoworld/Maps/Debug/L_Proving_Flat -game -windowed -ExecCmds="ew.InteractDebug 1,ew.TestInteract <id>" -csvCaptureFrames=400 -ExitAfterCsvProfiling`.
  Labels werken niet in -game; gebruik een stuk van de UAID (de waarschuwing toont alle namen).
  Screenshots komen in `%LOCALAPPDATA%\UnrealEngine\5.8\Saved\Screenshots\WindowsEditor`.
- Resultaat: kistje hand 9 cm van het doel, zak meel 18 cm; screenshots tonen hurken, hand op het voorwerp en
  het voorwerp in de hand bij het opstaan.
- Gebruiker: oppakken "het werkt". Let op: de editor start in `Lvl_ThirdPerson`; L_Proving_Flat is World
  Partition, dus in de editor zie je de objecten pas na *Load Region*; in PIE streamen ze vanzelf.
- `EWMontage::Build` (EWMontageUtils): gedeelde bouwer voor montages uit stukken (deel van een animatie, herhalingen).
- Zitten: `UEWSitComponent` (op AEWCharacter) + `AEWSeat`. Omdraaien op 60 cm voor de zitplek (0,35 s), dan
  Stand_to_Crouch 0-0,5 s (bekken ~53 cm) + AS_Sit_01 x1000 terwijl de actor naar zitplek + 17 cm schuift
  (bekken zit in AS_Sit_01 17 cm achter de root; de root blijft op de vloer). Opstaan: Crouch_to_Stand 0,05-0,9 s
  met 25 cm naar voren. De stoel wordt genegeerd door de capsule (`IgnoreActorWhenMoving`) tot de capsule er na
  het opstaan vrij van is. Bank bezet = interactable uit.
- MCP: `save_actor` faalt op een nieuwe World Partition-actor ("Asset does not exist"); `save_assets([])` werkt.
- `ew.TestInteract` maakt bij zitten na 2,5 s een screenshot, staat na 3,5 s op en maakt na 3,9 s nog een screenshot.
- Gebruiker: zitten "ziet er supergoed uit", maar na het opstaan stond één been even op de bank (als een traptree).
  Gemeten (ew.TestInteract logt nu voeten > 25 cm): na het opstaan stond foot_r op 52 cm, boven de rand van de bank.
  Oorzaak: de voet-IK (Foot Placement, Visibility-traces) vond de bank. Oplossing: de bank negeert Visibility zolang
  iemand zit en tot de speler er vrij van staat (OnLeftSeat pas dan), en een stap van 30 cm bij het opstaan.
  Daarna hoogste voet 17 cm.
- Ladders: `Tools/Unreal/measure_ladder_anims.py` -> anim_Ladder_Up: stap 1,2 s / 41,5 cm, cyclus 2,4 s / 83 cm
  (houding bij 2,4 s = begin + 83 cm), handen 42 cm en voeten 45 cm vóór de root. anim_Ladder_Down = Up achterstevoren
  maar 180 graden gedraaid opgenomen -> niet gebruikt; omlaag = Up teruglopen.
- `UEWLadderComponent`: montage [Up 0-2,4] gepauzeerd, `Montage_SetPosition(fmod(s, 2,4))` per frame; actor-Z =
  basis + s x 34,6 cm/s, mesh-Z = normaal - fase x 34,6 (root van de mesh blijft per cyclus op zijn plek, dus de
  voeten blijven op de sport). MOVE_Flying op de ladder. Bovenaan (voeten 175 cm onder de top) ->
  `UEWClimbComponent::GrabLedgeAndClimbUp` (grijpen en bij Hanging meteen TryClimbUp).
- `AEWLadder`: geen collision (anders storen de sporten de voet-IK, camera en het grijpen van de rand).
- Valkuil: een Python-replace op C++ met een andere inspringing faalde stil (de vlag werd nooit gelezen); daarna
  met Edit. TryClimbUp logt nu waarom optrekken niet kan.
- Test: `ew.TestInteract EWLadder` houdt 6 s "vooruit" vast: 135 cm na 4,6 s, daarna rand gegrepen en opgetrokken,
  eindigt bovenop de muur (voeten 302 cm, muur 300 cm). Screenshots: handen en voeten op de sporten.
- Gebruiker: ladder "werkt goed"; wens: sprintknop. Bugs: 1 frame fout bijna boven (omhoog en omlaag), arm raar bij
  onderaan loslaten.
  - Glitch: de laddercomponent tickte ná de mesh, dus bij de cyclusgrens (2,4 s = 83 cm) toonde de mesh één frame de
    oude houding op de nieuwe hoogte. Gemeten met `ew.InteractDebug 1` (sprong van het bekken per frame): zonder fix
    96 cm bij voortgang 2,40 s, met `Mesh->PrimaryComponentTick.AddPrerequisite(LadderComponent)` max 2,6 cm.
    `ew.TestInteract EWLadder updown` klimt 3,3 s op (voorbij de grens) en dan omlaag tot eraf.
  - Arm onderaan: na het afstappen (10 cm) stond hij zo dicht bij de muur achter de ladder dat de muur-hand inviel
    terwijl de arm nog van de sport kwam. Nu 30 cm terug in 0,5 s met een even lange uitblend.
  - Shift = sneller klimmen (1,6x).
- Gebruiker: bij klimmen zonder ladder en A/D (schuiven) clipt hij een beetje in de muur.
  - `Tools/Unreal/measure_hang_depth.py`: in de schuifanimaties komen handen/voeten 10-15 cm verder naar voren dan bij
    stil hangen (ze zijn dichter bij de muur opgenomen).
  - In het spel gemeten met `ew.TestClimb <x> <y> <yaw>` + `ew.InteractDebug 1` (hangt aan de richel, schuift 2,5 s
    links en rechts, logt het diepste punt per bot t.o.v. het muurvlak). Voor: hangen kuit 10 / voet 5, schuiven
    hand 27 / kuit 17 / voet 32 cm in de muur.
  - `UEWClimbComponent::UpdateWallClearance`: tijdens hangen en schuiven schuift de mesh elke frame zoveel van de muur
    af als het diepste deel (kuiten, voeten, borst, hoofd; handen mogen 6 cm over de rand) erin zou steken
    (snel weg, rustig terug). Na: schuiven kuit -1 / voet 11 (piek) / hand 8 cm; screenshot zonder zichtbaar clippen.
    Test: `ew.TestClimb -190 2450 0` (klimmuur, -X-kant).
- Gebruiker: "werkt beter", maar de schuifstappen lopen niet mooi in elkaar over, en bij het optrekken clipt hij nog.
  - Schuiven: de volgende stap/hangpose startte pas als de vorige montage helemaal uitgefadet was (OnMontageEnded),
    dus fadete hij eerst 0,2 s naar de basishouding (zweven). Nu `Montage_SetBlendingOutDelegate`: verder zodra de
    stap begint uit te faden (crossfade 0,25 s, `ShimmyBlend`), met een check op de montage zelf.
  - Optrekken: de muur-afstand stond tijdens ClimbingUp uit (offset terug naar 0, lichaam de muur in). Nu ook tijdens
    optrekken, maar alleen voor botten onder de bovenkant van de muur.
  - Na (ew.TestClimb, nu ook met optrekken): optrekken max 1 cm (tenen), schuiven tenen max 7 cm.
- Gebruiker: klimmen "werkt perfect". Roadmap: interactiesysteem, klimmen, zitten/ladders afgevinkt; ideeën in de
  backlog (zwaar dragen, neerleggen, zitten op de grond/randen, vrij klimmen, leunen, kou zichtbaar, natte kleding,
  voorwerp bekijken, testcommando's als regressietests).
- Contact met objecten:
  - Schouder-botsing in de lichaamslaag (`UpdateShoulderBump`): traces schuin naar voren langs de schouders
    (straal + 12 cm, WorldStatic/Dynamic/Pawn/PhysicsBody), alleen bij het begin van contact, sterkte op snelheid
    (150-700 cm/s): romp (spine_02-05) draait tot 22 graden weg en 6 graden achterover, ebt weg. BP-capsule heeft straal 35.
  - Wegduwen: `AEWPushable` (kubus, PhysicsActor, 30 kg). De CMC duwde met PushForceFactor 750000 (7500 N): kist
    21 m weg. Nu 40000 (~400 N), niet geschaald op massa -> 130-148 cm in 3 s lopen.
  - Lichaamslaag `UpdatePushing`: trace op heuphoogte, simulerend object en je loopt erop af -> twee handen
    (nieuw: tweede hand-IK, `ApplyHandIKFor` per hand) bovenaan de voorkant, palm plat, rug buigt mee (ReachLean).
  - `ew.TestWalk <x> <y> <yaw> <s> [walk|run]`: loopt rechtdoor en logt de verplaatsing van duwbare voorwerpen.
    Let op: met `ew.InteractDebug 1` maakt hij screenshots die het spel laten haperen (minder geduwd).
- Gebruiker: hij duwt met de rug van zijn handen. Oorzaak: `AlignPalmToSurface` raadde de palmkant uit de houding
  ("in rust wijst de palm naar het been"), wat tijdens het lopen niet klopt. Nu anatomisch vast:
  palm = (pols->middelvinger) x (pink->wijsvinger), voor links omgekeerd (`FEWAnimInstanceProxy::PalmDirection`).
  Geldt ook voor de hand tegen de muur. Debug (`ew.InteractDebug 1`) logt bij duwen de palmrichting en, als
  onafhankelijke controle, de kromming van de middelvinger (krult naar de palm): beide 0,92-1,00 naar de kist.
- Gebruiker: in het spel komt de kist amper vooruit. De CMC-duw hangt van de framerate af (een duwtje per frame met
  contact, een stilstaande kist alleen InitialPushForceFactor): in tests wisselend 15-148 cm. Nu eigen duwen in
  `AEWCharacter::UpdatePushing`: trace op heuphoogte in de looprichting, simulerend object < 150 kg -> snelheid
  PushPower / massa (3600 -> 30 kg = 120 cm/s, 20-150 cm/s) via SetPhysicsLinearVelocity, en de speler loopt met die
  snelheid mee (CalculateMaxSpeed). CMC bEnablePhysicsInteraction uit. Gemeten (3 s tegen de kist):
  rennen 192, wandelen 182, 30 fps 174, 144 fps 191 cm.
- Gebruiker: duwen "het werkt" -> contact afgevinkt.
- Neerleggen: `UEWInteractorComponent::PutDown(Item)` (zonder item: laatste stapel), zelfde fasen als een
  interactie maar zonder doel (`bPuttingDown`), animatie = `AEWPickup`-CDO GroundAnimation, hand-IK naar het
  vloerpunt (42 cm vooruit, 20 cm rechts), op het contactmoment `AEWPickup::SpawnDropped` (deferred spawn met
  Item/Count/mesh/schaal). `UEWItemDefinition::WorldMesh/WorldScale`. Invoer IA_PutDown (G, D-pad omlaag) via
  `Tools/Unreal/setup_putdown_input.py` (zet ook de WorldScale van de vier testvoorwerpen).
- `ew.TestPutDown <itempad>` (wacht 1,5 s tot de speler op de grond staat). Hand-afstand: eerst 23/18/43 cm
  (kistje/zak/mes); vloerpunt dichterbij, kleine dingen loslaten vanaf 25 cm en MaxReachLean 55 -> 70 graden:
  14/12/20 cm (de pols zit ~9 cm achter de handpalm). Onderkant van het voorwerp steeds precies op de vloer.
- Nog niet: neergelegde (gespawnde) voorwerpen opslaan -> roadmap-punt toegevoegd.
- Gebruiker: neerleggen "het werkt". Contextuele animaties afgevinkt. Einde sessie 9; volgende keer: gespawnde
  voorwerpen opslaan, dan mijlpaal M1 (zie STATUS).

---

## 2026-10-30 — Sessie 8: derdepersoonscamera
- Werkwijze: de gebruiker laat Claude zelfstandig doorwerken. Build-cyclus zonder hulp: editor dicht →
  `Build.bat ExoWorldEditor Win64 Development -Project=...` (~110 s) → editor starten → wachten tot de MCP
  antwoordt. Live Coding via Ctrl+Alt+F11 niet gebruikt (vensterfocus nodig; headerwijzigingen breken het).
- `UEWCameraRigComponent` (ExoworldGameplay): schouder-offset (0,55,60) met wisselen, arm 320/380 (sprint)/
  360 (lock-on), FOV 75→82 bij sprint, camera-lag, collision-probe op ECC_Camera, auto-centreren na 2,5 s
  zonder kijk-invoer (niet bij teruglopen > 120°), lock-on met zichtlijn, afstandsgrens, wisselen via een
  snelle muisbeweging. Strafen tijdens lock-on via bUseControllerDesiredRotation.
- `UEWLockOnTargetComponent` (registry per wereld) + `AEWLockOnDummy` (3 stuks op L_Proving_Flat).
- IA_LockOn (middelste muisknop / rechterstick-klik), IA_SwapShoulder (V / D-pad links) via MCP.
- Gecontroleerd in PIE: rig-waarden en input-acties staan op het gespawnde personage. Lock-on zelf nog
  niet getest (Claude kan geen toetsen indrukken). Gamepad-wisselen van doelwit werkt nog niet
  (drempel is op muisbewegingen afgesteld).
- Gebruiker: camera "werkt super goed".
- `AEWCharacter` + `UEWAbilitySystemComponent` + `UEWAttributeSet` (ExoworldGameplay). Het template-personage
  is teruggezet naar de originele versie (commit 5955e66); BP_ThirdPersonCharacter via MCP `set_parent`
  herouderd. Invoeracties met dezelfde naam bleven behouden; Sprint/LockOn/SwapShoulder opnieuw gezet.
  Touch-events in de BP (DoMove/DoLook/DoJumpStart/End) vinden de functies op AEWCharacter.
- PIE-check: attributen 100/100/100/100/0/0/0, rig-waarden en acties aanwezig.
- `GameplayCueNotifyPaths=/Game/Exoworld/Shared/GameplayCues` tegen de GAS-waarschuwing.
- Motion Matching geparkeerd (roadmap): animaties ontbreken; Game Animation Sample moet de gebruiker downloaden.
- Interactiesysteem: tags (native, `EWGameplayTags`), interactable/interactor, prompt-widget in C++
  (`RebuildWidget` bouwt de boom; anchors vóór `AddToViewport` zetten), deur en pickup. UHT verbiedt
  parameternamen die een member schaduwen (`Instigator`, `Interactable`).
- Screenshots: `CaptureEditorImage` faalt als de editor niet vooraan staat; dan via PowerShell
  `SetForegroundWindow` + `CopyFromScreen`. Prompt "[E] Openen Deur" gezien.
- Inventaris: `UEWItemDefinition` (data-asset, PrimaryAssetType EWItem), `UEWInventoryComponent` (riem 3/6 kg,
  buidel 6/2 kg, rug 16/30 kg, overbelast > 25 kg: 60% snelheid, niet sprinten), console `ew.Inventory`.
  Pickups gebruiken nu een itemdefinitie. Items: Kistje 3 kg, Zak meel 25 kg, Mes, Stuiver (12) op L_Proving_Flat.
- Automatische tests `Exoworld.Inventory.*` (4/4 groen) via `Tools/Scripts/Run-Tests.ps1` (headless, kan met de editor open).
  MCP set_properties: FText als string, tag-arrays als `[{"tagName":"..."}]`.
- Let op: PowerShell `Set-Content -Encoding utf8` zet een BOM en `.Replace` faalt stil op CRLF; docs via Python bewerken.
- Save/Load: wereldtoestand leeft in `UEWSaveSubsystem` (GameInstance). IEWSaveable-actors melden zich in
  BeginPlay (krijgen toestand terug of worden verwijderd) en geven hem af bij EndPlay RemovedFromWorld
  (World Partition-streaming). Laden zet de toestand klaar en opent de kaart opnieuw; de speler wordt na
  PostLoadMapWithWorld + 1 tick hersteld (transform, attributen, inventaris). Actor-ID = actornaam.
- Headless test: `-game -nullrhi -ExecCmds="ew.Fact ...,ew.Save Test,...,ew.Load Test,..."` met
  `-csvCaptureFrames=400 -ExitAfterCsvProfiling` om vanzelf te stoppen: feit terug, 5 actors, speler hersteld.
- Nog niet: actors die tijdens het spel gespawnd worden (alleen geplaatste actors), meerdere kaarten tegelijk.
- Gebruiker: alles getest, "werkt perfect". Fab-pakketten toegevoegd (zie docs/ASSETS.md, ~1,7 GB) -> buiten git.
  Bruikbaar: OverAnim (8-richtingen walk/jog, voet-IK Control Rig `CR_OA_Mannequin_FootIK`), klimmen, zitten.
  Geen starts/stops/pivots; LocomotionAnimPack onvolledig.
- De MCP kan geen AnimGraphs bewerken (graph-DSL alleen voor Blueprint-graphs), dus een Motion Matching-
  AnimBP bouwen gaat niet automatisch. Plan: Game Animation Sample als apart project laten aanmaken en de
  MM-opzet headless migreren (AssetTools.migrate_packages via -run=pythonscript).
- GASP-project (5.8) aangemaakt door de gebruiker. Afhankelijkheden: de CMC-AnimBP hangt niet van het
  GASP-personage of de input af, alleen van `BPI_SandboxCharacter_Pawn` (+ ~1 GB UEFN-animaties, PSD's,
  choosers, foley). Het GASP-personage zou 3,6 GB extra meeslepen (Echo, Paragon, MetaHumans) -> niet.
- Migratie headless in het GASP-project (`migrate_packages`, geen botsingen). Plugins erbij: Chooser,
  DrawDebugLibrary, CurveExpression, MovieSceneAnimMixer, AnimationLocomotionLibrary, Mover.
  Foley-/MotionMatching-tags in `Config/Tags/GameAnimationSample.ini` (anders ~2900 tag-waarschuwingen).
- `UEWEditorBlueprintLibrary::AddInterfaceToBlueprint` (ExoworldEditor), want Python/MCP kunnen geen
  interface aan een BP toevoegen. Interface-implementatie in BP via graph-DSL. Lessen: `select` met
  enum-namen werkt niet op enum-pinnen -> `BytetoEnumE_X` met het volgnummer; `Pawn|GetControlRotation`
  pakt de Controller-variant -> `Pawn|GetBaseAimRotation`.
- AEWCharacter: Gait (Walk/Run/Sprint) met GASP-snelheden 200/500/700 (strafen per richting), versnelling
  800, remmen 500/2000, draaisnelheid -1 op de grond (de animatie toont het draaien), Landed -> JustLanded.
  Tick vóór CMC en mesh (AddTickPrerequisiteActor).
- PIE: UEFN-mannequin in rusthouding, AnimBP draait. Lopen zelf nog niet getest (geen invoer mogelijk).
- Gebruiker: Motion Matching "werkt goed". Roadmap uitgebreid met contextuele animaties (contact,
  deuren, oppakken, bedienen, parkour, klimmen, zitten/ladders).
- Hurken: C / Gamepad B, CrouchSpeeds 225/200/180 (GASP), crouched half height 60, sprinten = opstaan;
  Stance gaat via `GetStanceIndex` naar de AnimBP (DSL bijgewerkt).
- Testgeometrie in L_Proving_Flat (outlinermap TestGeo): trap 10 x 18/30 cm + bordes op 1,80 m,
  hellingen 15/35/50 graden bij x = -100, y = -900...-1700.
- Test gebruiker: hellingen 15/35 perfect (lopend en gehurkt), 50 graden niet beloopbaar (klopt: walkable
  floor ~45 graden). Trap: stilstaand staan de voeten goed (voet-IK van GASP werkt), lopend clipt het
  (capsule stapt per trede). Oplossing: onzichtbare helling `Stair_PawnRamp` (30,96 graden, door de neuzen),
  profiel InvisibleWall (blokkeert de capsule, niet Visibility). Regel toegevoegd aan CLAUDE.md.
- Gebruiker: trap "werkt nu perfect".
- Lichaamslaag zonder AnimGraph-werk: `UEWAnimInstance` + `FEWAnimInstanceProxy::Evaluate_WithRoot` evalueert
  eerst de graph (`EvaluateAnimationNode_WithRoot`) en draait daarna in componentruimte (FCSPose,
  SafeSetCSBoneTransforms) spine_02..head: kijk-yaw/pitch verdeeld over de botten, ademhaling (sinus op
  spine_03-05), vooroverhangen bij vermoeidheid (1 - stamina). Alleen op de hoofdgraph (InRootNode == RootNode).
  De GASP-AnimBP is herouderd via `setup_motion_matching.py` (reparent_blueprint).
- Test in PIE: lichaam 70 graden gedraaid (RootComponent via MCP), camera vooruit -> romp/hoofd kijken vooruit.
- Gebruiker: lichaamslaag "ziet er goed uit"; na uitputting te snel weer sprinten -> herstel 10/s na 1,5 s,
  sprinten pas weer vanaf 50 stamina.
- Fab-animaties op het UEFN-skelet: `CompatibleSkeletons` van SK_UEFN_Mannequin = de SK_Mannequin-skeletten
  van de pakketten (ook in setup_motion_matching.py). AnimBP heeft `DefaultSlot`.
- Contextuele interactie: UEWInteractableComponent kreeg InteractionAnimation/ContactTime/StandDistance/
  AnimationPlayRate; UEWInteractorComponent: uitlijnen (0,25 s, sweep) -> PlaySlotAnimationAsDynamicMontage ->
  timer op het contactmoment -> Interact; beweeg-invoer genegeerd tijdens de reeks. Animaties per
  instantie gezet (C++ verwijst niet naar Fab-content). Deur: AS_OpenDoor (1,07 s, contact 0,4 s).
  `AEWSwitch` met anim_PushButton_R (2,83 s, contact 1,1 s), tag Interaction.Use.
- Gevonden in de pakketten: deur open/intrappen, knop, rad/hendel, aanraken, ladder op/af, klimmen,
  richel, mantle, vault, zitten. GASP: traversal (vault/mantle/hurdle) en bank-interacties.
  Geen oppak-animatie gevonden.
- Test gebruiker: deur altijd linkerhand en geen rekening met de kant; dichtdoen grijpt in de lucht;
  lamp: drukt naast de knop. Oplossing:
  - Hand-IK in de lichaamslaag (`UEWAnimInstance::SetHandIK`, TwoBoneIK uit AnimationCore op
    upperarm/lowerarm/hand, pols 9 cm terug langs de onderarm zodat de palm het doel raakt).
  - Interactable: `LeftHand`/`RightHand` (animatie, contactmoment, snelheid), `HandTarget` (klink/knop,
    kijkt langs +X), `bTwoSided`, `StandSideOffset`, `HandSurfaceOffset`. Hand = kant van het doel.
  - IK-gewicht: oplopen 0,35 s voor contact, 0,3 s vasthouden (hand volgt de draaiende klink), 0,35 s los.
  - Deur kreeg een `Handle` aan de vrije rand (draait mee); deur links AS_OpenDoor, rechts PushButton_R x1,6.
  - Spiegelen van animaties niet gedaan: geen MirrorDataTable in GASP/pakketten.
- Editor sloot één keer niet binnen 2 minuten (geen dialoog zichtbaar); tweede CloseMainWindow werkte.
- Test gebruiker: lamp rechts goed, links vervormt de arm; deur van buiten goed; in de deurpost sluiten
  clipt; van binnen oogt het vreemd. Aanpassingen:
  - Elleboog-pool vast t.o.v. het lichaam (naar buiten/omlaag/iets achter) i.p.v. uit de animatie;
    IK-gewicht zakt naar 35% als de animatie-hand 25-55 cm van het doel zit.
  - Contactmomenten gemeten met `Tools/Unreal/measure_contact_times.py` (verste reik van de hand):
    AS_OpenDoor 0,79 s (duw begint ~0,55), PushButton_R 1,35 s, PressButton_L 1,21 s (was 1,5 -> oorzaak).
  - Deur: open = alleen van de duwkant te bedienen (klink draait 180 graden mee), en het blad stopt als het
    in de nieuwe stand een pawn zou raken (ComponentOverlapMulti). Include: Engine/OverlapResult.h.
  - Daarna ging de deur niet meer open: de duwende hand (CharacterMesh, objecttype Pawn) blokkeerde het
    blad. Nu telt alleen de root-component (capsule) van een pawn. Gebruiker: "werkt goed genoeg".
- Hand tegen de muur: `UEWAnimInstance::UpdateWallTouch` (3 traces vanaf borsthoogte, vooruit en 40 graden
  schuin, verticale muur binnen capsule + 45 cm, alleen < 380 cm/s en als je erop afloopt of heel dicht staat).
  Gebruikt de hand-IK zonder afstandsdemping (`bHandIKFullReach`); een interactie gaat voor.
- Let op: tijdens het testen speelde de gebruiker zelf in de PIE-sessie die Claude startte; niet storen.
- Test gebruiker: arm komt mooi tegen de muur, maar de hand klapt dubbel en omlaag; lopend clipt de arm.
  Oorzaak: de IK zette alleen de arm, de hand hield zijn hangende stand (componentruimte). Nu:
  - hand draait mee met de onderarm (delta van lowerarm toegepast op de hand) - ook bij knoppen/deuren;
  - tegen een muur: palm plat op het oppervlak (palmnormaal uit middle_01/index_01/pinky_01, teken via
    de hangende pose: palm wijst naar het been), daarna om de normaal gedraaid tot de vingers omhoog wijzen;
    pols 8 cm onder het contactpunt en 3 cm van de muur.
  - Capsulestraal van BP_ThirdPersonCharacter is 35 (niet 42); grens 'dicht bij de muur' = straal + 20 cm.
- CaptureViewport toont de editorwereld, niet PIE; voor PIE-beelden het scherm vastleggen.
- Parkour: GASP's AC_TraversalLogic hangt af van LevelBlock_Traversable (randen als splines) -> niet
  bruikbaar voor gewone gebouwen. Eigen `UEWTraversalComponent`: capsule-sweep vooruit (knie-hoofd),
  top-trace, diepte-scan per 10 cm, grond erachter, kamer-check bovenop; type op hoogte/diepte/snelheid.
  MOVE_Flying + capsule negeert het obstakel tijdens de montage; terug naar Falling bij het einde.
  Montages (Neutral stand/walk/run) via `Tools/Unreal/migrate_gasp_traversal.py` (60 pakketten incl. Catch).
  Montage-sets op de BP-CDO-component gezet via MCP (pad `Default__BP_ThirdPersonCharacter_C:Traversal`).
  `UMotionWarpingComponent` 'MotionWarping' op AEWCharacter; spatie probeert eerst een traversal.
- Gebruiker: parkour "werkt goed", maar de camera volgt de sprong niet goed. Oorzaak: CameraLagMaxDistance 60
  (snelle root motion -> camera springt), camerabotsing met het obstakel, auto-centreren. Nu tijdens traversal:
  lag 200 cm / snelheid 7, geen collision test, geen auto-centreren; daarna de grens met 150 cm/s terug naar 60.
- Gebruiker: camera nu goed; personage clipt eerst in het obstakel en wordt teruggetrokken. Oorzaak: vaart
  blijft behouden in MOVE_Flying terwijl de collision met het obstakel al uit staat. Nu StopMovementImmediately
  bij de start en het obstakel pas na 0,2 s negeren (IgnoreCollisionDelay).
- Gebruiker: nog steeds clippen, ook lopend. Echte oorzaak: de montages beginnen op t=0 met een aanloop die
  voor een vaste afstand is opgenomen; dichterbij loopt die aanloop het obstakel in. GASP kiest het startmoment
  via de chooser/curve Distance_From_Ledge (niet in alle animaties). Nu `FindStartTime`: zoekt in de montage het
  FrontLedge-warpvenster (UAnimNotifyState_MotionWarping + URootMotionModifier_Warp) en kiest het startmoment
  waarop de horizontale root motion tot het einde van dat venster gelijk is aan de echte afstand tot de rand.
- Gebruiker: parkour "werkt nu goed" -> afgevinkt.
- Mesh-offset gecorrigeerd: capsule half height is 90 in de BP, mesh stond op -96 (voeten 6 cm in de grond,
  gemaskeerd door voet-IK). Nu -90; setup_motion_matching.py leest de capsulehoogte.
- Klimanimaties gemeten (`Tools/Unreal/measure_climb_anims.py`): hangen handen 143 cm boven de root, 20 cm
  vooruit; schuiven ~77 cm root motion per cyclus; optrekken 72 vooruit/151 omhoog; ladder: root blijft staan
  maar het bekken stijgt 249 cm in 7,2 s (niet herhaalbaar op de plaats -> ladders later).
- `UEWClimbComponent`: muur via horizontale traces op 15 cm-stappen (een capsule-sweep raakte eerst de bovenrand
  met een schuine normaal -> afgekeurd), bovenkant via trace omlaag. Hangen: MOVE_Flying, capsulestraal 22,
  voeten = top - 4 - 143, capsule 1 cm van de muur. Schuiven/optrekken als dynamische montage met root motion
  (bEnableRootMotion op de FAL-animaties, ook in setup_motion_matching.py). Vallend grijpen getest in PIE
  (spawn naast de 3 m-muur -> hangt op x=-173, handen 4 cm onder de rand).
- CloseMainWindow werd twee keer genegeerd zonder zichtbare dialoog; `taskkill /PID` (zonder /F) sluit netjes.

---

## 2026-10-30 — Sessie 7: prestatie-baseline, M0 bereikt
- Claude draait nu in een losse PowerShell (`claude --continue`), dus de editor kon dicht voor de meting.
- `Tools/Scripts/Run-PerfBaseline.ps1` + `analyze_perf_csv.py`: `-game -fullscreen` 2560x1440,
  `-csvCaptureFrames=3000 -ExitAfterCsvProfiling`, `-ExecCmds="ew.RenderProfile DoelPC,r.VSync 0,t.MaxFPS 0"`,
  VRAM via nvidia-smi. Valkuilen: met de engine in Program Files schrijft `-game` CSV/logs naar
  `%LOCALAPPDATA%\UnrealEngine\5.8\Saved`; de metadata-rij is groter dan de standaard csv-veldlimiet van Python.
- Resultaat: ~71 fps, GPU 12,7 ms (begrenzer), game thread 2,5 ms, VRAM spel ~2,7 GB. Rapport in `docs/perf/`.
- Fase 0 afgerond (behalve DLSS, wacht op download). Volgende: fase 1, derdepersoonscamera.

---

## 2026-10-30 — Sessie 6: profielen zichtbaar
- De ~-toets opende de console niet (toetsenbordindeling). Het **Cmd-veld** onderaan de editor
  (of Window → Output Log) werkt wel. Gebruik dat voortaan bij uitleg aan de gebruiker.
- `ew.RenderProfile` toont Ultra, Hoog en DoelPC in het Output Log. `ew.RenderProfile DoelPC` gaf `toegepast (11 cvars)` zonder waarschuwingen → afgevinkt.
- Contentmappen per tijdperk aangemaakt (lege mappen met `.gitkeep`).
- `L_Proving_Flat` omgezet naar World Partition. De gebruiker vond de kaart niet in het Convert Level-venster,
  daarom headless gedaan (editor mocht open blijven, want de kaart was daar niet geladen):
  `UnrealEditor-Cmd.exe <uproject> /Game/Exoworld/Maps/Debug/L_Proving_Flat -run=WorldPartitionConvertCommandlet -AllowCommandletRendering -SCCProvider=None -unattended -nullrhi`
  Standaard gebeurt dit in place (`-ConversionSuffix` geeft `_WP`). Draai het via PowerShell: Git Bash maakt van
  `/Game/...` een Windows-pad. Het rapport `L_Proving_Flat.ini` wordt naast de kaart gezet; dat is verwijderd.
- Na het laden toont de editor "No loaded region(s)": vloer en schaalobjecten zijn ruimtelijk geladen. De MCP
  kan geen regio's laden; de gebruiker heeft dat gedaan in de World Partition-editor (gelukt).
- De editor had zelf `bUsedWithNanite` aangezet op M_Debug_Brick/Neutral/Wood → gecommit, en
  `setup_proving_ground.py` zet de vlag nu zelf.
- Belichting via MCP (`ObjectTools.set_properties`; een gedeeltelijke `Settings`-struct overschrijft alleen
  de meegegeven velden): zon 10 → 100.000 lux; PostProcess: AEM_Manual + physical camera exposure,
  f/16, 1/100 s, ISO 100 → EV 14,6. Ook in het setup-script.
- Daarna een rode melding: Lumen-cache clipt buiten EV [-8;12]. Opgelost met
  `r.EyeAdaptation.CachedLightingPreExposure=8` in `[SystemSettings]` (bereik [-4;16]).
  Getest via het Cmd-veld: de waarschuwing is weg (screenshot).
- Rennen: code in `AExoWorldCharacter` (RunSpeed 350, SprintSpeed 650 cm/s, vloeiende overgang in Tick)
  + `Tools/Unreal/setup_sprint_input.py` (IA_Sprint, Shift/linkerstick-klik, SprintAction op de BP).
  Gebouwd door de editor zelf bij het heropenen (rebuild-vraag, 19:52). IA_Sprint + mapping + SprintAction
  via MCP gezet (DataAssetTools.create; IMC `DefaultKeyMappings` volledig teruggeschreven + 2 nieuwe,
  bestaande mappings gecontroleerd ongewijzigd; CDO van de BP via set_properties).
  Valkuil: zonder `compile_blueprint` kreeg het gespawnde personage in PIE SprintAction=None, hoewel de CDO
  hem had. Na compile + save klopt het (gecontroleerd in PIE). Les: Claude draait in een terminal die aan de editor vastzit; de editor sluiten sluit
  ook Claude. Voor een build: eerst een losse PowerShell openen, `cd "C:\Program Files (x86)\UE_5.8"`,
  `claude --continue`, en pas dan de editor sluiten.
- MCP-tips: `find_actors` wil `name`, `tag` en `collision_channels` (mogen leeg); `CaptureViewport` wil
  `captureTransform` + `annotations` (alles 0). Hulpscript: een kleine Python-client in de scratchpad.

---

## 2026-10-30 — Sessie 5: modules gebouwd
- De editor is herstart; `ExoworldCore`, `ExoworldGameplay`, `ExoworldWorld` en `ExoworldEditor`
  zijn gebouwd (19:01) en worden geladen (Output Log: `InternalLoadLibrary`).
- De test van de profielen is nog niet gelukt: in de console stond `(de ~-toets) ew.RenderProfile.`,
  met de uitleg en een punt erbij. Les: geef commando's los in een codeblok, zonder uitleg ernaast.

---

## 2026-10-30 — Sessie 4: build gelukt, testomgeving staat
- De gebruiker had de editor herstart; de module was opnieuw gebouwd en alle plugins en
  renderinstellingen waren geladen.
- `setup_proving_ground.py` draait via het Output Log (`py "<pad>"`). De Unreal-MCP kan geen vrije
  Python uitvoeren, maar is wel bruikbaar om de scène, materialen en meshes te inspecteren
  en screenshots te maken (CaptureViewport). Hulpscript: `call_tool` met `toolset_name` + `tool_name`.
- Lessen voor UE 5.8 Python / Interchange:
  - `StaticMesh.sockets` is protected → `mesh.find_socket(naam)`.
  - FBX gaat via Interchange: `auto_generate_collision=False` zet ALLE collision uit, ook UCX_.
    Zet het op True: UCX_ wordt gebruikt, en alleen zonder UCX_ wordt 18DOP gegenereerd.
  - Met een UCX-mesh telt Interchange meerdere meshes en neemt het alleen sockets mee die onder
    een mesh hangen → de Blender-export parent `SOCKET_*` nu aan de render-mesh.
  - Elementen van `static_materials` zijn kopieën; aanpassen doet niets → `mesh.set_material(i, m)`.
  - `ExponentialHeightFogComponent`: `set_volumetric_fog(True)` (de eigenschap heet anders).
  - Een geopende/net verwijderde `.umap` blijft op de schijf staan (OneDrive) → de testkaart wordt
    nu leeggemaakt en hergebruikt in plaats van verwijderd.
  - Shaders die nog compileren tonen tijdelijk het WorldGridMaterial (schaakbord).
- Resultaat gecontroleerd via screenshots: raster op 1 m/10 m, kubus, deurmuur (baksteen +
  houten latei, nu 90° gedraaid richting PlayerStart), persoon van 1,70 m. Kleuren flets → belichting.

---

## 2026-10-30 — Sessie 3: testomgeving voorbereid
- De build is nog steeds geblokkeerd: de editor van `OneDrive\...\oefenen games\ExoWorld` staat
  open met Live Coding (4 GB), en er is maar 0,4 GB RAM vrij. Die editor niet zelf gesloten
  (mogelijk niet-opgeslagen werk).
- `Tools/Unreal/setup_proving_ground.py` geschreven (stappen 3 en 4 van de oude lijst in één script).
  Het raster is een Custom-HLSL-node met `fwidth` voor anti-aliasing; de as langs de normaal is
  uitgeschakeld, anders kleurt een vlak op een hele meter volledig als lijn.
- **Verhuisd:** volgens de gebruiker is `OneDrive\Documenten\oefenen games\ExoWorld` het echte project
  (Third Person-template met C++-module `ExoWorld`, eigen aanpassingen in `Lvl_ThirdPerson`, Unreal-MCP).
  De gebruiker koos ervoor alles naar OneDrive te verplaatsen. `.git` is gekopieerd (geschiedenis intact),
  het `.uproject` staat nu in de root en de map `Unreal/` is vervallen. Samengevoegd: plugins,
  renderinstellingen (hardware-RT uit, mesh-SDF's aan), projectnaam, GAS-modules in Build.cs.
  De opstartkaart blijft `Lvl_ThirdPerson`.

---

## 2026-10-30 — Sessie 2: Blender-pipeline v1
- De build opnieuw geprobeerd. Hij is geblokkeerd door Live Coding van een andere open editor
  (`OneDrive\...\oefenen games\ExoWorld`). UBT blokkeert op de `UnrealEditor.exe` van de engine en
  dus voor elk project. Er was ook weinig vrij RAM (1,9 GB), waardoor UBT met maar 1 taak draait.
- Pipeline v1 gebouwd: `Tools/Blender/ew_pipeline.py` (vinden, valideren, exporteren),
  `validate.py`, `export.py`, `generators/scale_refs.py`, `Tools/Scripts/Export-BlenderAssets.ps1`
  en `Tools/Unreal/import_assets.py`. Documentatie staat in `Tools/README.md`.
- De export voegt de render-meshes samen (bmesh), trianguleert n-gons, bakt de transforms in ten
  opzichte van het draaipunt (`instance_offset`) en hernoemt collision naar `UCX_<Asset>_NN`.
- Les: tijdelijke export-objecten met dezelfde naam als een bronobject krijgen `.001`, en dan herkent
  Unreal de collision niet. De bronobjecten worden tijdens de export nu tijdelijk hernoemd.
- Les: na wijzigingen door een script is `matrix_world` pas actueel na `view_layer.update()`.
- Round-trip gecontroleerd: kubus 1,00 m, muur 2,40×0,33×2,60 m, persoon 1,70 m, socket op 1,58 m.

---

## 2026-10-30 — Sessie 1 (deel 3): Exoworld
- Titel **Exoworld**. Hoofdpersoon **Jeremy** (man, 23, reiziger uit de omgeving van Zwolle).
  Magie werkt ook in 2026; NPC's reageren per tijdperk anders. Dat is uitgewerkt als
  **Getuigensysteem** (`UEWWitnessSubsystem`) in WORLD.md en ROADMAP.
- Alles hernoemd: map `E:\Projects\Tijdbreuk` → `E:\Projects\Exoworld`, het .uproject, de module
  `Exoworld` en het C++-voorvoegsel `TB` → `EW`. De git-geschiedenis is intact.
- Les: `[IO.File]`-aanroepen in PowerShell gebruiken de proces-cwd (de enginemap), niet
  `Set-Location`. Gebruik altijd absolute paden.
- Het build-cachebestand `Unreal/Intermediate` is gewist (oude namen); bij de eerste build wordt
  het opnieuw aangemaakt.

## 2026-10-30 — Sessie 1 (deel 2)
- Keuzes van de gebruiker: Zwolle + Hattem, de Reiziger, derde persoon, fantasy-gevecht,
  realistisch 1535 met magie. `WORLD.md` geschreven (IJssel als grens Habsburg/Gelre,
  wederdopers 1535, ankergebouwen Sassenpoort/Peperbus/Dijkpoort).
- C++-project opgezet. De eerste build faalde: de editor was open (Live Coding). Er was weinig
  vrij RAM (2,2 GB), dus de build draait met maar 1 taak tegelijk.
- `gh repo create` geblokkeerd door de permissiecontrole; de gebruiker voert dit zelf uit.
- DLSS-plugin zit niet in de engine; die moet van NVIDIA komen. Tot die tijd TSR.

## 2026-10-30 — Sessie 1 (deel 1): start
- Systeem geïnventariseerd: UE 5.8.4, Blender 5.2, VS 2022, git 2.56 + LFS, gh (Solomnis).
  Hardware: i7-9700K, RTX 2070 SUPER 8 GB, 16 GB RAM. D: is vol, dus het project staat op E:.
- Repo aangemaakt (toen nog `E:\Projects\Tijdbreuk`), met context-systeem en een uitgebreide
  roadmap.

## 2026-12-08 — muren v17 afgerond, v18a-c
- v17: torens naar buiten (lijn cam 5), keien grijs-beige, kaarttag EWExposureBias (proef, niet gezet: lichtstudie zakt). Regisseur v17: 3×2, 9×1.
- v18a (leem 1,8 m/1,6: rijen op afstand) → v18b (2,5 m/1,25) ; v18c torenvoet schuine waterlijst, keien dieper.
- Dagvideo 2026-12-08 gemaakt; ruwe stembestanden 12-05 en tmp 12-07 weg.
