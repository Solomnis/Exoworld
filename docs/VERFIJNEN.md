# Verfijnen — doorlopend

Open verbeterpunten per onderwerp, met prioriteit (**H**oog/**M**idden/**L**aag, ook S/M/L als grootte in oudere regels).
Verplaatst uit `docs/ROADMAP_DETAILS.md` op 2026-12-08 (klant: minder context bij het opstarten). PLANNING kijkt hier bij het
kiezen van een order; open punten van een order die AF ging door de stopregel komen hier met prioriteit bij
(`werkwijze/WERKWIJZE.md` §4). Zoeken met grep; niet helemaal lezen bij het opstarten.

### Verfijnen — doorlopend *(toegevoegd door de gebruiker 2026-11-23)*
- [ ] **H** *(2026-12-09, order 002)* **Tests in ongekookte `-game` zien de stad niet op tijd:** meshes worden bij het
      laden gebouwd ("Waiting on static mesh ... being ready", >5000 FlushAsyncLoading); de stad verschijnt 30-60 s na
      aankomst en headless lopen gaat dwars door huizen. In de weekbuild staat de stad er op tijd. Testscripts die
      streaming, beeld bij aankomst of botsing in de stad meten (Test-Route-HQ01, Test-Missie-HQ01 deel 2) in de verpakte
      build draaien of eerst de stad volledig laten laden (bv. `ew.ShotLoaded` + wachten).
- [ ] **H** *(2026-12-08, order 002)* **Landschapsgras in het spel volgt het masker niet meer:** op het veerpad (4 m breed,
      masker A ~200 = geen gras) staan riet en onkruid op **exact dezelfde plekken** vóór en na (1) grass maps opnieuw
      bouwen + opslaan (`Tools/Unreal/rebuild_grass_hattem.py`, 21 proxies) en (2) masker opnieuw ingelezen; de
      grondtextuur verandert wel. `grass.FlushCache` in `-game`: al het gras weg, komt niet terug (ook niet na 30 s of
      `grass.Enable 0/1`). Uitzoeken: waar haalt het spel de grasinstanties vandaan (opgeslagen GrassData in andere
      proxies/HLOD, DDC, runtime grass map generation-cvar)? Foto's `docs/orders/002/v09_pad*_*.jpg`. Vroeger
      (2026-11-16, Dijkpoort) hielp FlushCache wel.
- [ ] **M** *(2026-12-08, order 002)* **`ew.TestRoute` beweegt de speler headless (-nullrhi) niet:** 0 cm in 4 s, VAST
      bij punt 1, ook vanaf de spawnplek; `ew.WalkTest` (FTSTicker) loopt wel 4,5 m/s. Verschil: TestRoute stuurt via een
      wereldtimer van 0,01 s. Uitzoeken (timer vs. ticker, input per frame) en dan `Test-Route-HQ01.ps1` op TestRoute
      zetten (één doorlopende wandeling i.p.v. losse stukken).
- [ ] **L** *(2026-12-08, order 002)* **Testscripts met ExecCmds en getallen:** een Nederlandse PowerShell schrijft een
      decimale komma, die ExecCmds als scheiding leest. Bij nieuwe scripts InvariantCulture zetten (zoals Test-Route-HQ01).
- [ ] **H** *(2026-12-08, order 002)* **`setup_landscape_material.py` verwijdert `M_Landscape_Hattem` vóór het opnieuw
      maken:** crasht het daarna (gebeurde 2x, GPU), dan is het landschap grijs tot herstel uit de back-up. Eerst onder
      een tijdelijke naam bouwen, dan vervangen. Ook: landschapsgras opnieuw laten berekenen na een nieuw masker (veerpad).
- [ ] **M** *(2026-12-08, weekbuild)* **Water in de verpakte build:** `LogEWWater` meldt bij Hadem 1535 "zonder meshdata,
      alleen de bounds als omtrek" (in de editor niet): in de build is de meshdata niet op de CPU leesbaar. Oplossing:
      `bAllowCPUAccess` op de watermeshes of de omtrek bij het bouwen opslaan. Kijk ook of de wateroppervlakken kloppen.
- [ ] **S** *(2026-12-08, kerk-hint 4)* **Zonnestreep:** 1) van dichtbij te strak en te wit, kronkel als traptreetjes
      (losse blokjes): doorlopende strook, vale krijt- of kraskleur, iets onregelmatiger (`streep_e.jpg` recht boven);
      2) werkt alleen rond 12:00 bij helder weer: bij bewolking of in een ander seizoen? (zonnebaan per datum nakijken);
      3) zerken 4 mm hoger dan de botsing: ook andere vloerdingen kunnen eronder verdwijnen (vloercheck vergelijkt met
      de botsing, niet met wat je ziet).
- [ ] **S** *(2026-12-08, kerk-hint 1)* **Klokkentouw:** 1) touwgat in het gewelf en het gesplitste stuk nog niet op
      foto bekeken (`kerk_hints/touw_b.jpg` toont alleen tot ~2 m); 2) touw hangt doodstil: licht zwaaien als de speler
      het aanraakt, of de koster die luidt (animatie); 3) koster staat buiten de kerk: zin pas vindbaar als hij binnen
      bij zijn tafel staat (dagritme).
- [ ] **S** *(2026-12-07, licht v13 af)* **Open lijst licht (regisseur):** 1) bergvoet cam 12: beige was met verticale
      strepen (y 450-680), eerst aan/uit-proef nevel; 2) L5: cam 06 (0,99) en kamer 18.36 (0,98) boven 1,0 zonder L3/kamer 08
      te laten zakken; 3) linker kloofflank cam 12 rond, laatste diagonalen duin cam 16. Ook: gevel rotsgraf is een plat bord
      met rafelige rand (moet ingehakt ogen, `v11_rotsgraf.jpg`).
- [~] **S** *(2026-12-03, dorp 2.4)* **Dorpshuizen binnen leeg:** v1 ingericht (stal: voerbak, hooi met MI_K_Stro, kruiken;
      wonen: slaapmat, dekens, kist, kruiken; `dorpshuis_binnen_v1.jpg`). Nog: hooi is een strak blok, binnen koel en grijs
      licht (zoals eerst in het badhuis: warm lampje of haardvuur), geen deuren.
- [x] **S** *(2026-12-03, karavanserai; opgelost: rijen baksteen met rafelige, verspringende randen, donkerder; `serai_herstel_v2.jpg`)* **Herstelplekken te strak:** strakke roze rechthoeken op de leem; rafelige rand,
      iets donkerder baksteen, een paar losse stenen en scheuren eromheen. `docs/lookdev/serai_herstel_v1.jpg`.
- [x] **M** *(2026-12-03, karavaanland)* **Bergen leken regelmatige bulten:** oorzaak: sinus-kammen in height_outside
      (visgraatpatroon). Nu geribbelde Perlin-ruis op 6 schalen in `build_karavaan_heightmap.add_ridges` en de rand buiten
      het gebied vervaagd (geen strepen meer). `docs/lookdev/karavaan_bergen_v2.jpg` (links schaduwkaart).
- [x] **M** *(2026-12-03, karavaanland; ook de vlakke grond opgelost: op 30-90 m alleen de grote schaal, en vanaf ~60 m
      geleidelijk naar de gemeten gemiddelde kleur; `karavaan_grond_herhaling.jpg` (links oud, midden nieuw van boven, rechts dichtbij); bergen opgelost: het honingraatpatroon was de rotstextuur, nu met een tweede 4,3x
      grotere gedraaide schaal en ruis, rots vanaf 115 m, grote kleurvariatie; `karavaan_hellingen_voor_na.jpg`. Nog: droge grond
      in het gebied herhaalt van grote hoogte)* **Berghellingen zanderig, textuur herhaalt op afstand** (honingraatpatroon). Meer rots
      op de hellingen (lagere hoogtegrens of meer helling-rots), en op afstand een grotere schaal of macro-variatie.
- [ ] **S** *(2026-12-03, nacht karavaanland)* **Vuurlicht iets roze** ~~(2026-12-03: karavaanland geler vuur 255/168/72, roze grotendeels weg)~~ door het blauwe nachtfilter op de lemen muren
      (zelfde kleur als Hattem, maar warmere leem). Kleur per kaart of iets geler (255/155/50) proberen; ~~ook geen sterren~~ (2026-12-03: sterrenhemel `setup_sterren.py`, alleen als de zon onder is; karavaanland, Hattem nog niet; `karavaan_sterren.jpg`)
      zichtbaar. `docs/lookdev/karavaan_nacht_lantaarns.jpg`.
- [ ] **S** *(2026-12-03, rotsgraf 2.10)* **Rotsgraf te strak:** ~~kleur, rechte rand~~ (2026-12-03: MI_K_Rots met de rots van de wand, onregelmatige brokken; `rotsgraf_v2.jpg`; textuur op het graf nog wat fijner dan op de wand) een rechthoekig blok steekt uit de schuine wand.
      Onregelmatige rotsrand (ruis op de buitenkant, gevel vlak houden), minder uitsteken (wand voor de gevel uithakken in
      de hoogtekaart), richel en treetjes om erheen te klimmen nakijken. `docs/lookdev/rotsgraf_kamp_v1.jpg`.
- [ ] **S** *(2026-12-02, roverskamp 2.10)* **Tenten te strak:** ~~geen scheerlijnen, kleur~~ (2026-12-03: scheerlijnen met haringen, donkerder doek, licht doorhangen; `roverskamp_v2.jpg`) doorhangen nog nauwelijks te zien,
      kleur eerder bruingrijs dan zwart geitenhaar; vuur heeft licht maar geen vlammen/rook (Niagara). `docs/lookdev/roverskamp_v1.jpg`.
- [ ] **S** *(2026-12-02, rijke huizen 2.4)* **Hof nog kaal:** ~~boomvakken leeg~~ (2026-12-02: appelbomen met wind, `setup_karavaan_hofbomen.py`, `rijkhuis_v2_bomen.jpg`; later granaatappel), tegelpaneel boven de
      deur is nog steen (eigen tegelmateriaal, klein en diepblauw/turquoise, H 2.2), kamers leeg, geen tuin buiten het erf.
      ~~Ook: de drie huizen zijn gelijk~~ (2026-12-03: huis 1 gespiegeld, boomgaard van 3 fruitbomen voor elke muur, `rijkhuis_v3_boomgaard.jpg`; tweede hof blijft wens). `docs/lookdev/rijkhuis_v1.jpg`.
- [x] **M** *(2026-12-02, dorp 2.4, test als speler; opgelost 2026-12-03: trap 32 graden i.p.v. 41 (treden 0,42 m), speler loopt rechtop het dak op, `dorpshuis_trap_v2.jpg`)* **Buitentrap dorpshuis A: speler klimt i.p.v. loopt.** Deur: binnen
      lopen gaat goed (7 m rechtdoor tot in de kamer). Trap: hij komt boven (Z +2 m na 1,4 s), maar in klimhouding (handen
      op de treden), ook met één schuine botsvorm (41 graden) i.p.v. treden. Proberen: minder steil (35 graden, langere
      trap) of klimmen (GASP-traversal) uitzetten op trappen; ook nog testen: van de bovenste trede het terras op.
- [x] **S** *(2026-12-02, dorp 2.4; v2: getrapte helling en groepjes, zie DORPSVORM.md; nog: paadjes, binnen leeg, rijen nog vrij recht)* **Dorp te regelmatig:** 3 rijen van 4 op een raster, alle huizen even groot en
      dezelfde draai. Wat schuiven en draaien, huizen tegen elkaar en tegen de helling (dak van de een = hof van de
      ander), paadjes, binnen nog leeg (stal, kruiken, bed). `docs/lookdev/dorp_v1.jpg`.
- [x] **S** *(2026-12-02, waterplaats 2.5; opgelost: elk stuk van punt naar punt op het land, lengte via schaal, 4% overlap;
      `setup_karavaan_map.py --goten` vervangt alleen de goot)* **Goot heeft gaten waar de helling verandert** (rechte stukken van 2 m
      met elk een eigen kanteling). Stukken laten overlappen of korter maken op knikken. `docs/lookdev/yadgar_v1.jpg`.
- [x] **M** *(2026-12-02, badhuis 2.4b; opgelost 2026-12-03: lamp 160 cd + vloergloed 80 cd, warm met zonnevlek door het daklicht, `badhuis_warm_voor_na.jpg`; stoom en olielampjes blijven wens)* **Warme ruimte overdag grijsblauw:** hemellicht door de daklichten wint van de
      lampjes (40 cd). Kijken naar belichting binnen (auto-exposure, Lumen-instellingen of zwakkere daklichten), stoom
      als lichtbundels, olielampjes als voorwerp. Foto: `docs/lookdev/badhuis_v1.jpg`.
- [x] **S** *(2026-12-02, waterplaats 2.5; opgelost 2026-12-03: stenen kraag rond de voet; hut met deur, drempel en 2 waterkruiken; `waterplaats_v2.jpg`)* **Rand van de kuil rond het reservoir** is een donkere naad (land 1 m
      raster). Een stenen kraag om de voet of een ring van aangestampte aarde; ook de hut kaal (dakbalken nauwelijks
      zichtbaar, geen dorpel of kruik). `docs/lookdev/waterplaats_v1.jpg`.
- [x] **S** *(2026-12-02, karavaanland; opgelost 2026-12-03: padmasker `build_karavaan_paden.py` -> aangestampte aarde in het grondmateriaal, 103 stenen weg met `--geenroutes`; `karavaan_paden_v1.jpg`)* **Grijze routestenen** van het blokmodel liggen nog overal; weg zodra de
      paden echt zijn (aangestampt pad in het grondmateriaal of een eigen laag).
- [x] **M** *(2026-12-02, karavaankaart)* **Verre bergen als losse ring lukte niet.** **Opgelost met het plan hieronder:**
      landschap 4065 x 4065 m (zscale 400, bergen tot 937 m via `height_outside`), alle 17 landschapsdelen altijd geladen
      (anders blauw achter de rand); 85-93 fps, VRAM-piek 4,3 GB (zelfde als 1 km); `docs/lookdev/karavaan_bergen_v1.jpg`. `build_karavaan_horizon.py` +
      `setup_karavaan_horizon.py` (OBJ-ring 0,45-6 km, 32-1077 m) bleef in vijf pogingen als band in de lucht hangen met
      blauw eronder. Gevonden en verholpen: Nanite gaf maar 265 van de 3328 punten (nu uit); ring sloot niet aan op het
      vierkante landschap (nu randhoogte); vlakrichting en mogelijk gespiegelde Y bij OBJ-import (niet bewezen). De echte
      oorzaak is **niet gevonden**; de ring is van de kaart gehaald (scripts blijven). **Plan:** het landschap zelf groter
      maken (2033 of 4065 m) met de bergen in de hoogtekaart, zoals `height_outside`; dan zijn er geen naden.
- [ ] **M** *(2026-12-02, karavaankaart)* **Crash bij een kaart zonder landschap:** `setup_karavaan_map.py` maakte eerst de
      kaart (new_level) en daarna faalde het landschap (maat 1009 past niet: 127*n + 1). De lege kaart werd toch
      opgeslagen; daarna crashte Unreal **bij elk laden** van die kaart (`CanResolveDataLayers`, 08:13 en 08:30). Oplossing:
      kapotte kaart naar `Saved/Backup/karavaan_kapot_2026-12-02`, de maat eerst controleren, dan pas een kaart maken;
      in één keer gebouwd. Na beide crashes startte de crashmelder de editor zelf opnieuw (zelfde opdrachtregel); die is
      gesloten na de controle dat er niets onopgeslagen was. **Echte oorzaak (09:19, derde crash):** `--rebuild` gooide alle
      actors weg, ook `WorldDataLayers`; daarna crasht het opslaan. Nu blijven WorldSettings/WorldDataLayers/WorldPartition-
      actors staan; `--rebuild` daarna getest zonder crash. Dezelfde regel staat nu ook in `setup_hattem_map.py` (niet getest:
      die zou heel Hattem opnieuw maken).
- [ ] **K** *(2026-12-02)* **Grassprietje door de kerkvloer** bij de westmuur (`docs/lookdev/koster_bij_tafel.jpg`, linksonder).
      Oorzaak: Landscape Grass groeit onder de kerkvloer en steekt er net doorheen. De verspreide planten
      (`build_hattem_scatter.py`) slaan de kerk al over, het landschapsgras niet. Oplossing: in
      `setup_landscape_material.py` het gewicht van de Grass Output vermenigvuldigen met (1 - G "onder een dak" uit
      landlat). Raakt alle gebouwen tegelijk (ook huizen met een vloer) en vraagt nieuwe shaders: daarna fps meten.
- [x] **M** *(2026-12-02, verfijnronde na knielen, klok, zacht praten, slottest, smidse en schrift)* (1) **Zondagsrust
      smidse:** smid en knecht hamerden op zondag; hun vier werkstops gelden nu niet op zondag (`NOT_SUNDAY` in
      `setup_church_mass.py`; back-up `Saved/Backup/npcs_2026-12-02_voor_zondagsrust`, 2 kaartbestanden veranderd).
      Test: zondag 6.5-7.0 knecht thuis/eten, maandag 6.8 naar het werk. (2) **Kerkantwoorden** passen nu bij elke
      vraag ("Ssst. Straks.", "Stil maar.", ...; "Dat zeg ik ook." en "Goed, dank u." eruit). Open: houtnerf tafelblad
      koster, leren band schrift, knielen met handen voor het gezicht.
- [x] **M** *(2026-12-01, slagboom)* Dubbele koppelingen na snel weggaan en terugkomen: World Partition laat dezelfde
      actor opnieuw beginnen en `AddDynamic` koppelde dan nog een keer (gezien bij AEWPickup: E, en AEWDoor: NPC-detectie).
      Alle 14 in `BeginPlay` zijn nu `AddUniqueDynamic`; zelfde 9 camerasprongen: 2 -> 0 ensures. Ook de twee
      gebaar-timers van NPC's controleren nu of er nog een wereld is (uit voorzorg; geen crash gezien).
- [x] **M** *(2026-12-01, vervolg)* Nagekeken wat er bij opnieuw beginnen nog meer mis kan gaan. **Winkels en praten:**
      geen wijziging nodig, want NPC's zijn altijd geladen (`is_spatially_loaded` uit; 0 NPC-uitladingen in 8 logs). Zet je
      dat ooit aan, kijk dan eerst naar de `NewObject`-punten met vaste naam. **Deuren: fout gevonden en opgelost:** een
      deur die een NPC opende, bleef na laden open (`bOpenedByNPC` werd niet opgeslagen). Nu wel; hij sluit na 1,5 s als er
      geen NPC staat, en `NPCsNear` begint bij `BeginPlay` op 0 (uit voorzorg). Getest met een huisdeur voor en na:
      NPC-deur na laden open -> dicht, spelerdeur blijft open. Oude saves kennen de vlag niet: zo'n deur blijft daar open.
- [x] **M** *(2026-12-01, slagboomtest)* **Boer van Zandkamp loopt vast tegen de zijmuur van het waakhuis bij de
      Dorppoort** (zondag, dag 136, op weg naar de kerk; rond (-28925,-4695)): elke ~9 s "staat stil tijdens het lopen",
      ook na de omweg met grotere navmesh. Met de slagboom open en dicht hetzelfde, dus niet door de slagboom. Foto:
      `docs/lookdev/boer_vast_waakhuis_dorppoort.jpg`. Uitzoeken: botsing van `SM_Poort_Waakhuis` tegenover de navmesh,
      ook bij de andere twee waakhuizen. Test: `ew.Day 136`, `ew.Time 7.47 1`, camera bij de Dorppoort, ~5 min wachten.
      **Opgelost 2026-12-01:** onder de dakoverstek was op de helling ~1,66 m vrij; de navmesh rekent met 1,44 m
      (`AgentHeight`, standaard), een NPC is 1,80 m. De dakbotsing van `SM_Poort_Waakhuis` loopt nu tot de muren (zelfde
      model voor alle drie; uiterlijk niet bedoeld anders). Zelfde camera, boer in beeld: 15x vast -> 0x. De andere twee
      waakhuizen niet apart getest. Tegelijk: detectievak van de slagboom groter (de balk zwaaide door de boer heen);
      nu is hij open voor de boer er is (`docs/lookdev/slagboom_boer_dorppoort.jpg`).
- [ ] **M** *(2026-12-01, navmesh)* `AgentHeight` van de navmesh is 144 cm, NPC's zijn 180 cm: ook elders kunnen ze onder
      iets laags vastlopen. **Uitgezocht 2026-12-01 (code en config gelezen, niets veranderd, niet in het spel gemeten):**
      celhoogte 10 cm (BaseEngine.ini, project zet niets anders); `walkableHeight = CeilToInt(AgentHeight / CellHeight)`,
      dus 144 -> 150 en 180 -> 180 cm. De "deur van 185 cm" was het schaalmodel in `scale_refs.py`, geen huisdeur; gevonden
      kit-deuren: 95x205 en 105x235, en voordeuren in `setup_npcs.py` gebruiken NavLinks. Ruimte wordt in stapjes van
      10 cm gemeten, dus iets boven 180 kan toch te laag zijn.
      **Vervolg:** het geplaatste `RecastNavMesh` heeft zelf 144 (alleen config aanpassen is mogelijk niet genoeg ❓). Als
      proef met back-up op 180; dan trappen, binnendeuren, poortjes, bolwerk en routes van alle 38 NPC's vergelijken
      (vastlopers en "geen pad" tellen voor en na). Pas houden als niets slechter wordt.
      **Beginmeting met 144 cm (2026-12-01, `Tools/Scripts/analyze_npc_routes.py`, 38 NPC's, vrijdag dag 134, normaal
      tempo, ~7 min per run, speler (3500, 1500), `ew.Cam 3500 1500 2600 -25 45 75 show`; regels na de eerste 30 s):**
      vanaf 11.54 uur vast 4 (Tuinvrouw), geen pad 0, omweg 6 (Boerin 5, Tuinvrouw 1); vanaf 16.54 uur vast 6 (Dienstmeid
      3, Groenteboerin 3), geen pad 0, omweg 2. Aan het eind niemand onderweg met snelheid 0. Eén run per tijdstip, dus
      kleine verschillen kunnen toeval zijn: voor de proef beide tijdstippen nog een keer met 144. Logs lokaal:
      `Saved/Metingen/routes_2026-12-01/`. Deze runs dekken ochtend, nacht, zondag, regen en NPC's dichtbij niet.
      **Herhaling (zelfde opstelling, 144 cm):** 12 uur vast 4 -> 4, omweg 6 -> 2; 17 uur vast 6 -> 4, omweg 2 -> 1; "geen
      pad" steeds 0. Dezelfde drie NPC's lopen vast; het aantal omwegen verschilt veel en is dus geen goede maat.
- [ ] **M** *(2026-12-01, routemeting)* **Vaste vastloopplekken na het vertrek:** Tuinvrouw na het wieden op
      (13412, 10240, 694), twee runs op 1 cm gelijk, 4 regels per run; Dienstmeid na de kerk (17 uur) op
      (8364, 4580, 620), 3 regels per run. Ze komen los doordat ze buiten beeld een stap verder worden gezet en daarna een
      omweg zoeken; met de speler erbij helpt die stap niet. Groenteboerin (17 uur, 3x en 1x): kwam in de herhaling bij
      haar bed aan, andere run nog bekijken. Eerst fotograferen: botsing, navmesh of werkplek te dicht op iets (❓).
      **Bekeken (2026-12-01, `docs/lookdev/npc_vastloopplekken.jpg`); met de camera erbij kwamen ze in de test niet los:**
      (1) *Tuinvrouw* zit klem in het half open `SM_Erf_Hekje` (horde tegen stijl), zie ook `setup_hattem_erven.py` (hekje
      telt niet mee voor de navmesh sinds 2026-11-23). Idee: botsing van de horde aanpassen of verder open, met back-up.
      **(1) opgelost 2026-12-01** (`docs/lookdev/tuinhekje_voor_na.jpg`): ze liep tegen een stijl (gemeten: 42 cm van
      midden tot midden = capsule 35 + halve stijl 7), want het hekje telde niet mee voor de navmesh; de horde had geen
      botsing. Nu opening 1,3 m, horde 90 graden open met botsing, en het hekje telt weer mee. Er staat er een op de
      kaart. Getest op vrijdag: 12 uur naar buiten (camera dichtbij) en 11 uur weer naar binnen, allebei 0x vast.
      (2) *Dienstmeid*: om 17 uur gebruiken minstens 4 NPC's hetzelfde punt `kerk` in `setup_npcs.py`; ze staan zichtbaar
      door elkaar op het kerkhof, naast een grafkruis (blokkeren elkaar waarschijnlijk). Idee: kerkgangers over eigen
      plekken verdelen, zoals de koperplekken op de Markt; eerst bekijken of dat zonder alle NPC's opnieuw te maken kan.
      **(2) grotendeels klaar 2026-12-01:** 22 van de 38 NPC's hadden hetzelfde kerkpunt. `setup_church_spots.py` geeft ze
      elk een eigen plek (minstens 165 cm uit elkaar, binnen het hek, niet op een graf, kijkend naar de kerk; alleen de
      Kerk-stops veranderd; na `setup_npcs.py` opnieuw draaien). Vrijdag 17 uur, camera dichtbij: dienstmeid vertrekt,
      0x vast bij alle 38. Zondag rond 8 uur, oud tegen nieuw (een run per versie): paren < 70 cm uit elkaar 10 -> 0,
      aangekomen 17/17 -> 16/17, vastloopregels 36 (15 NPC's) -> 43 (13 NPC's, waarvan Eierboerin 18).
      `docs/lookdev/kerkplekken_voor_na.jpg`.
- [ ] **XL** *(2026-12-01, wens gebruiker)* **Kerk van binnen:** NPC's bidden en praten in de kerk in plaats van op het
      kerkhof, met inrichting en een priester. Nu: `SM_Kerk_Hattem` is massief, de botsing bestaat uit dichte blokken en
      de zuiddeur (2,0 m breed) zit vast in het model. Pastoor en Koster bestaan al, maar staan buiten. Stappen:
      1. [ ] *(bezig: `docs/research/KERK_INTERIEUR_1535.md`; gebouw, inrichting, mis en
             priester op hoofdlijnen; kleuren, preek en misdienaar nog onbekend)* Onderzoek: katholieke parochiekerk rond 1535 (altaren, koorhek, doopvont, beelden, licht; stonden er al
             banken ❓), verloop van een mis, taak en kleding van de priester. Bronnen vastleggen; wat van de kerk van
             Hattem niet bekend is, als aanname (❓) noemen. Eigen ontwerp.
         *Ruimteproef klaar (2026-12-01, `church_interior_test.py`, los van het spel):* muren 0,9 m, 8 pijlers,
         zuiddeur en doorgangen naar koor en kapellen (maten zijn aannames). 2D-looptest met straal 0,35 m: deur open
         10/10 doelen bereikbaar, smalste doorgang ~1,9 m (op een raster van 0,1 m); deur dicht 0/10. De test met de deur dicht
         vond eerst ontbrekende stukken muur aan de westkant van de kapellen. `docs/lookdev/kerk_binnen_proef.jpg`.
         **Ook in Unreal getest (2026-12-01)** op de losse kaart `L_Test_Kerk` (`setup_church_test_map.py`; 44 van 44
         UCX): speler 20/20 punten (deur, schip, koor, beide kapellen en terug; drempel van 12 cm gaat goed). Muren en
         pijler houden hem tegen waar berekend (cm): noordmuur y -914,96 (-915), pijler 385,02 (385), westmuur zuidkapel
         x 525,02 (525). Een NPC liep met de echte navmesh naar het koor, beide kapellen en weer naar buiten, zonder
         vastloopmelding. Nog niet getest: deuren, meerdere NPC's tegelijk, alle andere muren en pijlers.
      2. [ ] Kerk hol maken (`hattem_church.py`, eerst back-up): muren met dikte, pijlers en bogen tussen schip en
             zijbeuken, vloer, gewelf of houten zoldering ❓, open zuidportaal. Buitenkant gelijk houden (foto's voor/na).
         **Eerste holle kopie klaar in Blender (2026-12-01)**, nog niet in Unreal: `hattem_church_hollow.py` ->
         `SM_Kerk_Hattem_Hol` (hattem_church.py en de echte kerk ongewijzigd). Gekalkte muren van 0,9 m, 8 pijlers met
         bogen, vensters van binnen open, triomfboog, kapellen en een open zuidportaal; plafonds nog vlak, toren dicht.
         373k driehoeken (gewone kerk 355k), 159 UCX. Stralentest: 7 plekken x 4000 stralen, 0 gaten en 0 omgekeerde
         vlakken. Obstakeltest van deur en doorgangen: goed. Buitenkant vergeleken op 7 beelden: het duidelijke verschil zit
         bij de deur (nu open), elders bijna nul. `docs/lookdev/kerk_hol_v1.jpg`. **In Unreal getest** op de
         losse kaart `L_Test_Kerk_Hol` (`setup_church_test_map.py --hol`): 159/159 UCX, alle materiaalslots gekoppeld, speler
         20/20 punten; stopt (cm) bij de noordmuur op y -914,33 (berekend -915), pijler 384,58 (385) en westmuur van de
         zuidkapel x 525,04 (525). Zonlicht valt door het bestaande glas (uitgespaard materiaal).
         `docs/lookdev/kerk_hol_unreal_v1.jpg`. De belichting van de testkaart past zich aan en is niet die van Hattem.
         **Gewelven v1 klaar (2026-12-01, `church_vaults.py`)**, ook op de testkaart: kruisribben in schip, zijbeuken en
         noordkapel, netgewelven met steekkappen in koor en zuidkapel (hoogtes en patroon zijn aannames). Ze blijven onder
         het massieve dak (onderkant gemeten: zijbeuken ~8,13 m, koor ~14,22 m; dat stak door de vlakke plafonds). 35/35
         vensters vrij (krapst 2 cm, oostraam noordkapel), stralen- en obstakeltest goed, buitenkant weer gelijk op de
         deur na. 545k driehoeken (eerst 895k door afgeschuinde ribranden). Opnieuw gelopen: 20/20 punten, noordmuur
         -914,31, pijler 384,58. Testkaart 1440p, binnen: 75 fps (een meting; zegt niets over Hattem).
         `docs/lookdev/kerk_gewelven_v1.jpg`.
         **Muren schoon en trapjes weg (2026-12-01):** de vlekken zaten in de textuur van `MI_Kalk` (scan van kapotte
         pleister). `gen_kalk_binnen.py` maakt een eigen naadloze kalktextuur (3 m, kwaststreken; naden nagerekend);
         `MI_Kalk_Binnen` gebruikt die, met `Variatie` 0,25 en zonder reliëf; `MI_Zandsteen_Binnen` ook `Variatie` 0,25 en
         zonder reliëf. Steekkappen eindigen nu waar het gewelf even hoog is: grootste sprong 0,1 cm (met vaste diepte
         1,5 m vindt de traptest tot 113 cm) en de kappen hangen niet meer voor de vensters. Stralen-, obstakel- en
         venstertest goed, buitenkant gelijk op de deur na. De twee "niet convexe" UCX (een pijler en een stuk koormuur)
         wijken maar 1,2 en 1,5 mm af: laten zo. `docs/lookdev/kerk_gewelven_v2.jpg`.
         **Vloer v1 (2026-12-01, `church_floor.py`, `gen_kerk_binnen.py`):** plavuizen van 22 cm en 84 zerken (plek, maat
         en tekens verzonnen; geen namen, teksten of wapens). Zerkentest: geen overlap, niet onder een pijler, niet buiten
         een ruimte (een expres foute zerk wordt gevonden). Eigen rustig zandsteen, golfjes in de kalk kleiner. Opnieuw
         gelopen: 20/20 punten, noordmuur -914,30, pijler 384,60, westmuur zuidkapel 525,02. 559k driehoeken, 159 UCX.
         `docs/lookdev/kerk_vloer_v1.jpg`.
         **Deuren v1 (2026-12-01, `church_doors.py`):** twee spitse helften (`AEWDoor`) aan de binnenkant van de muur, met
         een stenen aanslag (de muur staat daar tot 4,2 cm uit het lood; gemeten). Eerste NPC-test mislukte: bij 92 graden
         stak de deur een meter de kerk in en een geblokkeerde deur probeerde het niet opnieuw (5/6 binnen, 4/6 buiten).
         Nu 170 graden, openen vanaf 4,2 m en wachten als er iemand in de weg staat. `AEWDoor` heeft daarvoor
         `TriggerDepth` (170), `TriggerExtraWidth` (40) en `bRetryWhenBlocked` (uit); met die standaardwaarden blijven
         andere deuren hetzelfde. Zes NPC's tegelijk in en uit, twee runs: 24/24 aangekomen, 0 vastloopmeldingen, deuren
         daarna dicht. Speler (linkerhelft): dichte deur houdt tegen, E opent en sluit, opslaan/laden herstelt de stand,
         erdoor lopen werkt. Tekens op de zerken zijn nu donker en goed te zien, zerken minder blauw.
         `docs/lookdev/kerk_deuren_v1.jpg`.
         **Nog:** klampen aan de binnenkant van de deuren zijn in het spel niet te zien (nakijken); smalle lichtkier
         tussen de helften; een NPC was bij de eerste test op een foto even kaal (oorzaak onbekend); kalk naast de vensters
         in fel strijklicht nog wat gestreept.
         **Gewone huisdeur nagetest (2026-12-01):** (5470, -7329) gaat open voor een tweede personage zonder AI, sluit
         daarna vanzelf en werkt met E; niets opgeslagen.
         **Tijdelijk in Hattem geprobeerd (2026-12-01, `ew.KerkProef nieuw|oud|weg`):** vervangt de kerk alleen tijdens het
         spelen (geen kopie van 5.566 losse bestanden nodig); 0 bestanden in Content veranderd, "weg" zet alles terug.
         Speler: E opent de linkerdeur, daarna 20/20 punten door de kerk. 1440p, helder, 12 uur, beide kerken op dezelfde
         tijdelijke manier geplaatst; buiten bij de zuiddeur: oud 60 en 56 fps, nieuw 58 en 55 fps (twee runs, omgekeerde
         volgorde); VRAM-piek hele pc: oud 5767 en 5923 MiB, nieuw 5982 en 5952 MiB. Binnen (nieuw, een run): 53 fps,
         1% laag 34, piek 6421 MiB. Boven 30 fps, nog onder het einddoel van 60. `docs/lookdev/kerk_in_hattem_proef.jpg`.
         **Vast geplaatst (2026-12-01, akkoord gebruiker):** `setup_hattem_church.py` (`--check`, `--oud` = terug). Van 5.611
         kaartbestanden is er 1 veranderd (de kerk-actor) en zijn er 2 bij gekomen (deuren). Modellen staan in
         `Era1500/Architecture`; `setup_hattem_blockout.py` gebruikt nu ook de holle kerk. Vers opgestart spel: 20/20
         punten, E opent de linkerdeur. Een meting per plek: buiten 58 fps (1% laag 51, piek 6065 MiB), binnen 60 fps (1% laag 53, piek 6167 MiB). `ew.KerkProef` vindt de oude kerk
         nu niet meer en doet in Hattem dus niets meer (later opruimen).
         **Nog te testen in Hattem:** echte kerkgangers binnen, nacht, de haperingen binnen (langste frame 58 ms, oorzaak
         onbekend), en de kerk van veraf (HLOD); NPC's op deze kaart; fps in Hattem. Exportcontrole: 2 UCX "niet convex" (12 en
         23, nog uitzoeken); veel vlakken met bijna nul oppervlak, maar de gewone kerk heeft dat ook (zandsteen 57.370
         tegen 54.864).
      3. [ ] Botsing per muur, pijler en vloer in plaats van dichte blokken; losse kerkdeuren (`AEWDoor`) en navmesh naar
             binnen. Testen: speler en NPC's in en uit, geen gaten in muren of vloer.
      4. [x] Inrichting (Blender-generator): minstens hoofdaltaar, doopvont en kaarsen; de rest volgens stap 1.
         **v1 gemaakt, geëxporteerd en geïmporteerd (2026-12-01); eerst op de testkaart, daarna in Hattem:** `church_furniture.py` (eigen ontwerpen ❓): hoofdaltaar
         op een trede, zijaltaar, doopvont met water, kandelaar en staande kandelaar; `docs/lookdev/kerk_inrichting_v1.jpg`.
         Zelfcontrole: vloer, maat, botsvormen, vlamhoogte, materialen en dubbele vlakken (vond de zwarte hoekjes van de
         altaarpanelen: 44 per altaar, nu 0). Geen koorhek (alleen bekend van na 1535) en geen verhaalhints.
         **Testkaart (`setup_church_furniture.py`, 23 actors):** voorafcontrole goed (vloer, botsing, deur, plekken van kerkgangers).
         Speler liep 26/26 punten langs doopvont, altaren (ook op de trede van 16 cm) en de zuidbank. Nacht: op twee buitenbeelden geen
         licht door muren, alleen door ramen en deur. **Opgelost:** (1) linnen en koper te donker: `MI_Linnen`
         is 0,43 tegen 0,46 voor de steen (rood, lineair) en `MI_Koper` is getint ijzer (~0,07). Nieuw en alleen voor de kerk:
         `MI_Altaarlinnen`, `MI_Kaarswas`, `MI_Messing` (`setup_church_furniture_materials.py`; originelen gelijk, SHA1). (2) Gele vlek: lamp van
         0,7 naar ~1,1 m van de muur, zwakker en minder geel. (3) Zitten werkt, ook opstaan en weglopen (E kijkt 40 graden rond de
         camera; de eerste test keek ernaast). De donkere zijkanten van het kleed zijn de binnenkant in de schaduw: de
         doeken zijn rondom dicht en wijzen naar buiten.
         **In Hattem (2026-12-01):** voorafcontrole goed (direct na het laden eerst gestopt: botsing nog niet klaar). 25 nieuwe
         bestanden (23 actors, 2 outlinermappen), 0 van de 5.612 bestaande veranderd. Het script sloeg de mappen eerst niet
         op; dat is aangepast (zelfde code los getest, nog niet met een nieuwe plaatsing). Speler 28/28 punten, zitten en weglopen
         goed; `docs/lookdev/kerk_inrichting_hattem.jpg`. Meting vanuit het koor (1440p, DoelPC): dag leeg 62 fps (1 run), vol 64 en 62;
         nacht leeg 57 (1 run), vol 56 en 56 (1% laag 48 en 44; leeg 48). VRAM-piek leeg 6549/6599, vol 6268-6337 MiB
         (hele GPU, dus ook andere programma's). Terug: `setup_church_furniture.py --hattem --weg` (nog niet getest).
         **Nog:** Plekken, voorstel ❓ (kerkcoördinaten u, v in m): hoofdaltaar (25,4; -0,1),
         zijaltaren (15,2; 7,85) en (19,3; -8,5), doopvont (-19,5; 1,2); bestaande banken (`SM_Prop_Bank`) langs de muren van de zijbeuken. Daarna looppaden,
         botsing, kaarslicht, dag/nacht, fps en VRAM zijn getest (zie hierboven). **Zondagsdienst met inrichting (1 test):** 16/17 op hun
         eigen plek, vertrek goed, aan het eind niemand stil bij de kerk; stilstaan/vast bij aankomst 6 en 2 (gelijk aan
         zb7). Weer stond iemand klem bij de deur; de oplossing werkte (`docs/lookdev/kerkgangers_met_inrichting.jpg`).
         **Verfijnen:** (a) zitten op de twee noordbanken testen; (b) schaduw van kruis en kandelaars komt van een lamp tussen
         de kaarsen in, dus net niet van de vlammen zelf; (c) `setup_church_furniture.py --hattem --weg` en opnieuw plaatsen testen
         op een kopie, of bij de volgende wijziging.
      5. [x] Licht: ramen en kaarsen, dag en nacht; fps en VRAM meten (30 fps is de ondergrens).
      **Plan blok 1.4 (2026-12-01, voorstel ❓), in deze volgorde:**
         **Stand a en b (2026-12-01):** zondagstests liepen tot nu toe op tempo 1; het spel loopt op 30 (lopen kost dan 30x zoveel spelklok).
         De eerdere "16/17 op tijd" zegt dus niets over het gewone spel: daar was de metselaar er ~11.38 (berekend uit 437 s lopen) en
         begonnen de dorpelingen in die tests al in de kerk. **Vanaf nu zondag ook op tempo 30 testen.** Gedaan:
         (1) Stratengraaf: dichtbij (< 120 m) met een omweg van meer dan 2,5x en zonder poort of brug = geen straatroute (metselaar
         ~317 m via straten voor 74 m; geldt in heel Hattem). (2) Nieuw `RouteGoal` per stop: kerkroutes eindigen buiten voor de deur en niet bij de
         straat achter de kerk. (3) Activiteit "Mis": gevoel en stilte van "Kerk", geen openbare plek (de 20 m-grens speelt niet meer).
         (4) `setup_church_mass.py`: 7.30 vertrek, pastoor 9.00-10.30 op de trede, koster blijft (alleen-zondagse markt omgezet naar kerk), huisvrouw
         en knecht niet meer om 10 uur weg. **Test zt2 (tempo 30, een run):** stad 12/12 om uiterlijk 8.57, pastoor 9.06-10.30 bij het
         altaar, 11.47 nog 4 mensen volgens schema, niemand klem bij de deur; `docs/lookdev/mis_pastoor_altaar.jpg` (zt1: 8/12 op tijd).
         **Bruggen (2026-12-01):** de bruggen laadden alleen dichtbij; met de speler bij de kerk liepen dorpelingen heen en
         weer langs de gracht (de zweefstand komt sinds het altijd geladen landschap niet meer voor). Nu altijd geladen
         (`setup_bridges_always_loaded.py`, back-up `Saved/Backup/bruggen_2026-12-01`, 6 bestanden veranderd). Dorpelingen vertrekken 4.30
         (Zandkamp) en 5.15 (Het Dorp); bij tempo 30 kost hun weg ~4,5 spelluren ❓ (speelwaarde). **Test zt4 (hele ochtend vanaf 4.20, een run):**
         16/16 in de kerk, stad uiterlijk 8.56 (behalve groenteboerin 9.16), Zandkamp 9.19 en 9.32, keuterboer 9.42, pastoor pas 9.37 bij het
         altaar (3x stil onderweg). **Nog:** dorpelingen ~15 min eerder; pastoor eerder naar het altaar (of uitzoeken waarom hij
         stilstond). **Test zt5 (dorpelingen 4.15/4.45, pastoor 8.30):** iedereen voor 9.15 in de kerk (laatste keuterboer 9.13, pastoor 9.07
         bij het altaar, metselaar 9.01). Zandkamp vertrok vóór het begin van de test (4.20) en werd bij het laden al in de kerk gezet;
         zt4 liet hun wandeling wel zien (4,5 u). Pastoor stond nog 3x stil; smidsknecht stond die nacht 44x stil (los van de kerk, nakijken); fps/VRAM met bruggen; tweede run.
         **Oud:** (i) drie dorpelingen komen niet door de Dorppoort; hun reistijden passen bij de buitenste brug (`setup_outer_bridge_via.py`),
         ze halen dorp_out en lopen daarna terug langs de gracht. (ii) Zij lopen 555-732 m hemelsbreed (3,5 tot ruim 4 spelluren): aparte
         oplossing nodig. (iii) Tweede run met dezelfde instellingen. (iv) Korte-routeregel en RouteGoal ook op een gewone dag testen.
         a. [ ] **Tijd:** pastoor ging om 8.30 naar huis terwijl de meeste kerkgangers (zondag) van 8 tot 11 blijven. Eén gedeeld misschema: aankomen,
            mis, zacht praten, vertrekken. De metselaar vertrekt eerder (hij komt nu te laat).
         b. [ ] **Pastoor bij het altaar** (u ~24,6, v -0,1; op de trede van 16 cm, kijkt naar het oosten). Dat is meer dan 20 m van de achterste kerkgangers: dan ziet
            `BuildOptions` een tweede openbare kerk en kan iemand in vrije tijd naar het altaar lopen. Daarom een eigen activiteit
            (bijv. "Mis") die **niet** in de openbare lijst staat. Eerst uitzoeken wat gevoelens, opslaan en gesprekken daarmee doen.
         c. [x] **Knielen bij de elevatie (2026-12-01):** Kimodo (kniel_neer/lus/op, 3 varianten; gekozen op meting:
            neer_00, lus_00 (heup 43-44 cm, 2 cm beweging), op_02). `MaybeKneel`/`PlayKneel`: om 10.00 (`ew.KneelHour`) knielt
            wie bij "Mis" is, 0,1-2,5 s na elkaar, niet de pastoor. Test: 15 knielden en stonden weer op
            (`docs/lookdev/mis_knielen.jpg`). Verfijnen: handen voor het gezicht in plaats van gevouwen voor de borst; opstaan iets
            schokkerig; zonder klokgeluid nog geen aanleiding (stap d).
            (oud plan:) **Knielen bij de elevatie:** er is geen rustige knielanimatie (alleen twee magische). Eigen korte animatie maken
            (omlaag, blijven, omhoog) en eerst op één NPC testen; niet iedereen precies tegelijk.
         d. [x] **Klok (2026-12-01):** eigen berekend geluid (`Tools/Audio/gen_kerkklok.py`: klokdeeltonen hum/prime/tierce/
            quint/nominaal met zweving, prime 196 Hz; import `setup_church_bell.py`). `UEWChurchBellSubsystem` hangt de klok in
            de toren (via SM_Kerk_Hattem_Hol, ~20 m hoog, hoorbaar tot ~1,5 km): zondag 9.00 luiden (40 slagen), 10.00 drie
            slagen bij de elevatie (samen met het knielen), elke dag 6/12/18 uur angelus (3x3) ❓ kenners. Geen inhalen bij
            een tijdsprong. Test `kl1` (zondag, tempo 30): beide zondagsreeksen in het log, toren gevonden, 15 knielden.
            **Niet beluisterd** (Claude kan niet horen): gebruiker luistert naar `Art/Export/Audio/SW_Kerkklok.wav` of
            `ew.Klok luiden` in het spel. Verfijnen: Jasper aan het touw tijdens het luiden.
            (oud:) **Klok:** geen klokgeluid gevonden. Zelf een geluid maken (geen opname van een bestaande kerk) ❓. Bestaand geluid nagaan.
         e. [~] **2026-12-02:** Jasper is nu Taro (man; `setup_npc_look.py --npc Koster --look Taro`, back-up
            `Saved/Backup/npcs_2026-12-02_voor_koster_uiterlijk`, 1 kaartbestand veranderd; `docs/lookdev/koster_jasper_taro.jpg`;
            hij stond in de kerk met zijn gezicht naar de koormuur: **opgelost** met `setup_koster_spot.py`: zijn 3 kerkstops
            (6.0, zondag 10.0, 11.0) staan nu voor zijn eigen tafel en hij kijkt naar het schrift; back-up
            `Saved/Backup/npcs_2026-12-02_voor_kosterplek`, 1 bestand veranderd; `docs/lookdev/koster_bij_tafel.jpg`.
            Gezien: een grassprietje steekt door de kerkvloer bij de westmuur (verfijnen). Kledingvoorstel in
            `docs/design/personages/KLEDING_KERK_VOORSTEL.md`, vraag V7 in `vragen/VRAGEN.md`: **wacht op de gebruiker**.
            (oud:) **Jasper en kleding:** Jasper heeft nu het uiterlijk van Ada. Mannelijk model en kleding voor koster en pastoor. Kleding
            volgens het onderzoek, ontwerp eerst laten zien. Nieuw MetaHuman-werk kost veel tijd en VRAM: eerst kijken wat kan.
         f. [x] **Slottest (2026-12-02):** twee zondagen vanaf 4.35 op tempo 30 (zs1, zs2): om 9.18 16 en 15 kerkgangers
            binnen, pastoor 9.07 bij het altaar, klok om 9.00 in beide; geen crashes. De runs stoppen rond 9.50, dus knielen
            en elevatieklok zaten er niet in (wel getest in kn1/kl1). Koor, dag/nacht: **63 / 56 fps** (1% low 56 / 48),
            VRAM-piek **5,1 GB** (`docs/perf/2026-12-02_0140*`, `_0142*`). Smidsknecht stond 44 en 46 keer stil (smid
            33/12). **Oorzaak:** smidse (006379) en herberg (006383) hebben geen binnenkant/NavLink; de thuisplek lag in de
            dichte mesh en de padzoeker koos een punt binnen bij de buren (006375, achter Deur0). **Opgelost** met
            `setup_home_front.py` (Thuis/Eten/Slapen 1 m voor de voorgevel; smid, knecht, waard, meid) en dezelfde regel
            in `setup_npcs.py`. Test zs3: alle NPC's stil **35** / vast **8** (was 96-131 / 31-41), smidsknecht 0; 16 in de
            kerk. (Geen reservekopie vooraf gemaakt: alleen stops van 4 NPC's, controle dat andere stops gelijk bleven.)
            **Zacht praten (2026-12-02):** `EWChurchChatTime` in `EWFeelingsComponent::MaybeChat`: bij "Mis" voor 9.25,
            zondag bij "Kerk" 10.5-11.75; daar alleen eigen kerkzinnen (`ctx_kerk`, `antwoord_kerk` in EWZinnenBank.json,
            12 + 7, met de hand geschreven), ondertitel pas binnen 6 m met "(zacht)". Test zp1 (tempo 30): 11 kerkpraatjes,
            allemaal voor 9.25 (laatste 9.23), geen tijdens de mis. zp2: na de mis gaan de meesten naar huis; alleen
            koster en koopman praatten nog. Verfijnen: antwoord past soms niet ("Hebt gij de kaarsen gezien?" / "Dat zeg
            ik ook."); smid en knecht werken op zondag. **Nog te doen:** zondagstest twee runs, dag/nacht, fps en VRAM.
            (oud:) **Zacht praten** voor en na de mis, niet erin. Daarna zondagstest (twee runs), dag/nacht, fps en VRAM.
         Geen nagemaakte sacramentele teksten; terugdraaien uit tijdens de mis (`KERK_HINTS.md`, ❓). Profielen:
         `docs/design/personages/JASPER_EN_DE_PASTOOR.md` (voorstel). a-d kunnen zonder de profielen; e wacht op akkoord.
      6. [x] *(2026-12-02, zie 1.4 a-f)* NPC's: eigen plekken binnen met looppaden, priester bij het altaar, mis op zondag; zacht praten voor en na
             de dienst (nu slaat het praatjes-systeem de kerk over). Druk aankomen en vertrekken minstens twee keer
             meten. Daarna vervallen de plekken op het kerkhof.
      7. [~] **Stap 1 (2026-12-02): schrift van de koster.** Eigen tafel en open schrift (`church_furniture.py`:
             SM_Kerk_Kostertafel, SM_Kerk_Schrift; MI_Leer en MI_Papier in `setup_church_furniture_materials.py`),
             geplaatst met `setup_church_koster.py` (eigen tag, zuidwesthoek bij de toren, u -21,0 v -5,4; 2 nieuwe
             kaartbestanden, verder niets veranderd). Te lezen (AEWReadable, tekst `Schrift_Koster` in EWGesprekken.json):
             hints 1 (touw: "als niemand te vroeg loslaat"), 2 ("Kaarseindjes voor de lantaarn: 41"), aanloop naar 3 (lek
             onder de toren) en 4 (streep bij de pijler), plus een gewone regel over het brevier van heer Ambrosius. Hint 5
             hoort bij ZQ12 en staat er nog niet in. Getest: `docs/lookdev/kerk_schrift_koster.jpg` (leespaneel werkt).
             Houtnerf tafelblad: **opgelost 2026-12-02** (model met de lange kant langs X, 90 graden gedraaid geplaatst; nerf
             loopt nu in de lengte; tweede keer plaatsen nodig: de eerste botsingstest na het laden faalt soms). Leren band: **opgelost 2026-12-02** (rand
             14 mm en band 6 mm dik; van opzij nu een bruine rand om het papier).
             **Toren (2026-12-02, bekeken):** de begane grond van de toren is van binnen niet af: geen plafond, de muren zijn
             van binnen boven ~4 m niet zichtbaar (je ziet de tufblokken van buiten zweven) en de toren is één dichte
             botsdoos; de westdeur is een vaste deur, en naar het schip toe zit een dichte muur. Een speler komt er dus niet
             in en ziet dit niet (`docs/lookdev/kerktoren_binnen_open.jpg`: links vrije camera binnen, rechts de dichte
             westdeur). **Gevolg:** geen zichtbaar klokkentouw; hint 1 staat alleen in het schrift. Als de toren later
             open moet (Jasper aan het touw, de trap): eerst een plafond, binnenmuren en een eigen botsing in `hattem_church.py`.
             **Volgende:** hint 3 (emmer met druppel) en het effect van hint 6 hangen af van het verhaal (`Verhaal.HQ`-feiten,
             blok 4): nu nog niet zichtbaar te maken. Hint 4 (zonnestreep): eerst meten waar de middagzon in het schip valt.
             Subtiele hints over tijd terugdraaien en het verhaal (wens gebruiker 2026-12-01): voorstel in
             `docs/design/verhaal/KERK_HINTS.md`. Alleen in gewone dingen (touw, druppel, zonnestreep, stof, schrift van de
             koster), niet in het geloof of de mis; geen voorspelling en nooit nodig om verder te komen.
- [x] **M** *(2026-12-01, blok 1.2 klaar)* **Kerkgangers binnen** (`setup_church_inside.py`; het oude script draait alleen nog
      met `--toch-buiten`). Zeven zondagstests, steeds 17 kerkgangers (22 NPC's hebben een kerkplek, niet iedereen komt om 8 uur):
      in elke test 16 van de 17 op hun eigen plek toen gemeten werd (metselaar later), minstens 1,8 m uit elkaar. **Eerlijke telling** (alleen
      kerkgangers, eerste 290 s): stilstaan 6-9x binnen tegen 23-24x op het kerkhof; echt vastlopen 2-3x tegen 4x.
      De eerdere "27 en 29" zijn stilstaanregels en tellen anders; niet vergelijken met "echt vast". Vertrek is buiten nooit gemeten.
      **Gevonden en opgelost:** (1) wie bij het laden al op zijn plek begint, zweefde 3-9 cm (`SnapToFloor`, overal in Hattem).
      (2) Een NPC kon klem staan tussen het opengaande kerkdeurblad en de muur: blad en NPC wachtten op elkaar (gemeten bij
      99-112 van 170 graden). Na 2 s mogen die NPC en het blad nu door elkaar, tot hij het deurgebied uit is; dat geldt niet voor de speler
      (alleen deuren met `bRetryWhenBlocked`). Testopdracht: `ew.DeurKlem x y z`. Eindcode: klemtest goed (1 melding, 4 s later
      weg), zondag 2x goed; in een daarvan stond iemand vanzelf klem, en ook die was 4 s later weg. In vier zondagstests met
      een versie van de deuroplossing stond aan het eind niemand stil bij de kerk; de eindversie zelf is twee keer getest.
- [ ] **S** *(2026-12-01, blok 1.2)* Verfijnen: wie de kerk in zijn vrije tijd kiest, kan nog op iemands plek komen; kijken of NPC's
      minder dicht langs het deurblad kunnen lopen (dan is de noodoplossing zelden nodig); speler met de nieuwe deurcode
      apart natesten (deur blokkeert en E).
- [x] **M** *(2026-12-01; vervangen door "Kerkgangers binnen")* **Oude stand:** `setup_church_spots.py` verdeelt op
      aankomst (wie het eerst komt staat het verst van de poort). Zondag, 2 runs: 17/17 aangekomen, 27 en 29
      vastloopregels (was 43, een run; een herhaling van de vorige verdeling stopte door een crash in de renderer,
      oorzaak onbekend) en Eierboerin 18 -> 1x vast. Nog: 3-4 mensen per run 4-6 m van hun plek. Niet verder
      schuiven, want de kerk van binnen vervangt dit.
      Eerder: Druk aankomen op zondag: Eierboerin bereikt haar plek niet (7 m te gaan; nieuw) en anderen
      blokkeren elkaar (ook al in de oude situatie). Vier paren staan op 70 cm in plaats van 165, dus niet iedereen staat
      op zijn eigen plek. Ideeën ❓: meer ruimte of looppaden tussen de plekken, plekken verder van de ingang voor wie het
      eerst komt, of kerkgangers iets na elkaar laten vertrekken. Ook testen: vertrek na de dienst, en wie de kerk in
      zijn vrije tijd kiest (krijgt de plek van een ander). Elke variant minstens twee keer meten.
- [x] **S** *(2026-12-01, slagboom)* Open slagboom bij de Dorppoort nagekeken: **geen fout**. Recht van boven
      (`docs/lookdev/slagboom_open_van_boven.jpg`) ligt hij naast het karrenspoor (punt ~0,5 m ernaast); op een schuine
      foto leek de balk, die 1,15 m boven de grond hangt, over de weg te liggen. Hoenwaard en Dijkpoort ook goed.
- [ ] **S** *(2026-11-27, kopen)* Kopen zichtbaar maken: gekochte waar even in de hand (UEWHeldPropComponent) en de
      voorraad op de kraam die slinkt; kramers met meer dan één waar (keuzemenu met Praten erbij).
      *(Waar in de hand klaar 2026-11-28: na het kopen 4 s de WorldMesh van het voorwerp in de linkerhand
      (UEWHeldPropComponent, EWShopComponent::BuyFor); `docs/lookdev/gekocht_brood_in_hand.jpg`. Nog: slinkende
      voorraad op de kraam, keuzemenu.)*
- [ ] **S** *(2026-11-27, geld)* Geld verdienen/vinden (startbeurs 10 stuivers is nu de enige bron); duiten (1/8 stuiver)
      voor de tol. *(`ew.Geld -n` klaar 2026-11-27: tol zonder geld getest -> weigering + de wacht houdt je tegen.)*
- [ ] **S** *(2026-11-27, bus)* Kruit en kogels uit de bolwerkkelder nodig maken; laadanimatie; inslag/plons van de
      kogel; NPC-roep alleen als ze de knal konden horen.
      *(Munitie klaar 2026-11-28: laden kost 1 DA_Item_Kogel + 1 DA_Item_Kruit (SM_Prop_Kogel/Kruitzak, props_1535.py,
      setup_market_items.py); zonder: "Om te laden heb je een kogel en een zak kruit nodig..."; 4+4 als AEWPickup in de
      kelder van het Dijkpoort-bolwerk, 3+3 bij de bus van het Nieuwstadbolwerk (setup_cannons.py `munitie`). Getest:
      vuur -> laden geweigerd -> oprapen -> laden (kruit 4 -> 3) -> vuur. Nog: stapels in de kelder nafotograferen,
      laadanimatie, inslag.)*
- [ ] **S** *(2026-11-28, kasteel)* Zinnen voor de Drost in de zinnenbank (nu _algemeen) en een gespreksprofiel; het
      kasteel van binnen (zaal, wachtlokaal) zodat het kasteelvolk er kan slapen en eten.
      *(Zinnen klaar 2026-11-28: 33 drost-zinnen (pacht, schepenen, brieven uit Arnhem, wederdopers); in het spel: "Is de
      pacht van dit kwartaal al betaald?". Knecht_Hertog gebruikt de knechtzinnen, Poortwachter_Kasteel die van de
      poortwachter. Nog: gespreksprofiel, kasteel van binnen.)*
- [ ] **S** *(2026-11-28, handen)* Vingers per beweging: grijpen (hamer, bezem, kroes) vraagt een vuist, praten een open
      hand; nu overal dezelfde ontspannen kromming. ~~Ada van voren nakijken~~ (2026-11-28: Groenteboerin, rechterhand
      ontspannen gekromd, `docs/lookdev/handen_ada_voor.jpg`). Oude map `Saved/Kimodo/gebaar_zucht_v1` opruimen.
- [ ] **S** *(2026-11-28, weergang)* De treden bij de Molentoren-hoeken zijn engine-kubussen: vervangen door een echt
      hellend hoekstuk of treden in de muurgenerator (zelfde zandsteen als de dekplaten, afgesleten randen).
- [ ] **S** *(2026-11-27, deuren)* Het deurtje van het houtschuurtje bij het waakhuis en de tussendeuren binnen als AEWDoor;
      hijsdeuren op de verdieping.
      *(2026-11-28: het H-punt "Deuren open en dicht" is afgevinkt - alle deuren uit de feedback werken; tussendeuren
      (huizen hebben nog geen binnenwanden) en hijsdeuren (niet bereikbaar) blijven hier staan.)*
      *(Schuurdeurtje klaar 2026-11-28: opening in de kopse wand, los blad SM_Poort_Schuurdeurtje, bij alle 3 waakhuizen
      een AEWDoor (setup_hattem_gates.py `schuurdeurtjes`); dicht/open getest (`docs/lookdev/schuurdeurtje_dicht_open.jpg`).
      Scharnier staat aan de buitenkant (niet de huiskant zoals gepland) - oogt goed, zo gelaten.)*
- [x] **S** *(2026-11-27, trappen hof)* Trappen in het Dijkpoort-hof 1,1 m breed maken zodat de leuning kan botsen;
      loop E2 (naar 6,7) met een echte speler nalopen.
      *(1,1 m klaar 2026-11-28: STAIR_W 0,9 -> 1,1 (past nog, controles in stair_plan slagen); leuningen botsen nu op
      NW-A, NW-B en E2; op E1 niet (de muurboogpijlers steken de trap in: met botsende leuning klem na 1,7 m). Looptests:
      E1 6,0 m tot het bordes op 4,5, NW-A 5,4 m. `docs/lookdev/voorpoort_trappen_11m.jpg`. Nog: E2 nalopen.)*
      *(E2 klaar 2026-11-28: vanaf het bordes in de oosthoek (5743, -12479) richting 177: in 1,3 s 6,6 m en 1,7 m omhoog;
      in 4 s over het bovenbordes en de poortmuur door tot de NW-trap, nergens tegengehouden. `docs/lookdev/hof_trap_e2.jpg`.)*
- [ ] **S** *(2026-11-27, smid)* Rekwisiet per werklus (pook bij vuur oprakelen, tang bij afkoelen), echte haard +
      blaasbalg in de smidse, vonken bij hameren.
      *(Rekwisiet per lus klaar 2026-11-28: `FEWRoutineStop::AltProps` (zelfde index als AltAnimations), SM_Prop_Pook en
      SM_Prop_Smidstang (props_1535.py), setup_npcs.py `SMID_ALT_PROPS`; gevolgd: blaasbalg lege handen, afkoelen tang,
      hameren weer hamer (`docs/lookdev/smid_rekwisiet_per_lus.jpg`). De tang staat rechtop i.p.v. naar de bak (offset per
      rekwisiet). Nog: haard + blaasbalg in de smidse, vonken.)*
- [x] **S** *(2026-11-27, haard)* Stoofpot in de ketel zichtbaar lager naarmate er gegeten wordt; Cold/Hunger van de
      speler laten oplopen (kou buiten, honger in de tijd) zodat warmen/eten iets doet.
      *(v1 klaar 2026-11-28: EWPlayerNeeds.cpp. Honger 0 -> 100 in 16 speluren; kou buiten 's nachts (+8/u) en in de
      regen (+30/u), binnen -15/u, binnen 3 m van EW_Warmte -60/u; boven 60 herstelt het uithoudingsvermogen trager (tot
      de helft); boven 70 een gedachte als ondertitel (max. eens per 90 s). `ew.Needs [honger kou]`, `ew.NeedsRate`.
      Getest: nacht + regen buiten 65/0 -> 69/9, bij de haard kou 0, gedachte bij 72, pot -> 32. ❓ Afstemmen: tempo,
      gevolgen (ziek worden? alleen trager?), en een zichtbare aanwijzing (HUD/rillen).)*
      *(Stoofpot lager klaar 2026-11-28: AEWHearth legt een schijf stoofpot (engine-cilinder, MI_Leem) in de ketel die
      van 70 naar 58 cm zakt per portie en bij leeg verdwijnt; ketel kreeg een bodem (props_1535.py). `ew.Haard kijk` =
      camera boven de ketel. Vol/half/leeg: `docs/lookdev/stoofpot_vol_half_leeg.jpg` (bij vol stak de schijf een paar mm
      door de 12-hoek -> 1,2 cm smaller; nagekeken: sluit nu binnen de ketel).)*
- [ ] **S** *(2026-11-27, praten)* Mond: echte visemen uit de tekst en het kaakbot (gezichts-AnimBP), ook op LOD1; meer
      zinnen per profiel en zinnen die afhangen van tijd/weer/feiten.
- [ ] **S** *(2026-11-27, belichting)* Oogaanpassing binnen/buiten nameten met de speler (niet met ew.Cam): na 3, 7 en
      15 s; nacht binnen met de haard.
      *(Nagemeten 2026-11-28, huis bij (6159,-7417), 10 uur: in 4 van 6 runs bijna zwart (4-10, ook met EV -5 en met
      Lumen-schermsporen uit), in 2 runs normaal (96-104, met de tafel in beeld). In de zwarte runs vult een egaal zwart
      vlak de rechterhelft = de volgcamera tegen de speler/een balk geduwd; de belichting stelt zich daarop in. Dus: niet
      de belichting maar de camera binnen (zie "binnen botst de derde-persoonscamera tegen balken" bij (10/11)) ->
      dat punt eerst. Wel toegevoegd: Lumen Skylight Leaking 0,05 warm getint (`ew.SkyLeak`, 96 -> 104;
      `docs/lookdev/binnen_skyleak_ab.jpg`). Andere huis (6931,-7861) 88-97, straat 46, 's nachts bij de haard 109.)*
      *(Camera binnen 2026-11-28: UEWCameraRigComponent herkent binnen (dak binnen 6 m) -> arm 2,0 m i.p.v. 3,2 en
      schouder 30 i.p.v. 60 cm; komt de camera binnen 55 cm van het hoofd, dan wordt de speler verborgen. Zelfde
      inloop 3x: 103-104 (was 4 van 6 zwart); `docs/lookdev/camera_binnen_v1.jpg`. ❓ Speler dan liever doorzichtig
      (dither) dan weg; zijn schaduw verdwijnt nu ook even.)*
- [ ] **S** *(2026-11-26, ochtendtest routes)* Vaste vastlopers, ook zonder eigen routes: tolgaarder start op 7 m hoogte
      (geen navmesh, 70x "geen pad"), poortwachter Hoenwaard vindt geen pad naar zijn wachtplek (5339,-12342), koster
      blijft 35 m voor de kerk stilstaan, weduwe komt haar huis niet uit voor Kopen ("staat stil tijdens het lopen").
      *(Deels opgelost 2026-11-26: staat een NPC na 4 mislukte padverzoeken niet op de navmesh terwijl die er vlakbij wel
      is, dan naar het dichtstbijzijnde beloopbare punt (TeleportTo zonder check). Tolgaarder en poortwachter lopen nu
      (tolgaarder via zijn eigen route naar de tol). Weduwe: na het opstaan stond ze nog in de bedstee -> UEWSitComponent
      zet na het opstaan uit een bed (tag Bed_) naar de aanloopplek; ze loopt nu om 9 uur naar de kraam. Nog: koster bij
      de kerk.)*
      *(Noodgreep 2026-11-26: drie keer vast binnen 1,5 m en buiten beeld -> 2,5 m verder op de navmesh richting het doel.
      Ochtendtest: 29 aangekomen, 0 stil. Echte vaste plekken uit de log (`zit vast op`): kerkhof (7117,1264, bij boom
      + vlechthek), (7929,-1937), (6607,-10255), boerderij (-61766,-17329): ter plekke de oorzaak wegnemen.)*
- [ ] **S** *(2026-11-25, bedstee)* Binnenmeubilair telt niet meer mee voor de navmesh: NPC's kunnen door tafels lopen.
      Beter: inrichting (hattem_houses.py interior_dress) met een vrij looppad van deur naar bedstee, dan weer aanzetten.
- [ ] **S** *(2026-11-25, bedstee)* Buiten-beeld-verplaatsen is een noodgreep: navmesh-eilanden (binnenplaats koster
      006430) opsporen met ew.NavCheck over alle huizen en de oorzaak (hoe kwam hij erop?) wegnemen.
- [x] **S** *(2026-11-26, bedstee)* Lighouding: ze ligt nu op de matras (`docs/lookdev/bedstee_liggen_v2.jpg`), maar
      opgerold tegen de achterwand en met het hoofd aan de kant zonder kussen. Kussen-kant kiezen (BED_YAW 180 + teken
      SLAAP_TERUG omdraaien), SLAAP_TERUG/SLAAP_OP fijnstellen, een rustiger slaapclip (rug/zij, niet opgerold).
      *(Verfijnronde 2026-11-26: gemeten in de clip: lichaam langs de kijkrichting (hoofd +46 cm, voeten -60..-77 cm) ->
      BED_YAW -90, SLAAP_TERUG 0: langs de bedstee, hoofd op het kussen (`docs/lookdev/bedstee_liggen_v3.jpg`). Nog
      open: een rustiger slaapclip (minder opgerold), iets lager op de matras.)*
- [x] **M** *(2026-11-26, Kimodo)* Alle Kimodo-clips opnieuw door bvh_to_fbx.py + setup_kimodo_retarget.py --force:
      vóór de T-pose-fix was beeld 0 de referentiehouding, dus bukken/knielen op beeld 0 kwam rechtop uit de retarget
      (schoffelen_02L hoofd 152 cm, het origineel 92 cm). Werk-lussen opnieuw beoordelen.
      *(Gedaan voor de gebruikte lussen zagen/schoffelen/mortel_02L + kimodo_grip: hoofd nu 141-144 / 96-116 / 106-122 cm,
      `docs/lookdev/zagen_tpose_fix.jpg`. Nog: metselaar en tuinvrouw in beeld beoordelen (greep/steel bij het bukken).)*
- [ ] **S** *(2026-11-26, bedstee)* Gaan liggen speelt nu eerst de stoel-zitanimatie; instap-overgang (MotionBricks of
      Kimodo bedstee_in) en opstaan uit bed.
Na elk afgerond punt: 1-3 verbeterpunten hierheen, met datum, onderdeel en prioriteit (**H**oog / **M**idden / **L**aag).
Een **verfijnronde** na elke 3-4 afgeronde roadmappunten (H eerst), of meteen bij iets dat echt stoort. Afgevinkte
punten krijgen een korte notitie. Teller sinds de laatste ronde: **1** (verfijnronde 7 op 2026-11-25: H-punt herberglicht deels, wacht op de nachtkeuze) (verfijnronde 1 op 2026-11-23: alle H-punten, plus 3 M/L-punten; verfijnronde 2 op 2026-11-24: het H-punt, 1 L-punt, 2 punten nagekeken; verfijnronde 3 op 2026-11-24: 3 M-punten (gouden uur, plas, nacht Dijkpoort); verfijnronde 4 op 2026-11-25: 2 M-punten (kramers afwisselen, keien-zijkanten); verfijnronde 5 op 2026-11-25: 3 M-punten (wisselkosten gemeten, graan, omgevallen kom); verfijnronde 6 op 2026-11-25: 2 M-punten (schaapskooi-grond, poortdoorgangen droog)).
- [x] **M** *(2026-11-25, gevoelens)* Speltests met tempo 120 (1 speluur = 30 s) zijn scheef: lopen kost dan 1-2 speluren
      en "onderweg" telt als geen activiteit (12-19 van 35 NPC's onderweg). Een snelle-simulatiecommando (`ew.NPCFeelSim
      <uren>`) dat de gevoelens met het dagritme doorrekent zonder te lopen, om stap 3-5 te tunen.
      *(2026-11-25, meteen gedaan (nodig voor stap 3): `ew.NPCFeelSim <uren> [naam|*] [log elke uren] [keep]`. Liet zien dat
      kramers en de koster dagen op fullness 0 bleven (geen eetstop) -> tussendoor eten in eetvakken (ontbijt 6-9, middag
      11,5-13,5, avond 17-20 ook voor wie bij marktsluiting al "slaapt"). 120 uur: gemiddelde mood 0,49-0,70 voor alle 35.)*
- [ ] **M** *(2026-11-25, gevoelens)* Warmte: buiten zakt die 's avonds naar 0 voor wachters en boeren (geen kleding,
      geen vuur onderweg). Koppelen aan kleding/vuurplekken (smidse, haard) zodra die er zijn; nu alleen binnen/buiten.
      *(2026-11-26: vuurkorf/voetstoof (warmtebron) en het seizoen: afkoelen buiten midwinter x1,6, midzomer x0,4.
      Test 600x: dag 20 25x "koud", dag 200 0x; "eenzaam" 31 -> 22 sinds de praatjes. Nog: kleding.)*
- [x] **M** *(2026-11-25, gevoelens stap 3)* `ew.NPCFeelSim` volgt alleen het vaste dagritme, niet de keuzes; de sim de
      keuze laten maken (zonder lopen: afstand als tijd) om meerdaagse effecten van de keuzes te zien (bv. iedereen naar
      dezelfde herberg na een week, dopamine-afwisseling).
      *(2026-11-25, gedaan voor stap 5: de sim kiest de beste optie (zonder afstand, met openingstijden); `vast` = zonder.)*
- [ ] **L** *(2026-11-25, gevoelens stap 3)* De kerk scoort in vrije tijd hoog door de plicht-bonus (smid koos om 19 uur de
      kerk vóór het startgeheugen). Openingstijden/getijden voor de kerk en het verschil tussen dienst (plicht) en een
      bezoek (rust) scherper maken.
      *(2026-11-26: openingstijden kerk 6-19 uur voor vrij gekozen bezoeken (vaste diensten van koster/pastoor blijven);
      test dinsdagavond 18.30-21: 0x kerk gekozen. Nog: dienst (plicht) vs. bezoek (rust).)*
- [x] **M** *(2026-11-25, gevoelens stap 4)* De zinnen bij het langslopen zijn alleen getest met `ew.NPCBark` (zonder
      afstand); een speeltest door de gebruiker langs de Markt nodig: te vaak/te weinig, past de toon bij 1535?
      *(2026-11-26 getest zonder ew.NPCBark: de speler met BugItGo 6x naar de kaasboer en weer weg (8 m <-> 2 m): de
      kaasboer zei "Mijn zoon is thuis, het is goed." (zinnenbank) en hielp de speler als kramer. Log toont nu de naam.)*
- [ ] **L** *(2026-11-25, gevoelens stap 4)* Zinnen hebben nog geen stem (alleen ondertitel) en houden geen rekening met
      tijd van de dag ("goeiendag" 's avonds) of met wie de speler is (vreemde vs bekende).
      *(2026-11-26: tijd van de dag gedaan: na zonsondergang worden korte dag-groeten "Goeienavond." / "Ook goeienavond."
      / "Avond." (Config/EWGevoelensZinnen.json "groet_avond") bij langslopen, groeten, praatjes en kramers; test 21.30:
      0 dag-groeten. Nog: stem, vreemde vs. bekende.)*
- [x] **M** *(2026-11-25, setup_npcs)* Getallen die `setup_npcs.py` op de Feelings-component van een NPC-actor zette
      (mood_base, uber_ich), stonden na opslaan weer op de standaard; de tekst (speaker_name) bleef wel. Oorzaak niet
      gevonden (vermoedelijk het opnieuw opbouwen van de componenten na het zetten van de stops). Uitzoeken: andere
      scripts kunnen ongemerkt hetzelfde verliezen. Controle: `check`-script dat de waarden na het laden van de kaart leest.
      **Klaar 2026-11-28:** persoonlijkheid komt sinds 2026-11-25 bij het laden uit de config (op naam). Controle
      `Tools/Unreal/audit_npcs.py` (verse editorsessie, kaart laden, per NPC uiterlijk/spreker/gesprek/stops/starttijden/
      rekwisieten/is_spatially_loaded teruglezen) -> `docs/audit/npcs_2026-11-28.md`: 38 NPC's, 0 problemen; de rest van wat
      setup_npcs.py zet blijft dus bewaard.
- [~] **H** *(2026-11-25, animaties groep H)* Binnen in de herberg is het 's avonds pikzwart (opname Knecht 19.30 uur):
      geen haardvuur/kaarsen/lampen binnen. Hoort bij de belichtingskeuze in STATUS; binnenlicht (haard + kaarsen met
      EWFlickerLight) is in elk geval nodig.
      *(2026-11-25, verfijnronde 7: haardvuur in de herberg (`setup_hattem_lights.py`, EWFireLight 35, bereik 9 m, zonder
      schaduw). Opname 19.30 uur (`docs/lookdev/herberg_avond.jpg`): de ramen gloeien, maar het hele beeld (ook de straat)
      is zwart: de algemene nachtbelichting is het probleem. Wacht op de keuze "hoe donker mag een nacht zijn" (STATUS);
      daarna binnen opnieuw beoordelen.)*
      *(2026-11-26: haardvuur (35, 9 m, schaduw) + kaars boven de tafel in de herberg (setup_hattem_lights.py); opname
      winteravond 19.30 `docs/lookdev/herberg_avond_licht_v1.jpg`: warm verlicht. Nieuw punt: de herberg is van binnen
      kaal (geen tafels/tap/tonnen) -> inrichting herberg.)*
- [x] **M** *(2026-11-25, animaties groep H; 2026-11-26 nagekeken met ew.CamFollow: beiden zichtbaar (dienstmeid op weg, weduwe thuis), `docs/lookdev/meid_weduwe_zichtbaar_v1.jpg`)* Dienstmeid (9.30, Werken) en Weduwe (Markt) waren niet zichtbaar op hun plek
      bij `ew.CamNPC`: uitzoeken (binnen, verborgen door ew.NPCHideTag, zweefstand?).
- [x] **H** *(2026-11-25, fakkel)* De vingers sluiten niet om de steel (open hand naast de fakkel). Grijphouding voor de
      linkerhand: vingerbotten (index/middle/ring/pinky_01-03_l, thumb) gebogen in de lichaamslaag van UEWAnimInstance
      (of een pose-asset/hand-pose uit een pakket), gewicht = vasthouden. Ook bruikbaar voor kroes, hamer, bezem bij NPC's.
      *(2026-11-25, gedaan: `UEWAnimInstance::SetHandGrip(rechts?, 0..1)` + `FEWAnimInstanceProxy::ApplyGrip`: elk kootje
      draait met zijn kinderen naar de handpalm (as = kootje x PalmDirection, dus onafhankelijk van de botassen); vasthouden
      rechtop (`bHandHoldUpright`) draait de pols tot pink -> wijsvinger omhoog wijst; fakkel 2,5 cm vóór de palm.
      Opname `docs/lookdev/fakkel_grip_v2.jpg`: van voren overtuigend; close-up van de handrug nog niet helemaal dicht.
      Nog niet gebruikt voor NPC-rekwisieten (kroes, hamer): bij "Werklus per werk-activiteit".)*
- [x] **M** *(2026-11-25, fakkel)* Arm te gestrekt naar voren ("aanbieden"): HandTarget dichter bij het lichaam en de
      elleboog meer naar buiten/omlaag; vergelijken met referentiefoto's/schilderijen van iemand met een fakkel.
      **Klaar 2026-11-28:** EWTorchComponent HandTarget (38, -26, 15) -> (20, -36, 8): fakkel opzij naast het lichaam,
      elleboog omlaag, vlam naast het hoofd i.p.v. ervoor. Voor/na zelfde camera: `docs/lookdev/fakkel_arm_voor_na.jpg`.
- [x] **M** *(2026-11-25, fakkel)* Lichtsterkte nameten: de nachtopname v1 lijkt minder warm verlicht dan v0; vaste
      camera, zelfde plek, `ew.Torch` aan/uit, gemiddelde helderheid van de grond meten (fotorealistisch: echte fakkel
      ~100 lm).
      **Nagemeten 2026-11-28:** Markt 21.30 uur, vaste camera 5 m schuin boven de speler, grond rond de speler (midden-onder
      van het beeld): fakkel aan RGB (115, 75, 55) = warm oranje, uit (9, 9, 9). Warm genoeg, geen aanpassing nodig
      (LightIntensity 30, kleur ~2100 K). `docs/lookdev/fakkel_licht_aan_uit.jpg`.
- [x] **M** *(2026-11-25, huizen binnen)* Testcamera's op "de voorkant" (yaw_deg + front) stonden bij 2 van 3 huizen voor
      een gevel zonder deur: hattem_houses.py draait sommige huizen (c.flip, bereikbare achterkant). Voor opnames de echte
      deurplek uit huizen_kit.json/c.doors_g halen (bv. een `ew.CamHouse <id>`-commando dat naar de deur kijkt).
      **Klaar 2026-11-28:** `ew.CamHouse <id> [afstand] [fov]` (EWTestCommands.cpp): zoekt HuisKit_<id>, het eerste
      *Deur*_Blad, zet de camera 4 m buiten de deur (blad-X = straatkant) op 1,6 m en roept ew.Cam aan. Getest op 006502,
      005790, 005816: alle drie de voordeur in beeld (`docs/lookdev/camhouse_deuren.jpg`). Huizen zonder bouwsetdeur
      (smidse 006379) geven een melding.
- [ ] **L** *(2026-11-25, opnames)* Eén crash van de engine (RenderTargetPool RefCount, RenderCore) bij HighResShot direct na
      een camerawissel; met `shot` en meer tijd ertussen niet opnieuw. Bij herhaling: tijd tussen ew.Cam en HighResShot
      vergroten of `shot` gebruiken.
- [ ] **L** *(2026-11-25, gevoelens)* `ew.NPCFeel` toont NPC-namen via het actorlabel (alleen met de editor-binaries);
      in een gepackte build een eigen naam-eigenschap (bv. uit setup_npcs.py) gebruiken.
- [x] **H** *(2026-11-23, werf)* Ook een losse schop (Prop_Schop) op de werf terwijl de metselaar er een vasthoudt: samen
      met de zaag hieronder oplossen (gereedschap dat een NPC vasthoudt niet ook los neerleggen, of alleen buiten werktijd).
      *(2026-11-23, verfijnronde: losse schop uit LAYOUT['werf'] in setup_hattem_erven.py.)*
- [x] **M** *(2026-11-23, mortel)* De metselaar schept naast de mortelbak, niet erin (staat 1 m van het midden, de beweging
      reikt maar ~60 cm): plek dichter bij de bak of de bak op zijn reikwijdte; het blad in de mortel laten zakken.
      *(2026-11-23, verfijnronde: plek aan de lange kant 0,75 m van het midden, mortelbak telt niet mee voor de navmesh, en stoppen zonder capsule-overlap (zie hieronder): staat nu 14 cm van zijn plek, vlak bij de bak. De beweging zelf schept nog niet in de bak: nieuw punt hieronder.)*
- [ ] **M** *(2026-11-23, Kimodo-keten)* Varianten kiezen ging met losse metingen (handafstand, ritme, hoogte): die in
      `preview_motion.py` zetten (getallen onder de strip), zodat kiezen één blik is.
- [x] **L** *(2026-11-23, schoffelen)* De tuinvrouw stopt 52 cm van haar plek (navmesh rond de bedden), zelfde als bij de
      Markt; samen oplossen.
      *(2026-11-23, verfijnronde: oorzaak was `MoveToLocation(..., bStopOnOverlap = true)`: de capsulestraal (~34 cm) telde op bij de aankomststraal van 20 cm. Voor precieze plekken nu zonder overlap-stop (EWDailyRoutineComponent.cpp).)*
- [x] **H** *(2026-11-23, zagen)* Er ligt nog een zaag op de zaagbok (SM_Erf_Zaagbok) terwijl de timmerman er een vasthoudt:
      de zaag uit de zaagbok halen, of hem alleen tonen als niemand zaagt.
      *(2026-11-23, verfijnronde: zaag uit SM_Erf_Zaagbok (erf_1535.py); in het spel bekeken.)*
- [x] **H** *(2026-11-23, zagen; geldt ook voor schoffelen en mortel)* De animatie is 8 s en geen naadloze lus: zoek in `AS_KM_zagen_02` twee gelijke houdingen
      (rond een slag) en knip/overvloei daar (algemeen in de Kimodo-keten, voor alle werklussen).
      *(2026-11-23, verfijnronde: `Tools/Animation/make_loop.py` zoekt de twee best passende houdingen (ook 2 beelden ervoor/erna) en laat 0,33 s overvloeien: zagen 4,3 s, schoffelen 3,6 s, mortel 5,2 s; verschil op het knippunt 1,0-1,4 graden, naad 0,02-0,03 graden. AS_KM_*_02L in setup_npcs.py.)*
- [ ] **M** *(2026-11-23, zagen)* Er ligt geen plank: hij zaagt in de balk zelf (blad zakt een paar cm in het hout). Een
      plank op de zaagbok die over het eind steekt, en de zaagsnede daar.
- [ ] **M** *(2026-11-23, zagen)* Tempo rustig (~0,7 slagen/s; echt zagen ~1-1,5): opnieuw genereren met "quickly"/
      "fast strokes" of de lus iets versnellen; de linkerhand houdt nu niets vast (geen plank).
- [ ] **L** *(2026-11-23, Kimodo-keten)* `kimodo_make.py --all` laadt het tekstmodel per opdracht opnieuw (81 s): één keer
      laden voor alle opdrachten.
- [ ] **L** *(2026-11-23, Kimodo-keten)* Tekstcodering in 4-bit is niet vergeleken met de volle bf16-versie (kan alleen op
      de CPU met veel geheugen of op een grotere kaart): als bewegingen vaak niet bij de zin passen, dit eerst nagaan.
- [x] **M** *(2026-11-23, Markt)* Kramers spelen de hele dag één praat- of armen-over-elkaar-lus: afwisselen (meerdere
      animaties per stop of korte wissels), en ze laten reageren als er een koper voor de kraam staat.
      *(2026-11-25, verfijnronde 4: `FEWRoutineStop.AltAnimations`/`AltSeconds` + `MaybeSwitchActivityAnim` (overvloeien via
      een montage, daarna weer single node); setup_npcs.py optie "alt"/"alt_s" (kramers: de 5 verkoop-lussen, ~25 s). Gemeten:
      7 kramers, 48 wissels in ~3 min, nooit twee keer dezelfde. Reageren op een koper: nieuw punt hieronder.)*
- [x] **L** *(2026-11-23, Markt)* Kopers stoppen 50-75 cm naast hun plek (navmesh rond de tafel): plek iets verder van de
      tafel of kleinere agentstraal bij aankomst.
      *(2026-11-23, verfijnronde: zelfde oorzaak en oplossing; kramers staan nu 16-38 cm van hun plek.)*
- [x] **M** *(2026-11-23, gehuchten)* Haarsimulatie (groom, Niagara) loopt door bij NPC's op honderden meters: met de 6
      gehuchtbewoners verborgen daalt NiagaraGPUSimulation op de Markt van 1,54 naar 1,26 ms. Groom-simulatie uit
      buiten ~30 m (of bij NPC-LOD 2+). Ook gezien: de Markt-meting was vanochtend 16,0 ms GPU en nu 18,5 (andere run,
      meetruis kan tot ~7 fps zijn): A-B in één run doen om dat uit te sluiten.
      *(2026-11-23: opgelost met `ew.NPCBodyLOD` (roadmap "NPC's goedkoper"); de 18,5 ms was meetruis: een latere run gaf
      voor dezelfde basis 15,7-16,9 ms.)*
- [ ] **M** *(2026-11-23, gehuchten)* Het boerderijmodel (v1, 2.100-3.400 driehoeken) is veel eenvoudiger dan de huizen in de
      stad (geen fotoscans op leem/riet van dichtbij, strak strodak, keien als grijze strook): boerderij v3 met dezelfde
      bouwset-aanpak als de stadshuizen, varianten per erf (schuur, bakhuis, schaapskooi).
- [ ] **L** *(2026-11-23, gehuchten)* Nieuwstad krijgt 3 van de 5 erven en Steeg geen: daar loopt op onze kaart geen weg
      (alleen een stompje bij de Nieuwstadpoort). Oude zandwegen toevoegen (TMK 1850) en daarna de generator opnieuw.
- [ ] **M** *(2026-11-23, NPC-LOD)* De overgang op 12 m (romp/voeten van eigen nabewerking naar leader = lichaam, en
      terug) is niet van dichtbij bekeken: een NPC naar je toe laten lopen en kijken of de kleding verspringt; zo ja, een
      marge (aan bij 13 m, uit bij 11 m) of de wissel alleen als de NPC niet in beeld is.
- [ ] **L** *(2026-11-23, meten)* Tussen losse runs schommelt de GPU-basis op de Markt 15,7-18,8 ms: Run-ABTest.ps1 laten
      opwarmen (shaders/streaming) of een vaste referentievariant vooraan, zodat runs onderling te vergelijken zijn.
- [ ] **M** *(2026-11-23, mortel)* De mortelbeweging (Kimodo mortel_02) schept niet in de bak: de handen blijven naast elkaar
      op heuphoogte (heup 1,05 -> 0,95 m, linkerhand tot 0,52 m), dus de schop staat dwars. Opnieuw genereren met de steel naar
      voren ("pulls the shovel through a low trough in front of him, left hand forward on the handle") en kiezen op de lijn
      tussen de handen (naar voren, niet opzij).
- [ ] **L** *(2026-11-23, zagen)* De timmerman stopt 46 cm van zijn plek (de zaagbok zelf zit in de weg): plek een paar cm
      verder van de balk.
- [ ] **L** *(2026-11-23, NPC's goedkoper)* Werf- en marktvolk verschijnt bij het laden op de Markt en loopt ~3 min naar zijn
      plek: bij het laden (en bij `ew.Time`) meteen bij de stop zetten als de speler ver weg is (populatie doet dat al
      voor opgeslagen NPC's).
- [ ] **L** *(2026-11-23, NPC's goedkoper)* Een geduwde of aangestoten NPC die staand werkt reageert niet (bewegingscomponent
      slaapt): bij een botsing met de speler even wakker maken.
- [ ] **L** *(2026-11-23, NPC-lus)* In single-node-modus valt de voet-IK van de GASP-AnimBP weg: op vlakke grond niet te zien,
      maar op een helling of trap kan een werkende NPC zweven of door de grond zakken. Nakijken als er werk op schuine
      grond komt; anders alleen vanaf NPC-detail 1 (> 12 m).
- [ ] **L** *(2026-11-23, NPC-lus)* Terugschakelen maakt een nieuwe AnimBP aan (eenmalig per vertrek): bij veel NPC's die op
      hetzelfde uur vertrekken even een piek. Meten rond een heel uur (bv. 12.00) met `stat game`/csv.
- [ ] **L** *(2026-11-23, horizon)* Helemaal op de horizonlijn nog een dun blauw randje (voorbij de horizonring van 30 km?
      of de ring is daar donkerder): ring verder of de verre kleur naar de lucht laten overlopen. Ook: het verre land is één
      egale kleur zonder bomenrijen/hagen (verre begroeiing laadt niet; later HLOD of een horizonkaart).
- [ ] **M** *(2026-11-23, horizon)* Met het landschap altijd geladen is er overal grond: de zweefstand van NPC's (die hun
      lichaam en beweging stil zette) komt niet meer voor, dus verre gehuchtbewoners lopen nu echt. Op de Markt geen meetbaar
      verschil (GT ~12 ms), maar bij meer NPC's: NPC's ver weg (> ~300 m) alsnog onzichtbaar/stil laten schuiven.
- [x] **M** *(2026-11-23, nacht)* Om 22 uur bij de Dijkpoort (binnenkant) is het beeld bijna zwart met een rood-roze zweem op
      keien en speler; de doorgang zelf is zwart. Fakkelkleur/-bereik en de nachtbelichting daar nakijken (de review van
      11-06 noemde al een magenta zweem).
      *(2026-11-24, verfijnronde 2: om 22 uur in de straat naar de Dijkpoort (`ew.Cam 5205 -10200 480 -8 -90 70`) niet meer
      zwart of roze: grijze keien, poortboog zichtbaar (`docs/lookdev/keien_3d_nacht_dichtbij.jpg`). De doorgang zelf nog
      niet bekeken (de camerastand bij -9500 z 400 zat onder de grond).)*
      *(2026-11-24, verfijnronde 3: de rood-roze zweem kwam van de fakkelkleur (255/105/28) samen met het blauwe nachtfilter
      op de middentonen. Fakkels/lantaarns nu ~2100 K (255/142/40, `setup_hattem_lights.py`) en de middentonen krijgen 40 %
      van het nachtfilter. In de doorgang (poort 's nachts dicht) warm bruin licht; nog steeds donker, zoals een poort om
      22 uur hoort.)*
- [ ] **L** *(2026-11-23, local exposure)* Local exposure 0,5/0,7 alleen bekeken in de straat, op de Markt en 's nachts bij de
      poort: ook binnen (herberg, toren) en bij tegenlicht nakijken op halo's rond donkere randen.
- [ ] **M** *(2026-11-23, goot)* De middengoot is alleen een materiaal (geen echte diepte): van dichtbij leest hij als een
      donkere strook. Een gootstrook als mesh (langs de hartlijnen, gelegde langwerpige keien, 4-6 cm diep) of Nanite-
      displacement op de keienlaag; ook de goot laten aansluiten op de afvoer (gracht/poort).
      *(2026-11-24: de goot is nu 5 cm verdiept met de 3D-grond; van bovenaf (`ew.Cam 5205 -6000 1300 -50 -90 70`) nog niet
      duidelijk terug te vinden: van dichtbij bekijken samen met het L-punt van de 3D-grond.)*
- [ ] **L** *(2026-11-23, meten)* `ew.Cam` met een vaste Z kwam twee keer onder de grond (weiland, straat): een optie
      `ew.Cam ... ground <hoogte>` die de hoogte boven het maaiveld neemt.
- [x] **H** *(2026-11-24, 3D-grond)* Tessellatie van het landschap kost +1,1 ms (DicingRate 8) tot +2,8 ms (4) op de Markt,
      en het uitlopen op afstand (24/10 of 48/16 px) maakt bijna niets uit: waarschijnlijk tessellateert het hele landschap
      (ook gras met hoogte 0). Uitzoeken: per-cluster uitzetten (`r.Landscape.AllowNanitePerClusterDisplacementDisable`),
      een eigen landschapsmateriaal zonder tessellatie buiten de stad, of displacement alleen op keien/akker; doel < 0,5 ms
      zodat DoelPC weer DicingRate 4 kan (scherper voor baksteen en keien).
      *(2026-11-24, verfijnronde 2: `r.Landscape.AllowNanitePerClusterDisplacementDisable` 0/1 geen verschil (Markt 17,4/17,0
      ms); bij DicingRate 8: Markt +1,3 ms, weiland (-43000 1500, hoog) +0,8 ms waarvan schaduwen +0,3. De kosten volgen
      de hoeveelheid grond dichtbij in beeld, niet de afstand. Geaccepteerd bij DicingRate 8 (~1 ms). Verder omlaag kan
      alleen met minder tessellatie (aparte landschapsmaterialen per gebied of Nanite-landschap alleen in de stad):
      nieuw L-punt hieronder.)*
- [ ] **L** *(2026-11-24, 3D-grond)* Tessellatie alleen waar het telt (stad: keien/goot; akkers): bv. het landschap buiten de
      muur zonder displacement (eigen materiaal per proxy) of grotere `DISP_FADE`; pas doen als het budget krap wordt.
- [ ] **M** *(2026-11-24, 3D-grond)* De collision is vlak: voeten en wielen staan op het gemiddelde vlak, tussen de keien en
      in de karrensporen (7 cm) zakken ze iets weg of zweven. Voet-IK op de zichtbare hoogte is lastig (geen collision);
      nakijken met `ew.Cam ... show` in een karrenspoor; eventueel sporen ondieper.
- [ ] **M** *(2026-11-24, straatvuil)* Mest valt op de 3D-keien nauwelijks op (Modulate-vlakje maakt alleen wat donkerder,
      vijgen zonder bolling): paardenvijgen als kleine meshes (Blender, 6-8 cm, glanzend vochtig) of een belicht materiaal
      met normal map zoals het stro.
- [x] **M** *(2026-11-24, straatvuil)* Plas in de goot leest recht van boven als een lichtblauw plastic vlak (spiegelt de lucht,
      scherpe rand, geen natte rand): natte donkere rand eromheen (Modulate-ring of de goot-natheid in het landschap
      lokaal omhoog), iets troebeler (ruwheid 0,15) en de rand zachter.
      *(2026-11-24, verfijnronde 3: specular 0,25 (water), ruwheid 0,12, troebel bruine bodem en een zachte rand (dither in
      de Custom-knoop; DitherTemporalAA bestaat niet in Python). Van boven nu een troebel grijze plas in plaats van fel
      blauw plastic; blijft een vlak vlak (geen rimpels/natte rand): goed genoeg voor nu.)*
- [ ] **L** *(2026-11-24, straatvuil)* Nog niet bij de smidse (hoefstal) en de herberg (paarden): voorkant van die panden
      zoeken (blockout `front`) en daar mest/stro/modder.
- [x] **M** *(2026-11-24, avond)* Geen "gouden uur": om 16.30 (dag 290) en 18.40 (dag 135, zon 9 graden) is het zonlicht
      nauwelijks warmer dan overdag en vallen er weinig lange schaduwen op de Markt (zon achter de huizen). Zonkleur/
      -temperatuur onder ~10 graden warmer (of vertrouwen op de atmosfeer en de belichting iets lager) en een opname met
      laag strijklicht door een straat.
      *(2026-11-24, verfijnronde 3: zon onder 15 graden warmer, tot 5000 K bij de horizon (`ew.GoldenHourK`, 6500 = uit;
      EWTimeWeatherSubsystem). A/B op de Markt (dag 290 15.48, dag 135 18.40): subtiel warmer op zonnige daken en gevels.
      Vel `docs/lookdev/verfijnronde3.jpg` (boven).)*
- [ ] **L** *(2026-11-24, schemering)* Om 17.45 (zon ~-6 graden) is de grond met de correctie nog licht roze; bij 17.00 iets
      koud/grijs. Eventueel de piek iets lager (-5) of ew.TwilightDemagenta 0,15; door de gebruiker laten beoordelen.
- [ ] **L** *(2026-11-24, IJssel)* Op de westelijke (verre) oever van de IJssel bij de oude kanaalmonding zitten nog een paar
      inhammen (zie `ijsseloever_glad.jpg` rechts boven): IJSSEL_BANK_FIX/IJSSEL_FIX_BOX nakijken of de band daar ook laten werken.
- [ ] **L** *(2026-11-24, editor)* Hoogtes + water + landschapsmateriaal + scatter in één editorsessie gaf een GPU-hang
      (DXGI_ERROR_DEVICE_HUNG tijdens het Nanite-bouwen); los na elkaar ging het goed. In de README zetten.
- [ ] **L** *(2026-11-24, grond)* Keien rond kerk en kasteel naar een bron controleren (was er in 1535 bestrating op het
      Kerkplein en bij het Huis des hertogs, of aangestampte aarde?): klein onderzoek (ew-designer), dan landmask3 aanpassen.
- [ ] **L** *(2026-11-24, regen)* Karrensporen bij regen: nat en donker, maar geen staand water in de geulen; eventueel plassen
      in de diepste delen van de sporen (SPOOR_PLAS) sterker.
- [x] **M** *(2026-11-24, 3D-grond)* Van opzij/laag gezien rekt de keientextuur uit op de zijkanten van de stenen (de textuur
      wordt van boven geprojecteerd, de displacement trekt de zijkanten omhoog): zijkanten donkerder/egaal (op de
      hoogtegradiënt) of minder steile randen in de hoogtekaart (`DISP_LAAG` Keien of een zachtere hoogtekaart).
      *(2026-11-25, verfijnronde 4: zachtere hoogtekaart voor de keien (`straatkeien_dispsoft_2k.jpg`, ImageMagick blur 0x4,
      gemaakt door setup_landscape_material.py). Van laag (`ew.Cam 6500 1500 720 -22 200 50` en bij de kar) ronde stenen
      zonder uitgerekte zijkanten: `docs/lookdev/keien_zacht_laag.jpg`. Geen A/B-opname met de oude kaart gemaakt.)*
      *(2026-11-25: afgevinkt in verfijnronde 5; opgelost in ronde 4, zie de notitie hierboven.)*
- [x] **H** *(2026-11-24, verwering)* De vertexkleur-verwering van M_EW_Surface (vuil/mos/roet/ouderdom) geeft op de kar
      geen zichtbaar effect, ook niet met R = 1 overal. Nagaan of het ook bij de huizen niet werkt (sinds shaders v2 /
      3D-baksteen 2026-11-18/19?): debugmodus die VC.rgb direct als kleur toont, of in het editorvenster `ShowFlag.VertexColors`
      op een huis en op de kar; daarna de oorzaak (custom-ingang VC met uitgang "" = RGB of RGBA?, static switch op
      basiskleur vóór MF_EW_Nat, Nanite-vertexkleuren).
      *(2026-11-24, verder: in de draaiende editor (MCP: `ue_mcp.py cmd "py <script>"` + `shot`) een debug-MI op de kar:
      Verwering_Vuil 1/3/6/30 -> bij 3+ wordt de kar duidelijk grauw, bij 1 nauwelijks. In het spel ook met R 0,55-0,95
      (sterkte 1), profiel Ultra en Nanite uit geen zichtbaar vuil. Vermoeden: de vertexkleur komt (bijna) als 0 in de shader
      aan, of de gamma wordt dubbel toegepast (0,55^2,2 = 0,27 -> vuil (0,27 - 0,1) x 1,5 = 0,25). Volgende test: debug-MI
      met VerweringGamma 0,05 (elke VC > 0 wordt ~1). Let op: na een geforceerd gesloten editor blijft MCP hangen
      (herstelvenster): editor netjes sluiten of -unattended.)*
      *(2026-11-24, gamma-test: VerweringGamma op MI_Eikenbalk tijdelijk 1,0 (editorscript, opgeslagen, daarna terug op 2,2).
      Eerste spelrun: kar donkerbruin, maar het landschap ontbrak (Nanite-landschap nog niet klaar na de editorstap) en de
      belichting was dus anders; tweede run (landschap terug): kar weer licht en schoon. Niet doorslaggevend. Aanpak voor
      de volgende poging: tijdelijke debugmodus in M_EW_Surface (scalar `DebugVC` die VC.rgb als emissive toont), in het
      spel vergelijken bij gelijke belichting; zo zie je direct of de waarden 0, 0,3 of 0,55 binnenkomen.)*
- [ ] **L** *(2026-11-24, rekwisieten)* Het vuil op kar en ton neigt naar roodbruin (de vuilkleur c x (0,40/0,34/0,27) op
      verweerd eiken): iets grijzer/aardiger maken voor rekwisieten (eigen MosKleur/vuilkleur-parameter of minder rood in
      VERWERING_KLEUR via een parameter), en kijken of de huizen-verwering (bewust subtiel) ergens sterker mag (vakwerk onderaan).
- [ ] **L** *(2026-11-24, werkwijze)* Actor-wijzigingen via Python in World Partition worden alleen opgeslagen na
      `actor.modify()` (anders slaat `save_dirty_packages` het externe actorpakket niet op): in de handleiding zetten.
- [ ] **L** *(2026-11-24, 3D-grond)* Op de werf (aangestampte aarde) en in straten verder weg is het verschil klein; de
      middengoot en karrensporen van dichtbij bekijken (opname laag bij de goot) en zo nodig dieper.
- [x] **M** *(2026-11-25, Markt)* Kramers reageren nog niet op een koper voor de kraam: als een koper (of de speler) op een
      koperplek bij zijn kraam staat, naar die koper draaien en een praat-/knik-lus kiezen in plaats van een willekeurige.
      *(2026-11-26 klaar: `MaybeServe`: een kramer (Verkopen) ziet elke 2,5 s een stilstaande koper (Markt/Kopen of de
      speler) binnen 2,5 m, draait 6 s naar hem toe en maakt een praatgebaar; de speler krijgt een groet; dezelfde koper
      hoogstens eens per 40 s. Test maandagochtend: 5x in 2 minuten (log `[EW] kramer X helpt Y`).)*
- [x] **M** *(2026-11-25, NPC-lus)* Elke wissel (~25 s per kramer) schakelt kort terug naar de AnimBP (single node kan niet
      overvloeien); eerder genoteerd dat terugschakelen een nieuwe AnimBP aanmaakt. Meten op de Markt (csv, game thread)
      of dat pieken geeft; zo ja, de AnimBP laten staan bij NPC's met AltAnimations, of wisselen alleen buiten beeld/ver weg.
      *(2026-11-25, verfijnronde 5: gemeten met cvar `ew.NPCAltAnims` (nieuw) in één run op de Markt, maandag 10 uur, 30 s
      per stuk: GT gem. aan 12,17/11,88, uit 12,01/11,54 ms (dalende trend door de run), p99 aan 18,45/18,64, uit 17,79/18,88
      ms, geen extra pieken (de ~470 ms pieken zitten in elk stuk: HighResShot aan het eind). Geen maatregel nodig.)*
- [ ] **L** *(2026-11-25, NPC-lus)* De wissel kiest willekeurig uit 5 lussen, ook "armen over elkaar" midden in een praatje:
      eenvoudige volgorde/gewichten per lus (praten vaker, armen over elkaar zelden en langer).
- [x] **M** *(2026-11-25, rekwisieten)* Graan in de open zak leest als gladde bruine pasta (MI_Graan = leemtextuur
      getint; tint/tegel aanpassen hielp niet): een eigen graantextuur (korrels, hoogte/normal; fotoscan of procedureel in
      Tools/Textures) of losse korrels als displacement; het gemorste hoopje leest als een vlek.
      *(2026-11-25, verfijnronde 5: eigen textuur `gen_materials_1535.py Graan` (losse roggekorrels ~6 x 2,5 mm met groef,
      tegel 0,2 m) -> `reimport_gen_textures.py Graan` -> `setup_prop_materials.py` (GEN_TEX). Leest nu als korrels:
      `docs/lookdev/verfijnronde5.jpg` links.)*
- [ ] **L** *(2026-11-25, rekwisieten)* Water in de kuip is lichtgrijs gespikkeld (MI_Pekel spiegelt de lucht met de
      linnenstructuur): een eigen MI_Water (egaal, donkerder, specular ~0,25 zoals de plas) en een natte rand aan de duigen.
- [ ] **L** *(2026-11-25, rekwisieten)* De dichte graanzak (SM_Prop_Zak, 14 segmenten) ziet er hoekig uit naast de open zak:
      meer segmenten, glad gearceerd, een paar plooien.
- [x] **M** *(2026-11-25, aardewerk)* De omgevallen kom in de aardewerkstapel leest van boven als een bol met een gat:
      iets meer gekanteld (opening zichtbaar naar de kijker) of een omgevallen kruik op zijn zij.
      *(2026-11-25, verfijnronde 5: 35 graden gekanteld in plaats van 78, laagste punt op het stro; leest nu als een
      scheefliggende kom: `docs/lookdev/verfijnronde5.jpg` rechts.)*
- [ ] **L** *(2026-11-25, aardewerk)* Het glazuur verschilt in de zon weinig van de klei (beide oranje): MI_Glazuur iets
      geelgroener en glanzender (loodglazuur op rode klei), zodat de druppels beter lezen.
- [ ] **L** *(2026-11-25, aardewerk)* De oren van kruik en kan (props_1535) zijn nog losse hoekige blokjes: een buis
      (`market_1535.tube`) zoals bij de marktkruik.
- [ ] **M** *(2026-11-25, gebouwen)* De grond in smalle stegen tussen huizen (bv. naast de straat naar de Dijkpoort,
      `ew.Cam 5205 -9000 646 5 0 55`) is egaal grijs, als beton: landmask3 geeft daar waarschijnlijk geen keien/modder.
      Stegen (BAG-tussenruimte < 2 m) als aangestampte aarde of keien met goot.
- [ ] **L** *(2026-11-25, gebouwen)* Grote blinde baksteenmuren (zijgevel van het grote pand aan de Markt, lange
      zijmuren) zijn egaal en schoon: sterkere verwering in de hoogte (vochtrand, groene aanslag onder goten), dichtgezette
      oude openingen of een anker-jaartal, en herstelplekken ook op blinde muren.
- [ ] **L** *(2026-11-25, werkwijze)* Hashes in hattem_houses.py op `len(c.kit)` (roet) verschuiven als er ergens anders
      bouwsetstukken bijkomen: een eigen teller per soort, zodat nieuwe onderdelen de rest niet verplaatsen.
- [x] **M** *(2026-11-25, schaapskooi)* Heide loopt door tot tegen de deur en er loopt geen pad naartoe: vertrapte zandgrond
      voor de inrijdeur (landmask: modder/zand rond de kop) en een zandpad naar het dichtstbijzijnde pad (~85 m).
      *(2026-11-25, verfijnronde 6: build_hattem_landmask.py: vertrapte grond (ellips 14 x 12 m) voor de inrijdeur en een
      karrenspoor (~90 m) naar het dichtstbijzijnde pad; heide wijkt daar. Van voren zichtbaar als kale donkere strook voor
      de deur (`docs/lookdev/verfijnronde6.jpg` links); het spoor zelf valt op de heide weinig op (L-punt hieronder).)*
- [ ] **L** *(2026-11-25, schaapskooi)* Geen schapen: een kudde heideschapen (Veluws heideschaap, klein, grijswit met donkere
      kop) met een herder overdag op de heide, 's avonds in de kooi; eerst een schaapmodel (Blender of Fab, CC0).
- [ ] **L** *(2026-11-25, meten)* Run-ABTest.ps1 maakt aan het eind van elk stuk een HighResShot: die geeft een piek van
      ~470 ms in elk stuk, dus max/p99.9 per stuk zijn onbruikbaar. Schermafdruk optioneel of buiten het gemeten stuk.
- [x] **M** *(2026-11-25, regen)* Onder daken droog werkt met voetprints 0,6 m naar binnen: de binnenkant van buitenmuren en
      poortdoorgangen/luifels vallen erbuiten en worden nog nat. Poortdoorgangen (blockout gates, breedte x diepte) en
      luifels/kramen in het dakmasker, en de binnenkant van muren herkennen (normaal wijst naar het midden van de voetprint).
      *(2026-11-25, verfijnronde 6: poortdoorgangen (blockout gates, lokaal X +-6 m, Y +-2,2 m) in het dakmasker
      (build_hattem_groundmask3.py): onder de Dijkpoort droge doffe keien, buiten de boog nat (`verfijnronde6.jpg` rechts).
      Luifels en de binnenkant van muren nog niet: zie L-punt hieronder.)*
- [ ] **L** *(2026-11-25, dijken)* De Schellerdijk (NO, over de IJssel) is niet van dichtbij bekeken (luchtopname te ver);
      ook de aansluiting van de Hoenwaardse dijk op de kaartrand (+4,0 waar eerst 0,75: dijk loopt nu tot de rand) nakijken.
- [ ] **L** *(2026-11-25, dijken)* De dijken zijn kale grasruggen: grasdijk met een karrenspoor op de kruin, hier en daar
      rijshout/vlechtwerk aan de buitenkant en knotwilgen langs de voet (DIJKEN_1535.md "Voor de bouwkit").
- [ ] **L** *(2026-11-25, wapperen)* Het doek golft op en neer met een vaste vorm per plek; de was hangt aan de lijn maar
      beweegt als geheel ook bij de lijn (gewicht 0 alleen aan de rand van het raster, niet waar het over de lijn hangt):
      gewicht per sheet laten kiezen (vaste rand = lijn/palen) en de beweging in de windrichting.
- [ ] **L** *(2026-11-25, schaapskooi)* Het karrenspoor naar de kooi valt op de heide nauwelijks op (padmasker 0,8 x ruis):
      breder (3 m) en met wagensporen (landmask3 spoor) of als zandpad (zand-kanaal).
- [ ] **L** *(2026-11-25, regen)* Kraamluifels en afdaken staan niet in het dakmasker (alleen gebouwvoetprints en poorten):
      market_layout/erven-afdaken als rechthoeken in build_hattem_groundmask3.py.
- [x] **L** *(2026-11-23, Markt)* Boer, koopman en anderen gaan op zondag ook "kopen" bij lege kramen (hun marktstops hebben
      geen weekdagen): marktstops alleen op werkdagen.
      *(2026-11-24, verfijnronde 2: `market_people()` in setup_npcs.py geeft koopstops alleen werkdagen; een marktbezoek
      dat ook op zondag geldt, blijft op zondag het oude bezoek aan de open plek. Getest om 10 uur: zondag 0 koopstops /
      5 Markt, maandag 6 koopstops.)*
- **L (2026-12-09, HQ01):** het touw blijft na de oversteek in de tas; Berend zou het bij het instappen moeten overnemen (en aan de schuit zichtbaar maken).
- **M (2026-12-09, tooling):** `ExoWorld.exe` in de buildmap is een starter (171 KB); `Process.Kill()` op die PID laat het echte spel (`ExoWorld\Binaries\Win64\ExoWorld.exe`) doorlopen. Drie achtergebleven spellen (4 GB + geheugencompressie) maakten elke volgende meting trager tot ze "hingen". Altijd `taskkill /F /T /PID` of `Stop-Process -Name ExoWorld`; en geen compile tegelijk met een meting (16 GB RAM).
- **M (2026-12-09, build):** in de verpakte build ontbreken `Config/EWGesprekken.json` en `Config/EWQuests.json` ("niet gevonden"): gesprekken en quests werken daar niet. Build-Week moet ze meenemen (DirectoriesToAlwaysStageAsNonUFS of +AdditionalNonUSFDirectories).
- **H (2026-12-09, build):** de eerste start na een nieuwe build hangt: de render thread bouwt duizenden PSO's ("PSOPrecacheState: Missed") en overschrijdt de 120 s render-fence-timeout -> crash (3 van 5 starts; geen TDR in het eventlog). Gemeten 2026-12-09 04:17: eerste frame na een nieuwe build duurde **24 min** (nieuwe exe = lege PSO-cache van de driver); de volgende start is normaal. Ook: `ew.After` telt echte tijd, dus na zo'n eerste frame vuren alle testcommando's tegelijk (incl. quit). Tijdelijk: `-dpcvars=g.TimeoutForBlockOnRenderFence=600000` in Test-Route en `Speel Exoworld.bat`. Echt: gebundelde PSO-cache (r.ShaderPipelineCache) of PSO-precaching zodat een speler bij de eerste start niet 2+ min op een zwart scherm wacht. **Update 2026-12-09 12:10:** gebundelde cache staat (punt 7, 361 PSO's vooraf in 17 s), maar de eerste start hing tóch ~20 min op frame 0-2 met maar ~40 "Missed" in het log. Dus niet (alleen) de opgenomen PSO's: uitzoeken met `-logPSO`/Unreal Insights wat de render thread in die frames doet (PSO-precaching van alle materialen? Nanite-/Lumen-shaders?).
- **L (2026-12-09, NPC-detail):** `ew.NPCFarSimple` schakelt op 30 m zonder overgang: wenkbrauwen/wimpers en de schaduw van kleding verdwijnen in één frame. Van dichtbij bekijken of het opvalt bij een NPC die langs die grens loopt; zo ja, een marge (hysterese) zoals bij `ew.NPCCullDist`.
- **M (2026-12-09, prestatie):** na T10 is de rem overal gelijk: GPU ~21 ms en de render thread wacht ~13 ms op zichtbaarheid (19.000 secties, 98% Nanite, 8.300 componenten in de stad). Voor 60 fps op DoelPC: minder losse componenten (EWDoor 590, StaticMeshActor-props 2.000 -> ISM of HLOD), en de GPU-tijd per pass uitsplitsen (ProfileGPU).
- **M (2026-12-09, HQ01 kade):** de kaderoute langs de oude arm (`route_hq01_kade.py`) is loopbaar maar onzichtbaar: gras tot aan het water. Een speler vindt hem alleen als hij er iets van ziet: een getreden pad of beschoeiing langs de arm (zoals de kades bij de bruggen, `QUAY_SITES`), en waar hij van het veerpad afbuigt bij de dijk (201450, 498990) een duidelijke aftakking.
- **M (2026-12-09, werkwijze):** `ew.DrawStats` gebruikte `USkeletalMesh::IsNaniteEnabled()` (alleen in de editor): de editor bouwde, de weekbuild niet (code 6). C++ ook voor het spel-doel bouwen (`Build.bat ExoWorld Win64 Development`) vóór een commit, niet alleen `ExoWorldEditor`; eventueel in de pre-push-hook.
- **L (2026-12-09, logs):** elk editorlog heeft een Python-traceback uit de engine-plugin EditorToolset (`init_unreal.py`, `blueprint_basics`) en `LogAutomationTest: Error: Condition failed` van TextureGraph bij het opstarten. Niet van ons, maar het maakt "Error in de logs" als controle (TEST stap 5) ruis: uitfilteren in een logscan-script of de plugin uitzetten als we hem niet gebruiken.
- **M (2026-12-09, prestatie):** in de eerste rit door de stad (na de gebundelde PSO-cache) nog 2 haperingen van 1,1 en 1,3 s (s 169/180, `docs/perf/2026-12-09_1207`), maar spel-, render- en GPU-tijd van die frames < 50 ms: de tijd zit buiten de threads. Vermoeden: lezen van de trage E:-schijf (build staat op HDD) of paging (16 GB). Testen met de build op C: (SSD) en met Insights (`-trace=cpu,file,loadtime`).
- **M (2026-12-09, NPC's):** na `ew.Load` melden ~10 NPC's "geen pad ... (navmesh nog niet geladen)" en in de stad zitten 1-2 NPC's vast (speeltest A, `ew_speeltest_hq01_A_*.log`): de NPC's beginnen hun dagritme vóór de navmesh er is. Wachten op de navmesh (of opnieuw proberen na 1-2 s) voordat de routine start.
- **L (2026-12-09, HQ01 ophalen):** "Berend haalt je op" is een teleport met een ondertitel: Berend zelf is niet in beeld (speeltest B, foto `test_v09_B_02`). Beter: korte zwarte overgang en Berend naast de speler bij de brug, of Berend die echt aan komt lopen.
- **M (2026-12-09, HQ01 stoep):** Berend staat midden op de stoep (42700, -57450), precies in de looplijn van de oever naar de schuit; een speler loopt tegen hem aan. Hem een stap opzij zetten (naast de looplijn, bij de schuit) in `setup_hq01_veer.py`.
