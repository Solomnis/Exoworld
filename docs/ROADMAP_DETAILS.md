> **Dit zijn de details en alle losse punten.** De volgorde staat sinds 2026-12-01 in `docs/ROADMAP.md` (blokken 1-11);
> bij verschil gaat `ROADMAP.md` voor. Hieronder staat de oude roadmap ongewijzigd: nieuwe details en verfijnpunten
> komen hier, met een vinkje zodra ze klaar zijn.

# EXOWORLD — Roadmap

> Levend document. Vinkjes (`[x]`) worden bijgewerkt en gecommit zodra iets af is.
> Huidige stand en eerstvolgende stap: zie `docs/STATUS.md`.

---

## 1. Visie in één alinea

Een realistische, verhaalgedreven RPG. De speler is een mens uit de 16e eeuw: geen geboren held,
maar iemand met de kennis, het geloof en de angsten van zijn tijd. Hij is **de enige** met bovenmenselijke krachten,
waaronder magie; die leert hij beheersen op een school met (gewone) docenten en medeleerlingen *(gebruiker 2026-11-27)*. Een scheur in het
universum verbindt zijn wereld met 2026. Fragmenten van de moderne wereld lekken zijn tijd binnen, en
zijn daden in het verleden veranderen het heden. Zijn doel is de breuk te begrijpen en te herstellen.

### Ontwerppijlers
1. **Geloofwaardig verleden, met magie.** Het jaar 1535 ziet er realistisch uit: historisch
   onderbouwde kleding, materialen, licht en dagritme. Het is tegelijk een fantasywereld met magie,
   vaardigheden en fantastische architectuur, die als fantasy-laag op dat echte fundament is gebouwd.
   De regel: *alles wat niet magisch is, moet echt aanvoelen*.
2. **Twee tijdperken, één plek.** Dezelfde geografie in 1500 en in 2026. De speler herkent
   landschappen, kerktorens en rivieren door de eeuwen heen.
3. **Oorzaak en gevolg.** Daden in het verleden veranderen het heden zichtbaar en blijvend
   (het *Causaliteitssysteem*).
4. **Een vreemde in de toekomst.** De protagonist begrijpt 2026 niet. Wat de speler ziet en leest,
   gaat door zijn 16e-eeuwse blik (het *Perceptiesysteem*).
5. **Gericht op één PC.** Elk systeem wordt gebouwd en gemeten voor een RTX 2070 SUPER, i7-9700K en
   16 GB RAM.

### Setting (besloten)
**Zwolle en Hattem aan de IJssel, 1535 ↔ 2026.** Uitwerking in `docs/WORLD.md`.
- **Hoofdpersoon:** **Jeremy** (23), een reiziger uit de omgeving van Zwolle. Een buitenstaander
  zonder vaste stad, en daarom een vreemde in beide tijdperken.
- **Magie:** werkt in beide tijdperken, maar de wereld reageert er totaal anders op (het
  *Getuigensysteem*).
- **Camera:** derde persoon.
- **Gevecht:** fantasy-actie, met wapens, magie en vaardigheden in combinatie (zie fase 6).

---

## 2. Eerlijke kaders (belangrijk voor de verwachtingen)

- **Omvang.** Een volledige AAA-game wordt normaal gebouwd door honderden mensen. We werken met een
  **vertical slice**-strategie: eerst één klein gebied en 30–60 minuten gameplay op AAA-niveau,
  daarna uitbreiden. Liever klein en prachtig dan groot en leeg.
- **Realistische assets.** Met Blender-scripting maak ik goed: architectuur, rekwisieten, modulaire
  kits, procedurele textures, kleding-basismeshes, LODs en pipeline-automatisering. Voor
  fotorealistische **oppervlakken en natuur** gebruiken we gescande assets (Quixel Megascans via Fab,
  gratis binnen Unreal). Voor fotorealistische **mensen** gebruiken we **MetaHuman**, met
  16e-eeuwse kleding die we zelf in Blender maken.
- **Hardware.** De RTX 2070 SUPER (8 GB) kan Nanite, Lumen en VSM aan, maar alleen met discipline.
  Prestaties worden vanaf dag 1 gemeten, niet pas aan het einde.
  - *Advies:* een upgrade van 16 → 32 GB RAM maakt het tegelijk draaien van de Unreal-editor en
    Blender veel stabieler. Het is geen vereiste, maar wel de goedkoopste grote verbetering.
  - *Advies:* zet het project op een SSD. Staat E: op een HDD, dan worden shader-compilatie en
    laadtijden traag.

---

## 3. Technische architectuur (overzicht)

| Domein | Technologie | Waarom |
|---|---|---|
| Wereld | World Partition + **Data Layers** per tijdperk | Eén kaart, twee tijdperken op exact dezelfde coördinaten |
| Procedureel | **PCG Framework** + eigen PCG-nodes | Bossen, akkers, steden, puin en tijdperk-variaties |
| Rendering | Nanite, Lumen (software), Virtual Shadow Maps, Substrate-materialen | Realisme binnen het budget |
| Upscaling | DLSS 4 (NVIDIA-plugin) met TSR als fallback | Ruimte voor 1440p @ 60 |
| Animatie | **Motion Matching** + Pose Search, Control Rig, IK Rig/Retargeter | Natuurlijke beweging zonder handmatige state-machines |
| Personages | MetaHuman + Blender-kleding + **Chaos Cloth** | Fotorealistische mensen in historische kleding |
| Gameplay | **Gameplay Ability System (GAS)**, Enhanced Input | Schaalbaar systeem voor vaardigheden, gevechten en effecten |
| AI | **StateTree** + Smart Objects + EQS; **Mass Entity** voor menigtes | Geloofwaardige dagritmes en levendige steden |
| Data | Data Assets, Gameplay Tags, eigen subsystems in C++ | Data-gedreven, makkelijk uit te breiden |
| Audio | MetaSounds + Audio Modulation | Procedurele omgevingsgeluiden per tijdperk |
| Opslaan | Eigen serialisatie van het causaliteitsgrafiek + wereldstaat | Het verleden moet het heden onthouden |
| Pipeline | Blender (Python, headless) → FBX/USD → Unreal Python-import | Herhaalbaar en reproduceerbaar via git |

### Innovatieve kernsystemen (wat dit project onderscheidt)
1. **Causaliteitssysteem (`UEWCausalitySubsystem`).** Een gerichte graaf van *gebeurtenissen*
   in 1500 → *gevolgen* in 2026. Elk gevolg stuurt Data Layers, PCG-parameters, NPC-staten en
   tekst/dialoog aan. Voorbeeld: red je de molenaar in 1535, dan staat de molen in 2026 nog
   (als museum) en praten NPC's in 2026 over "de oude familie De Wit".
2. **Tijdperk-overvloeiing (Era Blend).** Rond scheuren vloeien beide tijdperken ruimtelijk in
   elkaar over: per pixel via een Material Parameter Collection + afstandsvelden, en per object via
   Nanite-geometrie die tussen tijdperk-varianten "verkruimelt". Er is geen laadscherm; de wereld
   scheurt letterlijk open.
3. **Scheur-vensters.** Live blik in het andere tijdperk via Scene Capture / tweede view-family met
   strikt budget (lage resolutie + upscaling + update om de paar frames). Dit wordt een gameplay-
   mechaniek: kijken, plannen en dan oversteken.
4. **Perceptiesysteem.** Objecten uit 2026 hebben een *betekenis-laag*: de UI, beschrijvingen en
   dialoogkeuzes tonen hoe een 16e-eeuwer ze interpreteert ("een spiegel die spreekt", "een kar
   zonder paard"). Naarmate de protagonist leert, verschuift die laag. Kennis is zo een
   progressie-as naast vaardigheden.
5. **Levende dagritmes.** StateTree + Smart Objects: elke NPC heeft een beroep, een rooster, een
   kerkgang, markttijden en reacties op weer en licht. Mass Entity zorgt voor menigtes op afstand
   zonder CPU-explosie.
6. **Historisch correcte belichting.** In 1500 is de nacht echt donker (kaarsen, toortsen,
   maanlicht). In 2026 bepalen lichtvervuiling en straatlantaarns het beeld. Het contrast in licht is
   een emotioneel instrument.
7. **Prestatiebewaking als systeem.** Een eigen in-game "budget HUD" en geautomatiseerde
   performance-captures (Unreal Insights / `stat` dumps) per milestone, vastgelegd in git zodat
   regressies direct zichtbaar zijn.
8. **Getuigensysteem (`UEWWitnessSubsystem`).** Elke NPC die magie (of iets anders vreemds) ziet,
   onthoudt wat, waar en wanneer. De reactie hangt af van tijdperk, beroep, geloof en karakter:
   in 1535 bidden, vluchten, de inquisitie halen of je als profeet aanbidden; in 2026 filmen,
   de politie bellen, viral gaan. Het nieuws verspreidt zich via een sociaal netwerk van NPC's met
   de snelheid van het tijdperk (te voet ↔ internet) en voedt reputatie en vijandige facties.
   Geen gescripte reacties, maar een systeem dat situaties zelf laat ontstaan.
9. *(Experimenteel, later evalueren)* Lokale, kleine taalmodellen voor ambient NPC-gesprekken.
   Dit gebeurt alleen als het binnen het VRAM-budget past en de kwaliteit historisch consistent te
   houden is. Het is geen kernafhankelijkheid.

---

## 4. Fases en mijlpalen

Iedere fase eindigt met een **mijlpaal**: iets speelbaars of zichtbaars, plus een
prestatiemeting die in git wordt vastgelegd.

### Betaalde tools — regel *(toegevoegd door de gebruiker 2026-11-10)*
- **Tot het spel bijna af is: alleen gratis tools** (Unreal, Blender, ImageMagick, ffmpeg, gratis Fab/Megascans,
  enz.). Geen betaalde apps of abonnementen tussendoor, ook niet voor korte tijd.
- Reden: betaalde apps (bijv. ElevenLabs, Substance, beeldgeneratie) zijn maandlicenties. Die wil de gebruiker
  **één maand volledig benutten** in plaats van meerdere maanden steeds een beetje.
- Werkwijze tot dan: werk met gratis placeholders (procedureel, Blender-bakes, ImageMagick). Noteer elke taak die
  later met een betaalde tool beter kan in de lijst **"Betaalde-tools-maand"** onder FASE 11, zodat die maand
  goed voorbereid en zonder zoekwerk afgewerkt kan worden.

### AI-team (agents) — doorlopend *(toegevoegd door de gebruiker 2026-11-04, uitgewerkt door Claude)*
Rollen en wanneer ze in te zetten: `CLAUDE.md` (sectie AI-team) en `.claude/agents/`. Mappen per rol worden in de
agentbestanden afgesproken (`.mcp.json` kan geen mappen per agent afschermen; dat is alleen de Unreal-MCP).
- [x] Rollen vastgelegd als Claude Code-agents: `ew-programmer`, `ew-techart` (incl. procedurele 3D/Blender), `ew-qa`,
  `ew-designer`. Producer = de hoofdsessie zelf (docs bijwerken kost via een agent meer dan het oplevert). (2026-11-04)
- [x] Tech Art: Blender-export (`Export-BlenderAssets.ps1`) -> Unreal-import (`import_assets.py`) end-to-end testen en
  stroomlijnen; aanpakken bij de volgende nieuwe Blender-asset. *(2026-11-06 met de kerk: generator -> export -> headless
  `UnrealEditor-Cmd -run=pythonscript import_assets.py --filter SM_Kerk_Hattem` -> UCX-collision kwam mee (55 vormen).)*
- [x] Programmer: code-review + refactorvoorstel voor `Source/ExoworldGameplay/` (UE 5.8-API, geheugen, tick-kosten).
  *(2026-11-06: `docs/reviews/2026-11-06_ExoworldGameplay.md`. Al opgelost: water opnieuw zoeken na WP-laden,
  WaitForGround door daken/bomen heen, acties afgeschermd via `AEWCharacter::IsBusyWithAction` (E niet op ladder/
  richel/tijdens klim, C niet zittend/zwemmend/bij interactie, niet springen tijdens interactie, geen prompt tijdens
  acties, lock-on los bij acties, zwemmen stopt bij richel/ladder). Open: dit later als GAS-tags (`State.*`), harde /Game-paden naar
  DeveloperSettings, botcache in de AnimInstance. Klaar 2026-11-06: Variant_* weg, save-interface null-veilig, actorsleutels
  per kaart (save versie 4, oude saves blijven werken), ladder die verdwijnt -> vallen, stamina niet elke frame.)*
  `Variant_*` is templatecode van Epic; die alleen opruimen/verwijderen als we ze niet gebruiken.
- [ ] QA: na elke grote wijziging `Run-PerfBaseline.ps1` + `analyze_perf_csv.py`, verslag in `docs/perf/`
      2026-11-27 22:28 (na glas/mist/zitplekken/haarden/winkels): 58 fps, GPU 15,85 ms (was 15,43 op 26-11), GT 9,3 ms
      (was 8,7), render thread 17,1 ms; 65 % frames > 16,7 ms (was 44 %: de mediaan zakt net over het budget). A/B
      `r.VolumetricFog.GridSizeZ 64`: geen verschil (15,84) -> niet de mist. Verdacht ❓: Masked glas-in-lood (Nanite
      programmeerbaar rasteren op alle ramen) -> A/B met Doorzicht via een tweede instantie / opaque op afstand;
      één hapering van ~112 ms op de game thread in beide runs (laden?). `docs/perf/2026-11-27_2228_*`, `_2230_*`.
      A/B `r.Nanite.AllowMaskedMaterials 0` (alle Masked Nanite als dicht, dus bovengrens voor het glas): GPU 15,66 ms
      (-0,2) -> het glas kost hooguit 0,2 ms, blijft. De rest (+0,2 ms GPU, +0,5 ms GT) is verspreid/ruis; de echte
      winst ligt bij het bekende GPU-budget (Lumen/schaduwen, zie "Prestatie-vervolg"). `_2341_*`.
  (gebeurt al bij mijlpalen; vanaf nu ook na grote wijzigingen).
- [x] Blender-MCP (live) onderzoeken voor interactief modelleren naast headless Blender (zie §6).
  *(2026-11-06: `docs/research/BLENDER_MCP.md`. Advies: later, en dan de officiële Blender Lab-server (5.1+), alleen
  voor schetsen/controleren; generators blijven de bron. Willekeurige Python -> nooit op de allow-lijst.)*

### Feedback van de gebruiker 2026-11-27 (16 screenshots, `Saved/Feedback/2026-11-27/lijst.md`) — na de lopende punten
Per punt: opmerking (nummer in lijst.md). Camera terugzetten met het `ew.Cam`-commando uit lijst.md.
**H:**
- [x] **H** Deuren open en dicht kunnen doen (4, 6, 8, 13): **standaard dicht**, alleen open als iemand (speler of NPC)
      naar binnen of buiten wil; ook achterdeuren en de deurtjes in de poort. -> deurblad als EWDoor-achtig onderdeel
      van de bouwset (scharnier, open/dicht, botsing alleen dicht), NPC's openen bij hun NavLink. Vervangt de huidige
      "voordeuren 92 graden open zonder botsing" (ew.KitDoorCollision).
      **Grotendeels klaar 2026-11-27:** alle 517 deuren op de begane grond (voor/achter/zij) zijn bouwset-kozijn + een
      los blad als `AEWDoor` (PanelMesh, scharnier L/R, alleen naar binnen, botsing): standaard dicht, de speler opent en
      sluit met E, een trigger laat NPC's de deur zelf openen en 1,5 s na hun vertrek gaat hij dicht. Avondtest: de
      Marktvrouw liep thuis door haar deur naar binnen; 2x "zit vast" (was 1x zonder deuren). Nog: dubbele staldeuren en
      deuren die deel van het huismodel zijn (13: feedback-foto 102204), poortdeurtjes (4), interieur-tussendeuren.
      **Staldeuren klaar 2026-11-27:** de dubbele staldeur van de pakhuizen (foto 102204) zat vast in het huismodel ->
      bouwset `Deur_StalHelft_100x250` (vleugel met Z-schoor, kit_houses_1535.py); hattem_houses.py zet op de begane
      grond kozijn/dorpel (zonder middenstijl) in het huis en twee losse `_Blad`s (links _L, rechts _R, scharnier aan de
      buitenkant) -> 35 pakhuizen, 585 AEWDoor's. Getest: beide vleugels met E open en dicht
      (`docs/lookdev/staldeur_open.jpg`). Nog: tussendeuren binnen, hijsdeuren boven (blijven vast).
      **(4) klaar 2026-11-27:** "dit deurtje" = het hekje van de oprit naar het bolwerk (stond vast open in
      SM_Poort_Dijkpoort_Oprit) -> los blad `SM_Poort_Hekje` (dijkpoort_voorpoort.py, plek in dijkpoort_hof.json "hekje")
      als AEWDoor `EWGate_Hekje_Bolwerk` (setup_hattem_gates.py): dicht, met E open naar de wegkant, weer dicht
      (`docs/lookdev/hekje_bolwerk_dicht_open_dicht.jpg`).
- [x] **H** Nog door muren kijken bij sommige huizen (12) en een muur die doorloopt (9) -> plekken nalopen.
      2026-11-27 nagefotografeerd: (9) en (12) hebben nu een dichte deur in het kozijn; (9) van binnen klopt (deur,
      muur, raam). (12) van binnen nog bekijken met de deur open (E) - de lichtstreep naast de dagkant is van buiten weg.
      **(12) klaar 2026-11-27:** van binnen bekeken met de deur open en dicht (`HuisKit_006355_Deur0`, kopgevel, de deur
      zit 6 cm van de binnenkant van de zijmuur -> van buiten lijkt het een gangetje, dat klopt): geen lichtlek, geen
      doorkijk (`docs/lookdev/feedback12_deur_binnen.jpg`). `ew.TestInteract` kiest nu het dichtstbijzijnde punt.
- [x] **H** Licht binnen: lichtinval klopt nog niet (10) en het is te donker in de huizen (11) -> belichting binnen
      (Lumen-instellingen, oogaanpassing, eventueel binnenlicht/haardgloed), meten met de rondgang.
      2026-11-27 onderzocht, nog niet opgelost: op dezelfde plek/tijd zijn mijn opnames veel lichter (helderheid 83-103)
      dan die van de gebruiker (11 bijna zwart). ew.Cam is een camera-cut (oogaanpassing springt meteen); met de
      spelercamera na binnenlopen gaat het van 66 naar 103 in ~3 s; dezelfde schaalbaarheid (sg.* = 2, Lumen aan).
      Zo donker als op de foto krijg ik het niet. ❓ Gebruiker: blijft het ook na 5-10 s binnen staan zo donker? Een
      ew.Shot na even wachten helpt. Mogelijke oorzaken: Lumen-oppervlakcache na lang spelen, oogaanpassing te traag
      (AutoExposureSpeedDown), MinEV -1,5. Ook: binnen botst de derde-persoonscamera tegen balken (eigen punt).
      **Klaar 2026-11-27 (vervolg):** (11) nagedaan met de spelercamera in het huis bij (6159, -7417): helderheid 2-4 (zwart,
      zoals bij de gebruiker; Lumen convergeert wisselend, een andere run gaf 39). De belichting stopte op MinEV -1,5
      (gekozen voor donkere nachten). Nu overdag `ew.ExposureMinEVDag` -3, geleidelijk met het daglicht; 's nachts blijft
      -1,5 (nacht nagemeten: 17-23). A/B -1,5/-3/-4/-5 in dat huis: 39/56/66/73. (10) de "lichtinval" was een grote
      witte wolk: volumetrische mist die door de zon via deur/raam oplicht en door het grove mistraster ook boven tegen
      de achterwand lekte (r.VolumetricFog 0 bevestigde het). Nu zon `VolumetricScatteringIntensity` 0,3
      (`ew.SunFogScatter`) + `r.VolumetricFog.GridSizeZ=128`: een subtiele zonnestraal naar de vloer
      (`docs/lookdev/lichtinval_voor_mistraster.jpg` -> `lichtinval_na.jpg`). Ook het halfdoorzichtige glas (7) laat
      nu licht binnen.
- [x] **H** Ramen: van binnen nog niet naar buiten kunnen kijken (7) -> glas-in-lood doorzichtiger / ruiten.
      **Klaar 2026-11-27:** M_EW_GlasInLood is Masked (Nanite kent geen translucent) met een eigen tijdelijke dither
      (Custom: interleaved gradient noise + StateFrameIndexMod8; TSR middelt het): parameter "Doorzicht" 0,5 van het glas
      valt weg, het lood blijft dicht, tweezijdig. Van binnen zie je de straat (`docs/lookdev/glas_doorzicht_v1.jpg`).
      `setup_building_materials.py --glas` maakt alleen het glas opnieuw. Let op: de eerste keer na de wijziging
      compileren de Nanite-shaders lang (in PIE kwamen er ~1 min geen screenshots). Verfijnen ❓: Doorzicht per huis
      (rijk = helderder glas), lichte vervorming/wazigheid van handgeblazen glas.
      2026-11-27: M_EW_GlasInLood is ondoorzichtig (donker glas + glans), en alle meshes met glas zijn Nanite (geen
      doorzichtige materialen op Nanite). Plan: ruiten als eigen niet-Nanite bouwsetonderdelen (SM_Kit_Glas_<maat>,
      kit_houses_1535.py) met een doorschijnend materiaal (licht + vage vormen, geen helder glas: 1535), lood als
      opaak masker; 's nachts kaarslicht behouden. Daarna prestatie meten (veel ruiten in beeld).
- [x] **H** De smid vliegt (5). **Klaar 2026-11-27:** hij liep tegen het blok van het aambeeld en stapte erop (laag
      genoeg om op te stappen) -> aambeeld `can_character_step_up_on = Nee` (setup_npcs.py); bij het bijschuiven
      negeert een werker kleine voorwerpen op zijn plek (< 1,5 m) zodat hij er niet bovenop gedrukt wordt. Getest: z 565
      (grond), 0 cm van de plek, hamert op het aambeeld.
**M:**
- [x] **M** Kan niet in het huisje (1, waakhuis bij de Dijkpoort); kanon niet te gebruiken (2); kopen op de markt (15,
      hoort bij de interactie-punten van 2026-11-26).
      **(1) klaar 2026-11-27:** het "huisje" is het trappenhuis op het bolwerk (`dijkpoort_bolwerk.py`). (a) De UCX van
      het dak begon 0,4 m onder de dakrand = 1,75 m boven de vloer, over het hele huisje en de deur -> de capsule (1,92 m)
      kon er niet in; nu op de dakrand (2,05 m). (b) Onderaan de keldertrap stootte het hoofd tegen de gewelfrand ->
      trapgat tot y -7,3 en het huisje 0,45 m langer. Getest met `ew.WalkTest`: naar binnen, trap af tot de keldervloer,
      weer op en naar buiten. Nieuw: `ew.Trace x y [z0] [z1]` (logt wat een lijn omlaag raakt; voor onzichtbare botsing).
      **(2) klaar 2026-11-27:** `AEWCannon` (C++) op de voet van de bussen van het Dijkpoort- en Nieuwstadbolwerk
      (`Tools/Unreal/setup_cannons.py`, uit bridges.json): [E] "Bus afvuren" -> flits, knal (`SW_Kanonschot`, synthetisch:
      `Tools/Audio/gen_kanonschot.py`), kruitrook (`M_EW_Kruitrook`, bolletjes die uitdijen en vervagen), een NPC in de
      buurt roept iets; daarna [E] "Bus laden" (4 s). Getest met `ew.Kanon` en `ew.TestInteract EWCannon` (opnames).
      Nog ❓: kruit/kogels uit de kelder nodig maken, laadanimatie, inslag van de kogel, de steenbus in de kelder (P1).
      **(15) klaar 2026-11-27:** `UEWShopComponent` (C++) hangt aan elke kramer uit `Config/EWWinkels.json` (Bakker brood 1,
      Kaasboer kaas 2, Visvrouw vis 1, Groenteboerin kool 1, Marktvrouw appels 1, Pottenbakker kom 2, Eierboerin eieren 1
      stuiver ❓ prijzen). Tijdens "Verkopen": [E] "Kopen: Brood (1 stuiver)"; stuivers uit de beurs, waar in de inventaris
      (7 nieuwe `DA_Item_*`, `Tools/Unreal/setup_market_items.py`, buidel/rug), brood via de economie (prijs + voorraad);
      te weinig geld / brood op / vol / niet aan het verkopen -> zin van de kramer. Speler krijgt eenmalig 10 stuivers
      startbeurs ❓. Getest in PIE (`ew.Koop <kramer>`, `ew.Geld <n>`): brood + kaas gekocht, derde koop geweigerd.
      `ew.TestInteract` zoekt nu ook op rolnaam. Nog: kopen zichtbaar maken (waar in de hand), afdingen, meer waren per kraam.
- [x] **M** Stuk steen loopt over de trap (3, Dijkpoort-hofje); het hek sluit niet mooi aan op het poortje (16).
      2026-11-27: (16) kerkhofpoort: het blad hing 55 graden schuin tussen de palen -> 90 graden, plat aan de paal
      (later een echt werkend hek als AEWDoor). **(3) klaar:** lijnen vanaf de camera raakten Bolwerk_Dijkpoort: de
      zandstenen rondlijst liep langs de westflank dwars over de opening van de toegangstrap (de opening werd alleen uit
      de muur gesneden) -> lijst onderbroken bij ACCESS_X (dijkpoort_bolwerk.py); nagefotografeerd. Mijn eerste gok (de
      waterlijst van de voorpoort) was fout - les: eerst de lijntest, dan pas repareren.
- [x] **M** Handen van de vrouwenmodellen kloppen nog steeds niet (14; zie handen 31/32 van 2026-11-26).
      **Klaar 2026-11-27:** oorzaak = de stap "EW Handen naar bron" (setup_metahuman_hands.py, 2026-11-13 voor de smid)
      zette ook bij Ada (vrouwelijk MetaHuman, kleiner dan de mannequin) de handen 1:1 op de mannequin-plek en -stand:
      armen wijd van het lijf, slap afhangende pols. Nu per retargeter: Ada FK (0/0), Taro en de speler blijven 1/1.
      Close-ups voor/na (praatgebaren op de markt, Weduwe die thuis eet: broodje bij de mond). De gespreide vingers bij
      praatgebaren zitten in de animatie zelf (bij de mannen net zo) -> blijft bij (31/32) voor vingerhoudingen.

### Feedback van de gebruiker 2026-11-26 (52 screenshots, `Saved/Feedback/2026-11-26/lijst.md`) — eerst doen
Per punt: (nr) opmerking -> wat Claude op de screenshot zag. Camera terugzetten met het `ew.Cam`-commando uit lijst.md.
**Eerst (afspraak 2026-11-26, "hoe voorkomen we dit"):**
- [x] **H** Automatische controles: (a) ~~stadsmuur/poorten: lijnen langs de hele muur -> kieren en doorloopbare plekken~~
      **klaar 2026-11-26**: `Tools/Unreal/audit_wall.py` -> docs/audit/muur_<datum>.md (23 -> 0 kieren); (b) ~~lichtlek per huis~~ **gebouwd 2026-11-26**: `Tools/Unreal/audit_light.py` -> docs/audit/licht_<datum>.md
      (punten binnen, lijnen in zonrichtingen, alleen punten die rondom door het eigen huis zijn ingesloten; `--only id`
      logt elk lek in huis-assen). Na correcties (kozijnhoogte, insluiting) **4 huizen met 1-3 lijnen**: kier dak/muur
      bij trapgevels (006590, 006693, 006553, 005965) -> nalopen. Geometrisch dus vrijwel dicht: de lichtbundels en
      -vlekken binnen uit de feedback (17, 18, 44) zijn waarschijnlijk schaduw/Lumen-lekken (render), niet gaten ->
      volgende stap: dezelfde plekken met `r.Shadow.Virtual` / Lumen-instellingen bekijken.
      (c) **gebouwd 2026-11-27**: `Tools/Unreal/audit_props.py` -> docs/audit/props_<datum>.md. Na het wegfilteren van
      bewust niet-botsende dingen (bomen: stamcilinder in AEWScatterCell; EWSeat-kubussen; gras/vuil/decals) blijft
      over: 1 van 152 schragentafels, 5 huizen zonder bouwset-deur (005882, 005926, 006379 smidse, 006737, 006751 ->
      nakijken of ze een eigen deur hebben). Deurbladen botsen niet: getest met botsing = NPC's 5-11x vast tegen 1x
      (blad niet in de navmesh, alle bereikbare voordeuren staan open) -> `ew.KitDoorCollision` standaard 0; deuren
      staan nu 92 graden open (plat tegen de muur). Hoefstal (36), wasgoed (21), lage muur (47): de meshes hadden wel
      botsing, maar de UCX-vormen dekten dat deel niet -> hoefstal: 2 wanden in de huis-collision (`c.extra_coll`);
      wasgoed: wand onder de lijn; (47) was de tufstenen poortvoet die dwars door de poortopening liep (ook visueel
      fout) -> nu onderbroken bij de doorgang. **Getest met `ew.WalkTest` (nieuw):** poort: 18,6 m vrij naar buiten;
      wasgoed: na 2,4 m tegengehouden; hoefstal dwars: tegengehouden (vrij lopen ter controle 300 cm/s).
      **Afgesloten 2026-11-28:** opnieuw gedraaid na de feedbackronde: licht 6 restmeldingen (geen echte lekken, in beeld),
      voorwerpen: alleen 28 stoofpotschijven (horen niet te botsen) en 1 van 152 schragentafels; deurloos alleen de smidse
      (open werkplaats). `docs/audit/licht_2026-11-28.md`, `props_2026-11-28.md`.
- **Testgereedschap 2026-11-27:** opnames ver van de speler misten gebouwen (World Partition laadt rond de camera,
  dat duurt 5-20 s; na `ew.Cam` + 3 s stond de Nieuwstadpoort er niet) en `HighResShot` via `GEngine->Exec` ving soms
  de editorviewport (het "extra beginbeeld" in elke reeks). Nieuw: `ew.ShotLoaded [max_s]` wacht op World Partition
  (+1,5 s) en schiet via de spelercontroller. Vanaf nu in alle rondgangen gebruiken; eerdere opnames ver van het
  startpunt zijn niet betrouwbaar. lichtlek per huis (zonlicht binnen zonder raam/deur); (c) lijst props zonder collision en huizen zonder
      deur/ramen/binnenkant; (d) hoogtekaart scannen op moderne rechte wegen/dijken. Uitvoer als rapport in docs/audit/.
- [x] **H** Vaste rondgang op spelerhoogte (~30 punten: poorten, muur, markt, elk huistype van binnen, boerderijen),
      screenshots op volle resolutie, voor/na vergelijken; bij elke wijziging aan wereld/gebouwen draaien.
      **Gebouwd 2026-11-27:** `Tools/Unreal/tour.py make|collect` (40 punten uit de kaartdata, ooghoogte 1,65 m,
      `ew.Cam ... vrij` schuift uit muren/bomen, `ew.ShotLoaded`) -> Saved/Tour/<datum>_<label>/ + docs/tour/<datum>.jpg.
      Eerste ronde: lichtbundels in huis 006590 (trapgevel-kier, zie lichtcontrole), smidse en huis 006257 van binnen
      leeg/zonder zoldering, rij lichtvlekjes langs de muurvoet in huis 006209 (nakijken), markt-punt moet op het
      marktplein (OLD_CENTER valt in een huis), IJssel-punt ziet de rivier niet.
      Basis vastgelegd: docs/tour/2026-11-27_basis.jpg (34 van 40 punten goed). Nieuw gezien: ~~zwart vlak bij muur_18~~ (geen fout: het tourpunt viel in de kasteelhal,
      je zag het raam van binnenuit; punt verplaatst). Nog verkeerde punten: Dijkpoort binnen (in een huis), Hoenwaardsche poort binnen,
      muur_08, kerkhof, huis 006441 (in de muur), boerderij_09 (in een struik) -> vaste plekken geven.
      Ook opgehelderd: de "lichtbundels" in 006590 kwamen van een tourpunt in de dubbele scheidingsmuur (brede huizen zijn
      2-3 panden); binnenpunten nu midden in het eerste pand. Bekend: soms is één opname het beeld van de editorcamera
      (vaak #2) -> ShotLoaded nakijken. Les: bij elke opvallende opname eerst nagaan of de camera goed stond.
- "Klaar" = van dichtbij, van binnen, van opzij en op ooghoogte bekeken en geprobeerd (ertegen lopen, zitten, gebruiken);
  wat de speler nog niet kan staat als bekend gemis op de roadmap. De speelrondes van de gebruiker (`ew.Shot`) zijn
  steekproeven, niet structureel: de loop wacht er nooit op; bij elke tik kijkt Claude of er een nieuwe map in
  `Saved/Feedback/` staat en zet die punten op de roadmap.
**H — gaten, door muren lopen/kijken, dingen die "kapot" ogen:**
- [x] **H** Stadsmuur: kieren en naden tussen muurstukken en waar de muur tegen de poorten loopt (10, 15, 49); licht
      door een punt van de muur (12); bij (47) loop je door de borstwering heen. -> muurstukken laten overlappen of
      afsluiten aan de poorten, collision nalopen.
      **Deels klaar 2026-11-26:** oorzaak van de spleten (15, 49) = buurstukken met een ander hellingshoek (tot 7 graden)
      draaien om hun midden -> bovenaan een wig tot 0,85 m. Nu: hoogtes als gladde ketting (max 0,8 graden verschil
      tussen buren) + 5 cm overlap; controle 0 kieren, (15)/(49) nagefotografeerd: dicht. ~~(12) lichtnaad~~ **klaar
      2026-11-27**: de naad zat achterin de wachtnis van de doorgang (boolean-rand); nis + trapdeur kregen een zandstenen
      boogrand en de nis een dichte achterplaat (gate_passage.py, alle poorten), nagefotografeerd. Nog open: (47) door de lage muur lopen bij de Nieuwstadpoort (collision),
      (10) nagekeken 2026-11-27: muur sluit zonder kier aan, de poort steekt voor de muur uit (schaduwrand, hoort zo) -> afgesloten.
- [x] **L** Weergang: treden van ~0,6 m bij twee hoeken aan de steile kant bij de Molentoren (s 49 en 97) en 0,4 m bij de
      Bolwerkstoren (prijs van de ketting zonder wiggen) -> traptreden in de weergang of een hellend hoekstuk.
      **Klaar 2026-11-28:** `Tools/Unreal/setup_wall_steps.py` zoekt in walls.json de naden hoekstuk/recht stuk met een
      trede >= 0,30 m en legt op het lagere vlak zandstenen treden (engine-kubus, MI_Zandsteen, max 22 cm, 30 cm diep, volle
      weergangbreedte): 4 naden (hoeken R41 s 48,5 en R28 s 96,7, elk 0,57-0,66 m) -> 2 treden per naad. `ew.WalkTest`
      vanaf beide hoeken naar beide kanten: 816-856 cm in 2 s (vrij, niet tegengehouden), hoge kant +0,66 m gehaald.
      Bolwerkstoren 0,40 m blijft: onder de stapgrens (45 cm), loopbaar. (`docs/lookdev/weergang_treden_molentoren.jpg`)
- [x] **H** Huizen van binnen: bij de deuropening kijk je door de muur naar buiten (16); bij vakwerk/houten huizen loopt de
      muur door terwijl de deur open staat en kun je de deur niet dicht doen (19); scheve houten ramen/deuren laten een
      zwarte kier zien omdat de stenen opening recht is (20); een scheve deur met een blok ervoor (13); huis waar je niet
      in kunt (14); huis zonder voordeur (43); huis zonder ramen van binnen terwijl er buiten wel ramen zijn (41/42);
      zon schijnt door de muur naar binnen (44).
      **Deels 2026-11-27:** (19) en (41/42) opgelost: bij vakwerkgevels werden deur- en vensteropeningen niet uit de
      vulling gesneden (alleen bij baksteen) -> dichte muur achter de open deur, van binnen geen ramen. Nu `openings_vak`
      in hattem_houses.py (huizen met binnenkant); Blender-straaltest oud/nieuw + nagefotografeerd (deuropening open,
      van binnen naar buiten kijken). **(13), (14), (16), (43) klaar 2026-11-27:** open deur draaide met kozijn en al
      naar binnen (kale opening, 15 cm kier) -> bouwset heeft nu `_Kozijn` + `_Blad`, alleen het blad draait; ramen en
      deuren in baksteen bij huizen met binnenkant dwars door de muur (was een nis van ~10 cm); kist/bedstee wijken
      voor achterdeuren. Alle vier nagefotografeerd. Nog: 5 huizen zonder bouwset-deur (controle props) nakijken.
      **Deels 2026-11-26:** (20) lichtspleet langs scheve kozijnen: het huis wordt vloeiend vervormd, het kozijn draait
      star mee -> nu anker op halve hoogte + kozijn 2x6 cm ruimer dan de opening: spleet weg (nagefotografeerd). Nog:
      lichte naad in de hoek zijmuur/voorgevel (huis 006502, `ew.Cam 10085 10804 653 20 -15 90`, links van het raam) en
      de 16 huizen uit docs/audit/licht_<datum>.md nalopen.
      **Lichtaudit 2026-11-28 (alle 195 huizen, na de nieuwe huizen-run):** nog 6 huizen met 1-18 van ~800 lijnen; in
      beeld gecontroleerd (`docs/audit/licht_2026-11-28_controle.jpg`): 006590 = meetpunt buiten het huis in een spleet
      tussen twee gevels (vals, zoals eerder), 006469 geen lek te zien, 006275 = zon door het bovenlicht van de deur
      (echt). -> lichtlek afgesloten. **Rest klaar 2026-11-28:** huizen zonder bouwset-deur = 12 weggelaten panden
      (bestaan niet) + de smidse 006379 (open werkplaats, bewust zonder deur); naad 006502 om 11 en 16 uur nagekeken: de
      lichte streep is zon door het raam op de dagkant, geen naad (`docs/lookdev/naad_006502_11u_16u.jpg`).
- [x] **H** Licht binnen: de lichtinval klopt niet (17, 18) en er hangt iets als een rookwolk in huis (18/19: Lumen-
      vlekken / dichte mist binnen). -> Lumen-instellingen voor binnen, mist binnen uit, binnenmuren dikker (lichtlek).
      **Opgelost 2026-11-27 als bijeffect van (43):** de ramen waren van binnen dicht (alleen een nis), dus de kamers
      kregen geen daglicht en Lumen gaf vlekken + getrapte lichtbundels. Met echte vensteropeningen is (18) nagefotografeerd
      een normaal belichte kamer (zachte zonnebundel door het raam). (17) "overbelicht buiten": gemiddelde helderheid
      206 -> 104 op dezelfde plek/tijd; de oogaanpassing na een donker huis is met lichte interieurs veel kleiner.
      Nog (L): rookpluimpjes bij de schouw nakijken (rook hoort de kap in).
- [x] **H** Door dingen heen lopen: de hoefstal/travalje bij de smidse (36), handdoeken/was aan de lijn (21: ook geen
      beweging), de borstwering (47). **Klaar 2026-11-27** (zie controle (c)); was laten bewegen bij aanraken nog open. -> collision op props, wasgoed als doek (cloth) of in elk geval botsen.
- [x] **H** De hoogtekaart (AHN, nu) bevat moderne autowegen/dijklichamen buiten de stad (50): voor 1535 wegpoetsen.
      **Klaar 2026-11-27:** controle `Tools/Terrain/audit_heightmap.py` (rest na mediaan 31 m, lange smalle stukken ->
      docs/audit/hoogtekaart_<datum>.md + kaartje), gekoppeld aan NWB-straatnamen en DIJKEN_1535.md. Weglichamen van
      Hoenwaardseweg (feedback 50), Jaagpad, Hertog Willempad, Koeweg en Stralsund platgemaakt (stap 3c, tot 1,84 m
      omlaag; oude dijken K1-K3, Dijkpoort en stad +30 m niet aangeraakt), landschap bijgewerkt
      (update_hattem_heights.py), begroeiing opnieuw. Nagefotografeerd: plek 50 is nu een karrenspoor op het maaiveld.
      Rest: 2 ruggen ~30 m naast het oude kanaal (andere kade) en rechte perceelsloten -> L, later nalopen.
- [x] **H** Een weg loopt door het water (1). **Klaar 2026-11-27:** de NWB-lijn van de Geldersedijk kruiste bij de
      Dijkpoort de gracht 30-50 m naast de brug (moderne aansluiting). In landmask + groundmask3 binnen 100 m van de poort
      weggelaten; nieuwe verbinding brug -> begin Gelderse Dijk (DIJKPOORT_LINK). Oude wegen stoppen nu aan de oever
      (beken Molecaten/Eijerdijk = doorwaadbare plaats). Nagefotografeerd. Nog: een houtwal kruist de dijkweg ~60 m
      noordwest van de brug (L).
**M — interactie die de speler verwacht:**
- [x] **M** Zitten op bankje (11) en krukje (24); de haard gebruiken (25: warmen, koken); eten uit de pot met animatie
      en een pot die leger wordt als speler/NPC's eten (27); vis kopen (33: kopen van kramers in het algemeen); praten
      met NPC's (40: nu alleen poortwachter/tolgaarder); de poortwachter reageert niet als je de tol niet betaalt (7).
      **(24) en deels (11) 2026-11-27:** onzichtbare AEWSeat op alle 602 banken en krukken van de huizen (binnen en de
      gevelbanken; setup_hattem_deco.py `place_seats`): je zit naar de tafel als die binnen 1,3 m staat, een kruk anders
      naar de schouw (warmen), anders van de muur af; aan tafel kom je van achter de bank. Getest: `ew.TestInteract _Zit`
      -> zit=1, voeten 19 cm. Ook: oogaanpassing sneller (AutoExposureSpeedUp 2 -> 3,5): 7 s na binnenkomen helderheid
      52 i.p.v. zwart. **(11) en (24) klaar:** de stenen bank in het Dijkpoort-hof kreeg ook een AEWSeat
      (dijkpoort_voorpoort.py -> dijkpoort_hof.json "bank" -> setup_hattem_gates.py `bank`; zit=1, heup op zithoogte);
      het krukje van (24) staat in huis 006023 bij de schouw: `ew.TestInteract _Zit` -> HuisDeco_006023_15_Zit, zit=1.
      **(25) en (27) 2026-11-27:** `AEWHearth` (C++) bij elke brandende schouw (28, setup_hattem_deco.py): [E] "Warmen"
      (koud-gebaar, Cold -50) en [E] "Eten uit de pot" (eetbeweging, Hunger -40, 4 porties; leeg -> "De pot is leeg").
      NPC's die thuis gaan eten nemen ook een portie (EWDailyRoutineComponent, haard binnen 8 m); na 6 uur 's ochtends
      op een nieuwe dag is de pot weer vol. Tag EW_Warmte. Getest met `ew.Haard eet|warm` en `ew.TestInteract _Haard`:
      4 -> 0 -> leeg, volgende dag weer 4. Nog ❓: de stoofpot in de ketel zichtbaar lager (aparte mesh), Cold/Hunger
      van de speler doen nog niets (geen systeem dat ze laat oplopen), echt koken (ingrediënten in de pot).
      **(40) 2026-11-27:** 27 nieuwe gespreksprofielen in Config/EWGesprekken.json (3-4 zinnen per rol, Hattem 1535:
      kramers, smid(sknecht), waard, dienstmeid, koster, pastoor, boer(in), knecht, varkenshoeder, koopman, molenaar,
      metselaar, timmerman, tuinvrouw, huisvrouw, buurvrouw, weduwe, poortwachters Hoenwaard/Waterpoort); setup_npcs.py
      koppelt elk profiel aan de NPC met dezelfde naam. Getest: smid (wisselende zinnen), pastoor. Bij kramers liggen
      [E] Kopen en [E] Praten vlak bij elkaar (richten bepaalt welke) ❓ later één menu.
      **(7) 2026-11-27:** `AEWTollCheck` (C++) in de doorgang van de Dijkpoort (setup_hattem_gates.py `tolcontrole`):
      feit TolBetaald_Dijkpoort = 0 en de poortwachter binnen 30 m -> "Halt! Eerst het weggeld..." (ondertitel, hij kijkt
      je aan) en je staat weer in het hof; is de wacht weg (eten), dan glip je erdoor. Getest: zonder betalen na 5 s
      lopen 1 m terug, na `ew.Talk Tolgaarder_Dijkpoort` 23 m de stad in. **Tol kost nu geld:** gespreksregels kregen
      `cost` (stuivers) + `no_money` (EWConversationData/EWTalkComponent); de tolgaarder vraagt 1 stuiver (getest: 10 ->
      9, daarna door de poort); zonder geld weigert hij en houdt de wacht je tegen (getest met `ew.Geld -100`). ❓ 1535: een duit
      (1/8 stuiver) voor voetvolk; er zijn nog alleen stuivers. Nog: andere poorten.
- [x] **M** Put zonder water (22/23); je kijkt door de lege pot heen (26: pot zonder binnenkant/achterkant).
      **Klaar 2026-11-27:** het putwater lag op -1,0 m, onder het landschap dat door de put loopt -> +0,15 m (0,75 m
      onder de rand); MI_Pekel blauwgroen en glanzend (put en trog lezen nu als water); ketel in de schouw kreeg een laag
      stoofpot (was een open schil). Nagefotografeerd. Was laten bewegen bij aanraken (22) staat bij "door dingen lopen".
**M — NPC's:**
- [x] **M** Handen in de animaties staan niet goed en daardoor ogen bewegingen en lopen onnatuurlijk (31, 32).
      **Klaar 2026-11-28:** oorzaak: Kimodo levert de vingers bijna gestrekt (10-20 graden), op de MetaHumans werd dat een
      stijve, gespreide hand (opname bij de viskraam). `Tools/Animation/bvh_to_fbx.py` `curl_fingers`: vaste ontspannen
      buiging per kootje (2/3/4 = 22/30/16 graden x wijs 0,8 .. pink 1,25; duim 8/14), buigas per bot zo dat de top in de
      T-pose (handpalm omlaag, nagemeten) omlaag gaat; T-pose-beeld blijft vlak zodat de retarget de kromming overneemt.
      Getallencontrole: wijsvingertop 16,6 -> 13,0 cm voor de pols, links/rechts gespiegeld. Blender 5: f-curves via de
      channelbag (`action_fcurves`). 56 BVH's opnieuw omgezet, 47 AS_KM_* opnieuw geretarget (let op: `--force` zonder
      `--only` botst op de oude map `gebaar_zucht_v1` met dezelfde namen). Nagefotografeerd: smid en speler met ontspannen
      gekromde vingers (`docs/lookdev/handen_gebogen_vingers.jpg`).
- [x] **M** Mond beweegt niet bij praten (34): lipsync/kaakbeweging bij ondertitels.
      **v1 2026-11-27:** bij elke ondertitel zoekt UEWSubtitleSubsystem de spreker (SpeakerName, dichtst bij de speler) en
      laat UEWAppearanceComponent::Talk de mond in een lettergreepritme (4,5/s onder een woord-omhullende) bewegen via de
      MetaHuman-morphs `jaw_open` + `mouth_lowerLipDepress_left/right` (gewichten 1,6/1,2, `ew.TalkMouth`); het kaakbot
      zelf beweegt niet (dat zet RigLogic). Nagemeten met `ew.Praat [s] cam` (camera voor het gezicht van de speler):
      lippen gaan zichtbaar open/dicht (`docs/lookdev/mond_praten_v1.jpg`). Nog ❓: echte visemen uit de tekst, het
      kaakbot via een gezichts-AnimBP (curve CTRL_expressions_jawOpen), alleen LOD0 (verder weg geen beweging).
      Ook: `ew.CamNPC` kreeg een 5e argument (richthoogte, 70 = gezicht).
- [x] **M** Kramers blijven handgebaren maken terwijl ze niets zeggen (35): verkoop-lussen rustiger, gebaren alleen bij
      een praatje/klant. **Klaar 2026-11-27:** VERKOPEN_ANIMS = armen over elkaar + waren schikken (pak op/zet neer);
      praatgebaren alleen via MaybeServe/MaybeChat. Nagefotografeerd (Marktvrouw gevolgd).
- [x] **M** Smid: hij slaat in de lucht/op een ton, het aambeeld mist (37); hij is nooit klaar en doet alleen slaan (38):
      werklus met meer stappen (vuur oprakelen, blaasbalg, afkoelen in de bak, product wegleggen) en een eind.
      **(38) 2026-11-27:** vier nieuwe Kimodo-bewegingen (kimodo_prompts.json smid_blaasbalg/vuur/afkoelen/wegleggen,
      3 varianten elk, gekozen op voorbeeldstroken -> `docs/lookdev/kimodo_smid_vuur_varianten.jpg`); de smid wisselt
      ~elke 16 s tussen hameren en die vier (setup_npcs.py `SMID_ALTS`, AltAnimations). Gevolgd in het spel
      (`docs/lookdev/smid_werklus_v1.jpg`, log: hameren -> vuur -> afkoelen). Het "eind" = zijn dagschema (eten/naar huis).
      Nog: tang/pook i.p.v. de hamer bij afkoelen/vuur (rekwisiet per lus), een echte haard + blaasbalg in de smidse om
      naar toe te werken, vonken bij het hameren.
      2026-11-27 (37): de smid stopte 16 cm voor zijn plek (aambeeld op 63 i.p.v. 50 cm) -> NPC's met een kijkdoel schuiven
      bij aankomst het laatste stukje (<45 cm, met sweep) naar de exacte werkplek (EWDailyRoutineComponent::Arrive); nu
      "nog 0 cm"; nagefotografeerd (hamert op het aambeeld). (38) werklus blijft open.
**M — gebouwen en dingen die onaf zijn:**
- [ ] **M** Huis bij de brug (Dijkpoort-buiten): hout steekt door het raam, het raam is niet doorzichtig (2); de
      houtopslag aan de zijkant heeft geen deur (3); de slagboom staat verkeerd gedraaid (4).
      2026-11-27 (2): de rechter schoor van het waakhuis liep dwars door het venster -> weg; het glas blijft dicht (het
      waakhuis heeft geen binnenkant). gate_surrounds_1535.py draaide niet meer (MI_EikenProp ontbrak in de
      materiaallijst sinds props_1535 Eiken omzet) -> toegevoegd.
      2026-11-27 (4) nagekeken van bovenaf: de boom ligt open langs het begin van de weg (paal bij het veldeinde van de
      brug). ❓ Vraag aan de gebruiker wat er verkeerd is: dicht over de weg (tol) of aan de andere kant?
      **(4) 2026-12-01 (keuze Claude, nacht met akkoord; ❓ oordeel gebruiker):** de boom kan nu draaien: `AEWTurnBar`,
      begint open, speler opent/sluit, stand in de savegame, gaat even open voor een lopende NPC. Model in tweeen
      (`SM_Poort_Slagboom` = palen, `SM_Poort_Slagboom_Boom` = balk met botsing), drie stuks geplaatst met
      `setup_hattem_turnbars.py`; `docs/lookdev/slagboom_draait.jpg`. Getest aan de Dijkpoort: open/dicht, speler
      geblokkeerd/erlangs, opslaan/laden beide kanten, lopend testpersonage. **Vervolgtest:** E deed eerst niets (het
      punt zat in het botsingsblok van de losse paal; nu 140 cm hoog) en werkt nu (`ew.TestE`). Speler in de weg: de balk
      wacht (-72 graden) en draait daarna door. **Crash opgelost:** boom dicht en dan ver weg gaan -> de timer liep door
      zonder wereld. Na uitladen en terugkomen is hij nog dicht. Alle drie de poorten bekeken
      (`docs/lookdev/slagboom_drie_poorten.jpg`). Stilstaand testpersonage: boom blijft
      dicht (controle: lopend op dezelfde plek -> open). **Echte NPC's:** zondag 7.30 ging de dichte boom bij de Dorppoort
      drie keer open en weer dicht.
      Nog bij (2): binnenkant voor het waakhuis, pas dan doorzichtig glas.
      **(3) klaar 2026-11-27:** de losse stapel brandhout tegen de zijgevel is nu een houtschuurtje (aanbouw 1,0 x 2,6 m
      met lessenaardakje van riet en een plankendeurtje aan de wegkant, brandhout binnen gestapeld;
      gate_surrounds_1535.py `waakhuis`; `docs/lookdev/waakhuis_houtschuur.jpg`). Het deurtje werkt sinds 2026-11-28 (AEWDoor).
- [x] **M** Stenen bij de brug hebben geen 3D-reliëf zoals de rest van de straat (5).
      **Klaar 2026-11-27:** MI_Straatkeien (bestrating van de Dijkpoort-doorgang en de oprit) kreeg dezelfde maat (3 m),
      tint (~28 % donkerder) en Nanite-displacement als de keien van het landschap (straatkeien_dispsoft, midden 0,62,
      4,5 cm, alleen bovenvlakken; setup_gate_materials.py). Nagefotografeerd met de camera van de feedback
      (`docs/lookdev/keien_poort_reliëf.jpg`): de naad tussen poortvloer en straat valt bijna weg.
- [x] **M** Trappen die nergens heen leiden of niet af zijn bij de poort (6, 8).
      2026-11-27 nagekeken: steile trappen zonder leuning langs de muren van het voorpoort-hofje naar de weergang. Nog:
      met `ew.WalkTest` omhoog lopen en kijken of de weergang boven doorloopt (anders bordes/deur), leuning/touw.
      **Klaar 2026-11-27:** looptests: oosttrap E1 5,1 m omhoog tot het bordes op 4,5, NW-trap loop A 5,4 m omhoog (de
      trappen leiden wel naar de weergangen). Wat "niet af" oogde: smalle steile stenen trappen zonder iets aan de open
      kant -> eiken leuning (staanders + leuningbalk 0,95 m) aan de open kant van alle vier de lopen
      (dijkpoort_voorpoort.py `flight(..., rail_w)`; `docs/lookdev/voorpoort_trappen_leuning.jpg`). Zonder botsing: langs
      de oostmuur steken de pijlers van de muurbogen de trap in, met een botsende leuning paste de capsule (0,84 m) niet
      meer. ❓ Later: trappen breder (1,1 m) zodat de leuning ook kan botsen; loop E2 (naar 6,7) nog met een echte
      speler nalopen (de teleport-looptest viel er steeds naast).
- [x] **M** Glas-in-lood in de waterbak (9: verkeerd materiaal op het water van de drinkbak). **Klaar 2026-11-27:** de
      trog in het Dijkpoort-hofje (dijkpoort_voorpoort.py) had MI_GlasInLood als water -> MI_Pekel (en MI_Pekel in de
      materiaallijst van die generator, anders kreeg het water het standaardmateriaal); MI_Pekel tegel 0,03 + ruwheid
      0,15 (setup_hattem_market.py). Nagefotografeerd. Les: een nieuw materiaal in een generator ook in diens
      materiaallijst zetten en de export-json controleren.
- [x] **M** Vierkante gaten in de kerktoren (46: steigergaten? te groot/te regelmatig).
      2026-11-27: steigergaten 10 cm i.p.v. 14, 12 cm diep, ~half zoveel (hattem_church.py). Nagefotografeerd: klein en
      onopvallend. Nog: onder de galmgaten donkere schaduwvlakken met schuine randen (boolean/vervorming) -> nakijken.
      **Klaar 2026-11-27:** dat waren platte facetten van de vervormde muur (deform ~4 cm golf, snijraster 1,5 m) die bij
      lage zon elk een eigen tint kregen, ook de schuine "schaduwstrepen" vanaf de steigergaten -> hattem_church.py:
      gladde shading met scherpe randen vanaf 35 graden. Voor/na bij 17:30 (`docs/lookdev/kerktoren_facetten_voor_na.jpg`).
- [x] **M** Kanonnen zien er raar en onaf uit (48).
      **Klaar 2026-11-27:** `bus()` (hattem_gates_1535.py, ook gebruikt door dijkpoort_bolwerk.py) v2: ronde gegoten
      loop (24 zijden) met versterkingsringen, mondingsverdikking, uitgeboorde monding en knop; draaipennen in twee
      eiken wangen met dwarsregels; as en twee spaakwielen (10 spaken, naaf, velg, ijzeren band). As van de loop gelijk
      gehouden (AEWCannon-monding klopt nog). Nagefotografeerd op beide bolwerken (`docs/lookdev/bus_v2.jpg`).
- [x] **M** "Dit huis is leeg" (41; nummer in de lijst is 41, niet 39): huizen zonder inrichting nalopen.
      **Klaar 2026-11-27:** kleine huizen (< 2 m vloer na de deurstrook) kregen niets (006398) -> kist, kruk, bank of
      bedstee + NavLink; bewoonde huizen krijgen altijd een bedstee (zijmuur als de achtermuur een deur heeft). Bij het
      nalopen bleek de achterdeurregel (13) te ruim (zijdeuren telden mee: 75 bedsteden weg) -> alleen deuren in de
      achtermuur. Nagefotografeerd; (42) ramen binnen, (44) voordeur en (45) zon door de muur ook bevestigd opgelost.
- [x] **M** Gewassen van de boeren zijn minimaal (51); de boeren kunnen niet in hun huis (52: boerderijen hol maken,
      deur + NavLink).
      2026-11-27 (51): `Tools/Terrain/add_moestuin.py` voegt aan de bestaande erven een tweede rij bedden (36) en een rek
      stokbonen (26) toe, alleen op vrije plekken. (build_hattem_gehuchten.py opnieuw draaien verschoof een boerderij,
      omdat de erven op de veranderde hoogtekaart/wegen opnieuw gezocht worden -> teruggezet, niet meer blind draaien.)
      Nog: bonenrek oogt kaal van ver (meer/groter blad).
      **Bonenrek klaar 2026-11-28:** erf_1535.py `bonenstokken`: blad 8-12 cm (was 4-6) om de 2 rankpunten (was 3), meer
      peulen; 50k driehoeken. Op ooghoogte nagefotografeerd (`docs/lookdev/bonenrek_v2.jpg`): dichte groene zuilen.
      **(52) klaar 2026-11-27:** hattem_farm.py: deeldeuren open naar binnen (geen middenstijl, lage drempel), hol dak
      (twee dakschilden + kap boven het wolfeind; v1 had een plat "plafond" op 1,4 m), lemen vloer, botsing als wanden
      met een gat in de deel. Looptest: 15 m door de deeldeur naar binnen. Nog: inrichting (vee/stallen, haard, bedstee),
      NPC-boeren 's avonds binnen; de schaapskooi heeft nog een dichte botsingsdoos.
**L — wereld:**
- [x] **L** Geen brug naar de Dikke Tinne en niemand woont/werkt er (28).
      **Brug klaar 2026-11-28:** Brug_Kasteel (houten brug, 13,7 m) over de kasteelgracht in de poortas
      (build_hattem_bridges.py BRIDGES; kasteeleinde op de hoogte van het kasteelplein, zoals setup_hattem_castle.py dat
      bepaalt: 1,9 -> 4,1 m NAP, 16 %), met beschoeiing langs de gracht. Eerste versie lag 1,1 m onder de poortdrempel
      (je liep eronder door) -> opgelost. Looptest: 24 m in 7 s van de oever over de brug door de poort tot op het
      binnenplein (z 344 -> 502). `docs/lookdev/kasteelbrug.jpg`.
      **Kasteelvolk klaar 2026-11-28** (setup_npcs.py `open_space_npcs`): Poortwachter_Kasteel (hellebaard, binnen de
      poort, kijkt naar de brug, 5.30-21.30), Drost (bestuurt het kasteel: 's ochtends en 's middags op het plein, markt,
      kerk) en Knecht_Hertog (loopt kasteel - kasteelbrug - markt - Dijkpoort, 's avonds de herberg); slapen in huizen
      bij het kasteel (geen binnenkant). 38 NPC's. Wacht in beeld: `docs/lookdev/kasteelwacht.jpg`.
- [ ] **L** Ridders ontbreken (29); bomen in de stad ontbreken (30).
      **(30) klaar 2026-11-28:** build_hattem_scatter.py `build_stad_bomen` kreeg een pleinronde: eik/beuk midden op open
      pleinen (>= 9 m tot een gebouw, meest open eerst, 22 m uit elkaar, niet op de markt/bij kerk/kasteel; eigen rng en
      de gewone rng teruggezet). 12 bomen erbij (stad_bomen 10 -> 22). Let op: een volledige herberekening verschuift
      ook alle andere categorieen (scatter.json was ouder dan de huidige huizen/bruggen) -> alleen de nieuwe stadsbomen
      in de bestaande scatter.json gezet; een boom midden op de markt eruit (kramen van market_layout staan niet in
      blockout.json -> MARKT_RD). `docs/lookdev/plein_boom.jpg`. (29) ridders: krijgsvolk van de hertog is er nu
      (kasteelwacht met hellebaard, Knecht_Hertog; zie 28); harnas/helm hangt aan het "Kledingpakket 1500" (fase 3) ->
      daar als onderdeel toegevoegd. Dit punt blijft open tot het harnas er is.

### Verfijnen — doorlopend *(toegevoegd door de gebruiker 2026-11-23)*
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

### FASE 0 — Fundament  ·  *Mijlpaal M0: "Lopen op een vlakte"* — **bereikt 2026-10-30** (alleen DLSS wacht nog op de download van de gebruiker)
Doel: een schoon C++-project, een werkende pipeline en een meetbare basis.

- [x] Git-repo met LFS, `.gitignore` en `.gitattributes` voor Unreal en Blender
- [x] Context-systeem: `CLAUDE.md`, `STATUS.md`, `SESSION_LOG.md`, `DECISIONS.md`
- [x] **C++-project** `ExoWorld` (UE 5.8, Third Person-template), `.uproject` in de repo-root
- [x] Plugins aan: Enhanced Input, GAS, StateTree, Smart Objects, Mass, PCG, Motion Matching /
      Pose Search, Chaos Cloth, Water, Python Editor Scripting *(MetaHuman → fase 1; DLSS → zie hieronder)*
- [ ] DLSS-plugin van NVIDIA installeren (zit niet in de engine; tot die tijd TSR)
- [x] Projectinstellingen: Nanite, Lumen (software), VSM, Substrate, TSR
- [x] Renderingprofielen *Ultra / Hoog / Doel-PC* *(console-commando `ew.RenderProfile [naam]`;
      getest in de editor 2026-10-30: DoelPC past 11 cvars toe zonder waarschuwingen)*
- [x] C++-modulestructuur: `ExoworldCore`, `ExoworldGameplay`, `ExoworldWorld`, `ExoworldEditor`
      *(gebouwd en geladen in de editor, 2026-10-30)*
- [x] Contentmapstructuur per tijdperk en naamgevingsregels *(regels in CLAUDE.md; mappen Era1500/Era2026/Shared aangemaakt
      2026-10-30, met `.gitkeep` zodat lege mappen in git blijven)*
- [x] **Vlakte-testkaart** (`L_Proving_Flat`): 2×2 km vlak, zon/lucht/atmosfeer/wolken/mist,
      schaalreferenties (1 m kubus, deuropening 0,85×1,85 m, mens 1,70 m), debug-rastermaterialen.
      Gebouwd door `Tools/Unreal/setup_proving_ground.py`; collision getest door de gebruiker
- [x] Testkaart omzetten naar **World Partition** *(2026-10-30 in place via `WorldPartitionConvertCommandlet`;
      actors staan nu als externe actors in `Content/__ExternalActors__/Exoworld/...`)*
- [x] Testkaart-belichting kalibreren: echte zonsterkte (~75.000–100.000 lux) en vaste/gekalibreerde
      exposure, zodat de prestatie-baseline en de look representatief zijn *(toegevoegd 2026-10-30:
      kleuren ogen nu flets door auto-exposure met een zon van 10 lux)*
      *(2026-10-30: zon 100.000 lux, handmatige belichting f/16 · 1/100 · ISO 100 = EV 14,6,
      `r.EyeAdaptation.CachedLightingPreExposure=8` tegen het clippen van de Lumen-cache)*
- [x] Basispersonage (tijdelijk de UE-mannequin) met Enhanced Input: lopen, rennen, springen, camera
      *(rennen 2026-10-30: Shift/linkerstick-klik, 3,5 → 6,5 m/s met vloeiende overgang; getest door de gebruiker)*
- [x] **Blender-pipeline v1**: script dat een `.blend` headless exporteert (schaal, assen,
      naamgeving, LOD-check, collision) en een Unreal-Python-script dat automatisch importeert
      *(beide kanten getest in UE 5.8 / Interchange)*
- [x] Prestatie-baseline: GPU/CPU-frametijd + VRAM op de vlakte, vastgelegd in `docs/perf/`
      *(2026-10-30: DoelPC 1440p ~71 fps, GPU 12,7 ms, game thread 2,5 ms, ~2,7 GB VRAM voor het spel;
      `Tools/Scripts/Run-PerfBaseline.ps1`)*

### FASE 1 — De speler  ·  *Mijlpaal M1: "Een mens die echt loopt"* — **bereikt 2026-10-31** (prestatiemeting: `docs/perf/2026-10-31_1919_L_Proving_Flat_DoelPC.md`, 65 fps / GPU 13,8 ms)
- [x] Keuze camera: **derde persoon**
- [x] Derdepersoonscamera: schouder-offset, collision, lock-on voor gevechten, cinematische
      camera bij verkennen
      *(2026-10-30 gebouwd: `UEWCameraRigComponent` + `UEWLockOnTargetComponent` in ExoworldGameplay,
      oefenpoppen `AEWLockOnDummy` op L_Proving_Flat; V = schouder, middelste muisknop = lock-on.
      Getest door de gebruiker: "werkt super goed")*
- [x] `AEWCharacter` in C++ met GAS (`UEWAbilitySystemComponent`, attributen: gezondheid,
      uithoudingsvermogen, honger, kou, angst)
      *(2026-10-30: `AEWCharacter` in ExoworldGameplay met camera-rig, sprinten en `UEWAttributeSet`;
      sprinten kost uithoudingsvermogen (12/s, herstel 15/s na 1 s, uitgeput tot 25).
      BP_ThirdPersonCharacter is erop overgezet; het template-personage is weer origineel)*
- [x] **Motion Matching**-locomotie: lopen, sluipen, rennen, starten/stoppen, draaien, hellingen,
      trappen
      *(2026-10-30: Motion Matching-AnimBP uit het Game Animation Sample gemigreerd (`Tools/Unreal/migrate_gasp.py`),
      BP_ThirdPersonCharacter implementeert `BPI_SandboxCharacter_Pawn` (`setup_motion_matching.py` +
      `GetPropertiesForAnimation.dsl`), mesh = UEFN-mannequin. Wandelen (Alt) / rennen / sprinten met de
      GASP-snelheden. Starts/stops/pivots komen uit de PSD's. Sluipen/hellingen/trappen nog te testen)*
      Getest door de gebruiker: "het werkt goed" (2026-10-30)
      Hurken (C), hellingen 15/35 graden en de trap (met onzichtbare pawn-helling) getest: "werkt nu perfect"
- [x] Voet-IK, kijk-IK, ademhaling en vermoeidheid in de houding
      *(2026-10-30: voet-IK zit in de GASP-AnimBP. Kijk-IK, ademhaling en vermoeidheid in C++: de AnimBP is
      herouderd op `UEWAnimInstance`, die na de graph rug/nek/hoofd draait (kijkrichting camera, begrensd 70/35
      graden), de borst laat ademen (14 -> 45 per minuut) en bij lage stamina voorover laat hangen.
      Kijk-IK gezien in PIE; ademhaling/vermoeidheid nog te beoordelen door de gebruiker)*
      Gebruiker: "ziet er goed uit". Herstel na uitputting trager gemaakt (sprinten pas weer vanaf 50%).
- [x] Interactiesysteem (deuren, voorwerpen oppakken, zitten, ladders), data-gedreven via tags
      *(2026-10-31 afgevinkt: deuren, oppakken, zitten (bank) en ladders werken en zijn getest door de gebruiker)*
      *(2026-10-30: kern klaar — `UEWInteractableComponent` (tag + tekst), `UEWInteractorComponent` (kijkrichting,
      bereik, zichtlijn, prompt "[E] ..."), `AEWDoor` (draait van de speler af), `AEWPickup`. Tags
      Interaction.Door/Pickup/Sit/Ladder bestaan; zitten en ladders wachten op animaties (Game Animation Sample))*
- [x] **Contextuele animaties** bij interacties en contact met de wereld *(toegevoegd 2026-10-30 op verzoek
      van de gebruiker)*. Motion Warping zodat hand/voet precies op het object komt; animatie per
      interactietag (data-gedreven, zelfde systeem als de interactie):
  - [x] Contact met objecten: hand tegen een muur/deurpost als je ertegenaan loopt, wegduwen, schouder-botsing
        *(2026-10-30: hand tegen de muur via de lichaamslaag (traces vooruit/schuin, alleen langzaam en op de muur af);
        wegduwen en schouder-botsing nog niet. Wacht op test door de gebruiker)*
        *(2026-10-31: schouder-botsing (romp draait kort weg en buigt iets achterover als een schouder al lopend iets
        raakt; alleen bij het begin van het contact) en wegduwen: `AEWPushable` (kist 30 kg met natuurkunde), duwkracht
        ~400 N i.p.v. de engine-standaard, en de lichaamslaag zet twee handen op de kist en buigt voorover. Getest met
        `ew.TestWalk`: botsing langs de klimmuur bij 420 cm/s. Daarna: handpalmen anatomisch bepaald (duwde met de rug
        van de hand) en eigen framerate-onafhankelijke duw (30 kg ~ 1,2 m/s). Gebruiker 2026-10-31: "het werkt")*
  - [x] Deur openen en dichtdoen (duwen/trekken, links/rechts, deur draait mee met de hand)
        *(2026-10-30 basis: interactie-animatie per interactable (animatie, contactmoment, stand-afstand);
        de speler lijnt uit, speelt de animatie (DefaultSlot, dynamische montage) en op het contactmoment
        draait de deur. Deur = AS_OpenDoor. Nog: aparte trek-animatie, hand exact op de klink (Motion Warping))*
        *(2026-10-30: hand-IK op de klink, juiste hand per kant, open deur alleen van de duwkant, deur stopt
        tegen een lichaam. Gebruiker: "werkt goed genoeg". Later nog: echte trek-animatie en rechts-deuranimatie)*
  - [x] Iets oppakken (van de grond, van tafelhoogte, boven je hoofd) en neerleggen
        *(2026-10-31: `AEWPickup` kiest de animatie op hoogte: laag = hurken + opstaan (GASP-overgangen als één
        montage uit delen), hoger = reiken (PushButton_R / PressButton_L). De hand gaat naar de bovenkant van het
        voorwerp; de rug buigt voorover als de arm te kort is (`bReachWithBody`). Het voorwerp gaat mee in de hand
        en verdwijnt dan in de inventaris. Gemeten met `ew.TestInteract`: hand 9-18 cm van het doel op het
        contactmoment. Gebruiker 2026-10-31: "het werkt". Nog: neerleggen, tafelhoogte/boven je hoofd testen, zware voorwerpen (> 10 kg) met twee
        handen tillen (toegevoegd 2026-10-31: de zak meel van 25 kg gaat nu met één hand). Wacht op test door de gebruiker)*
        *(2026-10-31: neerleggen met G / D-pad omlaag: dezelfde hurk-animatie, hand naar de vloer voor de voeten, op het
        contactmoment ligt het voorwerp er (vorm uit `WorldMesh`/`WorldScale` van de itemdefinitie). Voorlopig de laatst
        toegevoegde stapel, een stuk per keer (kiezen komt met het inventarisscherm, fase 9). Kleine platte dingen laat hij
        vanaf ~25 cm los. Gemeten met `ew.TestPutDown`: onderkant precies op de vloer, hand 12-20 cm van het doel.
        Gebruiker 2026-10-31: "het werkt". Zware dingen met twee handen en op één knie: zie de backlog)*
  - [x] Iets aan- of uitzetten / bedienen (hendel, schakelaar, kaars, lantaarn, luik)
        *(2026-10-30: `AEWSwitch` (paal met knop en lamp, Interaction.Use, anim_PushButton_R, opgeslagen stand))*
  - [x] Parkour/traversal: over een obstakel springen (vault), op een rand klimmen (mantle), hurdle
        (het Game Animation Sample heeft hiervoor `AC_TraversalLogic` + chooser-tabellen)
        *(2026-10-30: eigen `UEWTraversalComponent` (C++) op willekeurige geometrie: scant voorkant, bovenkant,
        diepte en grond erachter; kiest hurdle/vault/mantle/hoge mantle (tot 2,6 m) en speelt de GASP-montages
        met Motion Warping (FrontLedge/BackLedge/BackFloor). Spatie. Testobstakels op L_Proving_Flat.
        Getest: "werkt nu goed" (na camera-fix en startmoment op afstand). GASP's eigen AC_TraversalLogic werkt alleen met LevelBlock_Traversable)*
  - [x] Klimmen: muren/randen beklimmen en langs een rand schuiven (FreeAnimationLibrary heeft klimanimaties)
        *(2026-10-30: `UEWClimbComponent`: richel grijpen (springend 2,2-3,4 m of vallend), hangen, schuiven (A/D,
        root motion), optrekken (W/spatie), loslaten (C). Grijpen vallend getest in PIE. Muurklimmen (vrij over
        een muur) en ladders nog niet: ladder-animaties zijn niet herhaalbaar op de plaats)*
        *(2026-10-31: clippen in de muur bij schuiven opgelost: de mesh schuift van de muur af tot knieën en voeten
        erbuiten blijven; gemeten met `ew.TestClimb`. Schuifstappen vloeien in elkaar over, ook optrekken zonder
        clippen. Gebruiker 2026-10-31: "het werkt perfect". Vrij over een muur klimmen staat in de backlog)*
  - [x] Zitten en opstaan (bank, stoel, grond), ladders op en af
        *(2026-10-31 afgevinkt voor bank en ladder (getest: "werkt perfect"); zitten op de grond staat in de backlog)*
        *(2026-10-31: zitten op een bank/stoel: `UEWSitComponent` + `AEWSeat` (bank 160 cm, zithoogte 45 cm, op
        L_Proving_Flat bij x=-600, y=-350). Geen animatie voor gaan zitten: omdraaien -> begin van GASP-hurken tot
        zithoogte (voeten schuiven naar de zitplek) -> AS_Sit_01 als loop; opstaan = GASP opstaan-uit-hurken met een
        stap naar voren. E, spatie of vooruit = opstaan. Getest met `ew.TestInteract EWSeat` (screenshots zittend en
        opstaand). Gebruiker: "ziet er supergoed uit"; voet die na het opstaan op de bank stond is opgelost.
        Nog: zitten op de grond, andere zithoogtes dan 45 cm, ladders)*
        *(2026-10-31: ladders: `AEWLadder` (sporten om de 41,5 cm) + `UEWLadderComponent`. De klimanimatie is niet
        herhaalbaar op de plaats; de component zet zelf de positie in één klimcyclus van 2,4 s (83 cm), laat de capsule
        gelijkmatig stijgen en de mesh binnen de cyclus evenveel zakken. W = omhoog, S = omlaag (de animatie terug),
        loslaten = doorklimmen tot handen en voeten op een sport staan, onderaan S = eraf, C = loslaten (vallen).
        Bovenaan grijpt hij de rand van de muur (UEWClimbComponent) en trekt zich meteen op. Getest met
        `ew.TestInteract EWLadder`: 3 m-ladder op, bovenop de muur. Nog: omlaag en onderaan eraf testen, van bovenaf
        op de ladder stappen (nu alleen van onderaf), losse ladder zonder muur. Gebruiker: "werkt goed"; daarna
        opgelost: haperend frame bij de cyclusgrens, arm bij afstappen; Shift = sneller klimmen)*
- [x] Inventaris-basis (gewicht, plaats op het lichaam: riem, buidel, rug)
      *(2026-10-30: `UEWInventoryComponent` + `UEWItemDefinition`, overbelasting maakt trager; tests groen)*
- [x] Save/Load-fundament (wereldstaat + spelerstaat), voorbereid op het causaliteitssysteem
      *(2026-10-30: `UEWSaveSubsystem` + `UEWSaveGame` + `IEWSaveable` (SaveGame-velden), opgepakte actors
      blijven weg, wereldfeiten (`ew.Fact`), F5/F9 en `ew.Save`/`ew.Load`; headless getest)*
- [x] Tijdens het spel gespawnde voorwerpen opslaan (neergelegde voorwerpen verdwijnen nu bij laden)
      *(toegevoegd 2026-10-31: nodig sinds neerleggen. Klaar 2026-10-31: `RegisterDynamic` in de save-subsystem,
      save-versie 2 met klasse + plek + SaveGame-velden; getest: neerleggen -> opslaan -> laden ligt op dezelfde plek,
      weer oppakken -> opslaan -> laden blijft weg en zit in de inventaris)*

### FASE 2 — De wereld van 1500  ·  *Mijlpaal M2: "Een dorp bij dageraad"*

#### Prestatie-noodstop 2026-11-13 — vóór al het andere *(toegevoegd 2026-11-13, gebruiker: "ik speel het spel op misschien 10 fps, ik denk dat we moeten kijken naar optimalisatie")*
- [x] **Meten** (verslag `docs/perf/2026-11-13_noodstop_10fps.md`): los (-game) 48-50 fps (7-11: 59); in de editor (Play)
      GPU 35 ms, game thread 29 ms, VRAM 7,3 van 8 GB -> de ~10 fps komen van spelen in de editor. NPC's kosten los 6 ms
      game thread; gras en begroeiing nauwelijks.
- [x] **Play start het spel als apart proces** (Standalone, `Config/DefaultEditorPerProjectUserSettings.ini`) en
      `Speel Exoworld.bat` start Hattem zonder editor. Gebruiker bevestigt nog de fps.
- [x] *(2026-11-13)* **Stap 1 naar 60 fps los: 48-50 -> 54-55 fps, VRAM 6,7 -> 5,2 GB:** NPC-haar als kaarten, NPC-animatie
      volle detail tot 12 m, Mass-plugins uit (0,7 ms voor niets). *Teruggedraaid:* NPC-MetaHumans op gedwongen lagere LOD
      (44 i.p.v. 48 fps). Zie het verslag voor alle A/B-metingen.
- [x] *(2026-11-13)* **Stap 2:** wolkenschaduw 256 -> 128 in DoelPC: Markt **57-58 fps**. De render thread wacht op de GPU.
- [x] *(2026-11-14)* **Stap 3a:** loopmeting door de stad; logspam van de GASP-AnimBP (71.000 regels in 2 min, DDCvar.*)
      weg via `EWGaspCVars.cpp` (winst deels meetruis: runs verschillen tot 7 fps, nu A-B-A binnen één run).
- [x] *(2026-11-14)* **Stap 3b:** GPU-varianten A/B (VSM-bias, Nanite, Lumen-probes, wolkenstappen): binnen de ruis.
      Alleen TSR 58% helpt (lopend 52 -> 56 fps) -> **keuze gebruiker** (scherpte in beweging).
- [ ] *(2026-11-18, gebruiker: "laat de fps nu maar voor later" -> uitgesteld tot na de modulaire huizen; samen met de
      prestatiemeting M2)* **Stap 3 naar 60 fps los:** TSR (2,5 ms), Lumen-probes (1,5 ms), wolken (1,2 ms) — elk met een voor/na-opname
      beoordelen; 1% low (~37 fps) verbeteren; eventueel een lichtere NPC-AnimBP.
      *2026-11-20 (na de modulaire huizen): A/B binnen één run (`Run-ABTest.ps1`, `csv_segments.py`). Nanite-tessellatie
      van de 3D-baksteen kostte ~2,8 ms; `r.Nanite.DicingRate 4` + `MaxPixelsPerEdge 2` in DoelPC (-2,3 ms, geen zichtbaar
      verschil). Lopend 53-55 -> 57 fps, 1% low 44 (was ~37). TSR, Lumen, wolken, occlusie en haarfysica: binnen de ruis of
      slechter. Nog open (keuze gebruiker): minimum dynamische resolutie 58 -> 50 %, DLSS, of 57 lopend accepteren.
      Verslag: `docs/perf/2026-11-13_noodstop_10fps.md` stap 3d.*

#### Feedback gebruiker 2026-11-07 (`Feedback/7-11-2026/`, 31 screenshots) — vóór de rest van de roadmap
- [x] **Huizen door de stadsmuur / in elkaar** (Huis loopt door statsmuur heen, ... stadsmuur 2/3/4/6, huis clipt in elkaar
      1/2, meshes lopen in elkaar over, dit huis klipt door de muur, Ik snap dit gebouw nog niet)
- [x] **Door huizen heen kijken** (Ik kan door dit huis kijken 1-3, door de zijkant, Ik kijk door de objecten heen 1-2,
      raam loopt door huis): o.a. open strook onder de uitkraging
- [x] **Huizen mooier:** te simpel huis, lelijke zijkant -> tuin bij zulke zijkanten
- [x] **Stadsmuren en torens v2:** mooiere muren; toren: dak zonder texture, scherpe hoeken, later betreedbaar
- [x] **Bruggen 1535** (2 plekken) en **natuurlijkere gracht** bij de spawn
- [x] **Open ruimtes invullen** (2 plekken, 'wat komt hier'): ontwerpvoorstel klaar (`docs/research/OPEN_RUIMTES_1535.md`):
      stadswerf bij de Waterpoort, stadshof met boomgaard/bijen/varkenshof in de zuidoosthoek, schuttersdoelen tussen de
      grachten bij de Dorppoort, erfregel voor kale zijgevels. Uitvoeren (na de lopende huizen-/maskerfixes): kuilen
      Dorppoort dicht, `open_spaces` in blockout.json, landmasker binnen de muur (erven = tuin/gras), generators
      `erf_1535.py` + `doelen_1535.py`, scatter-categorie `tuin`, `build/setup_hattem_erven.py`, NPC-routines.
      *2026-11-20: de drie plekken staan in het spel (`docs/lookdev/open_ruimtes_spel.jpg`). Geul + kuil binnen de muur dicht
      (`OPEN_FILL` in build_hattem_heightmap.py; de kuilen bij de Dorppoort waren al weg door `KEEP_AHN_MOAT`), `open_spaces`
      in blockout.json (werf, boomgaard, moestuin, varkenshof, wal, doelen met twee banen), maskers (werf vertrapt + modder,
      varkenshof modder, gras, moestuin = akkerkanaal, banen kort gras), `erf_1535.py` (27 SM_Erf_) en `doelen_1535.py`
      (10 SM_Doelen_), appelboom in de PVE (SK_Appel_A/B), scatter `tuin` (7 appelbomen, brandnetels), plaatsing
      `Tools/Unreal/setup_hattem_erven.py` (89 stukken). GPU gelijk (15,13 ms, 60 fps). Rest in de twee punten hieronder.*
- [x] *(toegevoegd 2026-11-20, rest van "Open ruimtes")* **Erfregel** (OPEN_RUIMTES_1535.md §4): per huis vrije zij-/achtergevels
      aankleden (afdak, houtstapel, regenton, bank) en erven inrichten (vlechtheg, moestuinbedden, kippenren, waslijn, put per
      3-6 erven) met `SM_Erf_*`; `build_hattem_erven.py` -> erven.json, maskers en scatter lezen mee.
      *2026-11-20: `Tools/Terrain/build_hattem_erven.py` -> erven.json: 101 gevels (52 houtstapels, 56 regentonnen), 15
      achtererven (kippenren, waslijn, mesthoop), 4 putwippen; erven in het landmasker vertrapt gras; geplaatst door
      setup_hattem_erven.py (209 stukken incl. open ruimtes). `docs/lookdev/erfregel_spel.jpg`, GPU 15,19 ms / 60 fps.
      Weinig ruimte in het echte stratenplan: 88 huizen hebben ook achter een straat/steeg; afdakjes passen bijna nooit
      (2,5 m diep + ramen) en fruitbomen op erven 0 -> eventueel later met kleinere varianten. De moestuinbedden per erf
      bestaan al (33 tuinen uit hattem_houses.py).*
- [x] *(toegevoegd 2026-11-20, rest van "Open ruimtes")* **NPC-routines open ruimtes:** metselaar/timmerman op de werf,
      poortwachter Waterpoort, tuinvrouw + varkenshoeder, schutters op zondagmiddag op de doelen, praatplek bij de putwip.
      *2026-11-20: weekdagen in de klok (`GetWeekday`, 1535 juliaans: 15 mei = zaterdag; `ew.Weekday zondag`) en per stop
      `Days` (bitmasker) in `FEWRoutineStop`. Zes nieuwe NPC's in `open_space_npcs()` (setup_npcs.py): metselaar (mortel
      mengen met schop, stenen pakken), timmerman (slaat op de zaagbok, balken), wachter Waterpoort (opent/sluit de poort:
      `GUARDED` in setup_hattem_gates.py, overdag bij de kraan), tuinvrouw (wieden, water, fruit), varkenshoeder (voeren,
      hoeden, mest), buurvrouw; praatkring van drie bij de putwip achter het varkenshof (10 en 16 uur), middagpauze op de
      werf. Zondag: kerk, 13.30 metselaar + timmerman aan de schietpaal, smidsknecht + koopman kijken. 20 NPC's. Ontbreekt
      nog: echte schiet-, zaag- en wiedanimaties (nu bukken/wijzen/smidsslag) en varkens.*
- [x] *(toegevoegd 2026-11-20, gevonden bij de NPC-test)* **Smid vindt geen pad naar het aambeeld** (`geen pad naar
      (5391, -9129)` in elke run van vandaag, ook vóór de open ruimtes): blijft op de Markt staan. Uitzoeken (deco/erfregel op
      zijn werkplek?).
      *2026-11-20: drie oorzaken. (1) Het Markt-punt (gemiddelde van de kramen - 6 m) viel sinds de vollere Markt op Kraam_C:
      de smid verscheen bovenop de kraam. Nu een vaste open plek (201383,5; 498764). (2) Alle NPC's stopten ~1,5 m voor hun
      stop (AcceptRadius 120 + capsule): werk- en praatplekken (stops met kijkpunt) krijgen nu 20 cm. (3) Het aambeeld stond
      half onder de hoefstal: nu aan de andere kant van de gevel en zonder gat in de navmesh. In het spel: de smid slaat op
      het aambeeld (`docs/lookdev/smid_aambeeld_spel.jpg`), werf/put/varkens op ~50 cm.*
- [x] **Losse fouten:** boom beweegt 1 beeld per seconde, vis ligt onnatuurlijk, gras op looppaden weg, huis onbereikbaar
      *(2026-11-07: vis plat op zijn zij + visplank (gecontroleerd, naar Feedback/klaar); gras op paden weg (alle grassoorten 0
      bij pad-A 0,15-0,35); boom: windsnelheid sprong 4x/s in de DynamicWind-shader (Time*Speed) -> vaste snelheid,
      vlagen via amplitude (gebruiker beoordeelt in beweging); huis onbereikbaar = SM_Huis_005824 e.a. (39 huizen met
      onbereikbare voorgevel) -> bij de huizen-agent.)*
- *(2026-11-08: huizen v2.1 (258 huizen; 13 weggelaten wegens overlap/muur; voorgevels naar de straat, 52 tuinen),
  stadsmuur v2 + 10 holle ronde torens, 5 jukbruggen + 2 sluisbruggen, natuurlijke grachtoevers, PlayerStart op de wal.
  10 punten in het spel gecontroleerd -> `Feedback/klaar/`; stand per punt in `Feedback/7-11-2026/_STATUS.txt`.)*
- [x] *(toegevoegd 2026-11-08, reden: feedback-opnames)* ~~**Poorten v2**~~ (klaar als poorten v3, 2026-11-14), **kasteel v2** ('Ik snap dit gebouw'), Hoenwaardsche hoektorentjes
      *2026-11-21 afgevinkt: kasteel v2+v3 (`hattem_castle.py`, 2026-11-12) en de Hoenwaardsche poort met vier hoektorens
      (poorten v3, 2026-11-14) zijn klaar; brug/valhek/weergangtrap van het kasteel staan bij "Trap naar de weergang".*
- [x] *(toegevoegd 2026-11-08; klaar 2026-11-14)* **Beschoeiing** oogt als losse balken op de oever -> **kades** bij de
      vijf houten bruggen (`QUAY_*` in `build_hattem_heightmap.py`: water tot de waterlijn, kade op peil + 0,75 m) en een
      hogere beschoeiing (bovenkant peil + 0,8); bruggen lopen nu van kaderand tot kaderand (18-20 m i.p.v. 33 m, dek op
      kadehoogte). Voor/na: `docs/lookdev/beschoeiing_kade_voor_na.jpg`. Rest: bij Brug_Dorppoort_Buiten staan op de kromme
      oever twee stukken niet in lijn (losse grond ertussen).
- [x] *(2026-11-14)* Pad van de brug naar de poort (padmasker, `build_hattem_landmask.py`): strook van 4 m door elke poort,
      over de brug(gen) en 15 m het veld in (was: ronde vlek van 18 m voor elke poort); Waterpoort/Slotpoort: pad tot het
      dichtstbijzijnde water.
- [ ] Trap/ladder naar de weergang; trap van de Waterpoort naar de Streng
      *2026-11-21: trap Waterpoort -> Streng klaar (2026-11-15), voorpoort Dijkpoort heeft trappen naar zijn weergangen.
      Opgedeeld:*
      - [x] **Torentrap:** in elke muurtoren een houten trap langs de binnenmuur van de deur naar de balklaag op 5,2 m
            (= weergang), met gebogen trapgat, leuning en onzichtbare helling (`SM_Toren_Trap` + `_Helling` in
            hattem_walls.py, geplaatst door setup_hattem_walls.py). Zo kom je vanuit de stad op de weergang.
            *2026-11-21: 27 optreden van 19,3 cm, met de klok mee van noordoost naar zuidwest (hart ~33 graden),
            leuning binnen, drie stijlen; balklaag 5,2 m met gebogen trapgat + leuning. In alle 10 torens. Getest met het
            nieuwe `ew.TestRoute` (Knoekertstoren): deur -> trap op (+5,0 m in 4 s) -> westdeur -> 10 m over de weergang.
            Opnames `docs/lookdev/torentrap_spel.jpg`, `torentrap_blender.jpg`.*
      - [x] *(toegevoegd 2026-11-21, gevonden bij de trap-test)* **Torendeuren bereikbaar:** bij de Knoekertstoren ligt
            het maaiveld 1,0 m boven de drempel (hoofd stoot tegen de latei), bij de Bolwerkstoren 1,1 m eronder; binnen
            sommige torens steekt het landschap door de klinkervloer. -> stap 'torendeuren' in build_hattem_heightmap.py.
            *2026-11-21: stap 4e (TOWER_*): maaiveld binnen r 3 m 15 cm onder de vloer, pad van 2 m breed van de drempel
            naar het maaiveld (<= ~18 %, 3-8,5 m lang). Alle 10 drempels nu binnen 5 cm; 469 hoekpunten in Unreal.*
      - [x] Weergang rond lopen: controleren of je van toren naar toren over de muur kunt (hoekstukken, poorten).
            *2026-11-21 gevonden (toegevoegd): (a) Bolwerkstoren: weergang links +0,57 / rechts -0,24 m t.o.v. de
            torenvloer (stukken naast een toren hellen nu naar de vloer, build_hattem_walls.py); walls.json was sinds
            de open ruimtes verouderd (muur bij Waterpoort-Verkentoren tot 1 m te laag). (b) leuning van het trapgat stond
            in het looppad tussen de weergangdeuren (ST_HOLE_Y). (c) steiger van de werf stond voor de deur van de
            Bourgondische toren. (d) huis 005863 stond 25 cm voor de deur van de Nyentoren (vrije strook voor torendeuren
            in hattem_houses.py). (e) de weergang loopt dood tegen de poorten (zie hieronder).
            (f) de ring liep dwars door de grote SW-toren van het kasteel en over de westmuur ervan: stadsmuur nu
            onderbroken van s 834 tot 872 (eindpijlers tegen het kasteel, `castle_cuts` in walls.json).
            Getest met `Tools/Scripts/weergang_routes.py` (6 routes, 1,05 km, via de torentrappen): alle muurdelen
            van eind tot eind gelopen, elk punt binnen 25 cm van de verwachte hoogte. `docs/lookdev/weergang_rond_spel.jpg`.*
      - [x] Later: het muurdeel Slotpoort -> kasteel (s 791-834) heeft geen toren en is dus niet bereikbaar (trap of
            toegang via het kasteel).
            *2026-11-28: ladder (AEWLadder, 5,97 m) tegen de binnenkant bij s 813, voor een pijler
            (`Tools/Unreal/setup_wall_ladders.py`). Twee fouten gevonden: (1) bij < 10 fps viel de ladderinvoer tussen
            twee beelden weg (venster 0,1 s) -> klimmer bleef halverwege hangen; nu max(0,1 s, 2 beelden)
            (EWLadderComponent). (2) ladder 25 cm van de pijler = muur 72 cm voor de capsule, het grijpen zoekt binnen 70
            -> 10 cm. `ew.TestInteract <naam> <seconden>` klimt nu zo lang. Getest: 618 cm omhoog, bovenaan gegrepen en
            opgetrokken, staat op de weergang. `docs/lookdev/muurladder_boven.jpg`.*
      - [ ] Later: weergang door de poortgebouwen heen (deuren in de poorttorens), nu loopt hij daar dood.
      - [ ] Later: ladder naar de bovenste balklagen (8,6 / 11,4 m; `AEWLadder` kan nu alleen van onderaf), kasteel:
            ~~brug~~ (2026-11-28), valhek en weergangtrap.
- [x] *(toegevoegd 2026-11-08)* **Marktpotten en waterput** zijn open vormen (doorkijk) -> dicht maken
#### Feedback gebruiker 2026-11-08 (`Feedback/8-11-2026/`, 13 screenshots + BugIt-posities in `Saved/BugIt/`)
*Posities (BugItGo X Y Z) staan per screenshot in `Feedback/8-11-2026/_STATUS.txt`; daar ook de stand per punt.*
- [x] **Huizen onder water / half in de grond** (5 screenshots, westelijk deel van de stad rond X -9300..-400,
      Y 2700..6700): water tussen de huizen en een huis boven een kuil. Vermoedelijk één oorzaak: maaiveld lager dan
      het waterpeil sinds de grachtwijziging -> eerst onderzoeken, dan terrein/water-masker herstellen.
- [x] **Grond tegen de brug** loopt in scherpe driehoekige punten tegen het metselwerk (8219, -13191)
      *(2026-11-11: het landhoofd stond schuin op het 1 m-raster en de AHN-dam lag binnen de gevel nog 3-5 m hoog ->
      `build_hattem_heightmap.py`: alleen de kern op dekhoogte, de rest binnen het metselwerk omlaag, doorvaart voor/achter
      de drempel uitgegraven met water. Opname: gevel strak, geen punten meer.)*
- [x] **Zweven met zwemanimatie** bij de brug: zwemzone en waterhoogte kloppen niet met elkaar (10626, -12989)
      *(2026-11-11: `UEWWaterSubsystem` testte alleen de rechthoek rond een watervlak; de gracht (1,7) won zo van de Streng
      (0,5). Nu een rastermasker van 50 cm uit de echte watermesh. Opname: speler staat in het water, zweeft niet.)*
- [x] **Planten op hellingen** staan haaks op de helling i.p.v. recht omhoog (scatter: uitlijning op de normaal uit
      voor riet/gras/bloemen; 10546, -12553)
- [x] **Spleet tussen twee muurstukken** van de stadsmuur (10022, -11119)
- [x] *(2026-11-09: regen binnen opgelost; de lichtplekken blijken op de armen van het personage te zitten -> nog uitzoeken)* **Toren: belichting** in de deuropening overbelicht met twee felle lichtbollen; **het regent binnen** in de
      holle toren (regen afschermen onder dak/binnen) (19278, 1507)
      *2026-11-21: A/B in de Knoekertstoren (`ew.Cam`): de lichtbollen zijn **bloom** (engine-standaard 0,675 zonder drempel;
      binnen zet de automatische belichting het beeld hoog) plus **lensflares**. Volumetrische mist uit maakte het juist
      blauw-wazig (hoogtemist kent geen muren). Nu `ew.BloomIntensity` 0,2 en `ew.LensFlare` 0 (EWTimeWeatherSubsystem); buiten
      overdag geen verschil. Voor/na: `docs/lookdev/toren_bloom_voor_na.jpg`.*
- [ ] *(toegevoegd 2026-11-21, gezien bij de torentest)* Haar van de speler (MetaHuman Taro) glinstert wit in donkere
      ruimtes; samen met 'Protagonist: MetaHuman + eigen gezicht/haar' (fase 3) oppakken.
- [x] **Vast na klimmen:** aan de dakrand hangen zonder op te kunnen klimmen of los te laten (12530, 100)
- [x] **Meshes in elkaar** bij een fundering: balken, stoepjes en trapje door elkaar (-429, 4440)
      *(2026-11-11: de moestuin (vlechtheg + bedden) van huis 009387 lag tegen de voorgevel en stoep van 009385. Tuinen
      blijven nu buiten andere panden en 3 m vrij voor hun deur (`GARDEN_CLEAR`/`GARDEN_DOOR_CLEAR` in hattem_houses.py);
      tuinen 48 -> 36, 23 huizen opnieuw geimporteerd.)*
- [x] **Melding "Missing Project Settings"** rechtsonder in beeld uitzoeken en oplossen
- [x] *(toegevoegd 2026-11-08, gebruiker)* **Zwemanimatie verfijnen:** benen bewegen nu mee; de zwemslag nog
      natuurlijker maken (armen en benen in één ritme, romp en hoofd mee, rustig drijven vs. snel zwemmen, overgang
      van lopen naar zwemmen en terug). Samen met het zweven boven het water bij de brug (feedback 8-11).
      *2026-11-21: (1) armen en benen in één ritme: de benen lazen een eigen klok sinds de start van het spel, nu de positie
      van de armmontage (`GetSwimAnimationTime`). (2) het hele lichaam volgt de zwemanimatie (de GASP-graph hield bekken en
      rug rechtop; `ew.SwimFullBody`). (3) de animatie hangt zelf maar ~45 graden voorover: extra kanteling rond het bekken
      `ew.SwimLean` 15 en het zichtbare lichaam 30 cm lager `ew.SwimLift` (A/B van opzij met `ew.Cam ... show`; 0 = bovenlijf
      boven water, 30 = voeten eruit, 45 = hoofd onder; een lagere capsule raakte de bodem). (4) slagtempo volgt de snelheid
      (0,6-1,6x), sprintknop = snel zwemmen (260 cm/s), deinen +-2,5 cm in de fase van de slag. Het zweven bij de brug was al
      opgelost (11-11). Voor/na: `docs/lookdev/zwemmen_voor_na.jpg`.*
- [x] *(toegevoegd 2026-11-21, gezien bij de zwemtest)* **Uit het water komen bij steile oevers:** op een plek bij de
      Streng (RD ~201519, 498985) is de oever 42 graden over 1,4 m; wadend kwam de speler er niet uit. Testen met springen
      (GASP-klimmen) en zo nodig de oevers flauwer maken of een uitstapplek per gracht.
      *2026-11-21: twee oorzaken. (1) **Code:** een zwemmer hangt met de voeten ~120-130 cm onder water, zwemmen stopte pas
      onder 115 cm -> bij een oplopende bodem schuurde de zwemcapsule op ~119 cm over de bodem en kwam niet verder (ook op
      flauwe oevers). Nu stopt zwemmen ook als de voeten de bodem raken (`SwimGroundContact` 10 cm, alleen ondieper dan
      `SwimStartDepth`); zwemmen begint pas vanaf 150 cm (was 140). (2) **Hoogtekaart:** bij de testplek grensde de bodem
      van de gegraven Voorgang-Streng (-0,1) aan de vlakke AHN-bodem van de Voorgang (+1,06): een wand van 1,1 m; langs
      IJssel/Voorgang ~1450 driehoeken > 44 graden aan de waterlijn. Stap 4f in build_hattem_heightmap.py
      (`BANK_LIMIT_*`): binnen 5 m van de waterlijn en onder water hoogstens 0,5 m per m, alleen ophogen; kades, sluizen en
      Dijkpoort blijven. 4968 pixels, steile waterlijn-driehoeken 1448 -> 687 (rest: kades/sluizen, bewust, en de molenkolk).
      Getest met drie `ew.TestRoute`-routes van diep water de kant op (Streng, Voorgang-IJssel, IJssel): alle drie klaar.*
- [ ] *(toegevoegd 2026-11-08, wens gebruiker: "de nieuwe huizen zien er al mooi uit"; pas oppakken als de punten
      hierboven klaar zijn)* **Alle modellen v3: organischer en realistischer** — elk model nog een ronde: huizen,
      stadsmuur en torens, poorten, kasteel, bruggen, beschoeiing, rekwisieten (markt, put, kuipen), kerk en molen.
      Doel: niets meer recht of "uit een doos": scheve, doorgezakte en uitgesleten lijnen, onregelmatige stenen en
      planken, afgeronde randen, gebruiks- en ouderdomssporen, meer variatie per exemplaar. Bouwt voort op
      "Gebouwen realistischer (v2)" en "Rekwisieten realistischer (v2)" verderop; per model een voor/na-opname.
      *Werkwijze v3 (afgesproken met de gebruiker 2026-11-08, "wat zou een AAA-artist zeggen"):*
      1. **Lookdev-scène eerst:** vaste belichting en camerahoeken, referentiefoto's van echte Hattemse huizen
         ernaast; elke wijziging daar renderen en vergelijken (Claude verbetert op beeld, niet op gevoel).
      2. **Modulaire kit i.p.v. losse huizen:** 50-100 goed afgewerkte onderdelen (gevelstukken, vakwerk, kozijnen,
         dakranden, schoorstenen, trapgevels, deuren); huizen worden daaruit samengesteld. Proef: één huistype.
      3. **Middelste detailniveau:** dikke muren met ramen 15-25 cm diep, uitstekende balken, dakoverstek, riet
         30-40 cm dik aan de rand, dorpels/lateien, afgeronde randen, iets doorgezakte nok, scheve deurposten.
      4. **Materialen:** trim sheet voor randen/lijsten/balken, gescande tegelbare materialen, vertex paint per huis
         (vuil, mos, vocht) en decals (scheuren, regenstrepen, roet).
      5. **Nanite-displacement** voor baksteen (diepe voegen) en riet (bundels).
      6. **Set dressing** rond elk huis (regenton, brandhout, bankje, uithangbord, onkruid langs de voet, modder bij
         de deur) -> samen met "Rekwisieten realistischer".
      7. **Detail naar de hoofdgebouwen** (Markt, kerk, herberg, hoofdroute); achterstraten variatie op de kit.
      8. Laatste 10% te weinig? -> een middeleeuwse kit van Fab laten samenstellen/aanpassen, of handwerk.
      *Volgorde (gebruiker 2026-11-12: "wanneer je klaar bent met huizen, muren, torens, kastelen, ga verder met
      npc's"):* huizen v3 -> stadsmuur v3 -> torens v3 -> kasteel (v2 en v3 in één keer; staat hierboven nog als
      blokmodel) -> daarna de NPC-punten (loopanimatie, altijd geladen, archetypes, dagritmes). Poorten, bruggen,
      beschoeiing, rekwisieten, kerk en molen v3 komen daarna.
      *Voortgang Huizen v3 (gebruiker 2026-11-11: "ga bezig met Huizen v3", met ImageMagick als lokale beeldgenerator):*
      - [x] **Stap 1, lookdev-scène** (2026-11-11): `Tools/Blender/lookdev_houses.py` (vaste zon en camera's, echte
            texturen + verwering, figuur van 1,70 m), voor/na-vellen met `Tools/Scripts/lookdev_compare.py`,
            14 referentiefoto's in `Art/Reference/Huizen_1535/` (niet in git) met observaties in
            `docs/research/REFERENTIE_HUIZEN_1535.md`. Proefhuizen: 005835, 005824, 006370, 005886. Vellen: `docs/lookdev/`.
      - [x] **Ronde 1 in de generator** (2026-11-11, alle 245 huizen): gehakte eiken balken (krom, taps, nerf in de
            lengte, `MI_Eikenbalk`), toognagels, gekalkt leem (`MI_Kalk`), ramen 17 cm terug in baksteen met dagkanten,
            huis en rietdek golven licht, lisenen onderbroken bij vensters. Texturen: `Tools/Textures/gen_trim_1535.py`.
      - [x] **Ronde 2** (2026-11-11, uit de vergelijking met de foto's): baksteen doffer en bonter (verzadiging gemeten:
            0,35 -> 0,24; foto's 0,10-0,24; `gen_materials_1535.py`), deuren ook terug in de bakstenen muur, brede luiken
            tweedelig (hingen half voor deur/buurvenster), riet steekt verder over (0,5-0,8 m), eiken balken grijzer.
            *In Unreal (2026-11-11 23:08): alle 245 huizen opnieuw geïmporteerd, 0 mislukt; 5 opnames in het spel
            bekeken: balken met nerf in de lengte, gekalkte en lemen vakken, ramen en deuren terug in de bakstenen muur,
            geen gaten of doorkijk gezien.*
      - [x] **Ronde 3** (2026-11-12): veldkeien-voet onder 60% van de vakwerkgevels (`fieldstones`), bolle dikke
            rietrand aan de dakvoet, minder en kleinere vensters in baksteen (zij-/achtergevels met dichte vakken,
            voorgevel met minder vensterassen, topgevel max. 2 per rij). Vellen: `docs/lookdev/vergelijk_r3_*.jpg`.
            Doorgeschoven naar stap 4 (decals/texturen): krimpscheuren in leem, herstelvlakken in baksteen; naar stap 5
            (displacement): golvende holle pannen.
      - [x] **Stap 2, modulaire kit** (klaar 2026-11-19; gebruiker 2026-11-18: "was het ook niet een idee om huizen modulair te
            maken ... voor mij is hoge realisme het belangrijkst"; keuze in DECISIONS.md: half-modulair).
            1. [x] *(2026-11-18)* Bouwset v1 `kit_houses_1535.py` -> `Kit/Kit_Huizen_1535.blend`: 34 kozijnen (kruis,
               klooster, tweelicht, enkel; basismaten uit alle gevraagde maten van de stad, hoogstens 15 % rek), 18 luiken
               (brede luiken zonder middenstijl tweedelig, `_Half`), 8 deuren (plank, bovenlicht, onderdeur; L/R). Gefaseerde kozijnen met sponning, toognagels, duimen;
               glas-in-lood met losse, iets scheve ruitjes en loodstrips als geometrie (nieuw `MI_Lood`), brugstaven;
               deuren met V-naden, hengsels, spijkerrijen, ring, sleutelschild, uitgesleten drempel.
               Lookdev `Tools/Blender/lookdev_kit.py`; `lookdev_houses.py --kit` toont de onderdelen op de huizen.
            2. [x] *(2026-11-18)* `hattem_houses.py`: kit-huizen (`KIT_HOUSES`, `--kit`) schrijven plaatsingen naar
               `huizen_kit.json` (volgen de vervorming van het huis, schaal = rek); gewone huizen bleven bit-gelijk.
               C++ `AEWModularBuilding` (instanties), `Tools/Unreal/setup_hattem_kit.py`.
            3. [x] *(2026-11-18)* Proef in het spel bekeken (005835, 005886, 005829; 155 onderdelen): alles op zijn plek,
               glas-in-lood weerspiegelt per ruitje anders. Vellen `docs/lookdev/huizen_kit_v1.jpg`,
               `huizen_kit_proef_oud_nieuw.jpg`, `huizen_kit_proef_spel.jpg`. Huis-meshes 17-31 % minder driehoeken; bouwset
               15 MB (één keer). Echte geheugenmeting volgt bij alle huizen.
            3b. [x] Gebruiker beoordeelt de proef *(2026-11-18: "ik vind het er mooi uit zien en je mag ook verder")*.
            3c. [x] *(2026-11-18)* Alle huizen met de bouwset: 9302 onderdelen op 245 huizen (240 in de kaart; 5 huizen staan
               niet in L_Hattem_1535: 005832, 006062, 006080, 006797, 006858), 9083 instanties geplaatst.
            3d. [x] *(toegevoegd 2026-11-18, gebruiker: "dat de bakstenen meer 3d zijn in plaats van dat je ziet dat het een
               getekend texture is ... alsof iedere steen een eigen mesh is ... diepte en 3d")* **3D-baksteen:**
               Nanite-displacement (tessellation) in M_EW_Surface met de hoogtekaart `T_Baksteen_*_H` (stenen naar voren,
               voegen diep, afgeronde randen); proef op één muur, voor/na-opname + GPU-tijd, daarna alle baksteen (ook
               muren, kerk, poorten) en eventueel tufsteen/zandsteen/leien.
               *Gedaan 2026-11-18: `Tools/Textures/make_displacement.py` (ImageMagick: hoogtekaart licht vervaagd ->
               `T_Baksteen_*_Disp`, ongecomprimeerd grijs), M_EW_Surface: parameters Hoogte/Diepte, tessellation aan,
               1,6 cm, center 0,85 (steenkop blijft op het muurvlak), displacement-fade; `DISP_DIEPTE` 2 (voegen ~2,7 cm).
               Geldt voor alle baksteen (huizen, stadsmuur, kerk, poorten). Python kan MP_Displacement niet aansluiten ->
               C++ `UEWEditorBlueprintLibrary::ConnectMaterialDisplacement`. GPU: 14,81 ms (aan) vs 14,87 ms (uit), geen
               verschil (`docs/perf/2026-11-18_2348/2349_*.md`). Vellen `docs/lookdev/baksteen_3d_uit_aan.jpg`,
               `baksteen_3d_spel.jpg`. Gebruiker 2026-11-18: "ik vind het er voor nu goed uitzien".*
            3e. [x] *(toegevoegd 2026-11-18, gebruiker, in deze volgorde)* **3D voor tufsteen, zandsteen (lijsten en dorpels)
               en dakpannen** (+ leien), zelfde aanpak; per materiaal eigen diepte en middenwaarde.
               *Gedaan 2026-11-19: M_EW_Surface: DiepteMidden (per instantie), DiepteMinNz (daken: alleen dakvlakken),
               DiepteMaxNz (muren: alleen (bijna) verticale vlakken); displacement in één Custom-knoop. Fotoscans gebruiken
               hun Poly Haven-disp (`<id>_disp_2k.jpg`), tufsteen `T_Tufsteen_Disp` (make_displacement.py). Waarden
               (Midden, Diepte): tufsteen 0,88/2, zandsteen 0,64/0,8, pannen 0,65/2, leien 0,55/0,8. In het spel bekeken
               (`docs/lookdev/pannen_tufsteen_3d_uit_aan.jpg`); GPU 14,95 ms (was 14,81 met alleen baksteen).
               Bekend: van bovenaf golft het silhouet van een bakstenen gevelrand (uitstekende stenen); vanaf de straat niet
               te zien.*
            3f. [x] **Volgende bouwset-onderdelen:** korbelen/balkkoppen, schoorstenen, dakkapellen, muurankers, luifels.
               *Gedaan 2026-11-19 (ronde 2 van `kit_houses_1535.py`): muurankers (lelie, S, staaf; één soort per huis),
               karnis-korbelen met toognagels, afgeronde balkkoppen (schaal naar lengte), schoorsteenkoppen (rollagen +
               zandstenen afdekplaat, met/zonder kapje), luifels uit losse planken met schoren. Dakkapellen zaten al in de
               huis-meshes (geen bouwset nodig). 71 onderdelen in Unreal, 14.556 instanties op 240 huizen (was 9083).
               In het spel bekeken (`docs/lookdev/bouwset_v2_shaders_v2_spel.jpg`).*
            3g. [x] *(toegevoegd 2026-11-18, gebruiker: "ga als je hiermee compleet klaar ben bezig met het verbeteren van de
               shaders")* **Shaders verbeteren** (M_EW_Surface en verwante materialen); daarna het volgende roadmappunt.
               *Gedaan 2026-11-19 (shaders v2): holtes uit de displacement-hoogtekaart sturen vuil, mos, donkerte en AO in
               voegen en pannendalen (alleen waar Diepte > 0); glas-in-lood krijgt per ruit (cel ~9 cm) een eigen kleurzweem
               en glans, zoals handgeblazen glas. GPU 14,83 ms (was 14,95; `docs/perf/2026-11-19_0841_*.md`).*
            4. [x] *(2026-11-19, zie 3c/3f)* Daarna: alle huizen met de bouwset; volgende onderdelen (korbelen, balkkoppen, schoorstenen, dakkapellen,
               muurankers, luifels); verwering per instantie (ouderdom per huis) als het opvalt.
      - [x] *(toegevoegd 2026-11-19, gebruiker: "check bugit, er zitten fouten in de kerk model")* **Kerk: BugIt-fouten.**
            (1) dagkanten van vensters en portalen onzichtbaar (doorkijk de kerk in, zwarte stroken): `Part.add` herberekende
            de normalen van de losse dagkant-stroken na de boolean en keerde ze om -> `recalc=False` in `absorb` (ook de
            watermolen). (2) afdekking van de steunbeer-trappen was een wig die van opzij als losse schuine plank uitstak ->
            even dikke dekplaat, 2 cm overstek, onderste trap tot de bovenste. Vel `docs/lookdev/kerk_bugit_voor_na.jpg`.
      - [x] Stap 4-6: trim sheet voor lijsten, decals (scheuren, regenstrepen, roet) met ImageMagick, Nanite-displacement,
            set dressing rond de huizen. *(Nanite-displacement klaar, zie 3d/3e; kalk heeft al tegelbare krimpscheuren.)*
            4a. [x] *(2026-11-19)* **Decals v1: regenstrepen onder de dorpels** als vlakjes in de bouwset (1,5 cm voor de
                gevel, geen Nanite): `Tools/Textures/make_decals.py` (numpy: vier varianten met vuilrand, banen en
                druiplijnen) -> `Tools/Unreal/setup_decals.py` (M_EW_MeshDecal, MI_Decal_Regen) -> `SM_Kit_Decal_Regen_A..D`
                -> 4135 plaatsingen uit `c.streaks` in `huizen_kit.json`.
                *Gedaan: echte decals (Deferred Decal, ook een projectie-decal-actor) waren in dit project nergens te zien
                (Substrate/Nanite; niet verder uitgezocht) -> materiaal **Modulate** (onverlicht, maakt alleen donkerder).
                Subtiel op baksteen, duidelijker op kalk. GPU 14,94 ms (was 14,83). Vel `docs/lookdev/regenstrepen_v1_voor_na.jpg`.*
            4b. [x] Decals v2: roet (smidse/herberg, boven deuren), vochtrand aan de voet, herstelvlakken in baksteen.
                *Gedaan 2026-11-19. Afwijking: de **vochtrand** zit in de shader (M_EW_Surface, `Verwering_Vocht` per
                muurinstantie) i.p.v. als vlakjes: hij geldt zo voor alle muren (ook zij- en achtergevels), een grillige
                lijn op ~30-45 cm (uit het vuil-kanaal R van de voet) met een vlekkerige witte zoutrand erboven.
                **Roet** boven deuren op de begane grond (altijd bij herberg/smidse (zware varianten C/D), verder bij ~30 %,
                161 stuks) en **herstelplekken** boven de strek van bakstenen vensters (getrapte rand, donkerder/roder,
                459 stuks) als vlakjes (`SM_Kit_Decal_Roet_A..D`, `_Herstel_A..D`); geen rng (huizen verder bit-gelijk).
                Gevonden: de 3D-baksteen en de gevelvervorming staken door vlakjes op 1,5 cm -> M_EW_MeshDecal schuift ze
                6 cm langs de kijkrichting naar de camera (`NaarCamera`); daardoor zijn ook de regenstrepen op baksteen nu
                goed te zien. Bij vakwerk valt het roet grotendeels achter de bovenregel (de haard-roet in de vertexkleur
                blijft). GPU 15,00 ms (was 14,94). Vel `docs/lookdev/decals_v2_spel.jpg`.*
            4c. [x] Trim sheet voor lijsten/dorpels/balkranden.
                *Gedaan 2026-11-19: balken hadden al een strokentextuur (MI_Eikenbalk). Nieuw: zandsteen-trim-sheet
                (`Tools/Textures/gen_trim_steen.py`: 8 stroken 3-60 cm met afgesleten/geschilferde ribben en stootvoegen
                elke ~0,7 m) -> MI_ZandsteenTrim (Module = blad, geen schuiven per huis). `hattem_houses.py` Part.box:
                stenen balken (middelste maat <= 0,75 m: dorpels, plinten, afdekplaten) krijgen per vlak de passende
                strook (`trim_uv`). Gevonden: de FBX-import keert V om als 1 - v in meters -> een blad van 2 m schoof een
                half blad (vlakken op de verkeerde strook); `VerschuifV` 0,5 in M_EW_Surface (alleen MI_ZandsteenTrim).
                Ook de zoutrand van de vochtrand rustiger (was van dichtbij witte krabbels). GPU 15,16-15,58 ms (was
                15,00; spreiding tussen twee runs 0,4 ms). Vel `docs/lookdev/trim_steen_spel.jpg`.*
            6.  [x] Set dressing rond de huizen (regenton, brandhout, bankje, uithangbord, onkruid, modder bij de deur).
                *Bezig 2026-11-20: `hattem_houses.py` dress() -> `huizen_deco.json` (voorgevel: modder voor elke deur, regenton
                ~1/3, houtstapel ~1/4 (+ hakblok), bank ~0,3, plukjes onkruid (gras, paardenbloem, speenkruid) langs de voet;
                niet voor deur/stoep/kelderluik; geen rng). Nieuw in de bouwset: `SM_Kit_Brandhout_A/B`,
                `SM_Kit_Decal_Modder_A..D` (grondvlak, MI_Decal_Modder). `Tools/Unreal/setup_hattem_deco.py`: lijntest
                naar de grond; ton/bank/hout als actors met botsing, onkruid/modder als instanties per huis
                (AEWModularBuilding). Uithangborden bestonden al (c.sign, ~8 % + herberg). Eerste versie in het spel
                bekeken (ton, bank, hout staan goed); onkruid was te klein en modder te zwak -> aangepast (3607 stuks),
                die run nog niet gedraaid (geheugendruk).*
                *2026-11-20: tweede run gedraaid (237 actors + 3135 instanties, 161 overgeslagen: geen grond/te steil) en
                bekeken: onkruid en modder nu zichtbaar. **Afwijking (toegevoegd 2026-11-20):** de houtstapel en het
                hakblok ogen nep (grijze zeskantige staven, kaal achtkant) -> houtstapel v2: schors op de bolle kant
                (`MI_Schors`, eikenschors), kopse kanten met jaarringen en krimpscheuren (`MI_Kopshout`, atlas uit
                `Tools/Textures/gen_kopshout.py`, hart van elk blok op het hart van een schijf), 8-14 facetten, schuine
                uiteinden; hakblok met schors en een kopshout-bovenvlak. Klaar en in het spel bekeken (eerste versie zalmroze
                -> textuur donkerder/bruiner, tint met minder blauw). GPU 15,07 ms mediaan (was 15,16), 60 fps.
                Vel `docs/lookdev/set_dressing_spel.jpg`.*
      - [x] **Stap 7: detail naar de hoofdgebouwen** (Markt, kerk, herberg, hoofdroute). *Opgedeeld 2026-11-20 na opnames
            (de Markt is een groot kaal keienplein: kramen alleen in een strook aan de westkant):*
            7a. [x] **Markt voller:** derde rij kramen (oost), oost-rij naar het zuiden, verkopers op de grond met een kleed
                (`SM_Markt_Kleed`, market_1535.py) en manden, vertrapte modder rond kramen en put (modder-decals uit de
                bouwset), tweede kar en tonnen (`setup_hattem_market.py`). Valt samen met "Markt mooier" verderop.
                *Gedaan 2026-11-20: 19 kramen (was 8) in vier rijen (west, oost, derde rij oost, zuid-rij voor de kerk),
                4 kleden (`SM_Markt_Kleed(_Groente)`, eigen `MI_Kleed`: MI_Linnen las als wit papier), 7 modderplekken,
                tweede kar; 188 stukken (was 75). Meting startplek GPU 15,10 ms / 60 fps; op de Markt (nieuwe camera,
                `ew.Cam 5500 1200 700 -8 -90`) 54 fps, GPU 15,84 ms. Vel `docs/lookdev/markt_7a_spel.jpg`.*
            7a2. [x] *(toegevoegd 2026-11-20, gebruiker: "markt ziet er goed uit, mag wel diverser met verschillende soorten
                kraampjes en dingen om te verkopen")* **Markt diverser:** meer soorten kramen en waren.
                *Gedaan 2026-11-20 (market_1535.py): `SM_Markt_Kraam_Haken` (kruidenbossen, uienstrengen, koperen pannen),
                `SM_Markt_Handkar` (appels), `Mand_Appels`, `Mand_Eieren`, `Kippenkooi`, `Klompen`, `Touw`, `Manden_Stapel`;
                MI_Appel/AppelGeel/Ei/Kip/Stro/Kruid/Wilg. Zes kramen anders ingericht (fruit, pluimvee, kruiden, klompen,
                manden, touw). Na de eerste opnames: appels deels geelgroen (leken tomaten), kippen bruin, kruiden als losse
                stengels, klompen opnieuw gevormd (lazen als brood). Vel `docs/lookdev/markt_7a2_waren.jpg`.*
            7a3. [x] *(toegevoegd 2026-11-20, gebruiker: "het water gedruip onder de ramen ziet er overal het zelfde uit")*
                **Regenstrepen gevarieerder** (decals v1): meer varianten, lengte/breedte/sterkte per raam, soms geen.
                *Gedaan 2026-11-20: 8 varianten (`REGEN_KINDS` in make_decals.py: normaal, zwak, eenzijdig, algen, breed,
                kalk), `regen_pick()` in hattem_houses.py: verweringsgraad per huis, per raam variant/lengte/breedte/
                verschuiving, 5-35 % zonder streep (3272 i.p.v. 4135). Vel `docs/lookdev/regenstrepen_v2_spel.jpg`.*
            7b. [x] **Herberg:** eigen voorkant (tafel en banken buiten, tonnen, paal met ring om een paard vast te zetten,
                lantaarn bij de deur, groter uithangbord) — camera's via de editor-lijntest (opnames vielen in de daken).
                *Gedaan 2026-11-20: dress() voor de herberg (tonnen, tafel zonder botsing, drinkbak `SM_Kit_Drinkbak` en
                paal met ring `SM_Kit_Paal_Ring` uit de bouwset); lantaarn en uithangbord bestonden al. Gevonden en opgelost:
                de kar van de smidse en twee oude tonnen stonden voor de herbergdeur (build_hattem_blockout.py HOUSE_PROPS,
                nieuw `setup_hattem_blockout.py --props-only`); een NPC-bank stond pal voor de deur, de banken staan nu aan
                de tafel (setup_npcs.py leest de tafel uit huizen_deco.json, buitenste bank omgedraaid); eten/drinken ging
                naar het midden van het huis -> NPC's bleven in de zijsteeg staan; nu een punt voor de tafel. Getest: om
                19.30 uur zitten drie NPC's aan de tafel te drinken. Vel `docs/lookdev/herberg_7b_spel.jpg`.*
            7c. [x] **Hoofdroute** Dijkpoort -> Markt -> kerk: huizen aan de route krijgen vaker luifels, uithangborden,
                stoepen en set dressing; goot/afwatering langs de straat.
                *Gedaan 2026-11-20: `main_street()` in hattem_houses.py (voorgevel < 8 m van de route of naar de Markt
                gekeerd): luifel 28 -> 60 %, uithangbord 8 -> 40 %, vaker een stoep, ton/hout/bank x1,7. Alleen drempels
                veranderd: 10 huizen anders, de rest gelijk. Goot/afwatering blijft bij "Grond v2" (rest), want dat is
                werk aan het grondmasker. Vel `docs/lookdev/hoofdroute_7c_spel.jpg`.*
            7d. [x] **Kerk:** omgeving (kerkhof met grafzerken, muurtje/hek) — kerk zelf is v3.
                *Gedaan 2026-11-20 (onderzoek `docs/research/KERKHOF_1535.md`): kerkhofvorm in blockout.json (KERKHOF in
                build_hattem_blockout.py), gras i.p.v. keien (landmask + groundmask3), `kerkhof_1535.py` (kruisen, grafplank,
                stenen kruis, zerk, grafheuvels, vlechthek, hekpoort), `setup_hattem_kerkhof.py` (hek langs de vorm, 113
                grafplekken uit een raster, hoofd west). GPU 15,14 ms, 60 fps. Vel `docs/lookdev/kerkhof_7d_spel.jpg`.*
      *Voortgang muren, torens en kasteel v3 (2026-11-12):*
      - [x] **Stadsmuur v3** (`hattem_walls.py`): varianten `SM_Muur_Recht_10/_10_B/_10_C` en `_5/_5_B`
            (`setup_hattem_walls.py` wisselt ze af), kantelen ongelijk hoog en ~1 op 6 half afgebrokkeld, scheve
            dekplaten, ruwe tufblokken in het talud, regenstrepen onder de schietgaten, vlekkerige verwering, buik en
            zakking per stuk (nul aan de kopse kanten: de stukken sluiten nog aan). Hoek- en eindstukken: alleen kantelen.
      - [x] **Torens v3:** `SM_Toren_Rond/_B/_C` (dakhoogte 8,0 / 6,4 / 9,6 m), niet meer zuiver rond (2-4 cm), dak
            iets uit het lood, golvende dakvoet, tufblokken, regenstrepen onder sleuven en vensters.
      - [x] **Kasteel v2+v3** (`hattem_castle.py` -> `SM_Kasteel_DikkeTinne`, `setup_hattem_castle.py`): vervangt de
            blokkendoos. Ringmuur met weergang en kantelen, twee grote ronde torens ("dikke tinnen", doorsnede 14 m)
            aan de veldzijde, twee kleine hoektorens en een poortgebouw aan de stadszijde, zaalbouw met trapgevels.
            Alleen de twee grote torens, het bouwjaar 1404 en de dikke muren zijn overgeleverd; de rest is een keuze (❓).
            Nog: brug over de kasteelgracht, valhek, trap naar de weergang, interieur.
      - [ ] Lookdev-vellen: `docs/lookdev/muur_v2_boven_v3_onder_*.jpg`, `docs/lookdev/kasteel_v3.jpg`; gebruiker beoordeelt.
      - [x] In Unreal gezet en in het spel bekeken (2026-11-12): muurvarianten sluiten aan, kasteel staat op het
            maaiveld in zijn gracht. Kasteelvensters zijn nog vlak; brug/valhek/weergangtrap ontbreken.
      - [x] *(2026-11-14)* **Poorten v3:** de vijf blokmodel-poorten zijn echte modellen (`hattem_gates_1535.py`):
            Hoenwaardsche poort naar de Sassenpoort (vier achtkante hoektorens met spitsen, schilddak met dakruiter),
            Nieuwstadpoort (poorttoren met hakesteen-hoeken, kantelen, tentdak), Dorppoort (trapgevels), Slotpoort
            (zadeldak), Waterpoort (op muurhoogte met weergang, geen valhek). Zelfde doorgang als de Dijkpoort, dus de
            deuren/valhekken passen. Muur sluit aan (nieuw hoekstuk R21). Opnames: `docs/lookdev/poorten_v3_*.jpg`.
            Nog: trap van de Waterpoort naar de Streng, interieur/trap naar de weergang. Alles behalve de Dijkpoort-
            herkomst en "naar de Sassenpoort" is een keuze (❓).
      - [x] *(toegevoegd 2026-11-14, gebruiker: "laat een agent vergelijkingen maken met echte stadspoorten ... kritisch
            als game designer")* **Poorten v4** volgens `docs/research/POORTEN_1535_VERGELIJKING.md` (top-5):
            1. [x] *(2026-11-14)* verwering zoals muur v3 (vertexkleur 'Verwering', Bevel/WeightedNormal), tufstenen
               voet, schampstenen in de doorgang, ongelijke/afgebrokkelde kantelen;
            2. [x] *(2026-11-14)* Hoenwaard naar de Sassenpoort: veldtorens rond -> achtkant op boogfries, hangtorentjes
               aan de stadszijde, mezekouw met werpgaten, beeldnissen met beeld, windvanen (ijzer; verguld materiaal
               ontbreekt nog); kantelen weg. Opnames: `docs/lookdev/poorten_v4_*.jpg`;
            3. [x] *(2026-11-14)* Nieuwstadpoort anders dan de Dijkpoort: 10 m breed, zadeldak met de nok langs de muur
               en topgevels opzij, houten weergang aan de veldzijde, traptoren aan de stadszijde, hijsluik, vanen +
               wimpel, hakesteen alleen onderaan, bussengat; **bolwerk** (`SM_Poort_Nieuwstad_Bolwerk`: bakstenen
               wal met aarden kruin en palissade, toegang met open deuren, huisje, slagboom, bus) op de strook tussen
               binnen- en buitengracht, geplaatst via `bridges.json` "outworks";
            4. [x] *(2026-11-14)* omgeving (`gate_surrounds_1535.py`): houten waakhuis met bank, brandhout en lantaarn
               aan het veldeinde van de brug bij Dorppoort, Hoenwaard en Dijkpoort (vlakste droge plek), open slagboom
               ernaast, schampstenen aan beide brugeinden (5 bruggen), keien door elke poort (14 m binnen, 6 m buiten;
               `build_hattem_groundmask3.py`), fakkelpalen weg -> lantaarns aan de waakhuizen en het bolwerkhuisje;
               bolwerk: grasmat (`MI_Graszode`, `setup_gate_materials.py`), kleiner afdak, slagboom 30°. Kanon:
               alleen in het bolwerk. Opnames: `docs/lookdev/poorten_v4_omgeving.jpg`;
            5. [x] *(2026-11-15)* doorgang om te beleven (`gate_passage.py`, alle zes poorten incl. de Dijkpoort):
               zandstenen gordelbogen en kruisribben op consoles met sluitsteen per travee, deur naar de trap
               (eiken, gehengen, zandstenen omlijsting; Nieuwstad aan de kant van de traptoren), nis met stenen bank
               en eiken zitplank (collision met inham, je kunt erin staan), uitgeschuinde schietgaten. Alles tussen de
               opengedraaide deuren en de valheksleuf. Waterpoort: alleen ribben + schietgaten (te kort). Opnames:
               `docs/lookdev/poorten_v4_doorgang.jpg`. Nog niet: zitten op de bank (interactie), haardje, goot.
            Verder: [x] *(2026-11-15)* Waterpoort trap + steiger + smaller (doorgang 2,0 m met deuren `SpitsSmal`; tufstenen
            trap tussen bakstenen wangen die het oeverprofiel volgt, eiken steiger met meerpalen, pad over de trap; opnames
            `docs/lookdev/waterpoort_trap_steiger.jpg`; nog niet: kraanbalk, houten mezekouw, schuit aan de steiger),
            [x] *(2026-11-15)* Slotpoort nok langs de muur + wapensteen (topgevels opzij met luikje, schild in een
            zandstenen plaat boven de boog, vlaggenstok met vaantje; het wapen zelf nog als decal; **geen valhek meer**:
            het stak door het lagere dak), [x] *(2026-11-15)* Dorppoort trapgevel alleen stadszijde (veldzijde:
            uitgekraagde borstwering met kantelen, schild achter de borstwering, bussengat), [x] *(2026-11-15)* Dijkpoort
            voorpoort (`dijkpoort_voorpoort.py`, ontwerp `docs/research/DIJKPOORT_VOORPOORT_ONTWERP.md`: twee ronde torens ✅
            [Kouwenhoven 2019], poortmuur met open weergang, hofje 7,1 x 15 m met keien, verbindingsmuren met weergang op
            4,5 m, NW-muur met sleutelgatschietgaten ✅, trappen <= 35 graden, lantaarn; opnames
            `docs/lookdev/dijkpoort_voorpoort_spel.jpg`).
      - [x] *(toegevoegd 2026-11-15, uit het voorpoort-ontwerp; klaar 2026-11-16)* Dijkpoort vervolg: (a) [x] *(2026-11-16)* het talud
            voorpoort -> brughoofd was ~36 % (te steil voor karren): oprit met keermuurtjes, brughoofd/brug in `bridges.json`
            mee aanpassen. *Gedaan: `DIJK_RAMP` in `build_hattem_heightmap.py` (4,38 -> 3,38 m NAP, 8,4 %, alleen de kern
            |y| <= 1,6 m), brug begint aan de stadskant 0,9 m hoger (dek 3,37 -> 2,45, ~5 %), `SM_Poort_Dijkpoort_Oprit`
            (`dijkpoort_voorpoort.py`: bestraat dek `MI_Straatkeien`, bakstenen keermuren 0,6 m boven de weg met zandstenen
            deklaag en tufvoet, eindpijlers, bakstenen brughoofd); schampstenen aan de stadskant van die brug vervallen.*
            (b) [x] *(2026-11-16)* halfrond bolwerk met kanonkelders buiten de Dijkpoort (Kouwenhoven: 1500-1525 ⚠️) op x 15..22.
            *Gedaan: ontwerp `docs/research/DIJKPOORT_BOLWERK_ONTWERP.md` (barbacane ✅, D-vorm Ø 10,8 m aan de oostkant naast
            de oprit ❓), `dijkpoort_bolwerk.py` -> `SM_Poort_Dijkpoort_Bolwerk` (kelder met 3 geschutnissen en sleutelgaten,
            open dek met bus en huisje met keldertrap, toegang via een hekje in de oostelijke keermuur van de oprit), maaiveld
            binnen de muren onder de keldervloer (`DIJK_BOLWERK` in de heightmap), lantaarn in de kelder (brandt ook overdag).
            Opnames `docs/lookdev/dijkpoort_bolwerk_spel.jpg`, `_blender.jpg`. Nog: kogels/kruit in de kelder, bus bedienbaar;*
            (c) gameplay hofje: tolgaarder (*wechgelt* ✅), poortwachter die bezoekers controleert (Münster 1535),
            plakkaat tegen de wederdopers, 's nachts dicht (beweegbare deuren via AEWGate, scharnieren op x 13,05).
            *Uitwerking (2026-11-16; het echte dialoogsysteem is fase 6, dit is een eerste versie die daarin opgaat):*
            [x] c1 voorpoortdeuren als losse vleugels + AEWGate (dicht 21.30-6.00 met de wacht erbij);
            [x] c2 ondertitels + `AEWReadable` (plakkaat lezen) + praten met NPC's (korte regels per rol, C++);
            [x] c3 wacht in het hofje spreekt je aan bij binnenkomst en kijkt naar je; tolgaarder aan tafel met geldkist,
                "Tol betalen" zet het wereldfeit `TolBetaald_Dijkpoort` (de wacht reageert erop);
            [x] c4 plakkaat (plank met papier) naast de Dijkpoortboog, tekst naar het mandaat tegen de wederdopers ⚠️.
            *Gedaan 2026-11-16, getest in -game (`docs/lookdev/dijkpoort_hof_gameplay.jpg`). Nog: betalen kost nog geen geld
            (geen munten in de inventaris), het feit TolBetaald blijft voor altijd staan, de wacht houdt je niet echt tegen,
            gesproken stemmen; de rest komt met het dialoogsysteem (fase 6).*
            Opnames: `docs/lookdev/poorten_v4_slot_dorp.jpg`.
      - [x] Bruggen, beschoeiing, rekwisieten, kerk en molen v3. *(alle 5 stappen klaar 2026-11-18; opgedeeld 2026-11-16, in deze volgorde; per stap een
            voor/na-vel in `docs/lookdev/`)*
            1. [x] **Bruggen v3** (`hattem_bridges.py`): gehakte, kromme eiken balken met nerf (`MI_Eikenbalk`), palen
               scheef en ongelijk, dekplanken ongelijk breed/dik met kieren, dek zakt tussen de jukken, uitgesleten
               rijspoor (verwering), ijzerbeslag/spijkers, leuning niet strak; sluisbrug: borstwering zakt, uitgesleten
               dekplaat. Voor/na-render met een vast lookdev-script.
               *Gedaan 2026-11-16: `hewn()`/`pile()`/`nail()` in de generator, dek zakt 2-4 cm per vak (collision op de
               rechte lijn), leuningregels per vak, ketting met schakels, kist met ijzeren banden, rijsporen in de
               verwering; sluis: dekplaat in losse zandstenen blokken, borstwering/gevels licht vervormd. Lookdev:
               `Tools/Blender/lookdev_bridges.py` (vellen `docs/lookdev/bruggen_v3_voor_na.jpg`, in het spel
               `bruggen_v3_spel.jpg`). 45-70k driehoeken per brug (Nanite). Nog niet: gebroken/ontbrekende planken,
               mos/algen als eigen decal, de klep kan nog niet omhoog.*
            2. [x] **Beschoeiing v3** (`SM_Beschoeiing_4m`): palen scheef/ongelijk, kromgetrokken planken, een
               losgeraakte plank, 2-3 varianten zodat de rij niet herhaalt.
               *Gedaan 2026-11-16: `SM_Beschoeiing_4m` / `_B` (losgeraakte plank) / `_C` (schoorpaal, minder verweerd),
               afwisselend geplaatst door `build_hattem_bridges.py` (20/20/20).*
            3. [x] **Rekwisieten v3** (`props_1535.py`, `market_1535.py`): put, kuipen, kramen, manden.
               *Gedaan 2026-11-16: nieuwe module `organic_1535.py` (gehakte balk, ronde paal, losse duigen, scheve
               hoepel, planken bodem, getwijnd touw, vlechtwerk, spijker). Ton/kuip/haringvat/emmer uit duigen; put met
               scheve, bollende schacht, losse zandstenen randblokken, gehakte stijlen, opgewonden touw, plankendak met
               latten; kramen met kromme palen, gehakte schragen, ongelijke planken met spijkers, ongelijk bollende luifel;
               manden met rijen om en om, ovaal/scheef, getwijnde rand en hengsel. Lookdev `Tools/Blender/lookdev_props.py`;
               vellen `docs/lookdev/rekwisieten_v3_voor_na.jpg`, `rekwisieten_v3_spel.jpg`. Maten en collision gelijk.*
            3b. [x] **Texture streaming bij nieuw geïmporteerde Nanite-meshes** *(toegevoegd 2026-11-16 bij rekwisieten
               v3: de bakstenen put bleef in `-game` op de laagste mip (roze vlek); met `r.Streaming.FullyLoadUsedTextures 1`
               scherp. Uitzoeken: streamingdata bouwen (Build Texture Streaming) of de import/het materiaal aanpassen,
               zodat dit niet per asset opnieuw opduikt.)*
               *Gedaan 2026-11-17: geen asset-probleem maar een engine-fout (UE 5.8): bij het laden van een World
               Partition-cel noteert de streamer één keer welke textures dat level gebruikt; textures die dan nog niet
               klaar zijn, tellen daarna nooit meer mee voor de statische meshes in die cel. Dat gold niet alleen voor de
               put: in een meting misten huizen en muren tot de helft van hun textures. Oplossing in C++:
               `EWStreamingAudit.cpp` meldt de statische meshes van een cel 6 s na het laden opnieuw aan (`ew.StreamAudit`,
               standaard 1). Put nu 256x256 i.p.v. 64x64 (`docs/lookdev/streaming_put_voor_na.jpg`); geen meetbaar
               fps-verschil (4 runs om en om). Diagnose-commando: `ew.StreamDebug <meshnaam> [refresh]`.*
            4. [x] **Kerk v3** (`hattem_church.py`).
               *Gedaan 2026-11-18: zelfde maten, draaipunt en collision; afwerking zoals muren/kasteel (Bevel, Weighted
               Normal, vertexkleur 'Verwering', vloeiende vervorming, doorgezakte nokken van schip, toren en Mariakapel).
               Nieuw: zandstenen plint met waterlijst (open bij de deuren), gootlijst met klossen (niet boven de vensters),
               schuine dagkanten, ijzeren brugstaven, oculus in het maaswerk, scheve lekdorpels; deuren van losse eiken
               planken met hengsels, ring en uitgesleten drempel; toren met ruwe tufblokken, steigergaten, galmborden,
               kruis en haan; dakruiter met klokje en haan op het schip (aanname), kruisen op koor en Mariakapel, loden
               nokken. Lookdev `Tools/Blender/lookdev_church.py`; vellen `docs/lookdev/kerk_v3_voor_na.jpg` en
               `kerk_v3_spel.jpg`. 356k driehoeken (Nanite). Nog niet: glas-in-lood (eigen roadmappunt), interieur.*
            5. [x] **Watermolen v3** (`hattem_watermill.py`).
               *Gedaan 2026-11-18: zelfde maten, draaipunt en drie grote UCX-vormen (nu 25 UCX met jukken, lager,
               drempel, molensteen); afwerking via `hattem_walls.finish`. Rietdak als pakket van 35 cm met bulten, golvende
               dakvoet en doorzakkende nok, nok van graszoden, eiken windveren; muur als één romp (geen naad bij de
               topgevel); plint van veldkeien in kalkmortel; plankendeur, schuine dagkanten, lekdorpels, muurankers,
               hijsbalk met katrol/touw/haak, schoorsteen met kop. Rad: velgen uit overlappende velgstukken met bouten,
               gehakte armen, 32 schoepen + bodemplanken, achtkante as met banden, lagerpijler. Goot: losse planken met
               kieren en spijkers, U-klampen, jukken van ronde palen met schoren, kopschoren, schuif met heugel. Spatzone
               (nat/groen) op de noordgevel. Oude molensteen tegen de zuidgevel. Lookdev `Tools/Blender/lookdev_mill.py`;
               vellen `docs/lookdev/molen_v3_voor_na.jpg`, `molen_v3_spel.jpg`. 149k driehoeken (Nanite).
               Nog niet: water in de goot / over het rad (roadmappunt Water), draaiend rad, interieur.*
      - [x] *(toegevoegd 2026-11-18, reden: gevonden bij molen v3)* **Generators repareren na kerk v3:** `hattem_church.py`
            v3 heeft `bm_to_object` en de oude `Group()` (zonder Part) verwijderd; daardoor starten `props_1535.py`,
            `hattem_gates_1535.py`, `hattem_dijkpoort.py`, `dijkpoort_voorpoort.py`, `dijkpoort_bolwerk.py` en
            `hattem_farm.py` niet meer (de assets in Unreal zijn in orde, alleen opnieuw maken lukt niet). Ook veranderen
            `Openings.window/door` (schuine dagkant, brugstaven, plankendeur) en `saddle_roof` (loden nok) de uitkomst.
            Aanpak: oude API terugzetten in `hattem_church.py` (of een klein compat-module), elke generator naar een
            testpad draaien en vergelijken met de huidige .blend, pas daarna overschrijven.
            *Gedaan 2026-11-18: bevroren kopie van de v1-bouwdoos `Tools/Blender/generators/church_kit_v1.py` (zonder
            build); de 9 oudere generators (ook `gate_parts_1535`, `gate_passage`, `gate_surrounds_1535`) importeren
            daaruit. Testscript `Tools/Scripts/regen_compare.py` (build naar een testmap, vergelijking per collectie):
            props 21/21, boerderijen 3/3, poortdelen 8/8, poortomgeving 3/3, poorten 8/8, voorpoort 3/3, bolwerk 1/1,
            markt 15/15 gelijk. Dijkpoort: zelfde aantallen, coördinaten wijken cm's af omdat de .blend (15-11 18:33)
            ouder is dan de laatste wijziging van `gate_passage.py` (19:40, kleinere nis/consoles); niet door deze fix,
            .blend niet overschreven.*
- Werkwijze: afgehandelde screenshots naar `Feedback/klaar/` met een opname van na de fix ernaast.

#### Prioriteit (gebruiker 2026-11-06) — eerst doen, vóór nieuwe onderdelen
- [x] **Modder zonder schoenafdrukken:** Modder = Poly Haven `mud_forest` (blad, takjes, geen zolen) i.p.v. brown_mud_02
      (2026-11-06; opname buiten de Dijkpoort: geen afdrukken meer)
- [x] **Zwemmen: benen** bewegen niet (stijf naar beneden gestrekt), alleen de armen -> echte zwemslag met beenslag
      *(2026-11-06: de animatie heeft wel beenslag (kuit 50°, dij 20°); de GASP-graph overschrijft de benen na de slot ->
      UEWAnimInstance zet de beenbotten nu na de hele graph terug uit de zwemanimatie. Opnames in de IJssel: benen achter
      het lichaam en in beweging (beenslag). Gebruiker beoordeelt.)*
      *(2026-11-08: gebruiker bevestigt dat de benen meebewegen; verfijning staat bij de feedbackpunten.)*
- [x] **NPC-loopanimatie:** NPC's lijken heel snel kleine stapjes te zetten -> natuurlijk lopen (motion matching/
      versnelling bij AI-paden) *(2026-11-06: bUseAccelerationForPaths + bRequestedMoveUseAcceleration aan; gebruiker beoordeelt)*
      *2026-11-21 gemeten met het nieuwe `ew.NPCGait [naam|speler] [s]` (snelheid, stappen/s, paslengte, glijden van de
      standvoet, stilvallen): sinds 11-06 geen trippelen meer, NPC's liepen precies als de speler (200 cm/s, 2,0 stappen/s,
      passen van 1 m, 0 keer stilgevallen). Maar 200 cm/s = 7,2 km/u, stevig doorstappen. A/B `ew.NPCWalkScale`: 170 / **140**
      / 120 cm/s -> 140 heeft de rustigste pas (1,6/s, 86 cm) en glijdt het minst (17-19 cm/s; speler 27); bij 120 worden de
      passen weer korter en sneller. Nu standaard 0,7 (~140 cm/s) met +-7 % per NPC. NPC's komen daardoor ~30 % later aan
      (er is geen 'eerder vertrekken'). Gezien: buiten 12 m (animatie 30 / 15 Hz) schuift de standvoet tussen twee updates
      ~2 cm mee en springt terug -> zie het punt hieronder.*
- [x] *(toegevoegd 2026-11-21, gezien bij de NPC-gangmeting)* **NPC-animatie op afstand vloeiender:** de lagere
      animatiedetail (`AnimDetailIntervals` 30/15 Hz via tick-interval) interpoleert niet tussen updates; de voeten schuiven
      kort mee met het lichaam. Proberen: URO met `bInterpolateSkippedFrames` i.p.v. tick-interval, A/B op game thread
      (stap 1 van de prestatie-noodstop) en met `ew.NPCGait` (glijden bij detail 1-2).
      *2026-11-22 klaar: URO van de engine werkt hier niet (de mannequin is onzichtbaar -> 'niet gerenderd' = 1 op 4 frames
      zonder interpolatie). Nu externe animatie-aansturing (`EnableExternalTickRateControl` + interpolatie) in
      `UEWAppearanceComponent::TickAnimRate`: detail 1 = update elke 2 frames, detail 2 = elke 4, daartussen interpoleren;
      detail 3 (niet in beeld) houdt het tick-interval. `ew.NPCAnimInterp 0` = oude manier. Gemeten (`ew.NPCGait`, nu met
      "pose bevroren %"): glijden detail 1 152-221 -> 18-30 cm/s, detail 2 157-176 -> 25 cm/s (volle detail 20-51), pose
      bevroren 70-90 % -> 0 %. A/B op de Markt: game thread gelijk (11,1 ms), animatietaken op de werkthreads 1,2-1,5 ms
      minder.*
- [x] **Biodiversiteit:** de kaart rijker vullen met diverse grassoorten, stenen, bloemen en struiken
      *(2026-11-06: `wildflowers_1535.py` (tech-art-agent): 16 soorten x 3 (raaigras, kropaar, struisgras, zuring, pitrus,
      riet, boterbloem, madeliefje, rode/witte klaver, weegbree, duizendblad, klaproos, korenbloem, struikhei, jeneverbes),
      materiaal M_EW_FoliageVC (`setup_wildflowers.py`), 8 nieuwe grassoorten in het landschapsmateriaal. Opnames: weiland
      gemengd, heide met struikhei. Nog: hei te bleek/schaars, meer stenen, struiken langs erven, akkers/enk-kanaal.)*
      *(2026-11-07, sessie 15: eigen heidekanaal (21 ha) met dichtere, donkere struikhei, struisgras en jeneverbes;
      enk (3 enken, 88 stroken, laag Akker met voren, akkerrand, steentjes); keien 157 -> 654 (schaal gerepareerd);
      struiken bij erven, langs de beek en houtwallen. Fix: vertexkleur in M_EW_FoliageVC is sRGB -> pow 2,2 (hei en
      jeneverbes waren wit). Opnames: hei paarsbruin, enk met zachte randen. Nog: jeneverbes in groepjes i.p.v. gelijkmatig,
      heidebodem verder weg donkerder (`Tint_Heide`), eigen knotwilg- en vliermesh.)*
      *(2026-11-21/22, klaar: **knotwilg** eigen generator `knotwilg_1535.py` (3 varianten, 61 stuks in rijen langs sloten en
      de beek, 2-3,5 m van het water), **vlier** als PVE-struik (SK/SM_Vlier_A/B, geveerd blad; 31 stuks op erven/oevers/werf,
      vervangt Poly Haven shrub_02/03), **jeneverbes** in 342 groepjes van 3-8 rond een grotere moederstruik (scatter; het
      landschapsgras nog maar 0,02/m2), **heidebodem** vloeit tussen 35 en 60 m over naar donker paarsbruin `Tint_HeideVer`.
      Gevonden in het spel: de knotwilgstam was een dambord (M_EW_Surface miste de vlag Instanced Static Meshes) en de kop
      leek op een paddenstoel (smalle hals onder een bol van 1,6x) -> stam loopt nu over 85 cm uit naar 1,32x met een plat
      bovenvlak. Voor/na `docs/lookdev/knotwilg_voor_na.jpg`.)*
- [x] **Meer verlichting** in en rond de stad 's avonds (straat, poorten, erven, herberg); licht achter de ramen van
      binnenuit hoort bij "Huizen betreedbaar" (interieur) -> daar bewaard; v1 (kaarslicht in het glas) bestaat al
      *(2026-11-06: `SM_Prop_Lantaarn` + 25 lantaarnpalen (herberg, rijkere huizen, kerk, erven), totaal 50 vuurlichten)*
- [x] **Markt mooier:** meer kramen, waren, mensen, details (waag, pomp, kraampjes met luifels)
      *(2026-11-07, sessie 15: onderzoek `docs/research/MARKT_1535.md` (waag pas 1621, pompen 18e eeuw -> waterput met
      windas + waagbalk in de open lucht); `market_1535.py` (14 assets: 3 kramen met luifel, open kraam, schragentafel, put,
      waagbalk, manden, haringvat, kist laken, aardewerk, kaas) + `setup_hattem_market.py` (74 stukken, 8 kramen, oude 3
      kramen weg). Opname: twee rijen, put in het midden, waag voor de kerk, looppaden vrij. Nog: meer mensen (NPC's),
      kleurcontrole van de nieuwe materialen, schandpaal/kaak later.)*
      *(2026-11-23, **meer mensen** klaar: 7 kramers (groente, kaas, aardewerk, vis, fruit = de Marktvrouw, brood,
      eieren) staan van 6.45 tot 17 uur achter of naast hun kraam en kijken het gangpad in; 3 nieuwe marktgangers
      (huisvrouw, knecht, weduwe). Elk marktbezoek (ook van boer, koopman, koster, ...) wordt nu verdeeld over 34
      koperplekken voor 17 kramen, om de 25-50 min een andere, nooit twee tegelijk op één plek (was: allemaal naar één punt).
      Drukste moment 9.30: 14 mensen op de Markt. Werkdagen; zondag gaan de kramers naar de kerk. Kraamopstelling gedeeld in
      `Tools/Unreal/market_layout.py`. Kosten (A/B binnen één run, nieuw `ew.NPCHideTag EWMarktExtra 1`): frame 15,4-15,6
      -> 16,4-16,7 ms (~64 -> ~60 fps), game thread +4,8 ms (9,3-10,2 -> 14,0-15,1; niet de bottleneck), GPU +1 ms. Een
      lagere animatie-update voor stilstaande NPC's (vanaf 4 m) gaf geen meetbaar verschil -> teruggedraaid. Vel
      `docs/lookdev/markt_mensen_spel.jpg`. Nog open: kleurcontrole van de marktmaterialen, schandpaal/kaak, kleding 1535
      (nu twee lichamen in moderne kleding, zie "Kledingpakket 1500").)*
- [ ] *(toegevoegd 2026-11-23, reden: meting bij "Markt mooier")* **NPC's goedkoper op de game thread:** elke
      MetaHuman-NPC kost ~0,55 ms game thread (9 extra marktmensen: +4,8 ms, waarvan animatie +2,4, EndOfFrameUpdates +0,9;
      15 ticks per NPC, waarvan 6 groom). Met 29 NPC's zit de Markt op 14-15 ms game thread: weinig ruimte voor meer drukte.
      Onderzoeken: waar de animatietijd van een stilstaande NPC zit (GASP-AnimBP van de onzichtbare mannequin naast de
      activiteitslus?), groom-ticks, en later Mass/'populatie op papier' voor mensen op afstand.
      - [x] Meten per onderdeel (`ew.NPCCost <masker>|list`) en gezicht/kleding/haar op afstand goedkoper (`ew.NPCBodyLOD`)
            *(2026-11-23: elke NPC tikte gezicht (eigen AnimBP + RigLogic-nabewerking), romp en voeten (nabewerking die de
            pose kopieert) en 6 grooms elke frame, ook ver weg en uit beeld; alleen het lichaam volgde de NPC-LOD.
            Meting op de Markt (35 NPC's, A/B in één run): gezicht+kleding stil -4,9 ms GT, haar weg -2,3 GT/-1,7 GPU,
            gezichtsnabewerking -2,0 GT. Nu vanaf 12 m: gezicht in het ritme van het lichaam (zelfde interpolatie) zonder
            nabewerking, romp/voeten volgen het lichaam als leader, haarsimulatie uit; uit beeld ook geen haar. Dichtbij
            (< 12 m) en de speler: alles zoals het was. Resultaat: **GT -2,7 tot -3,7 ms, GPU -1,1 ms** (frame 18,5-18,8 ->
            17,3-17,6 ms); in beeld op 15-30 m geen verschil te zien.)*
      - [x] Bewegingscomponent stil bij staand werk (`ew.NPCMoveSleep`) en zweefstand stil
            *(2026-11-23: meting per onderdeel (`ew.NPCCost` 32/64/128/256): mannequin-animatie ~2,5-3 ms, CharacterMovement
            2,6 ms, lichaam 0,5-1 ms, actor-tick ~0,3 ms. Staand bezig (aangekomen, niet zittend, op de grond): CharacterMovement
            tikt niet, wakker bij vertrek/opstaan/teleport; zweefstand (onzichtbaar buiten het geladen gebied): ook mannequin en
            lichaam stil. Na opwarmen (iedereen op zijn plek): CharacterMovement 2,3-2,6 -> 1,5 ms, echt werk op de game thread
            ~1-2 ms minder; op de Markt is de GPU de rem, dus de beeldtijd blijft gelijk. 18 van 35 NPC's slapen dan.)*
      - [x] De onzichtbare mannequin bij staand werk alleen de werklus laten spelen (`ew.NPCAnimSingle`)
            *(2026-11-23: na het inblenden (0,6 s) schakelt de mannequin van de GASP-AnimBP (lus in de DefaultSlot) naar
            single node met dezelfde lus op dezelfde tijd; bij vertrek AnimBP terug, lus op dezelfde tijd en 0,4 s
            uitblenden. Markt na opwarmen (nieuw/oud/nieuw/oud): Animation 2,86/3,95/2,98/4,06 ms, GT zonder wachten ~1 ms
            minder; 17 van 35 NPC's spelen alleen hun lus. Op de werf bekeken: zagen/mortel bewegen, lichaam volgt, om
            12.30 lopen ze gewoon weg.)*
      - [ ] Rest: EndOfFrameUpdates (~1,8 ms); later Mass/'populatie op papier' voor mensen op afstand
- [x] **Alle huizen herzien** (behalve de kerk; die alleen nog glas-in-lood): realistischer en gedetailleerder
      (zie ook "Gebouwen realistischer (v2)")
      *(2026-11-07, sessie 15: **bezig** — vorm/variatie in `hattem_houses.py` (techart-agent) en materialen/fotoscans/
      verwering in `setup_building_materials.py` (tweede techart-agent). Afspraak verwering: vertexkleur `Verwering`
      R = vuil/vocht onderaan, G = mos, B = roet, A = ouderdom per huis; wit = geen verwering.)*
      *(2026-11-07, klaar v2: 271 huizen (vakwerk 100, baksteen+vakwerk 82, vakwerk/baksteen 54, trapgevels 71, puntgevel 26;
      37 pakhuizen; brede percelen in 2-3 panden), fotoscans (CC0), verwering in M_EW_Surface, mos begrensd. Gemiddeld
      22.700 driehoeken per huis (6,2 mln totaal; was 0,25 mln) -> prestatiemeting nodig. Import in delen (`--max 25`).
      Opnames: Markt, straat bij de Dijkpoort, vanuit de lucht. Gebruiker beoordeelt.)*
- [ ] *(toegevoegd 2026-11-23, gebruiker: "onderzoek via welke weg je zelf animaties kunt maken ... en integreren waar
      nodig")* **Eigen animaties maken** (onderzoek `docs/research/ANIMATIES_MAKEN.md`): drie lagen: Kimodo (tekst ->
      beweging, NVIDIA, commercieel toegestaan) voor werkbewegingen, markerless mocap van Epic (video -> beweging) voor
      gevecht/gebaren, rekenwerk in Unreal-Python voor handen op voorwerpen. HY-Motion valt af (licentie geldt niet in de EU).
      - [x] Kimodo installeren (eigen Python 3.11-omgeving) en testen op de RTX 2070 (tekst-encoder in 4-bit op de GPU)
            *(2026-11-23: geïnstalleerd in `C:/ExoTools/kimodo` (.venv, torch 2.14 cu126, CMake voor MotionCorrection),
            model Kimodo-SOMA-RP-v1.2 gedownload. Het tekstmodel (LLM2Vec op Llama-3-8B) is **gated** bij Meta en past in
            bf16 niet (16 GB): `Tools/Animation/kimodo_make.py` laadt het in 4-bit op de GPU. **Wacht op de gebruiker:**
            Hugging Face-toegang tot meta-llama/Meta-Llama-3-8B-Instruct + token in ~/.cache/huggingface/token.)*
      - [x] Omzetscript SOMA-skelet -> UEFN-mannequin
            *(2026-11-23: `Tools/Animation/bvh_to_fbx.py` (Blender: BVH -> FBX met blokjeslichaam, scène in cm) en
            `Tools/Unreal/setup_kimodo_retarget.py` (import, IK_EW_Kimodo met de Motifect-ketens, RTG_EW_Kimodo_naar_UEFN,
            AS_KM_<naam>, meting Saved/anim_houding_kimodo.txt). Getest met het Kimodo-voorbeeld rennen+springen: heup
            79-123 cm, voeten 8-91 cm, 8,9 m vooruit. Eerst kreeg elk bot schaal 100 (meters) -> heup op -78 m; opgelost.
            Nog: in het spel bekijken met een echte werkbeweging.)*
      - [x] Eerste inzet: timmerman zaagt, tuinvrouw schoffelt, metselaar mengt mortel (vervangen bukken/smidsslag)
            *(2026-11-23: **timmerman zaagt** (AS_KM_zagen_02 + SM_Prop_Handzaag) in het spel bekeken: zaag naar voren over
            de balk, slagen zichtbaar, voeten stil. Kimodo: tekstmodel 4-bit 5,7 GB, 3 varianten van 8 s in 67 s. Nodig
            gebleken: `kimodo_grip.py` (Kimodo-handen zijn open en de pols knikte 69-104 graden -> hand in het verlengde
            van de onderarm + vuist), zaagblad naar +Y in het model, `preview_motion.py` om varianten te kiezen. Vel
            `docs/lookdev/kimodo_zagen_spel.jpg`. Nog: schoffelen, mortel mengen.)*
            *(2026-11-23, klaar: **tuinvrouw schoffelt** (AS_KM_schoffelen_02 + nieuwe SM_Prop_Schoffel) en **metselaar
            mengt mortel** (AS_KM_mortel_02 + schop); varianten gekozen op handafstand/ritme/hoogte + strips. Gevonden en
            opgelost: (1) steel in twee handen klapte om als de handen van hoogte wisselden -> UEWHeldPropComponent hangt
            het voorwerp nu aan de onderste hand (marge 0,15); (2) de moestuin was een navmesh-eiland: het open hekje telde
            mee voor de navmesh, de tuinvrouw schoffelde buiten de heg -> Erf_Hekje zonder navigatie-invloed, werkplek 1,3 m
            verder naar binnen. Vel `docs/lookdev/kimodo_werk_spel.jpg`.)*
      - [ ] Markerless mocap: gebruiker voegt de plugin van Fab toe en maakt een testfilmpje; Claude zet de pijplijn op
- [x] **Meer huizen en gehuchten buiten het centrum** (agent-onderzoek naar plekken in 1535); wens van de gebruiker:
      een huis op de plek van Zandkamp 40 (8051 XD); geen rijtjes maar huizen los om elkaar heen, met NPC's die er hun
      leven leiden
      *(2026-11-23, opgedeeld; plekken en regels uit `docs/research/GEHUCHTEN_1535.md`)*
      - [x] a. Keuterijen: kleine los hoes 13 x 7,5 en 10,5 x 6,8 m (SM_Boerderij_D/E, smallere deeldeur, geen hooiberg) en een
            losse hooiberg (SM_Boerderij_Hooiberg) in `hattem_farm.py`
      - [x] b. Gehuchtgenerator `Tools/Terrain/build_hattem_gehuchten.py`: erven per plek (Het Dorp, Gaedsberg, Nieuwstad,
            buiten de Dijkpoort, Molecaten, Zandkamp 40, Zwijnenberg, Duister, Steeg) op vlakke droge grond, deeldeuren
            naar de weg, los om elkaar heen (afstanden uit de generatorregels); naar blockout.json, zodat bodem, enk,
            hagen en brandnetels vanzelf meegaan
            *(2026-11-23: 23 nieuwe erven (Zandkamp 40 vast op het adres, Het Dorp 5, Gaedsberg 3, Nieuwstad 3 van 5,
            Dijkpoort-buiten 3, Molecaten 2, Zwijnenberg 2, Duister 4); **Steeg weggelaten**: daar loopt op onze kaart geen
            weg. Erfpaden van de deeldeuren naar de weg (landmask), gehucht-erven geven geen eigen enk. Herhaalbaar:
            twee runs geven hetzelfde bestand. Plan `docs/lookdev/gehuchten_plan.jpg`.)*
      - [x] c. Erven aankleden: hooiberg, putwip, moestuinbedden, houtstapel, kippenren/waslijn per erf; in Unreal zetten
            en bekijken (`setup_hattem_blockout.py --farms-only` + `--props-only`)
            *(2026-11-23: 150 erfstukken + de vaste boerderijset; ook de 4 oude boerderijen kregen put/moestuin/houtstapel.
            Geen lantaarnpaal bij gehucht-erven. In het spel bekeken: `docs/lookdev/gehuchten_spel.jpg`.)*
      - [x] d. Bewoners: NPC's per gehucht met een dagritme (erf, akker, Markt, herberg, kerk op zondag)
            *(2026-11-23: 6 bewoners (`GEHUCHT_BEWONERS` in setup_npcs.py): boer en boerin op Zandkamp 40, keuterboer in Het
            Dorp, boerin in Gaedsberg, boer in Duister, veerman buiten de Dijkpoort. Werkdag: mest scheppen, hout, water
            putten, schoffelen in de moestuin (Kimodo); zondag Zandkamp/Het Dorp via de Dorppoort naar de kerk, de rest
            thuis. Tag `EWGehucht`. Kost op de Markt ~0,3-0,7 ms GPU (A/B in één run). Nog geen Markt/herberg: eerst de
            NPC-kosten omlaag (roadmap "NPC's goedkoper").)*
      - [ ] e. Later (geen model): Melatenhuis met Sint-Anthoniekapel bij Gaedsberg, versterkt huis bij Molecaten, veerhuis
- [x] **Controle van eerdere roadmappunten** die nog open staan maar al hadden kunnen gebeuren (agent), met voorrang
      *(2026-11-06: `docs/reviews/2026-11-06_roadmap_audit.md`; ook code-review `..._volledig.md` en visuele review `..._visueel.md`)*
- [x] **Visuele review, snelle winst:** roze debugmuur -> baksteen in wereldprojectie (M_EW_BaksteenWereld); blauwe 'zee' aan de
      rand -> ring van land (`setup_hattem_horizon.py`) (2026-11-06)
- [x] **Uit de visuele review:** kleding 1535 voor speler/NPC's (nu moderne hoodie/jeans), bestrating/goot/mest/stro in
      straten en op de Markt, graven op het kerkhof, verwering/variatie in gevels, grasrand langs gevels weg, zandvloer
      brandt door in de zon, avond te bleek, harde rand van de grasdichtheid, pop-in bij de poort
      *(2026-11-23, opnieuw bekeken op de plekken van de review (`docs/reviews/2026-11-06_visueel.md`): al gedaan elders:
      keien op Markt en straten (grond v2), graven op het kerkhof (7d), verwering in gevels (huizen v2), geen grasrand meer
      langs de gevels. Kleding -> "Kledingpakket 1500" (fase 3). Opgedeeld:)*
      - [x] a. Blauwe "zee" aan de horizon, vanuit de lucht en vanaf hoge plekken
            *(2026-11-23: in unlit zwart = geen grond: de 20 landschapsstukken (LandscapeStreamingProxy) laadden alleen
            binnen het World Partition-laadbereik en er zijn geen HLOD's, dus verder weg zat een gat tussen het landschap en
            de horizonring. Nu altijd geladen (`setup_hattem_horizon.py`, stap `landscape_always_loaded`). Markt: GPU
            +0,2-0,3 ms (NaniteVisBuffer 1,16 -> 1,36), frame gelijk 17,2 ms, geheugen 7,6 GB. Bijwerking: niemand meer in de
            zweefstand (er is overal grond). Vel `docs/lookdev/horizon_landschap_geladen.jpg`.)*
      - [x] b. Keien te licht in de zon (straten bij de Dijkpoort lezen bijna wit): albedo/ruwheid van de keien nakijken
            *(2026-11-23: de textuur zelf is normaal (lineair gem. 0,11, p99 0,28 = graniet). Oorzaak: in een smalle straat
            stelt de automatische belichting af op de schaduw, dan brandt de zon uit. (1) `Tint_Keien` 0,74/0,72/0,68 in
            `setup_landscape_material.py` (vuile, verweerde keien; op de Markt iets natuurlijker, in de straat compenseert de
            belichting het grotendeels). (2) Local exposure via de post process (`ew.LocalExposureHighlight` 0,8 -> 0,5,
            `ew.LocalExposureShadow` 0,8 -> 0,7, EWTimeWeatherSubsystem): A/B in één run 1 / 0,8 / 0,6 / 0,5: zonnige keien
            houden kleur, lucht minder uitgebeten. Markt en nacht bij de Dijkpoort (5 opnames, wisselende volgorde): geen
            verschil. Vel `docs/lookdev/keien_local_exposure.jpg` (links oud, rechts nieuw).)*
      - [x] c. Straten te schoon: goot in het midden of langs de gevels, mest, stro, plassen bij de pompen/putten *(c1 en c2 klaar; afgevinkt 2026-11-25)*
            - [x] c1. Middengoot in het landschapsmateriaal
                  *(2026-11-23: landmask3.A = goot toegestaan (keienstraten binnen de muur; niet op de Markt, 20 m bij de
                  poorten, kerkhof/open ruimtes; `build_hattem_groundmask3.py`), het materiaal tekent met landlat op de
                  hartlijn een strook van 0,8 m met vlakke bodem, randen van 4 cm (normal), donker/vuil in vlekken, vochtig
                  (ruwheid 0,22) en plassen bij regen (`GOOT_HALF_M`, SPOOR_* in `setup_landscape_material.py`). Eerste
                  versie liep als dunne lijnen dwars over de Markt -> masker. Van bovenaf en op afstand goed zichtbaar, van
                  dichtbij een vlakke donkere strook. Vel `docs/lookdev/middengoot_v1.jpg`.)*
            - [x] c2. Mest, stro en plassen: decals/vlakjes langs de goot, bij de putten en voor stallen (bouwset-modder als
                  voorbeeld, `setup_hattem_deco.py`)
                  *(2026-11-24: `Tools/Terrain/build_hattem_straatvuil.py` -> `straatvuil.json`: 354 stuks: in de goot om de
                  ~7 m (42), op de Markt (28), bij 26 putten (modder + plassen), 12 mesthopen en 27 deeldeuren. Texturen in
                  `make_decals.py` (mest/stro/plas_atlas). Materialen in `setup_decals.py`: MI_Decal_Mest (Modulate),
                  M_EW_GrondStro en M_EW_GrondPlas (belicht, uitgesneden; plassen groeien met MPC_EW_Weer.Nat, droog 60 %).
                  Meshes = kopieën van SM_Kit_Decal_Modder_A..D; plaatsing `setup_hattem_straatvuil.py` (AEWModularBuilding
                  per 64 m). Vel `docs/lookdev/straatvuil_v1.jpg`. Stro goed zichtbaar, plas bij de put leest als plas (ook
                  in de regen); mest nauwelijks, plas in de goot van boven als lichtblauw vlak: verfijnpunten.)*
      - [x] *(toegevoegd 2026-11-24, gebruiker: "maak de grond 3d door diepte mapping zoals je met de bakstenen hebt
            gedaan")* **3D-grond:** Nanite-displacement op het landschap (keien, karrensporen, pad, modder, goot) met de
            hoogtekaarten van de grondtexturen, zoals bij de baksteen (3d); voor/na-opname + GPU-tijd.
            *(2026-11-24: landschap op Nanite (`UEWEditorBlueprintLibrary::SetLandscapeNanite`, alleen een Nanite-landschap
            tessellateert) + displacement in `setup_landscape_material.py` (DISP_*): keien 4,5 cm, modder 10, pad 5, akker 6 +
            voren +/-5 cm, karrensporen 7 cm en middengoot 5 cm echt verdiept; gras/zand/bosgrond vlak. **Les:** de
            displacement werkt in de lokale ruimte van het landschap (Z-schaal 25): eerste proef gaf pieken van meters ->
            grootte / 25. Kosten op de Markt (Run-ABTest, één run): +5,1 ms met alle lagen, +3 ms met 4 lagen en uitlopen
            24/10 px; vrijwel los van het uitlopen, wel van de dichtheid: DicingRate 4 +2,8 / 6 +1,7 / 8 +1,1 ms. DoelPC nu
            `r.Nanite.DicingRate 8` (keien blijven rond en 3D, iets minder scherp). Vel `docs/lookdev/grond_3d_uit_aan.jpg`
            (links uit, rechts aan): Markt duidelijk, werf/straat op afstand weinig verschil.)*
      - [x] d. Avond 18.40 nakijken op een herfst-/winterdag (in de zomer is 18.40 nog volop dag; de review was op dag ?)
            *(2026-11-24: Markt, dag 290 (half oktober) 16.30-18.40 en dag 135 18.40. Dag 135 om 18.40 = zon 9 graden: gewoon
            dag (de "bleke avond" van de review was een lentedatum). Wel fout: in de schemering (zon ~-2..-7 graden) kleurde het
            hemellicht de hele straat lila/roze. `EWTimeWeatherSubsystem`: schemeringsfactor (+3..-11 graden, piek -4) met
            minder verzadiging in schaduwen/middentonen (`ew.TwilightSaturation` 0,65) en minder magenta
            (`ew.TwilightDemagenta` 0,12); de lucht houdt zijn kleur. A/B in één run: `docs/lookdev/schemering_uit_aan.jpg`
            (links uit, rechts aan; 17.00/17.30/17.45/18.00).)*
      - [x] e. Pop-in: alleen gezien direct na teleporteren (onkruid tussen de keien bij de Dijkpoort na ~1 s); in gewoon
            lopen controleren
            *(2026-11-24: rennend van de Markt door de straat en de Dijkpoort tot op de brug (`ew.TestWalk 5205 -6500 -90 20
            run noshot`, elke seconde een opname, `docs/lookdev/loop_dijkpoort_popin.jpg`): geen plantjes of stenen die
            zichtbaar opduiken. Wat leek op door de kar rennen (bij de smidse) was langs de kar: de kar botst (BlockAll,
            convexe UCX). Echte pop-in zie je alleen met een video; als de gebruiker het ziet, dan opnieuw.)*
- [x] **Uit de code-review (top-10):** NPC-lichaam lichter (geen speler-onderdelen/LOD/animatiebudget), water-zoektocht per
      WP-cel, populatiesubsystem (NPC's onthouden waar ze zijn bij ontladen/laden), dagritme vloeiender (ReceiveMoveCompleted),
      zon-VSM-cache, klok los van de zon, uiterlijk-fallback
      *(2026-11-07, sessie 15, programmer-agent: alle 7 gebouwd zonder fouten. NPC's zonder camera/klim/interactie-ticks +
      afstands-LOD (`ew.NPCLOD`), `UEWWaterSubsystem` (`ew.WaterInfo`), `UEWPopulationSubsystem` (`ew.Population`, save v5),
      dagritme op OnRequestFinished, zon/maan in stapjes (`ew.SunStepDeg`, `ew.ShadowSwap`), klok loopt ook zonder zon,
      uiterlijk eerst laden dan wisselen. Gedrag nog testen in het spel.)*
      *(2026-11-24: afgevinkt; het gedrag is in latere sessies (NPC-LOD, populatie in de save, dagritmes, zweefstand, NPC's
      goedkoper stap 1-3, gehuchten) steeds in het spel gebruikt en getest.)*
- [x] *(toegevoegd 2026-11-07, reden: log)* **Fakkelvlam:** `MI_Vlam` mist de Nanite-vlag -> in het spel standaardmateriaal.
      Additief kan niet in Nanite: Nanite uit op SM_Prop_Fakkel/SM_Prop_Lantaarn (of de vlam als losse niet-Nanite mesh).
      *(2026-11-07: `props_1535.py` `done(nanite=False)` voor fakkel en lantaarn; opname bij de Dijkpoort om 22 uur: gele vlam,
      geen waarschuwing meer)*
- [x] *(toegevoegd 2026-11-07, reden: test programmer-agent)* **Boer-NPC:** zijn erf ligt ~500 m west van de Markt; hij laadt
      pas als de speler in de buurt komt, vindt dan geen pad naar de Markt (tussendoelen nodig) en geeft elke frame
      'CharMoveComp ... would form a cycle' (movement base?).
      *(2026-11-07: tick-cyclus zat bij alle personages (AddTickPrerequisiteActor + bTickBeforeOwner) -> opgelost;
      lange paden: einddoel alleen binnen de navmesh-straal, uitwijken, tijdelijk 100 m navmesh bij vastlopen, waakhond
      bij stilstand. Test: erf -> Markt 7 min, terug 12 min via de Slotpoort.)*
- [x] *(toegevoegd 2026-11-07, reden: boer-test; gedaan 2026-11-12 in `setup_npcs.py`)* **NPC's altijd geladen** (`is_spatially_loaded = False` in
      `setup_npcs.py`), anders verdwijnen ze als hun WP-cel uitlaadt; later populatie 'op papier' bij veel NPC's.
- [x] *(toegevoegd 2026-11-07, reden: GPU-analyse Markt, `docs/perf/2026-11-07_markt_analyse.md`)* **Prestatie-vervolg:**
      DoelPC nu TSR High + wolkenschaduw 256 (Markt 43 -> 59 fps). Nog: TSR/wolkschaduw in beweging en in het weiland
      beoordelen; CloudShadowExtent 150 -> 30-50 km in `EWTimeWeatherSubsystem`; GASP-AnimBP-logspam ('Failed to find
      console variable DDCvar.*', ~20/frame) weg; MetaHuman-CPU (groom/LOD, ~2,3 ms game thread); A/B-meetscript
      (`ab_run.ps1`/`ab_analyze.py`) in `Tools/Scripts/` opnemen.
      *(2026-11-24: CloudShadowExtent 150 -> 40 km (`EWTimeWeatherSubsystem`; 128 px = ~300 m per pixel in plaats van 1,2 km);
      logspam 'Failed to find console variable' komt niet meer voor (0 in de laatste spelruns); MetaHuman-CPU opgelost in
      "NPC's goedkoper" (stap 1-3); A/B-meten = `Tools/Scripts/Run-ABTest.ps1` + `csv_segments.py`. TSR in beweging:
      aan de gebruiker bij het spelen (geen klachten tot nu toe).)*
- [x] *(toegevoegd 2026-11-07, reden: boer-test)* **Geen navmesh in het water** (NavModifier NavArea_Null op de
      watervlakken in `setup_hattem_water.py`): de boer waadt nu door de slotgracht; evt. `Via`-punten (poorten) per stop.
      *(2026-11-12: anders opgelost dan gepland, in C++: `UEWWaterNavComponent` (ExoworldWorld). Het
      watersubsysteem hangt bij het aanmelden van elk watervlak een lijst dozen (samengevoegde cellen van het watermasker,
      rooster 2 m, tot 15 cm boven het peil zodat bruggen vrij blijven) als NavArea_Null aan de water-actor. Console
      `ew.WaterNav 0/1`. Gebouwd en in het spel gestart: IJssel 641 dozen, grachten 216 + 179, molenkolk 10; de beek
      (aflopend peil) slaat over.)*
      *(2026-11-12, getest: de NPC's blijven uit het water, maar vonden daardoor de brug niet meer -> tussenpunten
      (`FEWRoutineStop.Via`: brughoofd + punt binnen de Dorppoort) voor boer en boerin. Test: erf -> brug -> poort ->
      Markt en terug. Open: tussenpunten voor de andere poorten zodra daar NPC's doorheen moeten.)*
- [x] *(toegevoegd 2026-11-12, reden: test 13 NPC's)* **NPC's buiten het geladen gebied:** altijd geladen NPC's vielen
      door de wereld waar het landschap niet geladen is. Zweefstand in `UEWDailyRoutineComponent` (geen grond ->
      onzichtbaar in een rechte lijn naar het doel; weer grond -> landen op de navmesh en echt lopen). Erf-stops buiten
      het gebouw gelegd.
De lookdev-mijlpaal: één klein gebied dat er AAA uitziet.

- [x] Onderzoek & referentieboek: architectuur, materialen, landschap en dorpsindeling
      (`docs/research/`)
      *(2026-10-31 v1: `docs/research/REFERENTIEBOEK_1500.md`, 20 bronnen, met zekerheid per feit. Voorstel
      M2-gebied: IJsselkant van Hattem (heide -> beek/watermolen -> enk/boerderijen -> Dijkpoort/kerk -> dijk -> IJssel).
      Open vragen staan in §7 en worden per onderdeel afgewerkt)*
- [x] Metselverband en baksteenkleur rond 1535 verifiëren vóór de bakstenen textuur
      *(toegevoegd 2026-10-31: "kruisverband" in de bouwkit is niet bevestigd voor de 16e eeuw.
      Klaar 2026-10-31: **staand verband** (kruisverband pas ~1550), platvolle voegen, rode rivierklei,
      groot formaat voor muren/poorten/kerk en klein voor huizen; referentieboek §4.2)*
- [x] Landschap ~2×1 km rond Hattem: rivier/gracht, polder (Hoenwaard), bos, heide, akkers (enk), dijk, zandpad
      *(2026-10-31: gebied vergroot op verzoek van de gebruiker, met de hele binnenstad; zie DECISIONS.
      Hoogtes klaar: echte AHN4-hoogtes, 2540×2032 m, moderne werken eruit (`Tools/Terrain/`), kaart
      `Maps/Era1500/L_Hattem_1535` (World Partition, dageraad). Nog: oevers van de IJssel bijwerken (rechte rand
      bij de oude kanaalmonding, restjes kribben), zandpaden, dijk- en akkervormen; bos/heide/akkers komen met het
      landschapsmateriaal en PCG)*
      *(2026-11-24: IJsseloever: de tanden van de kribbenvakken (> 36 m, de sluiting van 18 pixels haalde ze niet weg) zijn
      weg door de rivier-vorm te vervagen en opnieuw af te kappen (`IJSSEL_SMOOTH_M` 22 m), en de waterlijn is een band
      van 5 m gladgestreken (`IJSSEL_BANK_SMOOTH`; de bodem lag direct 0,9 m onder de rand langs het pixeltrapje -> zaagtand).
      Alleen de IJssel-hoek verandert (49.742 pixels). Keten opnieuw: water, landmaskers, scatter, editor (hoogtes + water,
      landschapsmateriaal, scatter apart: alles in één editorsessie gaf een GPU-hang bij het Nanite-bouwen). Vel
      `docs/lookdev/ijsseloever_glad.jpg`. Back-up oude hoogtekaart: `Art/Terrain/Hattem_1535/_backup_20261124_oever/`.
      Akkers, heide, wegen en sporen zijn in andere punten gedaan (biodiversiteit, grond v2). Nog: dijkvorm.)*
      *(2026-11-25, dijkvorm: onderzoek `docs/research/DIJKEN_1535.md` (ontwerper-agent): Gelderse Dijk, Hoenwaardse dijk en
      Schellerdijk bestonden in 1535, nu verhoogd tot +5,2..+5,9. Stap 3b `dikes_1535()` in build_hattem_heightmap.py
      (DIKES_1535: grond zonder dijk = lineair tussen de grond naast de strook, dan max(grond, Zc - (|d|-b)/s), Zc +4,0 ❓,
      zachte rand 4 m; niet bij water of binnen 62 m van de Dijkpoort): kruinen nu 4,26 / 4,67 / 4,08 (maxima waar ze op
      hogere grond aansluiten). Weg: jaagpad (OSM-lijn, 6 m) en steenovenplateau (19e eeuw); de kanaalopvulling komt
      daardoor ook lager uit (~1-1,5 m, Hoenwaard). Geen gebouw of rekwisiet in het veranderde gebied; verspreiding
      9806 -> 9498. Keten: heightmap -> water -> landmask -> groundmask3 -> scatter -> editor apart (hoogtes, water,
      landschapsmateriaal, scatter). Back-up: `_backup_20261125_dijken/`. Vel `docs/lookdev/dijken_1535.jpg`.)*
- [x] Blokmodel van de ommuurde binnenstad van Hattem: straten, Markt, kerkhof, muren, gracht, zes poorten,
      torens en kasteel (Huis des hertogs) als eenvoudige vormen, op ware schaal
      *(toegevoegd 2026-10-31: eerst de hele stad grof, dan detail per straat; bron: stadsrekeningen 1460–1487.
      Klaar 2026-10-31: 278 huizen op de BAG-percelen (nok haaks op de straat, panden van voor 1700 in baksteenkleur),
      muurring met 100 stukken, 6 poorten (Hoenwaardsche poort groter met 4 hoektorens), 10 torens, kasteel met
      voorburcht, kerk met westtoren. `Tools/Terrain/build_hattem_blockout.py` + `Tools/Unreal/setup_hattem_blockout.py`.
      Plekken van poorten, torens en kasteel zijn schattingen; grote moderne panden zijn nog grote blokken)*
- [x] Landschapsmateriaal (Substrate, runtime virtual texturing): modder, karrensporen, gras,
      plassen, natheid na regen
      *(2026-10-31 v1: `M_Landscape_Hattem` met 5 lagen (gras, modder, zand, bosgrond, pad; Poly Haven CC0), gemengd
      met een berekend masker (`Tools/Terrain/build_hattem_landmask.py`: oevers, natte uiterwaard, hoge grond,
      straten binnen de muur, 19 oude routes uit het NWB). Gras: tint, macrovariatie, egaal in de verte.
      Parameter Natheid (donkerder/gladder op modder en paden). Nog niet: runtime virtual texturing,
      hoogte-gemengde overgangen, echte plassen, minder herhaling op paden; dat volgt bij de optimalisatie/M2)*
- [x] *(toegevoegd 2026-11-12, wens gebruiker: "een v2 van de grond, nu je ook ImageMagick kan gebruiken")* **Grond v2:**
      de markt en de straten zijn nu één egaal oranjebruin vlak, de wegen buiten de stad een vage lichte band.
      - [x] Eigen textuur **straatkeien** (veldkeien in aarde; numpy + ImageMagick, `Tools/Textures/gen_ground_1535.py`)
            op de Markt en de hoofdstraten (Kerkstraat, Kruisstraat, Ridderstraat, Kerkhofstraat).
      - [x] Derde masker (`Tools/Terrain/build_hattem_groundmask3.py`): R = keien, G = karrenspoor, B = weg buiten de
            stad; de afstand tot de hartlijn van de weg (met teken) staat in een eigen grijs bestand `landlat_4096.png`
            (ongecomprimeerd, anders worden de geulen hoekig).
      - [x] Materiaal (`setup_landscape_material.py`): karrensporen (twee geulen op 1,44 m, gras ertussen buiten de
            stad) in kleur, reliëf, ruwheid en plassen; rafelige rand pad/gras; donkere vochtige plekken en minder
            oranje op de aangestampte grond (`Tint_Pad`); aarde in vlekken over de keien.
      - [x] In het spel bekeken (voor/na-vel in `docs/lookdev/grond_v2.jpg`); gebruiker beoordeelt.
      - [x] *(2026-11-13)* Eigen textuur **aangestampte aarde** (stro ingetrapt, mestvlekken, grind half in de grond,
            kluitjes; `gen_ground_1535.py aarde`) vervangt `brown_mud_dry` in de rol 'Pad'; geen opvallende losse vormen,
            dus geen zichtbare herhaling meer. Materiaal: scherpe menging met de gedraaide kopie (anders doorschijnende
            halmen), `Tint_Pad` 1,15. In het spel bekeken: `docs/lookdev/grond_aangestampt.jpg`.
      - [x] Rest: sporen bij regen (plassen) nog niet bekeken; goot/afwatering in de straten; keien rond kerk en kasteel
            naar bron controleren.
            *(2026-11-24: sporen bij regen bekeken buiten de Dijkpoort (`docs/lookdev/sporen_regen.jpg`): geulen worden donker
            en nat met wat glans, geen duidelijke plassen (goed genoeg). Goot: visuele review c1/c2 en 3D-grond. Keien rond
            kerk en kasteel: naar een verfijnpunt (bronnenonderzoek).)*
- [x] **Modulaire bouwkit 1500 (Blender):** vakwerk, baksteen in ~~kruisverband~~ staand verband, rieten daken,
      luiken, glas-in-lood, schoorstenen. Alles met Nanite en slijtage-/vuilmaskers
      *(2026-10-31, uit het referentieboek: "vakwerk" = eiken gebint met leem/vlechtwerk bij boerderijen, geen
      Duits sierlijk vakwerk; stadshuizen = houten voorgevel tussen bakstenen zijmuren; baksteen ~30x15x8,5 cm;
      verband nog te verifiëren)*
      *(2026-10-31 v1: huizengenerator `Tools/Blender/generators/hattem_houses.py` bouwt per BAG-perceel een huis uit
      vaste bouwdelen (bakstenen zij-/achtermuren, houten voorgevel met overstek of bakstenen trapgevel, kruiskozijnen
      met glas-in-lood en luiken, deur, riet- of pannendak, schoorsteen); 278 huizen, ~800 driehoeken, Nanite.
      Eigen texturen `Tools/Textures/gen_materials_1535.py` (baksteen staand verband klein/groot, riet, holle pannen),
      eiken/leem van Poly Haven; `M_EW_Surface` + instanties, `M_EW_GlasInLood`. Alles in één keer:
      `Tools/Unreal/setup_hattem_town.py`. Nog niet: slijtage-/vuilmaskers, vakwerk met leem bij boerderijen,
      variatie in gevelhoogte en dakhelling, interieurs)*
- [x] Huizen: geen huizen in de kerk (twee clippen erin, gemeld door de gebruiker)
      *(toegevoegd 2026-10-31; klaar: huizen die de kerk overlappen worden weggelaten, het waren er twee van 1621)*
- [x] Geen zichtbaar herhalend patroon op baksteen en grond: elk huis uniek (eigen verschuiving/tint/verwering
      per huis), en ook op het landschap variatie op grote schaal
      *(toegevoegd 2026-10-31, wens gebruiker; klaar v1: baksteentegel 3,6 m, per huis een vaste verschuiving in hele
      stenen + tint, vlekken op 9/31 m (T_Ruis), opspattend vuil onderaan; landschap: gedraaide tweede laag via ruis,
      vlekken op 61 m, alle lagen naar hun gemiddelde kleur en vlak reliëf op 15-90 m)*
      *(2026-11-01, gebruiker: "als dit later ook kan wanneer de gebouwen in Blender worden gemaakt, hoeft het nu
      niet". Rest naar later: zwakke structuur in het gras van bovenaf (bij de optimalisatie/M2), en per gebouw
      variatie al in Blender meegeven (vertex colors/eigen UV-verschuiving) bij de echte kernpanden en de bouwkit v2)*
- [x] Kernpanden: kerk met toren, molen, herberg, smidse, boerderijen, een poort
      *(2026-11-01: **kerk klaar (v1)**: `Tools/Blender/generators/hattem_church.py` -> `SM_Kerk_Hattem` (23k driehoeken,
      Nanite) op de BAG-plattegrond: basiliek met 5 traveeën, koor en Annakapel met 3/8-sluiting, rechtgesloten Mariakapel,
      romaanse tufstenen toren (lisenen, rondboogfries, galmgaten) met baksteen erboven en zadeldak (spits pas 1611),
      spitsboogvensters met maaswerk en middenstijl (echte uitsparingen via booleans), steunberen, leien. Nieuwe texturen
      Tufsteen/Leien/Zandsteen in `gen_materials_1535.py`. Nog: interieur (gewelven, koorhek) bij "huizen betreedbaar",
      dakruiter/haan, kerkhof met muur. Volgende: de Dijkpoort, dan herberg, smidse, boerderij, molen)*
      *(2026-11-01: **Dijkpoort klaar (v1)**: `Tools/Blender/generators/hattem_dijkpoort.py` -> `SM_Poort_Dijkpoort` op het
      echte BAG-pand (6333, ~1400): bakstenen poortgebouw, spitsbogige doorgang met opgehaald valhek in een sleuf, open
      eiken deuren aan de stadszijde, uitgekraagde borstwering op consoles met spitsboogfries en kantelen, tentdak met
      leien, geen hoektorentjes (Cuypers 1909). Muurring loopt nu door de poort; `ew.TestWalk` erdoor: 39 m, vrij.
      Nog: de verdwenen voorpoort met verbindingsmuren (plek en vorm onbekend), stadsmuur zelf nog blokken)*
      *(2026-11-01: **herberg en smidse klaar (v1)** als rol in de huizengenerator (`SPECIAL_PANDEN` in
      `build_hattem_blockout.py`, `inn_extras`/`smithy_ground` in `hattem_houses.py`), vlak binnen de Dijkpoort.
      Herberg (pand 6383, 14 x 8,7 m): brede deur, open luiken, bank, uithangbord aan een arm met schoor en een krans.
      Smidse (pand 6379, bouwjaar 1525): open werkplaats 4,5 m diep met haard, trekkap, brede schoorsteen, aambeeld,
      luifel op schoren, toonbank, pannendak, hoefstal (travalje) op straat. Nog: beschilderd uithangbord, smidsvuur met
      licht en rook (bij belichting/VFX), metaalmateriaal, interieur herberg (bij "huizen betreedbaar").
      Volgende: boerderij (los hoes) en watermolen buiten de stad)*
      *(2026-11-01: **boerderijen (v1)**: `Tools/Blender/generators/hattem_farm.py` -> `SM_Boerderij_A/B/C` (20x10, 18x9,
      24x11 m): los hoes met eiken stijlen op veldkeien, leemvakken met regels, planken topgevels, wolfeinden met uilenbord
      en makelaar, strodak tot 2,2 m, deeldeuren met middenstijl aan de schuurkant, zijdeur en luiken aan de woonkant,
      geen schoorsteen (uilengat), hooiberg en mestvaalt op het erf. Vier stuks op de zandrug ten westen van de stad
      (`FARMS` in `build_hattem_blockout.py`). In Unreal gecontroleerd (opnames langs de oude weg). Nog: veldkei-materiaal
      (nu tufsteen), stro i.p.v. riet, erf met hagen/houtwal (PCG), interieur met vee)*
      *(2026-11-01: **watermolen (v1)**: `Tools/Blender/generators/hattem_watermill.py` -> `SM_Watermolen_Molecaten`, eigen
      ontwerp (de huidige molen is van ~1597): bakstenen molenhuis met riet, bovenslagrad (4,6 m) met velgen, spaken en
      emmers, as op een stenen lager, houten goot op palen met schuif, zolderluik met hijsbalk. Bij Molecaten aan de voet
      van de Veluwerand (`LANDMARKS`). Nog: beek, molenvijver/dam waar de goot begint en de bedding onder het rad (bij
      Water), draaiend rad + vallend water (animatie/VFX), maalwerk binnen. Gedeelde dakfunctie verbeterd: zadeldaken
      zijn nu twee dakvlakken met dikte, zodat de topgevels onder de overstek zichtbaar zijn (ook bij de kerk))*
- [x] **Collision kerk:** je loopt nu door de steunberen rond de kerk heen (de collision is één doos per bouwdeel,
      zonder de beren). Steunberen, plint en trappen van de portalen krijgen eigen collision
      *(toegevoegd 2026-11-01, gemeld door de gebruiker; aandachtspunt voor later)*
      *(klaar 2026-11-06: `hattem_church.py` geeft elke steunbeer (2 delen), traptrede en de torenplint een eigen
      UCX-vorm: 55 i.p.v. 6 convexe vormen in SM_Kerk_Hattem. Nog door de gebruiker na te lopen.)*
- [ ] **Glas-in-lood voor de kerk(en)** (later): echte kerkramen met gebrandschilderd glas (heiligen, wapens,
      ornament; kleur), lood volgend de vormen, licht dat gekleurd naar binnen valt; ook voor andere kerken/kapellen
      *(toegevoegd 2026-11-01, wens gebruiker; nu nog het eenvoudige ruitjesglas `M_EW_GlasInLood` van de huizen)*
- [x] Rekwisieten: tonnen, karren, gereedschap, aardewerk, kaarsen, marktkramen (Blender)
      *(2026-11-01 v1: `Tools/Blender/generators/props_1535.py` -> 13 assets `SM_Prop_*` (ton, kuip, kar, marktkraam,
      kruik, kan, kom, grape, zak, hooivork, schop, hakblok met bijl, kaars) + texturen IJzer (metaal in ARM.B, nu ook
      aangesloten in `M_EW_Surface`), Aardewerk, Linnen. 64 stuks geplaatst t.o.v. de gebouwen (herberg, smidse,
      boerderijen, molen) en drie marktkramen met aardewerk op de Markt (`build_props` in `build_hattem_blockout.py`).
      In Unreal gecontroleerd (Markt, smidse, boerderij). Nog: meer soorten (manden, emmers, ladders, brandhout, hekken, kisten, smidsgereedschap,
      tafels/banken binnen), losse rommel via PCG, schuine/liggende plaatsing (hooivork tegen de muur))*
- [x] **Rekwisieten realistischer (v2)** *(af 2026-11-25: a-d klaar)* — samen met "Gebouwen realistischer": hogere detailgraad (afgeronde randen,
      ongelijke duigen, nerf en houtsplinters, deuken en scherven), fotoscan-texturen, gebruikssporen (vet, roet, modder,
      slijtplekken), losse inhoud (graan in de zak, water in de kuip, waren op de kramen) en natuurlijke, rommelige
      plaatsing *(toegevoegd 2026-11-01, wens gebruiker)*
      *(2026-11-24, opgedeeld na close-ups in het spel; ton/kuip zijn al v3 met losse duigen (2026-11-16))*
      - [x] a. **Kar v2** (`props_1535.py`): wielen met 6 velgstukken, ijzeren band (48 segmenten), 12 taps toelopende
            spaken, bolle naaf met banden en luns; bak uit losse gehakte planken met spijkers, disselbomen als palen
            (5.318 driehoeken). Vel `docs/lookdev/kar_v2_spel.jpg`.
      - [x] b. Gebruikssporen op houten rekwisieten: vuil en modder onderaan (wielen, voet van ton/kuip/bank), donkerder en
            grijzer verweerd hout op bovenvlakken, vet/roet bij aambeeld en smidse (masker in het materiaal op hoogte +
            ruis, of vertexkleur uit Blender)
            *(2026-11-24, bezig: `props_1535.py` `weather_props()` schrijft de vertexkleur 'Verwering' (R vuil 0,3 + onderaan
            tot 0,6 m + stof bovenop, G mos laag, B roet per rekwisiet, A ouderdom), zoals huizen/poorten; zit in de FBX en in
            Unreal (teruggeëxporteerd: R 0,29-0,81). **Maar in het spel geen zichtbaar verschil, zelfs niet met R = 1 overal**
            (kar, Nanite aan én uit). MI_Eikenbalk: GebruikVerwering aan, Verwering/Vuil 1, gamma 2,2, geen override op de
            actor, shader compileert de verwering (404 tegen 291 instructies bij MI_IJzer). Zie het H-punt hieronder.)*
            *(2026-11-24, klaar: de keten werkt (debugmateriaal met VertexColor als emissive: kar egaal rood ~0,55, huis zwart met
            rood onderaan). De verwering in M_EW_Surface is voor gevels bewust subtiel; voor rekwisieten nu eigen instanties
            MI_EikenProp/MI_EikenbalkProp met Verwering_Vuil 3 (`Tools/Unreal/setup_prop_materials.py`, in de editor geijkt
            1/3/6), `props_1535.py` gebruikt die slotnamen (PROP_MAT). Vel `docs/lookdev/rekwisieten_verwering.jpg`: grauw,
            vlekkerig hout, modder onderaan wiel en ton.)*
      - [x] c. Inhoud: graan in de zak (open zak), water in de kuip, hooi in de kar
            *(2026-11-25: nieuwe varianten in `props_1535.py`: SM_Prop_KarHooi (bolle hooilading tot ~0,45 m boven de
            borden, plukken, 320 losse sprieten, ook over de rand), SM_Prop_ZakOpen (omgeslagen rand, graan, gemorst hoopje),
            SM_Prop_KuipWater (wateroppervlak 6 cm onder de rand, MI_Pekel). MI_Graan in `setup_prop_materials.py`.
            Geplaatst via `_farm_props`/HOUSE_PROPS/MILL_PROPS (build_hattem_blockout.py): 16 karren met hooi, 5 open
            zakken, 5 kuipen met water (ook bluswater bij de smidse). Vel `docs/lookdev/rekwisieten_inhoud.jpg`.)*
      - [x] d. Aardewerk en manden v2 (ongelijke randen, glazuurdruppels, schilfers) en rommelige plaatsing (scheef, omgevallen)
            *(2026-11-25: `organic_1535.pot()` voor al het gedraaide aardewerk (props kruik/kan/kom/grape, markt kom/kruik/
            grape): licht ovaal en scheef, ongelijke rand, 0-2 schilfers, binnen geglazuurd, buiten een glazuurrand met
            3-6 druppeltongen. Aardewerkstapel op de markt rommeliger (kommen niet precies op elkaar, één kom omgevallen).
            Manden waren al v3 (gevlochten, 2026-11-16): niet veranderd. De draairingen in T_Aardewerk (60 per 0,5 m) gaven
            harde strepen: textuur zwakker (`gen_materials_1535.py Aardewerk` + nieuw `reimport_gen_textures.py`).
            Vel `docs/lookdev/aardewerk_v2.jpg`.)*
- [x] **Gebouwen realistischer (texturen en detail, v2)** — vóór de prestatiemeting M2:
      - texturen naar AAA-niveau: hogere resolutie en echte fotoscans waar het kan (baksteen, eiken, riet, leem, leien),
        Substrate-lagen (nat, mos, roet), tegelmaat en kleur per oppervlak nagekeken met referentiefoto's;
      - verwering per gebouw vanuit Blender (vertex colors/maskers): vuil en mos onderaan, regenstrepen onder vensters,
        roet boven schoorstenen, verkleurd hout, gebroken stenen; decals voor details;
      - vorm: afgeronde randen (bevels), scheve en doorgezakte lijnen, dikkere kozijnen, deurbeslag, dakgoten,
        ongelijke dakranden, zodat niets er "uit een doos" uitziet;
      - per huis meer variatie in gevelhoogte, dakhelling, vensterindeling en kleur.
      *(toegevoegd 2026-11-01, vraag gebruiker: "worden de huizen later nog geretextured zodat ze er realistischer uitzien?")*
      *(2026-11-25, afgesloten na een controle in het spel (`docs/lookdev/gebouwen_v2_controle.jpg`, straat Dijkpoort, gevels,
      Markt, daklijn): vrijwel alles is gedaan onder "Alle modellen v3" hierboven: fotoscans (baksteen, eiken, riet, leem,
      leien) en 3D-baksteen, verwering per huis in vertexkleur (vuil, mos, roet, ouderdom) + vochtrand, regenstrepen, roet
      en herstelplekken als decals, trim sheet, gehakte kromme balken, bevels, uit het lood, goten, deurbeslag, variatie in
      gevels/daken/vensters. Nieuw nu: **muurankers aan elke balk** langs vrije zijgevels (was alleen aan de uiteinden;
      `side_openings()` in hattem_houses.py, balkafstand 1,1-1,6 m per huis, niet over vensters): 1081 -> 2605 ankers,
      vel `docs/lookdev/muurankers_rij.jpg`. Bijwerking: het roet boven deuren kiest zijn plek op `len(c.kit)`, dus in 29
      huizen verschoof/verdween een roetvlek. Wat nog opviel staat bij "Verfijnen — doorlopend" (steeg, blinde muren).)*
- [x] PCG-regels: bosrand, hagen, akkerranden, rommel rond huizen, modder op looproutes *(af 2026-11-25)*
      *(2026-11-01, deelstappen (omweg: eerst begroeiing nodig, die was er niet):*
      - [x] *Bodembegroeiing CC0 (Poly Haven): `Tools/Terrain/download_vegetation.py` (gras, brandnetel, onkruid,
            paardenbloem, speenkruid, varen, struiken, stronken, dood hout, wortels, zwerfkeien) -> Blender
            `vegetation_polyhaven.py` (70 varianten `SM_Veg_*`, draaipunt onderaan, collision alleen op keien/hout) ->
            Unreal `setup_vegetation.py` (M_EW_Foliage two-sided foliage + kleurvariatie per instantie, M_EW_Rock).
            Geen dennen (op de Veluwe pas later aangeplant)*
      - [x] *Gras, bloemen, varens en onkruid via **Landscape Grass** (M_Landscape_Hattem -> GT_Weide/Bloemen/Bosrand/
            Onkruid, gewicht uit het landmasker; alleen rond de camera). Gemeten in het weiland (DoelPC, 1440p):
            57 fps met gras / 64 fps zonder; gras kost 1,8 ms GPU en ~270 MB VRAM (`docs/perf/2026-11-01_1330/1332_*`).
            Optimaliseren bij M2: lichtere grasmeshes (nu ~100k driehoeken per pol), dichtheid/afstand per profiel*
      - [x] *Bomen en hagen: eik, beuk, berk, meidoorn, hazelaar via de **Procedural Vegetation Editor** (keuze
            gebruiker 2026-11-01; presets Leaf_Tree_01-04/Shrub_01, Nanite-foliage met wind)*
            - [x] *Exportroute (2026-11-02): eigen plugin `Plugins/EWVegetationTools` met `ew.PVExport`/`ew.PVInfo` en de
                  opstartoptie `-EWExec` (de exporter van Epic is privé: kopie via `Tools/Unreal/vendor_pv_export.py`)*
            - [x] *Omweg (2026-11-02): `r.Nanite.Foliage=1` in DefaultEngine.ini; zonder dit voegt de exporter alle bladeren
                  samen tot één mesh van ~1 GB per boom*
            - [x] *Soorten v1 (2026-11-02): eigen bladeren (make_leaves.py) en takjes als geometrie (twigs_1535.py), schors van
                  Poly Haven gebakken per soort; 11 varianten geexporteerd (`setup_trees_pve.py`): eik 3, beuk 2, berk 2,
                  hazelaar 2, meidoorn 2 (struiken voor hagen)*
            - [x] *Vorm bijstellen (2026-11-02, proefreeksen `--sweep`): eik ~15-18 m hoog en ~14 m breed met uitwaaierende
                  zijtakken, beuk dichte gesloten kroon (~15 m), berk slank met witte stam (~14 m); meidoorn nog wat ijl*
            - [x] *Wind en prestaties (2026-11-02, `docs/perf/2026-11-02_bomen_samenvatting.md`): wind werkt via
                  InstancedSkinnedMesh + DynamicWind-provider; 100 bomen = ~2,6 ms GPU skinned met wind, ~1,7 ms statisch.
                  Besluit: dichtbij SK_ met wind, verder weg SM_ statisch. Testcommando `ew.TestTrees`*
            - [x] *Meidoorn dichter gemaakt (hagen); windprovider gekopieerd naar /Game/Exoworld/Shared/Vegetation/DA_EW_Wind_Bomen*
      - [x] *Fix (2026-11-02, gevonden door de verspreidingsberekening): `landmask_4096.png` was kapot: PIL vermenigvuldigt
            bij het schalen van RGBA de kleurkanalen met alfa (= pad), dus modder/zand/bosgrond stonden alleen op paden.
            Per kanaal schalen, masker opnieuw maken en opnieuw in Unreal laden*
      - [x] *Verspreiden v1 (2026-11-02): `Tools/Terrain/build_hattem_scatter.py` (hagen langs oude wegen en rond erven,
            bos + bosrand op de Veluwerand, solitaire eiken/beuken, keien op de heide, brandnetels/rommel bij erven en
            achter huizen, ~10 bomen in de stad; 6620 stuks) -> `scatter.json` -> `setup_hattem_scatter.py` -> 154 cellen
            `AEWScatterCell` van 128 m (skinned met wind binnen 60 m van paden/erven/stad, verder statisch).
            Gemeten in het weiland: 50 fps (GPU 18 ms, render thread 19,8 ms) -> optimaliseren bij M2*
      - [x] *Botsing op boomstammen (2026-11-06): onzichtbare cilinders per soort in AEWScatterCell (`TrunkRadius`, gemeten:
            eik 42, beuk 33, berk 18 cm; hazelaar/meidoorn kern 40 cm). Test: speler stopt op 92018 (verwacht 92018).*
      - [x] *Hagen bij moderne rotondes weg (2026-11-06): NWB fow 4 = rotonde -> 60 m vrij; hagen alleen langs de rijbaan
            (bstCode RB), niet meer langs moderne fietspaden. 7746 -> 6521 planten, 0 binnen 60 m van beide rotondes.*
      - [x] *Nog te doen bij de begroeiing: meer bos/heide als het referentieboek dat
            vraagt (nu alleen de zuidwesthoek)*
            *(2026-11-25: nagekeken tegen het referentieboek §5 [19]: in 1535 meer heide en minder bos dan nu, van west naar
            oost heide + schaapskooi | bosrand + beek + molen | enk; heide en bosjes op de Veluweflank (zuidwest) kloppen
            daarmee, de rest van de kaart is laag IJssel/enk-land. Wat ontbrak: de **schaapskooi**. Nieuw `SM_Schaapskooi`
            (hattem_farm.py: 22 x 9 m, goot 1,4 m, strodak bijna tot de grond, inrijdeur in de kop) op de heide bij RD
            200442, 497947 (LANDMARKS + LANDMARK_SIZES in build_hattem_blockout.py: geen heide/verspreiding binnen de kooi;
            editor `setup_hattem_blockout.py --landmarks-only`). Vel `docs/lookdev/schaapskooi_spel.jpg`.)*
      - [x] *Heidezand minder fel (2026-11-06): parameter `Tint_Zand` (0,78/0,78/0,82) in M_Landscape_Hattem; opname om
            7.12 uur op de heide (RD 200179, 497842): geen schittering meer. Gebruiker beoordeelt.*
- [x] Tijd van de dag + weer (mist, regen, wind die vegetatie en doek beweegt) *(2026-11-04: getest en goedgekeurd door de
      gebruiker: nacht, regen, natheid, gras, toetsen; open deelpunten hieronder blijven staan als verfijning)*
  - [x] `UEWTimeWeatherSubsystem`: zonnestand (breedte Hattem, dag van het jaar), maan, weertypes Helder/Bewolkt/Mist/
        Regen/Storm met overgangen en vanzelf wisselen, wolken (dekking/grijs), mist + ochtendnevel, belichting, wind via
        DynamicWind (met vlagen). Commando's `ew.Time`, `ew.Day`, `ew.Weather`, `ew.TimeInfo`, `ew.CloudParam`. (2026-11-04)
  - [x] *(fix 2026-11-04)* Crash bij afsluiten op L_Hattem_1535 (use-after-free in DynamicWind: scattercellen melden hun
        proxies nu af en laten de scene bijwerken in EndPlay). Bestond al sinds de verspreiding (sessie 12).
  - [x] Nachten: belichtingsgrens `ew.ExposureMinEV` -1,5 en kleurverlies + blauwe zweem in het donker
        (`ew.NightSaturation`). Gecontroleerd met opnames om 21, 23 en 2 uur. (2026-11-04)
  - [x] Regen v1 (2026-11-04, script door de tech-art-agent, ingebouwd en getest door de hoofdsessie):
        `Tools/Unreal/setup_weather_assets.py [--materials] [--rebuild]` maakt `MPC_EW_Weer` (Nat/Regen/Sneeuw/Daglicht),
        `MF_EW_Nat` (donkerder, gladder, plassen op vlakke delen; in M_EW_Surface en M_Landscape_Hattem) en de
        "regenkoker" (2 cilinders om de camera met strepenmateriaal, kantelt met de wind; Niagara is via Python niet te
        bouwen). Natheid loopt op tijdens regen en droogt op (zon/mist/nacht). `ew.Wet <0..1>`. Kost ~0,8 ms GPU.
  - [x] *(toegevoegd 2026-11-04, gebruiker)* Gras ontbreekt bij Play in de editor: de editor-scalability zette
        `grass.DensityScale` op 0 (ook r.ScreenPercentage 50) -> renderprofiel DoelPC nu ook bij PIE (ExoworldCore).
        Gecontroleerd met `Tools/Unreal/check_pie_settings.py`: voor Play 0, tijdens Play 0,8.
  - [x] *(toegevoegd 2026-11-04, gebruiker)* Tijd/weer bedienen in het spel zonder console: PageUp/PageDown (+/-1 uur),
        Home (volgend weer), End (tijd snel/normaal), melding in beeld; console ook op F10. Uitzetten: `ew.TimeKeys 0`.
        Toetsen niet door Claude te testen (Windows blokkeert SendKeys naar het spel) -> gebruiker test.
  - [x] *(toegevoegd 2026-11-04, gebruiker)* Gras alleen op grasbodem: water telt in het masker nu als modder (rivierbodem),
        gras pas vanaf 60% zuivere grasbodem, onkruid alleen in een smalle strook gras->modder. Bug gevonden: het masker
        werd nooit opnieuw geimporteerd (bestond al) -> wordt nu altijd opnieuw geimporteerd. Gecontroleerd op pad en oever.
  - [x] *(toegevoegd 2026-11-04, gebruiker)* Console ook op `/` (gebruiker test)
  - [x] *(toegevoegd 2026-11-04, gebruiker)* Regen "pas halverwege het scherm": de lichte druppels waren tegen de lichte lucht
        onzichtbaar. Verre regenlaag donkerder/dekkender (zichtbaar tegen de lucht), Niagara 6 m boven de camera
        (`ew.RainHeight`; op 12 m verdwenen de druppels).
  - [ ] Later: tijd/weer-toetsen vervangen door rusten/wachten in het spel (bed, bank, kampvuur)
  - [x] *(toegevoegd 2026-11-04, gebruiker)* Regenpakket van de gebruiker overgenomen (`Tools/Scripts/Import-WeatherSystem.ps1`
        -> `Content/WeatherSystem/{Rain,Materials,Textures,BluePrints}`): `RainNiagaraSystem` rond de camera
        (`ew.RainDensity` 3 = SpawnRateMultiplyer bij Regen, `ew.RainParticles`), regenkoker alleen nog als verre laag
        (`ew.RainShell`), `GeneralMPC.Humidity` volgt de natheid.
  - [ ] Regenpakket: materiaalfuncties (kringen in plassen `AnimatedPuddleNormalMapMF`, aflopende druppels
        `WetMaterialWithSlidingDropsMF`) in MF_EW_Nat verwerken; Niagara-regen laten meewaaien bij storm
        *(2026-11-25: meewaaien bij storm zit er al in (deeltjes vallen schuin met de wind, `LeanP`). De pakketfuncties hebben
        geen ingangen (UV = TexCoord van de mesh): ongeschikt voor landschap/gebouwen. Poging: de regenkringen van het water
        (setup_hattem_water.py RIPPLE_CODE) in NAT_NORMAL van MF_EW_Nat, op wereld-XY, alleen in plassen
        (`Tools/Unreal/wip/regenkringen_poging1.patch`). **Gaf in het spel het standaardmateriaal op M_EW_Surface en het
        landschap** ("(Function MF_EW_Nat) Missing function output connection 'Ruwheid'"); teruggedraaid en hersteld (0 fouten).
        Volgende poging: in de draaiende editor (MCP) de compileerfout van M_EW_Surface uitlezen; verdacht zijn de extra
        Custom-knoop met WorldPosition (LWC) en de Time-knoop in een functie. Altijd na de editorstap een spelrun met
        "Failed to compile" tellen.)*
  - [x] Regen niet onder daken (2026-11-06): trace omhoog vanaf de camera (elke 0,2 s), Niagara-druppels -90% en zacht
        overvloeien; getest door de Dijkpoort (log: overdekt onder de poort, open lucht erna).
  - [ ] Regen v2: kringen in plassen, begroeiing en glas-in-lood nat,
        regen 's nachts controleren, storm: minder harde zonvlekken op de grond
        *(2026-11-25, nagekeken (`docs/lookdev/regen_nacht_storm.jpg`): storm overdag op de Markt: geen harde zonvlekken meer
        (bewolkt licht), in orde. Regen om 22 uur: de Markt met verlichte vensters en spiegelingen in de natte keien is
        mooi, maar de straat naar de Dijkpoort is pikzwart (geen maan bij bewolking, geen fakkel dichtbij): nieuw punt
        hieronder. Open: kringen in plassen (zie het punt hierboven), begroeiing en glas-in-lood nat.)*
  - [ ] *(toegevoegd 2026-11-25, gevonden bij "Regen v2")* **Regennacht pikzwart:** in straten zonder fakkel is het bij regen
        of bewolking 's nachts volledig zwart (`ew.Day 280`, `ew.Weather Regen`, `ew.Time 22`, `ew.Cam 5205 -10200 628 -8 -90 70`).
        Historisch donker is goed, maar de speler moet de straat nog kunnen vinden: een ondergrens voor skylight/belichting bij
        bewolkte nachten (wolkendek verstrooit het licht van de stad), en/of een lantaarn die de speler kan dragen (fase 3).
        *(2026-11-25, eerste stap: de weer-verdonkering (ExposureOffset -1,2 regen / -1,6 storm) geldt nu alleen overdag
        (`AutoExposureBias = ExposureOffset * (1 - Night)`). Helpt niet zichtbaar: ook bij helder weer op dag 280 en met
        `ew.ExposureMinEV` -3 / -4,5 bleef de straat bijna zwart (`docs/lookdev/regennacht_ev.jpg`): er valt geen licht, dus
        de belichting kan niets ophalen. Volgende stap: skylight 's nachts meten (`ew.TimeInfo`, intensiteit + maanfase op
        dag 280) en een ondergrens voor het hemellicht bij bewolking/nieuwe maan.)*
        *(2026-11-25, oorzaak: het skylight wordt live van de hemel gevangen; 's nachts is dat alleen maan-strooilicht en bij
        regen houdt de wolkenonderkant 95 % tegen (SetSkyLightCloudBottomOcclusion 0,95). De maan (altijd vol, 0,4 lux;
        bij regen 0,06) staat laag tegenover de zon en valt in een smalle straat op de gevels. Een kunstmatige nachtgloed
        kan, maar hoe donker het mag zijn is een ontwerpkeuze: **voorgelegd aan de gebruiker** (STATUS).)*
  - [x] Tijd van de dag + weer in de save (versie 3, `FEWSavedClock`); getest: 22:00/mist opslaan, 12:00 zetten, laden -> 22:00/mist.
        Daarbij de afsluitfix afgemaakt: ook bij laden (kaartwissel) en als World Partition de cellen bij afsluiten ontlaadt.
        4/4 runs schoon (2x laden+afsluiten, 2x afsluiten). PIE-stop nog niet apart getest. (2026-11-04)
  - [x] Wind op doek (vlaggen, uithangborden, was aan de lijn) zodra er doek is
        *(2026-11-25: M_EW_Surface heeft een statische schakelaar **Wapperen** (standaard uit): golvende World Position
        Offset, gewicht = UV1.x, sterkte = nieuwe MPC-scalar `MPC_EW_Weer.Wind` (windsnelheid / 28 m/s, gezet door
        EWTimeWeatherSubsystem). `market_1535.sheet()` schrijft UV-kanaal "Wapper" (0 aan de randen, 1 in het midden);
        doekdelen met MI_Zeildoek/Laken_Blauw/Laken_Rood/Linnen krijgen de slotnaam <naam>_W (alleen met dat kanaal; de
        stromat onder het aardewerk niet). `Tools/Unreal/setup_wapper_materials.py` maakt de _W-instanties (WapperAmp 4-7
        cm). Bij storm bewegen de was aan de lijn en de kraamluifels (`docs/lookdev/wind_op_doek.jpg`, twee beelden 0,6 s
        na elkaar); 0 compileerfouten. Eerste poging: TextureCoordinate heeft geen uitgang "R" (fout alleen in het spel).)*
        - [ ] Uithangborden laten zwaaien (star bord aan een stang: rotatie i.p.v. golven; component of WPO rond de
              scharnierlijn); vlaggen zodra er vlaggen zijn.
- [ ] *(toegevoegd 2026-11-04, gebruiker)* Speler tijdelijk als MetaHuman om de animaties te beoordelen (**bezig**).
      - [x] Character `MHC_Speler` via `Tools/Unreal/setup_player_metahuman.py` (2026-11-06): parametrisch lichaam
        (`--list`/`--shape`, werkt zonder Optional Content), auto-rig + huidtexturen via de Epic-clouddienst
        (`--rig`/`--textures`, ingelogd account nodig) en assembleren (`--build`) naar `.../MetaHumans/Speler`.
      - [x] Koppeling (2026-11-06, v2): `UEWAppearanceComponent` op AEWCharacter spawnt het gekozen uiterlijk, hangt het
        lichaam onder de onzichtbare mannequin en zet `ABP_EW_Retarget_<naam>` erop (Retarget Pose From Mesh; IK-rigs,
        retargeter en AnimBP per skelet via `setup_player_metahuman_link.py`). Uiterlijken: Taro (standaard), Ada,
        Speler. Wisselen: `ew.Appearance [index|naam|-1]`. Getest in -game: Taro met kleding en haar loopt en rent mee.
      - [ ] Gebruiker beoordeelt de animaties. Bekend: zonder Optional Content geen basiskleur van de huid
        (texture synthesis) en geen vaste lichaamstypen/presets.
- [ ] *(toegevoegd 2026-11-06, gebruiker)* **Gedownloade systemen in `E:/System weer`** beoordeeld:
      - [x] **MetaHumans** (Epic-sample, UE 5.7): Ada en Taro gekopieerd naar `/Game/MetaHumans` (zelfde pad, 2,2 GB,
        alleen lokaal). Uiterlijk wisselen in het spel: `UEWAppearanceComponent` + `ew.Appearance`; ook bedoeld voor NPC's.
      - [ ] **MLDeformerSample** (38 GB): getrainde ML-deformers (o.a. `MLD_Ada_FaceRig`, Emil) voor realistischer
        vervormen van huid/spieren. Pas zinvol bij de protagonist (fase NPC's/protagonist); dan een eigen model trainen.
      - [ ] **HyperAttributeManager v4**: groot Blueprint-raamwerk (voetstappen, dialoog, crafting, NPC-gedrag, ...).
        Overlapt met onze C++-systemen; alleen als naslag, bv. `FootstepSystem` bij "Voetstappen per ondergrond".
      - [ ] **Voyager Cover System**: schuttersdekking; mogelijk voor gevechten in 2026, niet voor 1535.
      - [x] **WeatherSystem**: al in gebruik (regen, sessie 13).
      - [x] ConvAI-plugin uit het project gehaald (bewaard in `E:/System weer/_uit_project/ConvAI`).
- [x] Water: rivier, gracht, regenplassen *(af 2026-11-25, zie het laatste deelpunt)*
  - [x] IJssel, uiterwaardplassen, oude rivierarm en drie bestaande grachtstukken als eigen watervlakken (2026-11-04):
        `python Tools/Terrain/build_hattem_water.py` -> `water.json` (contour per lichaam + peil; IJssel +0,50 m NAP),
        daarna `-EWExec="py @Tools/Unreal/setup_hattem_water.py --quit"` (M_EW_Water Single Layer Water met stromende
        golfjes, mesh + actor per lichaam, altijd geladen). Water-plugin bewust niet (experimenteel, extra GPU, WP-ontladen).
        Kost weinig: 19,7 ms GPU aan de oever. Script en onderzoek door de tech-art-agent; drie fouten bij het draaien
        verholpen (Python-naam `set_mesh_u_vs_...`, ComponentMask -> Custom float2, materiaal vers aanmaken).
  - [x] Historisch nagekeken door de ontwerper-agent (2026-11-04): referentieboek §5.1 + voorstel met coordinaten in
        `docs/research/WATER_1535_VOORSTEL.md`. Modern (weg): noordelijk IJsseldeel (nevengeul RvdR), uiterwaardwater midden
        (kleiput), vijver binnen de muur. "Oude rivierarm" = Grift/Voorgang (12 m, houden, peil +0,6).
  - [x] Hoogtes van het bestaande landschap vervangen zonder actors weg te gooien (2026-11-04, tech-art-agent):
        C++ `UEWEditorBlueprintLibrary::ReplaceLandscapeHeightsFromRaw` (zoals de Import-knop; laag 0, samenvoegen,
        dirty markeren, BuildAll) + `Tools/Unreal/update_hattem_heights.py [--dry-run]`. Werkvolgorde: Tools/Terrain/README.md.
        Eerste run: 105.267 hoekpunten vervangen, eindhoogte en collision kloppen.
  - [x] Modern water dichtgevuld (nevengeul, kleiput, tuinvijver) en binnengracht (18 m, +1,7), buitengracht west (10 m),
        kasteelgracht, Streng (12 m, +0,5 = IJsselpeil i.p.v. +0,6: open verbinding) en Voorgang-verbindingen gegraven met
        dammen (`CHANNELS`/`DAMS` in build_hattem_heightmap.py). Landmasker, landschapsmateriaal, water en verspreiding
        opnieuw. Gecontroleerd met opnames vanaf de oevers. Back-up kaart: `Saved/Backup_L_Hattem_1535_20261104`.
  - [x] Inkeping in de IJsseloever: gemeten 2026-11-04 is het een sprong van ~90 m in de zuidoever op x ~201450 (oostrand van
        de kanaalverwijdering): west y ~499580, oost y ~499490. Welke oever klopt voor 1535? -> ew-designer (oude kaarten), dan
        CANAL/oeverlijn in build_hattem_heightmap.py aanpassen.
        *(klaar 2026-11-06: de sprong kwam uit onze kanaalknip; oeverlijn = ongestoorde AHN-oever doorgetrokken
        (`IJSSEL_BANK_FIX`, `docs/research/IJSSELOEVER_1535.md`). Gemeten: y 499524 bij x 201450 (doel 499525); hele keten
        opnieuw gedraaid (hoogtes, materiaal, water, begroeiing), luchtopname: gladde schuine oever.)*
  - [x] Oude SM_EW_Water_*-assets opgeruimd (setup_hattem_water.py ruimt ongebruikte nu zelf op); navmesh: geen (nodig in fase 3). (2026-11-04)
  - [x] Molecatense beek (2 m, aflopend peil 9,4 -> 1,8) als lint met hoogte per hoekpunt (`BEEK` in build_hattem_heightmap.py
        -> beek.json/beek_mask.npy -> lichaam "Molecatense_beek" met z_cm) + molenkolk (+7,3) met kade en oplopende bodem
        (gladde waterlijn). Gecontroleerd met opnames (2026-11-04).
  - [x] *(fout gevonden 2026-11-04, opgelost)* Watermolen nu aan de beek (200371, 497812, 51 graden, rad boven de beek; gecontroleerd
        met een opname). Model heeft nog een bovenslagrad; voor 1535 eerder middelslag (~1,3 m val) ❓. Was: staat ~130 m naast de beek (LANDMARKS 200205, 497785 = straat Molecaten):
        verplaatsen naar ~200360, 497805, beekrichting ~54 graden
  - [x] Waden (2026-11-04): AEWCharacter meet de waterdiepte (wateractors met tag EWWater, peil = actor-Z, binnen de omtrek,
        grond eronder), snelheid x1 -> x0,35 bij 1,2 m, niet sprinten boven 40 cm; `ew.WaterDebug 1`. Getest met ew.TestWalk
        door de Streng (500 -> 175 cm/s bij 1,5 m). Oevers van gegraven geulen hadden een trede van 0,8 m: nu talud 1:2.
  - [x] Zwemmen v1 (2026-11-04): dieper dan 140 cm MOVE_Flying, drijven op peil - 40 cm, terug lopen onder 115 cm;
        anim_SwimIdle / anim_Swim_Surface_Fwd (FreeAnimationLibrary, compatibel skelet) als lus op DefaultSlot. Getest met
        ew.TestWalk de IJssel in (opname: schouders boven water). Nog: zwemmen kost uithoudingsvermogen, links/rechts-anims,
        uit het water klimmen bij een steile oever, onderwater (duiken), natte kleding.
  - [x] Regenkringen op het water v1 (2026-11-04): Custom-node in M_EW_Water (setup_hattem_water.py), cellen van 0,5 m,
        sterkte en dichtheid uit MPC_EW_Weer.Regen; op afstand subtiel. Nog: regenplassen op paden (MF_EW_Nat doet al plassen
        op vlakke delen; controleren op de paden)
  - [x] Regenplassen op paden nagekeken (2026-11-25): in de straat naar de Dijkpoort natte keien met plassen
        (`docs/lookdev/plassen_paden.jpg`). **Fout gevonden:** binnen een boerderij werd de grond nat met plassen die de lucht
        spiegelden (`regen_binnen_voor.jpg`). Opgelost voor de grond: `landlat_4096.png` is nu RGB met G = onder een dak
        (gebouwvoetprints uit `gevelstrook()`, 0,6 m naar binnen; 0,68 % van de kaart; build_hattem_groundmask3.py) en het
        landschapsmateriaal vermenigvuldigt natgevoeligheid en plassen met (1 - G) (setup_landscape_material.py, textuur als
        ongecomprimeerde kleur). Binnen nu droge aarde (`regen_binnen_na.jpg`). Rest: zie het volgende punt.
- [x] *(toegevoegd 2026-11-25, gevonden bij de regenplassen)* **Regen onder daken:** (a) de regendeeltjes rond de camera
      vallen ook binnen (boerderij, poortdoorgang): Niagara-botsing met de dieptebuffer of een dakmasker van bovenaf;
      (b) binnenwanden en balken worden nat en glimmen (MF_EW_Nat in M_EW_Surface kijkt niet naar overkapping): natheid
      per object uit (binnenkant) of een hoogtemasker; (c) poortdoorgangen en luifels zitten niet in het dakmasker van
      de grond (alleen gebouwvoetprints).
      *(2026-11-25: (a) de dakcontrole voor de druppels bestond al (lijn omhoog + 4 kanten, log "[EW] regen: binnen"); wat
      binnen nog regende was de verre regenkoker (cilinders rond de camera, door de muren heen): RainFar/RainNear nu ook
      uit bij RoofCover >= 0,95 (EWTimeWeatherSubsystem.cpp). (b) MF_EW_Nat leest landlat (G = in een voetprint, 0,6 m naar
      binnen; B = maaiveld m NAP / 25,5, build_hattem_groundmask3.py): binnen een voetprint geen natheid/glans/plassen op
      wanden en onderkanten, naar boven gerichte vlakken alleen droog als ze laag liggen (< maaiveld + 1,2 m), dus daken
      blijven nat (setup_weather_assets.py `--rebuild --materials`). In het spel: boerderij binnen droog en zonder druppels,
      straat en Markt nat (`docs/lookdev/regen_binnen_na.jpg`), 0 compileerfouten. (c) en de muurranden: verfijnpunt.)*
- [x] *(toegevoegd 2026-11-04; stap 1 klaar: wolkenschaduwkaart 512 -> 46 fps / 20,0 ms, zie
      `docs/perf/2026-11-04_weiland_ab_samenvatting.md`; volgende: gras ~4 ms, verspreiding ~3 ms, vol. mist ~3 ms)* Prestaties weiland opnieuw uitzoeken: 41 fps / GPU 22,6 ms / render thread 24 ms met vaste
      camera (`docs/perf/2026-11-04_0829_..._weiland_droog.md`); de 50 fps van 2 nov. had geen vaste camera. Eerst
      bepalen wat de render thread zo zwaar maakt (verspreide cellen, natheid in materialen, wolken), dan optimaliseren.
      *(2026-11-25: opnieuw gemeten (`docs/perf/2026-11-25_weiland_ab.md`): GPU 18,8 ms (was 20,0), de render thread wacht op
      de GPU (RT = frame). Gras ~0, mist 0,3, wolken 1,9 ms; ShadowDepths 3,0 ms. VSM-zon LodBias 0,5 in DoelPC (-0,5 ms).
      Nog ~1,7 ms boven budget: verder bij "Prestatiemeting M2". Punt afgesloten.)*
- [ ] Belichting: historisch donkere nachten, vuur- en kaarslicht met flikkering (**bezig**)
      - [x] `UEWFlickerLightComponent` / `AEWFireLight` (ExoworldWorld): flikkert met ruis, brandt pas als de zon onder
            6 graden zakt; `setup_hattem_lights.py`: 4 fakkellichten per poort (12 cd) + smidsvuur met schaduw (2026-11-06).
            Nachtopname bij de Dijkpoort: donker met warme lichtplekken (eerste versie 45 cd was te fel en egaal).
      - [x] Fakkelpaal `SM_Prop_Fakkel` (props_1535.py: eiken paal, ijzeren korf, teerkop) met vlam `MI_Vlam` (M_EW_Vlam:
            onbelicht, additief, flikkert) bij elk poortlicht (2026-11-06). Opname: twee fakkels flankeren de Dijkpoort.
      - [x] Nachtfilter alleen op schaduwen/middentonen (ColorSaturationShadows/Midtones, hooglichten vol): de vlam is nu
            geel-oranje (2026-11-06). Muurlicht oogt nog wat roze (middentonen).
      - [x] Kaarslicht in vensters (2026-11-06): M_EW_GlasInLood gloeit 's nachts (MPC_EW_Weer.Daglicht < 0,35) achter
            ~35% van de vensters (per cel van 2,5 m, parameter `KansVerlicht`), licht flikkerend. Opname: warm venster
            zichtbaar in een donkere straat. Let op: kerkramen doen ook mee.
      - [ ] Gebruiker beoordeelt fakkels, vensters en nachtkleur.
- [ ] Prestatiemeting M2 en optimalisatie tot binnen het budget
      *(2026-11-06: een MetaHuman-speler kost ~1,7 ms GPU + ~2,4 ms game thread; voor NPC's LOD/groom-LOD en de
      gezichts-AnimBP alleen dichtbij laten rekenen)*
      *(2026-11-25, meting M2 (DoelPC, 1440p, dynamische resolutie 58-67 %, `Run-PerfBaseline.ps1`): **Markt** maandag 9.30
      52 fps (1 % low 41; `docs/perf/2026-11-25_1203_...`), **straat Dijkpoort bij dageraad** 61 fps (1 % low 52; `_1205`),
      **weiland** 50 fps (1 % low 39; `_1206`). Overal GPU-begrensd. A/B op het weiland: goedkopere wolken (ViewRaySample,
      VolumetricRenderTarget.Scale) <= 0,1 ms, Lumen DownsampleFactor geen winst (staat al lager dan 16), VSM-LodBias 1 nog
      -0,3 ms. De rest is basiswerk (Nanite ~5 ms, TSR 2,5 ms, schaduwen 2,5 ms). Voor 60 fps op weiland en Markt is een
      kwaliteitskeuze nodig: **voorgelegd aan de gebruiker** (STATUS).)*

- [ ] *(toegevoegd 2026-11-25, gebruiker: "het mag donker zijn maar wel met fakkel in hand ... een fakkel is een must")*
      **Fakkel in de hand:** de nacht blijft donker (geen nachtgloed); de speler kan een fakkel dragen om zich 's nachts te
      redden. (1) Model `SM_Prop_Fakkel_Hand` (props_1535.py: eiken steel ~60 cm, teerkop met windsel, roet; vlam als
      bij de fakkelpaal); (2) dragen: oppakken/aansteken, in de linkerhand (UEWHeldPropComponent of de pickup-hand),
      arm iets omhoog en naar voren (bovenlichaamhouding over motion matching); (3) licht: EWFlickerLight aan de vlam
      (~2000 K, fysieke lichtsterkte, schaduw aan voor de speler), walm/vonken (Niagara); (4) toets aan/weg, brandduur
      later; (5) regen: vlam kleiner, sist (later); (6) daarna NPC's die 's nachts buiten lopen een fakkel/lantaarn geven.
      Test: straat zonder lantaarn bij nieuwe maan en bij regen, opnames vóór/na.
      *(2026-11-25, stap 1-4 v1: `SM_Prop_Fakkel_Hand` (props_1535.py `fakkel_hand()`: eiken steel, pekzwarte teerkop
      (MI_Pekel) met beroet touw, vlam ~23 cm; opgebouwd op paalhoogte en omlaag geschoven zodat M_EW_Vlam (kleur uit de
      UV-hoogte) klopt), C++ `UEWTorchComponent` op elk AEWCharacter (mesh volgt de handpalm, rechtop, 12 graden naar
      voren; EWFlickerLight ~2100 K, 30, bereik 12 m, schaduw; componenten één keer gemaakt), arm via nieuwe
      `UEWAnimInstance::SetHandHoldIK` (volle IK zonder rugbuiging; de gewone hand-IK zwakt af tot 35 % bij > 55 cm).
      Toets T / D-pad omhoog (`setup_torch_input.py`; D-pad links was IA_SwapShoulder), console `ew.Torch [0|1]`.
      Opnames `docs/lookdev/fakkel_hand_nacht_v0.jpg` (warm licht op keien en gevels) en `fakkel_hand_v1.jpg`.
      Nog open: vingers om de steel (verfijnpunt H), armhouding iets te gestrekt (M), lichtsterkte nameten (M), regen (5)
      en NPC's met een fakkel (6).)*
      *(2026-11-26, stap 6: NPC's steken 's nachts (zon < -4 graden) een fakkel aan als ze buiten lopen (niet bezig,
      niet zittend, geen voorwerp in de hand, geen dak boven zich) en de speler binnen 50 m is; zonder schaduw (veel
      fakkels tegelijk). `ew.NPCTorch 0/1`. Opname `docs/lookdev/fakkel_npc_nacht_v1.jpg` (knecht op weg naar huis,
      licht op de keien). Nog: greep van dichtbij bekijken bij het MetaHuman-lijf; lantaarn voor wachters/rijken.)*
- [ ] *(toegevoegd 2026-11-25, gebruiker: "ik wil uiteindelijk dat npc's zelf zinnen kunnen maken net als een ai")*
      **NPC's maken zelf zinnen (taalmodel):** vervangt de vaste zinnen uit `Config/EWGevoelensZinnen.json`. Eerst
      onderzoek (`docs/research/NPC_TAALMODEL.md`): lokaal model (klein, gekwantiseerd; VRAM naast het spel op 8 GB?) vs.
      cloud-API; vertraging (zin moet er binnen ~1 s zijn, of vooraf klaarzetten), kosten, offline spelen, taal van 1535
      in het Nederlands, veiligheid/inhoud, wat het model krijgt (persoonlijkheid, gevoelens, activiteit, plek, tijd,
      wereldfeiten, wat de speler deed). Daarna een proef met één NPC. Hoort bij het dialoogsysteem (fase 6), maar het
      onderzoek kan eerder.
      *(2026-11-26: onderzoek in `docs/research/NPC_TAALMODEL.md`. Aanbeveling: llama-server (llama.cpp) op de CPU als
      los proces, HTTP vanuit het spel, cache op de achtergrond, vaste zinnen als terugval; eerst offline 2-3 kleine
      modellen (Fietje 2,7B, Qwen3 1,7B/4B, MiniLingua 1B) zinnen laten maken en kritisch beoordelen. Cloud alleen als
      optie (keuze gebruiker).)*
      *(2026-11-26, proef 1+2: Fietje 2,7B onbruikbaar; Qwen3 1,7B/4B op de CPU 2-2,5 s per zin maar te zwak Nederlands
      en vaak onzin, ook met voorbeelden + filter (~1 op 4 goed). Uitslag en opties (groter model 8-14B / zinnenbank
      vooraf / cloud) in `docs/research/NPC_TAALMODEL.md`; **keuze gebruiker open**. Tot dan blijven de vaste zinnen.)*
      *(2026-11-26: keuze gebruiker = zinnenbank met Qwen3 4B. Gedaan: 388 nagekeken zinnen per beroep x gevoel in
      `Config/EWZinnenBank.json` (`Tools/AI/npc_zinnenbank.py` + `zinnenbank_keur.py`), het spel kiest eerst het eigen
      beroep. Echte gesprekken/live zinnen later (groter model of cloud).)*

- [x] **M** *(2026-11-26, zinnenbank)* Zinnen hangen nog niet af van activiteit, weer, uur of plek (alleen beroep x
      gevoel): een tweede bank-as "context" (aan het werk / op de markt / thuis / regen / nacht), dan opnieuw maken.
      *(klaar v1: ctx_regen/nacht/werk/thuis (10 nagekeken zinnen; markt: geen kandidaat goed genoeg), ~35 % van de keren
      een zin bij de situatie; weerfilter: bij regen of nacht geen zinnen met "zon", droog geen "regen" (test: 0 zonzinnen
      in de regen, was 2). `npc_zinnenbank.py --context`, `EW_KANDIDATEN=20`.)*
- [x] **S** *(2026-11-26, zinnen)* De waard (werk in de herberg) zei bij regen "De regen wil me wegspoelen.": werk
      binnen (herberg, smidse, bakkerij) als binnen markeren (bIndoors per plek i.p.v. per activiteit).
      *(klaar: binnen = een dak boven hem (lijn 8 m omhoog) bij het kiezen van de zin; ook kramers onder het zeil tellen
      als droog. Test: de waard eenmaal in de herberg 9 van 10 zinnen zonder regen. Let op: bij het testen liep hij de
      eerste ~2 minuten nog buiten (koude start: zijn stop ligt binnen).)*
- [x] **S** *(2026-11-26, zinnen)* Markt-situatiezinnen opnieuw laten maken (geen enkele kandidaat was goed).
      *(klaar: concretere opdracht (waren, prijzen, drukte), 3 van 15 gekozen, bv. "Wat koopt ge? Ik heb weinig geld.")*
- [x] **S** *(2026-11-26, zinnenbank)* Sommige beroep x gevoel hebben 0-1 zinnen (honger en blij_wakker het dunst):
      die combinaties opnieuw laten maken met meer kandidaten (`--rollen X --sleutels honger`).
      *(Deels 2026-11-28: honger, koud en blij_wakker (de dunste) met de hand geschreven: 3 zinnen per beroep voor alle 29
      beroepen + _algemeen (270 zinnen; goede oude zinnen behouden, kromme eruit zoals "Geef me een brood, ik ben honger",
      kou-zin "Stenen vallen met een zware klank"). Bank laadt in het spel: 629 zinnen. Daarna ook boos_wakker, boos_moe
      en bang (3 per beroep, 270 zinnen; met 1535-kleur: wederdopers, Gelderse ruiters, pest in Zwolle, IJssel hoog).
      Ook eenzaam en verveeld (3 per beroep, 180 zinnen); bank nu 890 zinnen. **Klaar 2026-11-28:** ook gewoon, blij_rustig en moe;
      alle 11 gevoelens x 29 beroepen + _algemeen hebben nu 3 zinnen (1021 in de bank). In het spel (`ew.NPCBark`): "Kolen
      halen, dan de blaasbalg." (Smidsknecht), "Goeiedag, reiziger." (Poortwachter), "Straks moet de klok geluid." (Koster).)*
- [ ] **S** *(2026-11-26, zinnenbank)* Speeltest door de gebruiker: klinken de zinnen goed in het spel? Afgekeurde
      zinnen eruit in `Config/EWZinnenBank.json` (`ew.ReloadGevoelensZinnen`).

- [x] **S** *(2026-11-26, gedachtenlogboek; klaar: 16 zinnen, de enige ontbrekende rol uit bewoners.json)* Er loopt een Visvrouw rond zonder eigen zinnen in de zinnenbank: haar
      (en andere rollen uit bewoners.json die ontbreken) toevoegen aan `npc_zinnenbank.py` en nakijken.
- [x] **M** *(2026-11-26, uit gedachtenlogboek)* Warmte buiten: vuurkorf bij de poortwachten en de markt (NPC's warmen
      er zich, warmte-bron in UEWFeelingsComponent), wintermantels voor wie buiten werkt.
      *(klaar v1: `SM_Prop_Vuurkorf` (3 poten, ijzeren korf, blokken, vlam) 1,4 m achter elke poortwacht met vuurlicht,
      `SM_Prop_Voetstoof` (kistje met kolentestje) naast elke kramer; tag EW_Warmte, binnen 2,5 m warmt een NPC buiten
      op (+0,2/u) en denkt niet "koud"; `ew.NPCFeel` toont "bij een warmtebron". Wintertest: "koud" van 30 naar 16, de
      wachters en kramers niet meer. Opnames `docs/lookdev/vuurkorf_hoenwaard_v1.jpg`, `voetstoof_kraam_v1.jpg`.
      Wintermantels nog niet.)*
- [ ] **M** *(2026-11-26, warmte)* Vlam van de vuurkorf is een gladde kegel (M_EW_Vlam op een draaiprofiel): onregelmatige
      vlammen (meerdere tongen of Niagara met vonken en rook); houtblokken rond i.p.v. hoekig.
- [ ] **S** *(2026-11-26, warmte)* NPC's lopen nog niet zelf naar een warmtebron als ze het koud hebben (keuze "Warmen"
      bij een vuurkorf/haard in ScoreActivity), en kramers zitten niet met de voeten op de stoof (zit-animatie).
- [ ] **S** *(2026-11-26, warmte)* Wintermantels/omslagdoek voor wie buiten werkt (minder afkoeling, ook zichtbaar).

- [x] **M** *(2026-11-26, praatjes)* NPC's kijken elkaar niet aan tijdens een praatje en er is geen gebaar (knikken,
      hand); kort omdraaien zonder de werkanimatie te breken (bovenlijf/hoofd, look-at).
      *(klaar deels: beiden draaien 5 s naar elkaar toe via `UEWTalkComponent::FaceFor` (zelfde draai als bij de speler,
      daarna terug), niet bij werk (Make > 0: smid, metselaar). Opname `docs/lookdev/praatje_aankijken_v1.jpg` (koster
      draait naar de visvrouw). Nog: knik/handgebaar en alleen hoofd/bovenlijf bij werk -> eigen punt hieronder.)*
- [x] **S** *(2026-11-26, praatjes)* Gebaar bij een praatje (knikken, hand opsteken: Kimodo-clip) en bij werk alleen het
      hoofd draaien (look-at in de AnimBP).
      *(klaar deels: Kimodo-clips gebaar_praten / gebaar_knik / gebaar_groet (x2, `kimodo_prompts.json`); bij een praatje
      maakt wie praat een handgebaar (0,8 s) en knikt wie luistert (1,6 s), alleen in beeld en zonder gereedschap in de
      hand (`ChatGesture`, `CanGesture`); draaien nu ook bij kramers. Opname `docs/lookdev/praatje_gebaren_v1.jpg`.
      Nog: alleen het hoofd draaien bij werk met gereedschap (look-at), gebaar_groet bij het groeten (lopend: montage
      over de loopbeweging, alleen bovenlijf).)*
- [~] **M** *(2026-11-26, praatjes)* Het antwoord hangt alleen van B's stemming af, niet van wat A zei (honger -> "Wat is
      er dan?" past, maar soms vreemd): antwoorden per onderwerp (A's sleutel x B's stemming) laten maken en nakijken.
      *(2026-11-26 deels: klaagt A over honger/eenzaam/bang, dan reageert B in 60 % met een antwoord op die nood
      (`--nood`, 4 bruikbare van ~48 Qwen-kandidaten: "Gij bent niet alleen.", "Niks is zeker." ...; moe/koud/verveeld
      niets goeds). Nog niet in het spel gezien: in de test had niemand die kletste een nood. "Wat is er nu?" / "Zo is
      het." komen vaak terug: meer antwoorden nodig (groter model of met de hand aanvullen, keuze gebruiker).)*
- [x] **S** *(2026-11-26, praatjes)* Groeten in het voorbijgaan (twee lopende NPC's knikken/zeggen "Goeiendag").
      *(klaar: `MaybeGreetPassing`: lopend binnen 2,5 m, kans 60 %, hetzelfde paar niet binnen 90 s; groet + groet terug
      uit de vaste groeten (opener nooit "Ook ..."), gezelschap +0,04; ondertitel binnen 10 m. Ochtendtest: 6 groeten in
      2,5 speluur, bv. timmerman "Goeiendag." / varkenshoeder "Ook goeiendag.". Knikken nog niet (zie gebaar-punt).)*

- [x] **M** *(2026-11-26, verfijnronde)* Eet-animatie was een noodoplossing (drinken uit een kroes met een broodje):
      eigen Kimodo-lus `AS_KM_eten_00L` (3 varianten gemaakt, gemeten met `Tools/Unreal/measure_hand_head.py`: eten_00
      3 happen, hand tot ~20 cm van het hoofd; naadloze lus 5,2 s met 2 happen, vuist links). Opname
      `docs/lookdev/eten_kimodo_v1.jpg` (testkaart: hap, kauwen met het brood op borsthoogte).
- [ ] **S** *(2026-11-26, eten)* Het broodje wordt niet kleiner en er gaat geen hap af; zittend aan tafel eten (binnen,
      herberg) heeft nog geen eigen lus (staand bij de tafel).

- [x] **S** *(2026-11-26, verfijnronde)* Zuchten was te subtiel (oude zucht_01: hoofd 0,3 cm, schouders 0,4 cm):
      6 nieuwe Kimodo-kandidaten (`zucht_kandidaten`, krachtiger opdracht), gemeten (hoofd/schouder-uitslag) en bekeken:
      kandidaat 00 gooide het hoofd achterover (afgekeurd), 02 en 05 laten hoofd en schouders zakken -> nu
      gebaar_zucht_00/01. Opname `docs/lookdev/gebaar_zucht_v2.jpg`. **Les:** de grootste uitslag is niet altijd de
      beste; ook de richting nakijken (achterover vs. voorover).
- [x] **S** *(2026-11-26, gebaren)* Koud-gebaar: slappe handen bij het armen wrijven (vlakke hand nodig, geen vuist).
      *(nagekeken op de testkaart: variant 0 houdt de bovenarmen vast, variant 1 wrijft en brengt een hand naar het
      gezicht; de handen zien er niet slap uit (`docs/lookdev/gebaar_koud_check.jpg`), dus niets veranderd.
      `kimodo_grip.py` heeft nu `--curl a,b,c` voor een eigen vingerbuiging, voor als het later toch nodig is.)*

- [x] **M** *(2026-11-26, economie)* Prijzen en seizoenen: brood kost 1 stuiver, 2 als het schaars is (< 10 in de
      stad; Kopen met te weinig stuivers -> gedachte "brood te duur") ❓ prijzen 1535; boeren oogsten alleen in de
      oogsttijd (dag 196-288, half juli - half oktober) 1 zak per stuk werk, de schuren beginnen met 400 zakken. Getest:
      mei geen oogst (graan blijft 400), augustus ~21 zakken per dag (met 6 per keer 126: veel te veel); ew.Economy toont
      prijs en oogsttijd. `ew.NPCInfo [naam]` toont nu namen en filtert.
- [x] **M** *(2026-11-26, verfijnronde)* Nieuw spel: NPC's begonnen op hun spawnplek (meest de Markt) en liepen eerst
      50-250 m door de stad (de molenaar kwam pas om 8:20 bij de molen, hij woont er wél naast). Nu: zonder bewaarde plek
      meteen naar de stop van het uur (navmesh-punt op de hoogte van de stop) en daar beginnen; ligt de stop binnen
      (herberg, smidse, huis: de botsing duwde ze het dak op, 3-4 m hoog) dan terug en door de deur lopen.
      Na 15 s: 71 % op de plek (was 19 %), niemand op een dak. `ew.NPCColdStart 0/1`; `ew.NPCInfo` toont ook de hoogte
      van de stop.
- [x] **S** *(2026-11-26, economie; opgelost door de koude start hierboven)* De molenaar woont ~250 m (route) van de molen en is ~1,5 speluur onderweg (bij
      tempo 30); in snelle dagtests (600x) komt hij nooit aan en maalt hij niet. Woning bij de Molentoren
      (bewoners.json) of de molen als werkplaats met slaapplek.
- [x] **S** *(2026-11-26, economie)* De bakker krijgt geen stuivers als iemand brood koopt (geld verdwijnt); omzet naar
      de verkoper, en meel/graan kopen met dat geld.
      *(klaar deels: de prijs gaat naar de bakker (log `[EW] kopen`); dagtest: 5 broden verkocht, bakker 6 -> 11.
      Meel/graan kopen met dat geld nog niet (meel is stadsvoorraad).)*

- [x] **S** *(2026-11-26, testgereedschap; klaar: `ew.CamFollow <naam> [afstand] [hoek] [fov]`, zonder argumenten terug)* `ew.CamNPC` zet een vaste camera; een lopende NPC loopt eruit of tegen de
      camera aan (opnames fakkel 2026-11-26 onbruikbaar). Een meelopende camera (`ew.CamFollow <naam> [afstand] [hoek]`,
      elke frame bijgewerkt) voor controles van lopende NPC's.
- [x] **S** *(2026-11-26, fakkel NPC; klaar: greep goed in de linkerhand, NPC-fakkel 15 i.p.v. 30, afstand tot de camera i.p.v. het lijf; `docs/lookdev/fakkel_npc_dichtbij_v1.jpg`)* Greep van de fakkel bij het MetaHuman-lijf nog niet van dichtbij gezien (wacht op
      CamFollow); het fakkellicht overbelicht de eigen kleding fel geel (lichtsterkte 30 op ~40 cm): voor NPC's lager of
      het licht iets hoger/voor de vlam.

- [x] **S** *(2026-11-26, gevoelens)* Na een tijdsprong (ew.Time vooruit, lang weg) had iedereen honger: het inhalen
      telde de uren zonder de maaltijden. Nu bij een inhaalslag > 2 uur een maaltijd per maaltijdmoment (7, 12.5, 18 uur)
      in die uren (brood uit huis zolang er is). Test sprong naar 21.30: 8 van 8 zinnen "honger" -> 0 (nu moe/koud).

- [x] **M** *(2026-11-26, herberg; klaar: `tavern_dress()` in hattem_houses.py: brandende schouw, 2 tafels met banken, kan en kroes, 3 tonnen; `docs/lookdev/herberg_binnen_v1.jpg`)* De herberg is van binnen kaal (lemen muren, aarden vloer, niets erin): tafels met
      banken, tap/tonnen, schouw, kannen en kroezen (hattem_houses.py: eigen dress voor de herberg).

- [x] **S** *(2026-11-26, koude start; klaar: buitenpunt van de NavLink waarvan het binnenpunt het dichtst bij de stop ligt (12 m); 13 van 13 vanaf de voordeur, na 30 s 94 % op de plek, de rest ~4,5 m ervandaan)* Wie een stop binnen heeft (herberg, smidse, huis) loopt bij een nieuw spel vanaf
      de spawnplek (Markt) erheen: de dienstmeid was na 60 s nog 40 m van de herberg. Beter: neerzetten bij het
      buitenpunt van de eigen voordeur (NavLink) en dan naar binnen lopen.

- [x] **M** *(2026-11-26, NPC's lopen door elkaar)* Twee lopende NPC's liepen door elkaar heen (opname dienstmeid langs de
      gevel): ontwijken onderling (RVO / detour crowd) aanzetten of nameten; ew.CamFollow heeft nu vrij zicht (sweep).
      *(gemeten met nieuw `ew.NPCOverlaps` (paren binnen 45 cm), ochtendspits 41 metingen: 0 met en 0 zonder RVO; het
      door-elkaar-lopen is zeldzaam en kort (vermoedelijk lijven breder dan de capsule). RVO-ontwijken staat nu aan
      (`ew.NPCAvoid`, radius 250, gewicht 0,5).)*

### FASE 3 — Mensen  ·  *Mijlpaal M3: "Het dorp leeft"*
- [x] *(toegevoegd 2026-11-24, gebruiker)* **Gevoelens voor NPC's (behoeftes, stemming, energie, dopamine):**
      onderzoek `docs/research/GEVOELENS_NPC.md` (Freud + moderne emotie-/beloningsleer, vertaald naar het spel).
      Ontwerp van de gebruiker:
      - twee assen: **mood** van *grumpy* tot *chuffed* en **energy** van *flat* tot *buzzing*;
      - **needs:** fullness, energy, wonder, joy, calm;
      - **factoren** (elk met een niveau) die de needs bepalen: hunger, rest, calm, company, something new, the urge to make;
      - **dopamine-regel:** kiest een NPC steeds dezelfde korte, makkelijke route naar bevrediging, dan geeft die route
        **7x minder dopamine** (gedwongen iets nieuws te zoeken); vindt hij een **originele** manier, dan **2x meer**;
      - Freud erin verwerkt: driften (Es) stellen voor, plicht/geloof/eer in 1535 (Über-Ich) weegt mee, het Ich kiest wat
        haalbaar is (realiteitsprincipe); sublimatie = de drift omzetten in werk (past bij "the urge to make").
      Voorstel van Claude (**gebruiker akkoord 2026-11-24**: "ik ben het eens met je voorstellen voor gevoelsysteem"): de behoefte zelf (bv. honger) wordt altijd gevuld, de dopamine stuurt alleen
      stemming/joy (anders verhongert een NPC die steeds brood eet); de 7x geleidelijk opbouwen per herhaling en na een paar
      dagen weer laten herstellen (niet aan/uit); "origineel" = combinatie van behoefte, handeling, plek en gezelschap die
      deze NPC de laatste dagen niet deed. Mogelijke extra's die bij 1535 passen: warmte (kou), veiligheid (angst voor magie,
      de Breuk, oorlog), aanzien/eer, geloof/plicht. Bijwerken 1x per speluur, niet per frame.
      Stappen: (1) onderzoek + ontwerp met de gebruiker vastleggen (DECISIONS); (2) C++ `UEWFeelingsComponent` (needs,
      factoren, mood/energy, dopaminegeheugen, in de save); (3) dagritme kiest stops met utility-scores i.p.v. alleen een
      vast uur; (4) zichtbaar maken: houding/loop­tempo/animatie per stemming, korte zinnen, `ew.NPCFeel`; (5) test met 3
      NPC's (smid, marktvrouw, koster) over een paar speldagen.
      *(2026-11-25, stap 2 klaar: C++ `UEWFeelingsComponent` (ExoworldGameplay) volgens §3.1-3.4 + warmte/veiligheid/aanzien
      (§4): factoren, needs, mood/energy, joy-voorraad, korte dopamine-piek, dopaminegeheugen (sleutel need|activiteit|
      zone (raster 40 m)|gezelschap (alleen/anderen/speler)), 2x origineel na 168 u met Berlyne-rem op calm, werkbeloning
      bij het einde van werk >= 1 u. Activiteitentabel (Slapen, Thuis = ook ontbijt/avondeten, Eten, Werken, Mest ...)
      als UPROPERTY; onbekend = licht werk. Bijwerken per 0,25 speluur, tick ~1 s gespreid. In de save via
      FEWSavedNPC (versie 6; getest: ew.Save/ew.Load geeft dezelfde waarden). Nieuwe NPC: eigen dagritme in het geheugen
      (h 3,9), zodat dag 1 niet alles "origineel" is. `ew.NPCFeel [naam]`. Tests `Exoworld.Feelings.*` (4). Op
      BP_EW_NPC via `setup_npcs.py` (component "Feelings"). Persoonlijkheid per NPC (MoodBase, UberIch, CalmBase) nog
      standaard: komt bij stap 5.)*
      *(2026-11-25, stap 3 klaar: `UEWDailyRoutineComponent::ChooseStop`. Werk, kerkdienst, wacht en slapen blijven vast (plicht);
      in vrije tijd (FEWFeelingActivity::bFree: Thuis, Eten, Markt, Kopen, Drinken, Praten, Rondhangen, Wandelen, Pauze,
      Kijken) kiest de NPC uit zijn eigen vrije stops + openbare plekken uit de dagritmes van anderen (herberg, Markt, kerk,
      ...; als bOptionOnly-stops achteraan Stops, vast gesorteerd). Score = max(0, Es + Über-Ich) x haalbaar
      (`UEWFeelingsComponent::ScoreActivity`: druk² x winst over ~2 speluur + 0,5 x verwachte dopamine; gewoonte +0,1 x
      Über-Ich, plicht +0,15 x, herberg -0,6 x (Über-Ich - 0,5), zondag geen markt). Haalbaar: looptijd t.o.v. de geplande
      stop, genoeg tijd heen en terug, openingstijden (Markt 7-16,5 niet zondag, herberg 10-21,5), donker x0,5 (niet voor
      de herberg). +15 % volhouden, gewogen uit de top 3 (>= helft van de beste), opnieuw kijken per 0,75 speluur en alleen
      als hij er is. Openbare plekken in het geheugen als bekend (h 1,5, 48 u geleden). `ew.NPCWhy [naam]` (scores),
      `ew.NPCChoose 0` (uit). Persoonlijkheden in `setup_npcs.py` (PERSONALITY: smid, marktvrouw, koster, pastoor, waard,
      weduwe, dienstmeid). Test 18.30 uur: 6 van 27 keuzes anders dan gepland (hongerig eerst eten, laat nog kopen).)*
      *(2026-11-25, stap 4 deels klaar: (a) wandeltempo volgt energy en stemming (x0,92-1,08 +-0,02; `ew.NPCFeelWalk 0` = uit;
      niet verder: onder ~120 cm/s trippelen ze); (b) korte zinnen: loopt de speler binnen 3,5 m langs, dan zegt de NPC soms
      (kans 0,5, per NPC 120 s, in het dorp 8 s) een zin bij zijn grootste nood (bang, honger, moe, koud, eenzaam, verveeld)
      of zijn kwadrant (blij_wakker, blij_rustig, boos_wakker, boos_moe, gewoon), als ondertitel met zijn naam
      (`Config/EWGevoelensZinnen.json`, `ew.ReloadGevoelensZinnen`, `ew.NPCBark <naam>`, `ew.NPCBarks 0` = uit). NPC's met
      een eigen groet (TalkProfile) zeggen niets extra. Opname `docs/lookdev/gevoel_zin.jpg`. (c) **Houding en
      animatie per stemming** (gebogen/rechtop, armen, idle-varianten) zijn nog niet gedaan: hoort bij het punt
      "Animaties herzien" hieronder (lopen en staan per stemming), want daar komen de animaties vandaan.)*
      *(2026-11-25, stap 5 klaar en punt afgesloten: weeksim van alle 35 NPC's met en zonder keuzes, verslag
      `docs/reviews/2026-11-25_gevoelens_test.md`. Marktvrouw 0,73, smid 0,63, koster 0,57 (de somberste, nooit de herberg);
      met keuzes mediaan 0,63 vs 0,60 vast. `ew.NPCFeelSim` maakt nu ook de keuzes (`vast` = zonder). Persoonlijkheden op
      naam in `Config/EWGevoelensZinnen.json` ("persoonlijkheid"). Open: houding/animatie per stemming (bij "Animaties
      herzien") en de speeltest van de zinnen door de gebruiker (verfijnpunt).)*
- [ ] *(toegevoegd 2026-11-25, gebruiker)* **Huizen toewijzen en inrichten:** "huizen moeten toegewezen worden aan npc's op
      basis van hun beroep welk huis etc." en "hiervoor moeten alle huizen wel ingericht zijn". (1) Register wie waar woont en
      werkt (smid in/bij de smidse, waard in de herberg, bakker bij de oven, koster bij de kerk, boer op zijn erf, knechten
      en meiden bij hun baas of in een kleiner huis), afgeleid van blockout.json (rollen, gevel/grootte = stand) en
      opgeslagen als data (`Art/Terrain/Hattem_1535/bewoners.json`); setup_npcs.py gebruikt dat i.p.v. vaste huisnummers.
      (2) Inrichting per huis (Blender-generator + plaatsingsscript): bedstee/bed, tafel en bank, haard met ketel, kist,
      kast, werkplek per beroep; rijker/armer naar stand. (3) Deuren die NPC's kunnen openen (AEWDoor) en binnenlicht
      (haard, kaars). Eerst één huis van elke soort, opnames, dan alle huizen.
      *(2026-11-25, stap 1 klaar: `Tools/Terrain/build_hattem_bewoners.py` -> `Art/Terrain/Hattem_1535/bewoners.json`
      (27 NPC's in 25 huizen, met beroep, stand rijk/middel/arm uit gevel en grootte, en de reden: smid + knecht in de
      smidse, waard + meid in de herberg, pastoor in een behoorlijk huis bij de kerk, koopman in een rijk trapgevelhuis aan
      de Markt, kramers eromheen, wachters bij hun poort, werfvolk bij de werf, weduwe/knecht klein en houten).
      setup_npcs.py verplaatst de thuis-stops naar dat huis. Test 22 uur: 28 van 35 thuis, 4 nog lopend, 3 stil op 8-111 m
      (doel = midden van het huis; zonder deur/binnenruimte onbereikbaar) -> stap 2/3 (inrichting + deuren) lost dat op.
      232 huizen nog leeg.)*
      *(2026-11-25, stap 2 ontwerp: `docs/research/HUIS_INTERIEUR_1535.md`. De huizen zijn nu dichte blokken (collision =
      één romp). Plan: begane grond hol (binnenmuren, vloer naar stand, balkplafond, deuropening uit c.doors_g), romp-
      collision in stukken met een gat bij de deur, inrichting (bedstee, schouw, tafel/bank, kist, spinde, krukken, wieg)
      uit een kamerplan per huis naar stand en beroep, haardvuur alleen 's avonds dichtbij, NPC slaapt in de bedstee.
      Volgorde: (a) prototype arm/middel/rijk (weduwe, kramer, koopman), (b) meten, (c) alle bewoonde, (d) alle huizen.)*
      *(2026-11-25, (a) deel 1: `hattem_houses.py` INTERIOR_HOUSES {009590 weduwe, 006260 marktvrouw, 006209 koopman}:
      `interior_shell()` (vloer leem/planken/zandsteen naar stand, plankenzoldering met balken), voordeur van de bouwset
      80 graden naar binnen open, `collision()` in stukken met een gat bij elke voordeur (`_front_door_gaps`). Proefbouw:
      `hattem_houses.py -- --only '009590,006260,006209' --out .../Hattem_Huizen_Proef.blend` (PowerShell: id's tussen
      aanhalingstekens!) -> export -> `import_assets.py --filter SM_Huis_` (alleen gewijzigde) -> `setup_hattem_kit.py`.
      Opnames `docs/lookdev/huizen_binnen_v1.jpg`: hol, balkplafond, zonlicht door de ramen, open deur van binnen gezien;
      de weduwe slaapt thuis; 29 van 35 thuis. Nog: inrichting, binnenlicht, bedstee + liggen.)*
      *(2026-11-25, (a) deel 2: inboedel `props_1535.py binnenhuis()`: SM_Prop_Schouw (haardvloer, haardplaat, schouwbalk
      op consoles, rookvang, houtblokken, vuur, ketel aan de haal), SM_Prop_Bedstee (kastbed met strozak, deken, kussen,
      half gordijn), SM_Prop_Kist, SM_Prop_Kruk; `hattem_houses.py interior_dress()` per stand (arm: bedstee, schouw,
      kist, kruk; middel/rijk + tafel, twee banken, kan; rijk + kist, ton), deco-vlag c=2 = op de huisvloer;
      `setup_hattem_deco.py` zet bij elke schouw een EWFireLight (25, 7 m, schaduw). Opnames
      `docs/lookdev/huizen_inboedel_v1.jpg`: 's avonds warm verlicht met schouw, bank, kruk, tafel; overdag donker met
      zonvlekken (realistisch). Nog: NPC in de bedstee (liggen: animatie), alle bewoonde huizen, meten.)*
      *(2026-11-25, (c) alle 25 bewoonde huizen hol + ingericht (INTERIOR_HOUSES uit bewoners.json; smidse/herberg houden
      hun eigen begane grond); deco 446 actors + 3125 instanties. Meting Markt maandag 9.30 (`docs/perf/2026-11-25_2051_...`):
      **52 fps, GPU 17,0 ms** (was 52 / 17,6): geen meetbare kosten. Nog: (d) leegstaande huizen, NPC in de bedstee.)*
      *(2026-11-26, (d) alle huizen van binnen: hattem_houses.py INTERIOR_HOUSES "all"; bewoonde huizen (bewoners.json)
      een brandende schouw met vuurlicht, de rest `SM_Prop_Schouw_Koud` (as, geen vuur, geen licht: 214 stuks). Keten
      ~1,5 uur: Blender 198 s, export, import 244 huizen, kit, deco (1862 actors + 3123 instanties, 241 navlinks), NPC's.
      Meting Markt maandag 9.30 (`docs/perf/2026-11-26_1743_...`): **60 fps** (1% low 52), GPU-begrensd: geen meetbare
      kosten. Opname `docs/lookdev/huizen_leeg_koude_schouw_v1.jpg` (v1-as glom blauw als water -> MI_Leem). De melding
      "huis-actor niet gevonden" voor 6 huizen is in orde: 5 staan sinds 2026-11-18 bewust niet in de kaart (005832,
      006062, 006080, 006797, 006858; zie bouwset 3c) en 008252 is een weggelaten pand.)*
      *(2026-11-25, NPC in de bedstee, stap 1: Kimodo `bedstee_in` (3x: gaat op de vloer liggen, geen bed in de generator ->
      niet bruikbaar als instap) en `slapen_lus` (3x: rustig op de zij); `slapen_lus_00` -> make_loop (6,8 s, naad 0,01
      graden) -> `AS_KM_slapen_lus_00L`. Meting: heup 94-97 cm, voeten 71-99 cm (retarget houdt de staande heuphoogte
      aan) -> hoogte bijstellen op de ligplek. Volgende: bedstee als AEWSeat-ligplek (matras 64 cm, 1 plek, blokken
      onzichtbaar) in setup_hattem_deco.py, Slapen-stop met seat + SeatedAnimation = slaaplus; instap later met
      MotionBricks (staan -> lighouding).)*
      *(2026-11-25, NPC in de bedstee, stap 2: in elke bedstee een onzichtbare AEWSeat (matras + bekken 76 cm, tag
      Bed_<huis>, setup_hattem_deco.py), `FEWRoutineStop::SeatTag` (alleen die zitplek; zonder tag worden bedden
      overgeslagen), Slapen-stop met seat + SeatedAnimation = slaaplus (setup_npcs.py; niet voor smidse/herberg).
      Probleem gevonden met `ew.NavCheck`: de navmesh verbond binnen en buiten niet (schuine huizen, cellen 19 cm, straal
      35 cm), terwijl de speler wel door de deur loopt -> per voordeur een NavLinkProxy (1 m buiten <-> 1,3 m binnen,
      "EW_NavLink" in huizen_deco.json) + collision-gat tot de buitenkant van het kozijn: pad naar binnen nu volledig.
      De weduwe loopt 's avonds naar binnen en "gaat zitten" in haar bedstee (`docs/lookdev/bedstee_weduwe_v1.jpg`: hand
      zichtbaar in de bedstee). Nog: lighouding en -hoogte beoordelen (binnen in de bedstee te donker; testlampje of
      overdag), de koster stond nog buiten (huis 006430: deur controleren), instap-animatie.)*
      *(2026-11-25, stap 3: **alle 16 bewoners met een bedstee gaan er 's avonds in** (test: "gaat zitten" per Bed_<huis>).
      Oplossingen: `AEWSeat::ApproachOffset` (aanloop aan de open kant van de bedstee i.p.v. +70 X langs de zijwand),
      thuis-stops op het binnenpunt van de eigen voordeur-NavLink (huismidden projecteerde op binnenplaatsen), los
      binnenmeubilair zonder navmesh-invloed (tafel+banken sloten het achterhuis af), 3 nieuwe pogingen en als laatste
      redmiddel buiten beeld naar de aanloopplek zetten (koster: navmesh-eiland). `Tools/Unreal/dump_navlinks.py` (diagnose).)*
      *(2026-11-26, stap 4: ze **liggen** nu. Oorzaak rechtop: Unreal nam beeld 0 van de Kimodo-FBX als referentiehouding
      (liggend) -> de retarget zag geen verschil. Oplossing: bvh_to_fbx.py zet een T-pose-beeld vooraan (+ <naam>.tpose),
      setup_kimodo_retarget.py schrijft de botsporen daarna zonder dat beeld terug. Plus `SeatedUpShift` (mesh omhoog
      tijdens een eigen zit-loop) en SLAAP_TERUG/SLAAP_OP in setup_npcs.py; BED_YAW 0.)*
- [ ] *(toegevoegd 2026-11-25, gebruiker)* **Behoeftes vervullen met echte voorwerpen en handelingen:** "zoals brood wat ze
      kunnen eten of dat ze het eerst kopen bij een kraam of van huis mee en dan ergens ook echt eten ... of thuis
      daadwerkelijk slapen". (1) Voorwerpen als bron (Smart Objects of eigen EW-objecten): brood/kaas/appel (kraam, thuis,
      bakker), kroes (herberg), bed (thuis), bank/tafel, put/water, haard. (2) Ketens: honger -> brood halen (kopen bij een
      kraam met geld, of van huis meenemen) -> ergens gaan zitten of staan -> echt eten (voorwerp in de hand, hap-animatie,
      het brood raakt op); moe -> naar zijn eigen bed -> gaan liggen -> slapen -> opstaan. (3) De gevoelens-component
      (stap 3, ChooseStop) kiest het doel; de keten voert het uit. Vervangt het "tussendoor eten" (bImplicitMeals).
      (4) Inventaris/geld per NPC (klein), kramen met voorraad.
      *(2026-11-26, stap 1 gedaan: `FEWFeelingsState::Bread/Coins` (bewaard); Kopen = 1 stuiver -> 1 brood (max 4 in huis),
      Eten = brood uit de voorraad of een stuiver (herberg), anders geen vulling + gedachte; tussendoor eten kost een brood;
      werk levert 2 stuivers loon. Broodje (props_1535.py SM_Prop_Broodje) in de linkerhand bij Eten, hand naar de mond
      (AS_MF_drink_from_cup), niet als hij niets te eten heeft. `ew.NPCFeel` toont brood/stuivers.
      `docs/lookdev/eten_broodje_v1.jpg`. Volgende: eigen bijt-animatie (Kimodo), thuis aan tafel eten (binnen i.p.v.
      voor de deur), elke NPC een Kopen-moment bij de broodkraam/bakker als de voorraad laag is (ChooseStop), het
      broodje kleiner laten worden.)*
      *(2026-11-26, stap 1b: Kopen is een openbare keuze (BuildOptions); ScoreActivity: +0,25 zonder brood / +0,08 met één
      (alleen zonder echte honger), -0,6 met volle voorraad, zonder geld of als hij zelf bakt. "bakt_zelf" in
      Config/EWGevoelensZinnen.json (Boer, Bakker, Molenaar, Varkenshoeder, Veerman): voorraad vult thuis aan. Weeksim:
      boeren kopen niet meer in de stad; de smid koopt 's middags brood en eet thuis.)*
- [ ] *(toegevoegd 2026-11-25, gebruiker: "npc's ook een compleet ecosysteem van jagen, verzamelen, klaarmaken van
      materialen, daarvan een product maken, product verkopen en van dat product weer verder tot iets komen wat weer
      genuttigd kan worden of gebruikt wordt")* **Economie met productieketens (levend ecosysteem):** goederen bestaan echt
      en gaan van hand tot hand. Ketens rond 1535, bv.: graan (boer, oogst) -> molen (meel) -> bakker (brood) -> kraam
      -> eten; vee -> slachter (vlees, huid) -> looier (leer) -> schoenmaker (schoenen); schapen -> wol -> spinnen ->
      weven -> kleermaker (kleding); hout (houthakker, bos) -> timmerman (bank, kist, kar); ijzer (handel per schip) ->
      smid (hoefijzer, schoffel, mes) -> boer/vakman; jagen/vissen/verzamelen (wild, vis uit de IJssel, hout, kruiden,
      bessen) -> markt; klei -> pottenbakker (pot) -> keuken; hop/gerst -> brouwer (bier) -> herberg. (1) Onderzoek
      (`docs/research/ECONOMIE_1535.md`, met bronnen): welke ketens in Hattem/Zwolle bestonden, prijzen (stuivers/
      penningen), gilden, weekmarkt, wat per schip kwam. (2) Datamodel: grondstof/product als item (UEWItemDefinition),
      recepten (invoer -> uitvoer, werkplek, tijd, gereedschap), voorraad per werkplaats, kraam en huis, geld per NPC.
      (3) Gedrag: beroepen voeren hun stap uit (halen, maken, brengen, verkopen) met echte voorwerpen en animaties; de
      gevoelens sturen (honger -> kopen/eten, "urge to make" -> werken); prijzen volgen vraag en aanbod (licht). (4) Ver
      van de speler "op papier" doorrekenen (populatiesubsysteem), dichtbij zichtbaar. (5) De speler doet mee: kopen,
      verkopen, leveren, opdrachten. Bouwt op "Behoeftes met echte voorwerpen" en "Zoveel mogelijk beroepen"; groot
      punt, in stappen (eerst één keten: graan -> meel -> brood -> eten).
      *(2026-11-26, stap 1: `UEWEconomySubsystem` met stadsvoorraad graan/meel/brood; bij het begin van een stuk werk
      produceert het beroep (heel woord van de naam: Boer/Boerin/Keuterboer 2 graan, Molenaar 4 graan -> 4 meel,
      Bakker 2 meel -> 12 brood); Kopen haalt brood uit de voorraad (leeg -> gedachte "geen brood bij de kraam"),
      ontbrekende grondstof -> gedachte "werken | geen meel"; `ew.Economy`. Dagtest: de hele keten draaide (molenaar
      maalde, bakker bakte). Voorraad gaat mee in de savegame als feiten "Economie.<goed>" (getest: na ew.Load verder
      vanaf 41 brood; ew.Load leest de voorraad opnieuw in, getest). "bakt_zelf" en de beroepen nu op hele woorden. Nog: vervoer echt (zakken naar de molen/bakker dragen),
      ~~de broodkraam toont de voorraad~~ (2026-11-26 klaar: per kraam toont elke broodmand-groep zijn deel van de
      stadsvoorraad, 30 = vol, 0 = lege tafel; `ew.Economy <brood>` om te testen; `docs/lookdev/broodkraam_voorraad_v1.jpg`), prijzen, seizoen (oogst in de zomer, opslag in de winter), "bakt_zelf" ook op
      hele woorden.)*
      *(aanvulling gebruiker 2026-11-25: "hier zijn ook weer huizen nodig (als deze voor deze beroepen nog niet zijn),
      npc's die deze beroepen op zich nemen, en animaties, assets nodig".)* Per keten dus ook: (a) werkplaatsen/huizen
      die nog ontbreken (molen staat er; nodig o.a. bakkerij met oven, looierij aan het water, brouwerij, weverij,
      slachterij, pottenbakkerij, houtzagerij, visserssteiger) met inrichting en gereedschap; (b) NPC's met dat beroep
      (wonen + werken via "Huizen toewijzen"); (c) werkanimaties per stap (zie "Non-verbaal gedrag en varianten",
      realistische bronnen); (d) assets: grondstoffen, halffabricaten, producten (zak graan, meel, deeg, brood, huid,
      leer, wol, garen, laken, vaten bier, ...). Per keten een checklist huis/NPC/animatie/asset.
- [ ] *(toegevoegd 2026-11-25, gebruiker: "een verbeterd spraaksysteem onder de ai npc's")* **NPC's praten onderling
      (taalmodel):** gesprekken tussen NPC's (niet alleen met de speler), gemaakt door het taalmodel uit beider
      persoonlijkheid, gevoelens, relatie, beroep, wat ze die dag deden en roddel/wereldfeiten (Getuigensysteem); kort,
      in het Nederlands van 1535; hoorbaar als de speler dichtbij is (ondertitel, later stem), ver weg alleen "op papier"
      (de uitkomst telt: roddel verspreidt, stemming verandert). Bouwt op "NPC's maken zelf zinnen (taalmodel)".
      *(2026-11-26, stap 1 (zonder live taalmodel, uit gedachtenlogboek "eenzaam"): `UEWFeelingsComponent::MaybeChat`:
      twee NPC's die binnen 4,5 m allebei op hun plek iets doen (niet slapend, niet in de kerk) maken soms een praatje:
      A zegt een zin naar zijn gevoel en beroep (zinnenbank), B antwoordt naar zijn stemming (nieuw: antwoord_blij/
      rustig/boos/moe/gewoon, 17 nagekeken Qwen3-4B-zinnen) of groet terug op een groet; beiden gezelschap +0,15.
      Ondertitel als de speler binnen 12 m is, anders alleen "op papier" (log `[EW] praatje`). `ew.NPCChat 0/1/2`.
      Test 3 speluren: ~10 praatjes, bv. weduwe "Mijn hart is zwaar, maar ik hou bij." / marktvrouw "Zeg het, ik
      luister.". Nog: echte gesprekken met meer beurten en onderwerp (roddel, wereldfeiten, wat ze die dag deden) =
      taalmodel; elkaar aankijken; groeten onderweg.)*
- [ ] *(toegevoegd 2026-11-25, gebruiker: "hou ook een logboek bij van de npc's gedachten als daar iets nuttigs in staat
      waar de npc's behoefte aan hebben wat er nog niet is in het spel, dat je dit in een update kan toevoegen")*
      **Gedachtenlogboek van NPC's -> wensenlijst voor updates:** (1) regelgebaseerd, kan nu al: als een NPC een behoefte
      niet kan vervullen omdat iets ontbreekt (geen plek, voorwerp, beroep of handeling die past; bv. "wil vis, er is geen
      visverkoper", "koud, geen haard thuis", "verveeld, niets nieuws te doen"), schrijft hij een gedachte met de
      behoefte en wat ontbreekt; per soort geteld (`Saved/EWGedachten.json` + console `ew.NPCThoughts`). (2) Later met
      het taalmodel: vrije gedachten ("ik wou dat er een badhuis was"), samengevat. (3) Claude leest de lijst bij elke
      sessie (meest genoemd eerst) en zet nuttige, bij 1535 passende punten in de roadmap (met "(uit gedachtenlogboek)").
      *(2026-11-26, stap 1 gedeeltelijk: `UEWFeelingsComponent::AddThought` + `ew.NPCThoughts` + Saved/EWGedachten.json;
      gedachten nu bij honger zonder brood/geld en kopen zonder geld. Nog: andere behoeftes (warmte, gezelschap, nieuw)
      en ontbrekende plekken/beroepen.)*
      *(2026-11-26, verfijnronde: ook kou (buiten, nat of droog), eenzaam en verveeld, per soort hoogstens 1x per speldag
      per NPC; namen zoals boven de ondertitel. Wintertest (dag 20, 16 uur, 600x): 31x "eenzaam | niemand om mee te
      praten", 30x "koud | buiten, geen vuur of warme plek onderweg" -> sterkste wensen: **NPC's praten onderling** en
      warmte buiten (vuurkorf bij de poortwacht, mantels).)*
- [ ] *(toegevoegd 2026-11-25, gebruiker: "laat npc's ook zelf hun route bepalen ik zie dat ze een voor geprogrammeerde
      route lopen")* **Zelf de route bepalen:** nu lopen NPC's via vaste tussenpunten (FEWRoutineStop::Via) omdat de navmesh
      alleen rond elke NPC bestaat (30-100 m). Plan: (1) een stratengraaf van Hattem (uit het padmasker/blockout: straten,
      poorten, bruggen, paden) als grove kaart; (2) de NPC zoekt zelf een route over die graaf (A*, met kosten: afstand,
      modder/regen, druk, poort dicht 's nachts, voorkeur/gewoonte, soms een omweg uit nieuwsgierigheid = gevoelens) en
      loopt elk stuk met de navmesh; (3) Via-lijsten uit setup_npcs.py weg. Test: dezelfde NPC kiest op verschillende
      dagen verschillende routes; niemand loopt vast.
      *(2026-11-26, stap 1: `Tools/Terrain/build_hattem_stratengraaf.py` -> stratengraaf.json: NWB-straten binnen de ring +
      oude wegen buiten, muurdoorbraken zonder poort weggeknipt, poorten en bruggen als verbindingen; 1553 knopen, 1573
      verbindingen, 5 poorten (`docs/lookdev/stratengraaf_v1.png`; de Waterpoort ligt niet aan een weg). Volgende:
      UEWStreetGraphSubsystem (A* met kosten + dagelijkse variatie) -> tussenpunten i.p.v. Via.)*
      *(2026-11-26, stap 2 gebouwd, staat UIT: `UEWStreetGraphSubsystem` (A*, ruis per NPC per dag tot +-30 %, poorten
      's nachts duur, uitgedund tot ~25 m, grondhoogte met een lijntest), `ew.Route x y [seed]`; het dagritme vult
      `Route` uit de graaf als een stop geen Via heeft en > 60 m weg is (cvar `ew.NPCStreetRoutes`, standaard 0).
      Onbereikbare tussenpunten worden overgeslagen. Ochtendtest: met routes 25 van 35 aangekomen, zonder 29: nog niet
      goed genoeg. Volgende: de overgeslagen punten in kaart brengen (log met plek), hoogte via de navmesh i.p.v. een
      lijntest (bomen/daken), knopen alleen op beloopbare grond (padmasker/landmask), dan opnieuw vergelijken.)*
      *(2026-11-26, stap 2b: de "onbereikbare" punten waren tussenpunt 0 bij het opstarten (navmesh nog niet klaar);
      overslaan nu alleen als de NPC zelf op de navmesh staat -> 0 overgeslagen, 55 gehaald in een ochtend. Routes staan
      AAN. Nog: Via-lijsten uit setup_npcs.py weghalen (gehuchten/Dorppoort), test "andere dag andere straat".)*
- [ ] *(toegevoegd 2026-11-25, gebruiker)* **Non-verbaal gedrag en veel animatie-varianten (realistisch):** "de behoeftes
      van npc's uitgedrukt in non-verbaal gedrag, maak meerdere soorten mogelijke animaties per emotie of gedraging of om
      iets uit te voeren zodat het niet iedere keer hetzelfde is, wees ook kritisch ... de tot nu toe zelf gemaakte
      animaties zien er totaal niet realistisch uit. zoek hier eventueel informatie op van het internet."
      (1) Onderzoek (`docs/research/ANIMATIE_BRONNEN.md`, met internet): betere bronnen dan Kimodo voor realistische
      beweging: motion-capture-pakketten (Fab/Marketplace, ActorCore, Rokoko/Mixamo-achtig, MoCap Online), gratis mocap
      (CMU, Bandai-Namco Research), video-naar-mocap (Move AI, Rokoko Vision, DeepMotion), eigen opname met een telefoon,
      MotionBricks; licenties voor een commercieel spel; wat AAA doet (veel varianten, additieve lagen, motion matching
      voor idles). (2) Per behoefte/emotie/handeling een lijst varianten (bv. moe: gapen, nek wrijven, schouders laten
      hangen, leunen, rekken; honger: buik, zoekend kijken; blij: neuriën-houding, armen los; boos: armen over elkaar,
      voet tikken; eten: 3-4 manieren; slapen: liggen op zij/rug, omdraaien). (3) Kiezen zonder herhaling (zoals
      AltAnimations, maar per emotie), gewicht uit de gevoelens; houding via de lichaamslaag van UEWAnimInstance.
      (4) Kimodo-animaties (zagen, schoffelen, mortel) kritisch opnieuw beoordelen en vervangen door mocap waar ze niet
      realistisch zijn.
      *(2026-11-25, stap 1 onderzoek klaar: `docs/research/ANIMATIE_BRONNEN.md`. Advies: echte mocap als basis (Fab-pakketten
      op de UE5-mannequin: MC Village Life 310+, MC Blacksmith 40+, MetaHuman/Xsens motion library 562), zelf opnemen met
      video-naar-mocap (Move AI / Rokoko Vision / DeepMotion) voor wat 1535-specifiek is; Bandai Namco-dataset niet
      (niet-commercieel); MotionBricks later. Variatie: basis-idle + tweede idles/fidgets op een timer, additieve lagen.
      Handen: kromming per vinger in de lichaamslaag. **Wacht op de gebruiker: pakketten kopen of alleen zelf opnemen?**)*
      *(2026-11-26, stap 1: 6 gebaren x 2 varianten met Kimodo (gebaar_gapen/nek/koud/honger/rekken/zucht, prompts in
      kimodo_prompts.json, T-pose-fix, handhoogtes gemeten), `UEWDailyRoutineComponent::MaybeGesture`: elke 45-150 s
      bij een staande activiteit zonder gereedschap, als de speler kijkt, het gebaar van de laagste behoefte onder zijn
      drempel (energie 0,45, vol 0,4, warmte 0,45, joy 0,28); cvar ew.NPCGestures. `IsSeen` vraagt het MetaHuman-lijf
      (AActor::WasRecentlyRendered was altijd "niet gezien": ook de noodgrepen gebeurden in beeld). Nog: in beeld
      beoordelen, meer varianten per gebaar, gebaren tijdens het lopen, gezichtsuitdrukking.)*
      *(Beoordeling 2026-11-26 met `ew.NPCGesture <naam> <gebaar> [variant]` (`docs/lookdev/gebaren_v1_afgekeurd.jpg`):
      AFGEKEURD, staat uit (ew.NPCGestures 0). Gapen/nek: niets te zien (de verkoop-lus bleef staan; single-node-pad of
      timing); koud: armen wijd uit; honger/rekken/zucht: armen stijf half opzij met geknikte polsen (pop). Vermoeden:
      armen in de retarget sinds de T-pose-referentie (bron T, doel A-houding; auto_align) -> handen/ellebogen meten
      t.o.v. een gewone staande clip, eventueel de retarget-pose van het doel naar T zetten; ook de werk-lussen opnieuw
      bekijken. Daarna pas weer aan.)*
      *(Onderzoek 2026-11-26: de clipgegevens zijn goed (zucht: handen hangen 4-6 cm naast de schouder, gemeten met
      AnimPoseExtensions), maar in het spel gaan bij "rekken" de armen nooit omhoog: ze staat gedraaid met de armen
      horizontaal (`docs/lookdev/gebaar_rekken_reeks.jpg`) = lijkt de referentiehouding. Vermoeden: na het herschrijven
      van de botsporen (drop_tpose_frame) is de gecomprimeerde animatie niet goed opnieuw gemaakt (de editor-meting leest
      de ruwe data, het spel de gecomprimeerde); de slaaplus werkt wel. Volgende: compressie expliciet opnieuw
      (AnimSequence opnieuw comprimeren / opslaan na finalize), of het T-pose-beeld in Blender als aparte referentie-FBX
      i.p.v. sporen herschrijven.)*
      *(Vervolg 2026-11-26: (a) single node (RefreshAnimSingle) speelde na 0,6 s weer ActivitySeq: nu niet tijdens een
      gebaar (bGesturing); (b) finalize_bone_animation na drop_tpose_frame. Toch nog fout (`docs/lookdev/
      gebaren_v2_nog_fout.jpg`): bij 4 van 6 draait ze ~90 graden weg met een arm naar voren, bij 2 armen voor het
      lichaam met geknikte polsen. Sporen: root motion uit de montage (Kimodo-wortel had een draaiing), of de gebaren
      spelen in de AnimBP anders dan de slaaplus (SetSeatedLoop, werkt wel). Volgende keer: een gebaar via
      SetSeatedLoop-achtige weg testen, root motion van de clip uitzetten (EnableRootMotion false / ForceRootLock), en
      eerst één gebaar in een lege testkaart bekijken. Tot dan ew.NPCGestures 0.)*
      *(Root motion stond al uit (getest met force_root_lock: geen verschil). De uitkomst wisselt per run (verkoop-lus
      of de A-referentiehouding van het lijf): eerder de koppeling mannequin -> MetaHuman-lijf (UEWAppearanceComponent,
      detailniveau / pose kopiëren) dan de clip. Daar het volgende onderzoek beginnen.)*
      *(OPGELOST 2026-11-26: PlayGesture haalde de AnimInstance op vóór SetAnimSingle(false), dat een nieuwe AnimBP-instantie
      maakt: het gebaar speelde op een weggegooid exemplaar. Nu goed (`docs/lookdev/gebaren_v3.jpg`): gapen (hand voor de
      mond), nek, koud (armen gekruist), honger (hand bij de buik), rekken (armen hoog), zucht (nauwelijks zichtbaar).
      Weer AAN. Verfijnen: slappe handen/vingers bij "koud" (vuist/greep zoals kimodo_grip), zucht duidelijker (schouders,
      hoofd), meer varianten.)*
- [ ] *(toegevoegd 2026-11-24, gebruiker: "de animations te herzien en opnieuw kritisch te bekijken, dit is wel een groot
      project")* **Animaties herzien (groot project):** alle animaties van speler en NPC's opnieuw kritisch bekijken:
      lopen/rennen/sprinten (motion matching), stoppen en draaien, hurken, trap en helling (voet-IK), klimmen, ladders,
      zwemmen, interacties (deur, oppakken, neerleggen, zitten, duwen), werkanimaties (smid, zagen, schoffelen, mortel),
      kramers en kopers, praten, bidden, drinken, en de overgangen daartussen. Werkwijze: (1) inventaris van alle animaties
      en waar ze gebruikt worden (`docs/reviews/<datum>_animaties.md`); (2) per animatie opnames beeld voor beeld (`ew.Cam`,
      `slomo`) en metingen (voetglijden, clippen, handen op het voorwerp, ritme, sprongen bij lussen); (3) per punt een
      cijfer en prioriteit; (4) oplossen per groep (eigen Kimodo-animaties, Control Rig/IK, betere pakketten, MotionBricks);
      (5) gebruiker beoordeelt per groep. Gekoppeld aan de gevoelens hierboven (lopen en staan per stemming).
      *(2026-11-25, stap 1 klaar: inventaris `docs/reviews/2026-11-25_animaties.md`: 10 groepen (A lopen ... J ongebruikt),
      per groep bron, gebruik en bekende problemen; voorstel volgorde stap 2-3: lopen/stilstaan eerst, dan werk en markt,
      interacties, traversal; stemming in houding als additieve bovenlichaamlaag per kwadrant.)*
      *(2026-11-25, groep A (lopen/stilstaan) gemeten: speler 200 cm/s, 1,99 stappen/s, glijden 26 cm/s; NPC's 139-142 cm/s,
      1,6-1,75/s, glijden 16-20 cm/s, geen trippelen. Trap/hellingen/hurken al 10-30 goedgekeurd. Zwakste punt: iedereen
      dezelfde idle zonder stemming (M). Gevonden: UEWAnimInstance heeft al "vooroverhangen bij vermoeidheid" -> voor NPC's
      uit de gevoelens voeden. Volgende: groep G (werk) en H (markt/herberg).)*
      *(2026-11-25, groep G/H eerste opnames (`ew.CamNPC`, contactblad `docs/lookdev/animaties_werk_g.jpg`): smid 7,
      marktvrouw 6; timmerman (Timmeren), metselaar (Stenen) en tuinvrouw (Wieden) 4: die activiteiten hebben geen of een
      verkeerde werklus. Nieuw punt hieronder. Nog: herberg, kopers, dienstmeid.)*
      *(2026-11-25, groep H vervolg: koper (huisvrouw) passief met armen over elkaar 5, marktvrouw 6; herberg 's avonds
      binnen pikzwart (H, verfijnpunt); dienstmeid/weduwe niet zichtbaar (verfijnpunt). Contactblad
      `docs/lookdev/animaties_markt_h.jpg`.)*
- [ ] *(toegevoegd 2026-11-25, uit "Animaties herzien" groep G)* **Werklus per werk-activiteit:** de dagritmes kennen meer
      werk (Timmeren, Stenen, Wieden, Mest, Hout, Balken, Kraan, Voeren, Water ...) dan er lussen zijn; wie geen lus heeft
      staat stil, de tuinvrouw schoffelt als met een schop. (1) Tabel activiteit -> lus + rekwisiet uit setup_npcs.py halen
      en gaten tonen; (2) ontbrekende lussen maken met de Kimodo-keten (`kimodo_make.py`, `make_loop.py`) of uit de
      pakketten (Motifect/Tavern); (3) per NPC opnemen met `ew.CamNPC` en beoordelen.
- [ ] Protagonist: MetaHuman + eigen gezicht/leeftijd/littekens; haar en baard passend bij de tijd
- [ ] **Kledingpakket 1500 (Blender):** hemd, wambuis, hozen, mantel, kap, schort, keurs,
      *(2026-11-28, feedback 26-11 (29) "ik mis ridders": ook krijgsvolk: stormhoed/helm, borstkuras, maliënkraag voor
      Poortwachter_Kasteel/Knecht_Hertog/poortwachters.)*
      leren schoenen. Lagen, naden, gebruikssporen. Chaos Cloth-simulatie
      *(aanpak, afgesproken met de gebruiker 2026-11-08):*
      1. patroon: platte lappen in Blender op maat van kleding uit 1535 (script);
      2. naaien en laten vallen: Blender-cloth naait de lappen om een MetaHuman-lichaam -> echte plooien en spanning;
      3. detail: naden, zomen, knopen, veters, stofdikte; fijn detail bakken naar een normal map;
      4. stof: gescande stoftexturen (Fab/Poly Haven) + gebruikssporen (vuil aan de zoom, slijtplekken);
      5. Unreal: Chaos Cloth voor mantel/schort/rokken, passend maken voor de MetaHuman-lichaamstypes.
      Eerst één outfit (de marktvrouw) als proef naast een MetaHuman; gebruiker beoordeelt. Niet goed genoeg ->
      Marvelous Designer (gebruiker bedient, kost geld) of middeleeuwse kleding van Fab aanpassen naar 1535.
- [ ] Textiel-materialen: linnen, wol, leer, bont, met realistische weefstructuur en vuil
- [ ] NPC-archetypes (8–12): boer, molenaar, smid, pastoor, koopman, waard, kinderen, soldaat (**bezig**)
      *(2026-11-12: `setup_npcs.py --map hattem` plaatst nu 13 dorpelingen met een eigen dagritme: smid, smidsknecht,
      marktvrouw, boer, boerin, koster, pastoor, waard, dienstmeid, koopman, molenaar (perdemolen bij de Molentoren) en
      twee poortwachters (Dijkpoort, Hoenwaardsche poort). Nog: eigen uiterlijk per rol (er zijn maar twee lichamen,
      Taro en Ada, in moderne kleding -> wacht op het kledingpakket), kinderen (geen kinderlichaam), werk-animaties.)*
- [ ] *(toegevoegd 2026-11-08, wens gebruiker)* **Marktdag leeft:** marktlieden komen 's ochtends met kar of
      draagjuk naar de Markt, zetten hun kraam op (schragen, planken, luifel) en stallen waren uit; overdag verkopen;
      's avonds pakken ze in, breken de kraam af en gaan naar huis, zodat de Markt 's nachts leeg is.
      Kramen als Smart Objects met fasen (leeg -> opbouw -> open -> afbouw), animaties voor dragen, opzetten en
      inpakken; marktdagen volgens de kalender van 1535 (niet elke dag).
- [ ] StateTree-dagritmes + Smart Objects (werken, eten, kerk, markt, slapen) (**bezig**)
      - [x] v1 (2026-11-06): `UEWDailyRoutineComponent` (stops met uur/plek/activiteit, AIController.MoveToLocation,
            wandeltempo), `BP_EW_NPC` (kind van de speler-BP, AI-gestuurd; interactie en camera-rig uit), navmesh alleen
            rond invokers (DefaultEngine.ini, RuntimeGeneration Dynamic) + NavMeshBoundsVolume via `setup_npcs.py`.
            Test op L_Proving_Flat: 2 NPC's (Taro, Ada) lopen om 12.10 uur 30 m naar hun nieuwe stop en komen aan.
            Console `ew.NPCInfo`.
      - [x] NPC's in Hattem (2026-11-06, `setup_npcs.py --map hattem`): smid, marktvrouw, boer, koster met dagritmes
            tussen huis, smidse, herberg, Markt, kerk en boerderij (uit blockout.json). Doelen buiten de navmesh rond de
            NPC -> tussendoel richting het doel; doel in een gebouw -> dichtstbijzijnde begaanbare plek (10 m). Test:
            smid loopt 96 m naar de herberg, koster naar de kerk, allemaal aangekomen; geen mislukte paden.
      - [x] Animatie per stop (`FEWRoutineStop::Animation`, lus in de DefaultSlot bij aankomst): Kerk = AS_ChantingPrayer
            (opname: koster bidt staand bij de kerk), Drinken = AS_DrinkingWineFromGlass. Zittende animaties (Bench-
            Conversation, Eats) gaven NPC's die in de lucht zitten -> weggelaten tot er banken/stoelen (Smart Objects) zijn.
      - [x] *(afwijking 2026-11-12: eerst eigen zitplekken in plaats van de Smart Objects-plugin; die komt samen met
            StateTree)* **NPC's zitten op banken:** `AEWSeat` (bestond al voor de speler) heeft nu een echt model
            (`BenchMesh` = `SM_Prop_Bank`), meerdere zitplekken en `TrySit`; een stop met `bUseSeat` zoekt bij aankomst een
            vrije bank binnen 15 m, loopt ervoor en gaat zitten; bij de volgende stop staat de NPC eerst op. Stops hebben
            ook `LookAt` (kijken naar het werkstuk). `setup_npcs.py` zet twee banken tegen de voorgevel van de herberg en
            een aambeeld (`SM_Prop_Aambeeld`) voor de smidse; eten en drinken bij de herberg = zitten. Opname: twee NPC's
            naast elkaar op de bank.
      - [x] *(2026-11-12)* Nieuwe pakketten van de gebruiker (Fab): **TavernAnims** (UE5-mannequinskelet, compatibel
            gemaakt met `setup_anim_packs.py`, dat ook per animatie de houding meet -> `Saved/anim_houding.txt`):
            waard en dienstmeid tappen (`AS_Bartender*`), op de markt wordt gepraat (`AS_TalkAtTheBar3`). In het spel
            gezien. **Motifect Daily Life / Emotes** (vegen, eten, dragen, groeten): 58 animaties met elk een eigen
            skelet met andere botnamen -> eerst retargeten. Zittende TavernAnims (kaarten, praten aan tafel) wachten
            op een tafel voor de bank.
      - [x] *(2026-11-12)* **Motifect omgezet** naar ons skelet: `setup_motifect_retarget.py` (IK-rig
            `IK_EW_Motifect`, retargeter naar `IK_EW_UEFN`, 26 animaties -> `/Game/Exoworld/Shared/Animations/Motifect/
            AS_MF_*`). Gebruikt: vijf verschillende praatgebaren op de markt (om de beurt per NPC), de dienstmeid
            veegt van 9 tot 11 uur voor de herberg (`AS_MF_sweep_floor`). In het spel gezien: de marktgebaren; het
            vegen alleen van ver. Niet bruikbaar: de zittende (eten met vork, zitten): heup blijft op stahoogte.
      - [x] *(2026-11-12)* **Rekwisiet in de hand** tijdens een activiteit: `UEWHeldPropComponent` (greep elke frame
            uit de handbotten berekend; één hand of steel door twee handen), `FEWRoutineStop.PropMesh/PropSocket/
            PropAimSocket`, modellen `SM_Prop_Bezem`, `SM_Prop_Smidshamer`, `SM_Prop_Kroes` (`props_1535.py`).
            Dienstmeid veegt met bezem, smid houdt een hamer vast, drinkers een kroes. Op de testkaart van dichtbij
            gezien: bezem en hamer goed; de kroes niet duidelijk in beeld gehad.
      - [x] *(2026-11-12, fout gevonden op de testkaart)* De omgezette Motifect-animaties lieten de NPC knielen: het
            wortelbot stond op heuphoogte (het bronskelet heeft geen wortelbot). Op 'Root Motion' uit de retargeter
            gehaald, hulpbotten (ik_foot/ik_hand) naar de rusthouding; alle 26 opnieuw omgezet. Ook: de oude
            drink-animatie was zittend (NPC zat in de lucht) -> nu `AS_MF_drink_from_cup` (staand).
      - [x] *(2026-11-12, gemeld door de gebruiker: "NPC's op de testkaart zitten in een vlieg-animatie")* Met Play
            in de editor was de vloer een tel later geladen dan de NPC's: zweefstand in, en er nooit meer uit omdat
            alleen naar landschap werd gezocht (de testkaart heeft een gewone vloer). Nu eerst de grond vlak onder de
            voeten, dan pas het landschap; het uiterlijk (aangehangen MetaHuman) verbergt nu mee in de zweefstand.
            Nagespeeld en gecontroleerd met het nieuwe `Tools/Unreal/pie_test.py` (start Play vanuit een script).
      - [x] *(2026-11-13)* **Smid slaat met de hamer:** eigen animatie `AS_EW_Smid_Hameren` (`make_smith_anim.py`:
            sta-animatie + per beeld rug/armen/vingers met eigen twee-botten-IK; de greep uit dezelfde botten als
            `UEWHeldPropComponent`; 9 slagen per 10 s, de hamer rust even op het werkstuk, linkerhand op het aambeeld).
            Smid staat 50 cm van het aambeeld (`SMID_AFSTAND`). Hamerkop gedraaid (`props_1535.py`): sloeg eerst opzij.
            Op de mannequin gecontroleerd met een vertraagde reeks (`slomo 0.1`): `docs/lookdev/smid_hameren_mannequin.jpg`.
      - [x] *(toegevoegd 2026-11-13, reden: gevonden bij het hameren)* **Handen op het MetaHuman-lichaam wijken af:**
            met Taro kwam de hamer ~15-20 cm boven het aambeeld uit en hing de linkerhand ernaast (op de mannequin
            klopte het). Oorzaak: de retargeter UEFN -> MetaHuman zette de armen alleen als FK over (eigen armlengtes).
            Opgelost met `setup_metahuman_hands.py`: stap "Blend To Source" onder "Run IK Rig", armketens op 1 (plek en
            stand van de hand), in alle drie de retargeters (ook aangeroepen door `setup_player_metahuman_link.py`).
            Gecontroleerd: hameren op Taro (`docs/lookdev/smid_hameren_taro.jpg`), vegen, lopen en rennen.
      - [x] *(2026-11-13)* **Kroes van dichtbij + zittend drinken:** staand (`AS_MF_drink_from_cup`) zat de kroes in het
            gezicht (palm vlak voor de mond; kroes nu 4,5 cm naar de pinkkant, helpt maar half). Zittend drinken op de
            bank is nu de gewone manier: `FEWRoutineStop.SeatedAnimation/SeatedForwardShift/SeatedPropSocket`,
            `UEWSitComponent::SetSeatedLoop` (vervangt de zit-loop zodra hij zit en schuift de actor naar voren, want het
            bekken zit in de TavernAnims 33,5 cm achter de voeten i.p.v. 16,7; gemeten met `measure_seated_anims.py`).
            Bij de herberg: `AS_CheersAndDrink`/`2`, kroes rechts. Testkaart: zij-opname goed
            (`docs/lookdev/npc_zittend_drinken.jpg`). Hattem nog niet in het spel bekeken.
      - [ ] Staand drinken (geen bank vrij): kroes past niet tussen palm en mond in `AS_MF_drink_from_cup` -> kleinere
            beker of een andere staande drink-animatie; rekwisiet ook voor de speler.
      - [ ] Werk-animaties (smid, boer): er is geen hamer-, zaai- of hak-animatie in de pakketten (alleen zitten, slapen,
            bidden, drinken, speer-idle) -> eigen animaties of een pakket; StateTree + Smart Objects-plugin i.p.v. de
            vaste lijst; banken en krukken bij meer huizen; zittend eten/drinken (nu alleen zitten).
- [ ] **Kroegen en herbergen als ontmoetingsplek:** in 1535 meerdere herbergen, tapperijen en bierhuizen (bier was het
      dagelijkse drinken) waar dorpelingen 's avonds en op marktdagen samenkomen: drinken, eten, dobbelen, roddelen,
      muziek, ruzie; de waard schenkt, gasten zitten aan tafels en op banken. Betreedbaar met interieur (tapkast, vaten,
      haard, tafels). In 2026 hetzelfde met **bars en cafés** (terras, bediening, muziek). NPC's gaan er volgens hun
      dagritme heen; ook een plek voor geruchten en het Getuigensysteem
      *(toegevoegd 2026-11-01, wens gebruiker; hangt af van betreedbare huizen + dagritmes)*
- [ ] **Poortwachters:** NPC's bewaken de stadspoorten, sluiten 's avonds de poortdeuren (en laten het valhek zakken)
      en doen ze 's ochtends weer open; 's nachts kom je alleen binnen met een reden/omkoping of via een andere weg.
      Poortdeuren en valhek worden daarvoor beweegbaar (nu staan ze vast open)
      *(toegevoegd 2026-11-01, wens gebruiker; hangt af van tijd van de dag (fase 2) en de dagritmes hierboven)*
      - [x] *(2026-11-13)* **Beweegbare poorten:** deuren (eiken planken, ijzeren gehengen, spijkerrijen; spitsboogtop voor
            de Dijkpoort, recht voor de blokmodel-poorten) en valhekken als losse modellen (`gate_parts_1535.py`; vast
            valhek en deuren uit `hattem_dijkpoort.py` gehaald). `AEWGate` (C++): om 21.30 deuren dicht en dan het valhek
            neer, om 6 uur andersom; bewaakte poorten (Dijkpoort, Hoenwaard) alleen als de wacht er twee keer achter elkaar
            gezien is; bij laden meteen in de stand van het uur. NPC's met dagritme lopen erdoor, de speler niet.
            `setup_hattem_gates.py` zet alle zes poorten neer; wachters blijven tot 22 uur. Getest: dicht/open op de klok,
            bewaakte poort blijft open zonder wacht, speler 's nachts tegengehouden en overdag erdoor.
            Console `ew.Gates`, cvar `ew.GateForce`. Opnames: `docs/lookdev/poort_dijkpoort_dicht.jpg`.
      - [x] *(2026-11-13)* **Wachters met hellebaard:** `SM_Prop_Hellebaard` (`props_1535.py`: essen steel 2,2 m, bijlblad,
            haak, steekpunt, langetten) en een eigen wachthouding `AS_EW_Wacht_Hellebaard` (`make_guard_anim.py`, op de
            rekenfuncties van `make_smith_anim.py`; `AS_Spear_Idle` bleek een gevechtshouding). Steel rechtop naast het
            lichaam, voet op de grond (gemeten met grondopnames), blad naar voren. Wachtpost 5 m binnen de poort en 2,2 m
            opzij van de weg, kijkt naar de poortopening. Opname: `docs/lookdev/poortwachter_hellebaard.jpg`.
      - [x] *(2026-11-13, gevonden bij de wachters)* **Moestuin midden in de straat voor de Dijkpoort** (de "zandkleurige
            platen" uit STATUS 12-11 = moestuinbedden met vlechtheg van huis 006290): hield de speler en de wacht tegen.
            `hattem_houses.py`: tuinen ook 2,8 m van elke straat-hartlijn (NWB) en 14 m van elke poort; 3 huizen verloren
            hun tuin (005832, 006290, 006479), opnieuw geïmporteerd. Speler loopt nu van de stad door de Dijkpoort.
      - [ ] Wachters doen nog niets zichtbaars bij het sluiten (duwen/hijsen); 's nachts binnenkomen met een
            reden/omkoping (dialoog, fase 6); wachters voor de andere vier poorten.
- [ ] Mass-menigte voor markt- en kerkpleinscènes (LOD naar Mass op afstand)
- [ ] Gezichtsanimatie/lip-sync-pipeline voor dialoog
- [ ] **MotionBricks (NVIDIA) uitproberen** voor extra/betere animaties
      *(2026-11-25, gebruiker heeft de code gedownload. Beoordeling `docs/research/MOTIONBRICKS.md`: bruikbaar (mocap-
      getraind, SOMA-skelet = zelfde als Kimodo, commercieel toegestaan; voorbeeldclips niet). GR00T WBC = robots, niet
      bruikbaar. Plan: (1) C:/ExoTools/motionbricks + model via git lfs, (2) motionbricks_make.py -> BVH -> Kimodo-keten,
      eerst zitten/opstaan, moe lopen (Injured Torso/Leg), stoppen/draaien; (3) later realtime via NNE/Fab-plugin.)*
      *(toegevoegd 2026-11-01, voorstel gebruiker; code staat in `Downloads/motionbricks-main`. Bevindingen: generatief
      model (~200M parameters, ~380 MB per ONNX-model) dat vanuit 4 recente poses + 1-4 doelposes 0,6-1,9 s beweging maakt
      (30 Hz); code Apache 2.0, modellen NVIDIA Open Model Agreement (commercieel toegestaan); de BVH-voorbeeldclips alleen
      voor evaluatie (niet in het spel). Geen Unreal-plugin: alleen een Python-runtime met TensorRT. GPU-tijd 1,3 ms (FP16)
      per generatie op een RTX 4090, op onze RTX 2070 SUPER naar schatting 3-5 ms: dat past niet naast ons budget van
      16,6 ms als het in het spel draait. Eigen skelet (SOMA, 30 gewrichten, Y-up) -> retargeten naar ons skelet.
      Plan: (1) **offline** gebruiken: met de editors overgangen en interacties maken die we missen (knielen in de kerk,
      over een hek stappen, zwaar dragen, zitten op een rand), als BVH exporteren, in Unreal retargeten (IK Retargeter)
      en toevoegen aan de Motion Matching-database of als montage; (2) pas daarna eventueel **in het spel** via Unreal NNE
      (ONNX) voor alleen de speler, eerst meten. Eerst nodig: `git clone` + `git lfs pull` (de ZIP-download bevat alleen
      LFS-verwijzingen, geen modellen) en Python/uv)*
      *(2026-11-01, besluit gebruiker: voor later, en alleen inzetten als het beter is dan de alternatieven (kant-en-klare
      mocap van Fab/ActorCore, eigen video-mocap met Move AI/Rokoko). Per ontbrekende beweging kiezen)*
- [ ] Reacties: NPC's merken de speler op, roddelen, reageren op misdaad en vreemd gedrag
- [ ] *(toegevoegd 2026-11-06, gebruiker)* **Zoveel mogelijk beroepen** van rond 1535 (ambachten, handel, landbouw,
      geestelijken, stadsbestuur, wacht, rondtrekkers), elk met eigen werkplek, gereedschap, kleding en dagritme
- [ ] *(toegevoegd 2026-11-06, gebruiker)* **Groepsgedrag van mensen** (onderzoek door een agent): hoe mensen buiten
      rondlopen waar anderen zijn, groepjes die praten, uitwijken, blijven staan als er iets gebeurt, kinderen die
      spelen, nieuwsgierigheid -> ontwerp voor NPC-gedrag
- [ ] *(toegevoegd 2026-11-06, gebruiker)* **NPC's leren en onthouden:** gedrag past zich aan naarmate het spel langer
      loopt (gewoontes, relaties, wat ze van de speler weten) en dat wordt opgeslagen in de save
- [ ] *(toegevoegd 2026-11-06, gebruiker)* **Dieren:** vee (koeien, schapen, varkens, kippen, paarden), honden en
      katten in de stad, vogels, wild in bos en uiterwaard
- [ ] **Smidse betreedbaar:** de werkplaats is open maar heeft nu één dichte collision-doos; bij de betreedbare huizen
      krijgt de smidse collision per muur zodat je de werkplaats in kunt lopen *(toegevoegd 2026-11-01, gemeld door de gebruiker)*
- [ ] **Huizen betreedbaar (1535):** de meeste huizen in Hattem kun je binnenlopen (echte deur, binnenmuren,
      verdiepingen, trap/ladder naar de zolder). De inrichting wordt pas gegenereerd als de speler in de buurt komt
      of naar binnen gaat, en weer opgeruimd als hij weggaat (rekenkracht sparen), met een vaste uitkomst per huis
      (zelfde huis = zelfde inrichting, en wat de speler verplaatst blijft bewaard via het save-systeem).
      Inrichting volgens beroep en stand van de bewoners (haard, bedstee, kist, tafel, gereedschap)
      's Avonds natuurlijk licht van binnenuit door de ramen (haardvuur, kaars, olielamp per bewoner) *(gebruiker 2026-11-06)*
      *(toegevoegd 2026-10-31, wens gebruiker; afhankelijk van de NPC-archetypes en de rekwisieten)*
- [ ] **Gilden, werkplaatsen en markten (1535):** winkels/werkplaatsen aan de straat zoals toen (luiken die
      opengaan als toonbank, werkplaats achter de voorkamer, uithangtekens), gildebepalingen (wie wat mag maken en
      verkopen), marktdagen op de Markt met kramen, waag, keurmeesters en marktrecht; kopen, verkopen en afdingen
      met munten van die tijd (stuivers, Gelderse guldens)
      *(toegevoegd 2026-10-31, wens gebruiker; eerst onderzoek: gilden en markten in Hattem/Zwolle rond 1535)*
      - [x] *(toegevoegd 2026-11-21, gebruiker: "kan je ook zoeken welke huizen in 1500 ook al als winkels dienden?")*
            **Onderzoek winkels en werkplaatsen in Hattem rond 1500-1535** (ew-designer): welke panden/straten (Markt,
            Kerkstraat, Hoenwaardsestraat, Dijkstraat ...) dienden als winkel, werkplaats, brouwerij, herberg of
            pakhuis; bronnen (stadsrekeningen, monumentenregister, Hattemse geschiedschrijving) of anders het patroon in
            vergelijkbare Gelderse/Overijsselse stadjes. Resultaat `docs/research/WINKELS_1535.md` met een voorstel per
            huis-ID uit blockout.json (`role` + soort winkel), zodat hattem_houses.py ze later een winkelpui (toonbankluik,
            uithangteken) kan geven.
            *2026-11-21 klaar (agent, `docs/research/WINKELS_1535.md`): voor geen enkel Hattems huis is een winkel rond 1500
            met een bron aan te wijzen (stadsrekeningen 1460-1487 noemen beroepen en drinkhuizen zonder adres). Wel zeker:
            ~700 inwoners in 1526 (Roessingh), markt met vischbank, waag zonder gebouw, vleeshuis, wijnhuis, bierimport;
            beroepen bij naam (bakkers, smeden, kuipers, schoenmaker, zadelmaker ...); alleen schuttersgilden bekend.
            Voorstel: 45 van de 257 huizen een rol (7 winkels, 3 bakkers, 2 slagers, 3 brouwerijen, 5 herbergen/tapperijen,
            wijnhuis, 16 werkplaatsen, 2 pakhuizen, 6 openbaar), per huis met zekerheid (✅/⚠️/❓). Huizen gekoppeld aan
            hun BAG-adres (221 van 257 direct).*
      - [ ] *(toegevoegd 2026-11-21, vervolg op het winkelonderzoek)* **Winkels en werkplaatsen in het spel:** rollen uit
            WINKELS_1535.md §3 in blockout.json, hattem_houses.py een winkelpui per rol (onderluik als toonbank, bovenluik,
            luifel met waren, uithangteken per beroep, kelderingang), NPC-routines erbij. Eerst de open vragen (§5) met de
            gebruiker: aantal, vleeshuis, wijnhuis als raadsplek, leerlooierij binnen/buiten, echte herbergnamen.

### FASE 4 — De Breuk  ·  *Mijlpaal M4: "De eerste scheur"*
Het technische hart van het spel.

- [ ] Data Layers `Era_1500` / `Era_2026` op dezelfde kaartcoördinaten
- [ ] `UEWEraSubsystem`: actief tijdperk, overgangen, streaming en budgetbewaking
- [ ] **Era Blend-materiaalfunctie**: per-pixel overvloeiing rond scheurpunten (MPC + SDF)
- [ ] Scheur-VFX (Niagara): vervorming, licht dat verkeerd valt, geluid dat uit de toekomst lekt
- [ ] **Scheur-vensters**: live blik in het andere tijdperk met strikt budget
- [ ] `UEWCausalitySubsystem` v1: gebeurtenis → gevolg-graaf, opslag, Data Layer- en PCG-sturing
- [ ] Eerste causaliteitsdemo: één keuze in 1500 verandert zichtbaar een plek in 2026
- [ ] Prestatiemeting tijdens overgangen (geen haperingen: PSO-precaching, streaming-budgetten)

### FASE 5 — De wereld van 2026  ·  *Mijlpaal M5: "Dezelfde plek, 500 jaar later"*
- [ ] Hetzelfde gebied in 2026: asfalt, stoepen, nieuwbouw, het dorp als oude kern, de kerk
      gerestaureerd, de molen afhankelijk van de causaliteit
- [ ] Moderne bouwkit + rekwisieten (lantaarnpalen, auto's, verkeersborden, fietsen, afval)
- [ ] Moderne belichting: natriumlampen/LED, lichtvervuiling, schermen
- [ ] Moderne NPC's + kleding, Mass-verkeer (auto's/fietsers)
- [ ] Perceptiesysteem v1: betekenis-laag voor moderne objecten
- [ ] **Huizen en winkels betreedbaar (2026):** net als in 1535 (inrichting pas genereren in de buurt, vaste
      uitkomst per pand), maar met een modern interieur: woningen, winkels en horeca in de binnenstad van Hattem en
      Zwolle, met werkende winkels (kassa, schappen, openingstijden)
      *(toegevoegd 2026-10-31, wens gebruiker; hergebruikt het systeem van fase 3)*

### FASE 6 — Gameplay  ·  *Mijlpaal M6: "Het spel is speelbaar"*
- [ ] **Fantasy-actiegevecht (GAS):** lichte en zware aanvallen, combo's, ontwijken, pareren,
      lock-on. Wapens met een historische basis (zwaard, dolk, hellebaard, haakbus) en een
      fantasy-twist. Zwaar en geloofwaardig in animatie, vloeiend in besturing
- [ ] **Magiesysteem:** spreukenscholen, mana/energie, combinaties van wapen + magie.
      Verbonden met de breuk (zie `WORLD.md`)
- [ ] *(toegevoegd door de gebruiker 2026-11-27; bijgesteld: **alleen Jeremy heeft krachten/magie**)* **Magie en de
      school** (eerst een ontwerpdocument
      `docs/design/MAGIE_SCHOOL.md`, dan bouwen; past op het fundament van 1535: *alles wat niet magisch is, voelt echt*):
      - [ ] **Ontwerp:** Jeremy's krachten (magie + bovenmenselijk: bijv. kracht/snelheid, elementen, licht/schaduw, zien
            door de breuk), waarom alleen hij ze heeft (de breuk ❓), hoe hij ze leert beheersen (oefenen, boeken, de
            lessen geven kennis en discipline, niet de kracht zelf), kosten (energie, vermoeidheid, risico) en wat de
            wereld ervan vindt (Getuigensysteem: ketterij-gevaar in 1535, wonder of truc in 2026). Fase 6 "Magiesysteem:
            spreukenscholen" en "vijanden/AI met magie-tegenmaatregelen" hierop aanpassen: vijanden hebben geen magie
            (wel wezens uit de breuk ❓).
      - [ ] **De school:** ❓ welke soort (voorstel: de Latijnse school van Hattem - Latijn, rekenen, natuurkennis,
            alchemie en oude boeken - waar Jeremy de kennis opdoet om zijn krachten te begrijpen; of een geheim genootschap
            van geleerden die de breuk bestuderen), met lokalen, bibliotheek, oefenplaats en slaapzaal; als bouwset.
      - [ ] **Docenten:** 3-5 vaste NPC's (elk een vak), gewone mensen; met dagritme (lessen, eten, studeren), eigen stem
            en karakter (gevoelens/zinnenbank); hoe ze reageren als ze Jeremy's krachten zien (getuigen!), rol in quests.
      - [ ] **Leerlingen:** 10-20 NPC's van verschillende leeftijden en standen, met roosters (les, pauze, ruzie/
            vriendschap), relaties met Jeremy; zij kunnen niet toveren (geheimhouden of laten zien = keuze met gevolgen).
      - [ ] **Lessen als gameplay:** een les = korte opdracht (kennis, toets); de kennis ontgrendelt of versterkt een
            kracht (bijv. sterrenkunde -> licht, alchemie -> vuur) ❓.
      - [ ] **Eerste spreuk speelbaar** (prototype op L_Proving_Flat): animatie, VFX (Niagara), effect, energie, en de
            reactie van NPC's die het zien.
- [ ] *(toegevoegd 2026-11-30, ideeën gebruiker)* **Gedachtenkracht en tijd terugdraaien** (ontwerpvoorstel:
      `docs/design/KRACHTEN_EN_REGIO.md`; eigen invulling, geen kopie van bestaande personages, voorwerpen of levels):
      - [ ] **Gedachtenkracht:** luisteren, influisteren, duwen/trekken en **NPC's overnemen tot 10 m**. Eerst een
            proef op L_Proving_Flat met één NPC; daarna wilskracht, energie en gevolgen via het Getuigensysteem
      - [ ] **Tijd terugdraaien** (tot 30 s, gebruiker 2026-12-02; was ~8 s) met een eigen voorwerp (voorstel: breukastrolabium ❓, geen tijddolk). Proef:
            speler -> voorwerpen -> één NPC -> samen met overnemen; CPU/geheugen meten; causaliteit blijft vastliggen
- [ ] **Getuigensysteem v1:** waarnemen → herinnering → reactie per tijdperk → verspreiding van
      nieuws → reputatie (1535: per stad; 2026: "online bekendheid")
- [ ] **Vaardighedenboom** per discipline (wapens, magie, reizen/overleven, kennis)
- [ ] Vijanden: mensen (soldaten, rovers, inquisiteurs) + bovennatuurlijke wezens uit de breuk
- [ ] Gevechts-AI (StateTree): flankeren, terugtrekken, overgave, moraal, magie-tegenmaatregelen
- [ ] Gevechts-VFX (Niagara): magie, impact, scheur-energie
- [ ] Questsysteem (data-gedreven, gekoppeld aan causaliteit)
- [ ] *(toegevoegd 2026-11-06, gebruiker)* **Gildehuizen/-kroegen met een questbord:** een muur met opdrachten waaruit
      je kiest; daar ook NPC's ronselen en met een eigen groep (team) op pad gaan en die aanvoeren
- [ ] Dialoogsysteem met keuzes, reputatie en perceptie-varianten
- [ ] Progressie: vaardigheden (GAS) + **kennis** (perceptie) + reputatie per tijdperk
- [ ] Overleving-light: honger, kou, rust; geen grind, wel betekenis
- [ ] Ambachten/handel passend bij de tijd

### FASE 7 — Verticale slice  ·  *Mijlpaal M7: "30–60 minuten AAA"*
- [ ] Openingsscène: het normale leven in 1500 → het eerste teken van de breuk
- [ ] Eerste bezoek aan 2026 (schok, verwarring, perceptiesysteem in actie)
- [ ] Eén causaliteitsboog met minstens twee uitkomsten
- [ ] Cinematics (Sequencer), cameravoering, muziek
- [ ] Afgerond tot polish-niveau, inclusief menu's, opslaan, instellingen
- [ ] Externe speltest + feedbackronde

### FASE 8 — Audio  *(loopt parallel vanaf fase 2)*
- [ ] MetaSounds-omgevingen: 1500 (wind, vee, klokken, smidse) en 2026 (verkeer, sirenes,
      luchtvaart)
- [ ] Geluid dat "lekt" door scheuren
- [ ] Voetstappen per ondergrond, kleding-foley, wapens
- [ ] Muziek: renaissance-instrumentatie (luit, schalmei, koorzang) vs. modern/elektronisch, die in
      scheuren door elkaar loopt

### FASE 9 — UI/UX  *(loopt parallel vanaf fase 1)*
- [ ] Minimalistische, diegetische UI (kaart als perkament, dagboek in de hand)
- [ ] Perceptie-UI: beschrijvingen in de stem van de protagonist
- [ ] Instellingen inclusief grafische presets, afgestemd op de doel-PC
- [ ] Toegankelijkheid: ondertitels, toetsen herdefiniëren, kleurenblind-opties

### FASE 10 — Optimalisatie & polish  *(doorlopend, piek vóór M7 en release)*
- [ ] Wekelijkse prestatie-captures met vaste camera-routes (geautomatiseerd)
- [ ] Nanite/VSM-budgetten, Lumen-instellingen, texture streaming pool
- [ ] PSO-cache tegen shader-haperingen
- [ ] Geheugenaudits (Memory Insights), CPU-threading (Mass, async loading)
- [ ] Laadtijden, World Partition-streamingafstanden

### FASE 11 — Uitbreiding & release
- [ ] Meer gebieden (stad, kasteel, moderne stad) via dezelfde kits en PCG
- [ ] *(toegevoegd 2026-11-30, idee gebruiker; **optie B gekozen 2026-11-30**)* **Het karavaanland** (werknaam): eigen
      regio met Perzische architectuur, woestijn, kloven, rotsgraven en bandieten. Hattem blijft het begin,
      daarna reist Jeremy naar het oosten (optie B in `docs/design/KRACHTEN_EN_REGIO.md`)
      - [x] Gebruiker koos B; WORLD.md en DECISIONS.md aangepast (2026-11-30)
      - [x] *(2026-11-30, gebruiker; klaar, bronnen met [Z]/[F]/[S] nog nakijken vóór gebruik als feit)* **Onderzoek** naar `docs/research/karavaanland/`: alle dieren
            uit de Bijbel (moeten in het spel), wapens rond 1500, werk/economie/vermaak, huizen/rangen/kleding. Hoeft
            niet allemaal exact te kloppen (fantasy)
      - [x] *(2026-11-30, gebruiker; klaar: 24 hoofd- en 20 zijquests, 19 gevechten, 147 scènes, 4 eindes; open keuzes in
            ORIGINALITEIT_EN_OPEN_VRAGEN.md §6)* **Verhaallijn met quests, gevechten en script** naar
            `docs/design/verhaal/`: origineel, films uit die omgeving alleen als inspiratie
      - [ ] *(2026-11-30, gebruiker)* **Vaste metgezel uit de streek** (**Talora**, met romantiek; `docs/design/METGEZEL.md`): opvallend
            mooi, eigen gezicht (geen kopie van een actrice), eigen doel en keuzes. Verhaal nu alvast met de schrijver; later
            3 gezichtsvarianten ter keuze, MetaHuman + kleding en metgezel-AI (eerst op L_Proving_Flat)
      - [ ] *(2026-11-30, gebruiker: MetaHuman-editor gebruiken, ook later voor NPC's en Jeremy; downloaden mag)*
            **MetaHuman Creator Core Data** installeren (gratis; de editor zelf is er al). De gebruiker zet het vinkje in de
            launcher (UE 5.8 > Opties). Daarna: `setup_player_metahuman.py` algemeen maken (naam als optie), drie
            gezichtsvarianten van Talora ter keuze, later Jeremy en NPC's. Kosten meten (een MetaHuman-speler kostte ~1,7 ms GPU)
            **2026-11-30:** Core Data staat; 3 Talora-gezichten (mix van presets) gemaakt en gefotografeerd. Nog: haar,
            wenkbrauwen en wimpers (grooms), kleding, keuze van de gebruiker, rig + build.
            Gebruiker koos **B, jeugdiger en vriendelijker** -> B4/B5 (meer Celeste/Aera) staan klaar, met lichtere ogen en
            krullend haar (Hair_L_AfroCurly, Eyebrows_M_SlightArch). Gebruiker kiest B4 of B5; daarna rig + build.
            **Open:** haar/wenkbrauwen worden in de editoropname soms niet getekend. Nagekeken: grooms, bindingen en
            zichtbaarheid kloppen, r.HairStrands.* aan, ~4 GB VRAM vrij, 80 opwarmbeelden helpen niet. Oorzaak onbekend (2026-11-30:
            bij de eerste MetaHuman na een editorstart is het haar tot nu toe steeds te zien, bij latere meestal niet -> voor
            haarfoto's de editor eerst opnieuw starten);
            opnieuw bekijken na een verse editorstart en na de build in het spel.
            **Vervolg 2026-11-30:** in een verse editor was het haar van de eerste MetaHuman meteen te zien (één proef, de
            oorzaak blijft onbekend). AfroCurly is een strakke afro en past niet bij de sheet -> voorlopig weer MessyClumps.
            **Gebruiker koos B5.** Rig (alleen joints) + huidtexturen in 37 s via de Epic-dienst; gebouwd naar `.../Talora/Build`
            (73 assets, 103 MB, kwaliteit Medium). Gezicht goed, **haar kapot**
            (`docs/lookdev/talora_b5_build_haarfout.jpg`). Nog:
      - [x] **H** Haar van de build (2026-11-30): de build was **niet** kapot. (1) Het haar zat scheef doordat het
            portretscript de actor na het neerzetten draaide; (2) de grove vlakken waren het laagste detailniveau (LODSync koos
            LOD 2). Nu meteen gedraaid neerzetten + `forced_lod 0`: haar en wenkbrauwen goed. Ook gebouwd met `--quality high`
            (`Talora/Build_High`, 259 MB tegen 103 MB): losse haren en een veel mooiere haarlijn
            (`docs/lookdev/talora_b5_medium_boven_high_onder.jpg`).
      - [x] **H** Talora in het spel (2026-11-30): als extra uiterlijken `Talora` (Medium) en `TaloraHoog` toegevoegd met
            `setup_appearance_add.py` (bestaande uiterlijken en standaard ongewijzigd). Haar en wenkbrauwen goed in Hattem
            (`docs/lookdev/talora_in_hattem_v1.jpg`). Gezicht van dichtbij, 1440p, één meting per uiterlijk: Taro 45 fps
            (GPU 20,2 ms, VRAM-piek 7,1 GB), **Medium 55 fps (16,4 ms, 6,1 GB)**, **Hoog 48 fps (19,3 ms, 6,9 GB)**.
            VRAM is van de hele pc. Verslagen `docs/perf/2026-11-30_1815`, `_1819`, `_1823`. Advies: Medium tijdens het spelen,
            Hoog voor tussenfilmpjes; keuze gebruiker ❓. Beide builds blijven staan.
      - [x] **H** Talora **naast de speler** (2026-11-30): testcommando `ew.TestMetgezel <uiterlijk|weg> [opzij cm] [praat]`
            (tijdelijk, geen AI, niet in de savegame). Beeld goed (`docs/lookdev/talora_naast_speler_v1.jpg`). Gemeten, 1440p,
            beide personages op ~2 m: Taro alleen **50 fps**; + Medium **48** (neutraal) / **50** (praat + glimlach);
            + Hoog **45 / 47**. GPU-mediaan 18,4 / 19,1 / 18,6 / 20,2 / 19,5 ms; VRAM-piek hele pc 6,6 / 6,7 / 6,8 / 6,8 /
            6,8 GB. Elk één meting; dat praten "sneller" meet, laat zien dat ~2 fps verschil toeval kan zijn. Alles > 30 fps,
            maar VRAM ligt ook zonder Talora al boven het doel van ~6,5 GB. **Keuze gebruiker: Hoog als dat haalbaar is, anders Medium.** Wat fps
            betreft haalbaar; opnieuw meten met Jeremy Hoog + Talora Hoog (VRAM). Verslagen `_1919`, `_1922`, `_1925`, `_1929`, `_1932`.
      - [ ] **M** VRAM omlaag (al te hoog zonder metgezel): uitzoeken wat het meest gebruikt (texturen, haar/kleding van Taro).
            **Uitgezocht 2026-12-01** (`rhi.DumpResourceMemory 70 all` + `Tools/Scripts/analyze_rhi_memory.py`, poort, Taro +
            TaloraTest, 1440p): ~1,5 GB van de piek is Windows en andere programma's. Door Unreal bijgehouden 3,8 GB: Nanite
            566, afstandsvelden 447, MetaHumans 425, Lumen 401, schaduwen (VSM) 345, virtuele texturen 324, haar 273,
            landschapstexturen 246, beeld/TSR 212 MB (de rest: tijdelijk geheugen/stuurprogramma, niet uitgesplitst).
            **Stap 1:** Nanite-voorraad 512 -> 384 MB (`DefaultEngine.ini`): de voorraad zelf 128 MB kleiner, beelden gelijk
            (`docs/lookdev/nanite_voorraad_512_384.jpg`), geen Nanite-waarschuwing. Piek met TaloraTest 6,94 -> 6,62 GB
            (losse runs: meer dan 128 MB is ruis). `landlat_4096` (85 MB) bewust ongecomprimeerd laten (straatgoot).
            **Stap 2 (2026-12-01): 256 MB.** Live (geen vast tempo) met rennen op de Markt en bij de poort en camerasprongen,
            CSV `NaniteStreamingDetail`: voor het beeld hooguit 106-108 MB nodig; 512/384/256 MB geeft 55,4/55,5/55,7 fps
            en 6/7/6 beelden boven 50 ms; beelden gelijk (`docs/lookdev/nanite_voorraad_512_256.jpg`). **Correctie:** het
            geheugen van alleen het spel (CSV `GPUMem/LocalUsedMB`, gemiddeld over beeld 3000-4500) daalt minder dan de
            voorraad: route 4972/4924/4846 MB, met TaloraTest 5115 -> 5034 MB (512 -> 256), dus ~80-125 MB; oorzaak van het
            verschil onbekend, steeds een meting. Piek hele pc met TaloraTest 6,62 GB (bij 384 ook), 46 fps
            (`docs/perf/2026-12-01_0030_*`). Bij een nieuw gebied opnieuw meten. Gebruik voortaan `GPUMem/LocalUsedMB`.
            **Haar en MetaHumans bekeken (2026-12-01, log met 384 MB):** direct bij Talora's build hoort ~17 MB (gedeelde
            onderdelen, virtuele texturen en haarbuffers staan apart); gedeelde kledingmaterialen (o.a. moderne trui/jeans)
            ~69 MB: opnieuw meten als de 1535-kleding er is (die kost zelf ook geheugen); haarbuffers samen 210 MB: niet
            dunner maken voor 0,1 GB. Nu niet verder verkleinen.
            **Nog:** ~0,1 GB tot 6,5 (hele pc); haar/MetaHuman-texturen (o.a.
            `T_head_wm_msk_Array` 40 MB) en Jeremy Hoog + Talora Hoog samen.
      - [ ] **H** Talora verder testen. **Gedaan 2026-11-30 (Medium, `docs/lookdev/talora_bewegen_praten_v1.jpg`):** haar
            blijft bij het rennen goed zitten (4 foto's, geen filmpje), handen in rust natuurlijk (FK 0/0), beeld op 8 m
            goed. **Filmpje Medium (2026-11-30):** rennen,
            omdraaien en stoppen goed, haar zwaait mee en blijft zitten (`docs/lookdev/talora_film_rennen.jpg`); huid komt
            soms door de mouw en korte broek van de **tijdelijke** kleding (bij haar echte kleding: huid eronder verbergen
            en in beweging testen). **Nog:** 15 m (stond deels achter de muur), handen bij gebaren en
            vasthouden, en hetzelfde met Hoog. Ook meten **als metgezel naast de speler** (twee MetaHumans dichtbij): deze meting verving alleen de speler.
      - [x] **H** Praten (opgelost, zie het volgende punt): de mond bewoog bij Talora **niet zichtbaar** (`ew.Praat`, 1 foto ervoor, 3 tijdens; het log
            meldt wel "praat"). **Oorzaak gevonden 2026-11-30:** Taro/Ada hebben 822/821 morphs, Talora Medium en Hoog 0. Met een rig met
            blendshapes heeft de bewerkversie er 858, maar de opnieuw gebouwde Medium nog steeds 0: gezicht Medium = bron-LOD 3
            (4.067 punten), Hoog = bron-LOD 1 (19.285, nog de build van de oude rig), en `Talk` gebruikt morphs van
            `head_lod0`. Een andere rig helpt dus niet.
      - [x] **H** **Mond via RigLogic (2026-11-30):** `UEWFaceAnimInstance` (C++) kopieert net als ABP_Face de pose van het
            lichaam en zet `CTRL_expressions_jawOpen` + `mouthLowerLipDepressL/R` als curves vóór de nabewerking. Alleen
            voor gezichten zonder de morph, met ABP_Face en aan een lichaam; anders morphs (Taro en andere Epic-MetaHumans)
            of een waarschuwing. In het spel bekeken met `ew.TalkMouthHold 0/1`: Medium en Hoog openen de mond duidelijk,
            hoofd blijft vast, Taro werkt als eerst (`docs/lookdev/talora_mond_riglogic.jpg`).
      - [ ] **M** Mond vervolg: ~~filmpje van gewoon praten~~ (2026-11-30: ritme en sterkte zien er geloofwaardig uit, waarden
            blijven; `docs/lookdev/talora_film_gezicht.jpg`). Nog: NPC's nakijken (Ada als speler
            gebruikt volgens het log nog morphs; op één foto is de beweging klein),
            praten op afstand (NPC-detail 1+ zet de nabewerking uit: dan staat een RigLogic-mond stil).
            **Fps gemeten 2026-11-30** (Talora Medium dichtbij, 1440p, elk één meting): eerste build 55 fps (GPU-mediaan
            16,4 ms), nieuwe build + code neutraal 54 (16,6 ms), praten + glimlach 53 (17,1 ms); VRAM-piek hele pc 6,1 / 6,3 / 6,3 GB.
            Kleine verschillen die ook toeval kunnen zijn (`docs/perf/2026-11-30_1819`, `_1907`, `_1910`).
      - [x] **M** Glimlach (2026-11-30): `UEWAppearanceComponent::SetSmile(0..1)`, test `ew.Glimlach [0..1]`. Mondhoeken, wangen
            en ogen; links is geprogrammeerd om iets voor te lopen (sheet); werkt samen met praten en gaat terug naar
            neutraal. Bij wisselen van uiterlijk stoppen praten en glimlach. In het spel bekeken: Medium en Hoog goed
            (`docs/lookdev/talora_glimlach_v1.jpg`). Ada heeft geen RigLogic-route: `SetSmile` geeft daar netjes false.
      - [ ] **M** Gezichtsuitdrukkingen vervolg: ~~overgang van de glimlach als filmpje~~ (2026-11-30: vloeiend, één kant begint zichtbaar
            eerder). ~~**H: knipperen**~~ (2026-11-30: in `UEWFaceAnimInstance`, pauze 2,5-6 s, soms dubbel, uit met
            `ew.Knipperen 0`; filmpje van 12 s Medium: 3 knippers met 4,0 en 3,7 s ertussen, ogen helemaal dicht, ook met
            glimlach; `docs/lookdev/talora_knipperen.jpg`). Nog: dubbele knipper, Hoog en op afstand bekijken. Taro/Ada gaan
            niet via deze klasse. Daarna boos, bang, verdrietig en verrast; daarna koppelen aan de gevoelens en gesprekken (eerst Talora).
      - [ ] **Gezicht dichter bij de close-up (bezig).** 2026-11-30: gezichtspunten van de sheet (`face_landmarks.py`, lokaal) +
            3D-punten van 10 presets op één vast model (`face_points3d.py`) -> `face_fit.py` zoekt de mix. Controle met B5:
            0,02 mm. Afwijking van voren 2,8 % (B5) -> 2,3 % van de oogafstand: een kleine, zichtbare stap (zachtere onderkant).
            Gemaakt naast B5: B7 en B8 (basis Vivian: huid oogt ouder) en **B9** (vorm van B7, basis Jelena: rustigere
            huid; advies). `docs/lookdev/talora_gezicht_sheet_v3.jpg`. Huid nog niet eerlijk te vergelijken: alleen B5 heeft
            hoge-resolutietexturen. **Gebruiker koos B9 (2026-11-30)**; B5 blijft in het spel tot B9 af is. Nu gericht bijwerken
            (ogen, wenkbrauwen, kaak) met `translate_face_landmarks`; een portret zegt niets over de diepte.
      - [ ] **Talora B10 (2026-11-30)** = B9 + verplaatste 3D-punten (`face_sculpt.py`, hooguit 4 mm): afwijking 2,1 -> 1,0 % van
            de oogafstand; duidelijk dichter bij de sheet (`docs/lookdev/talora_b10_sheet.jpg`). Doelpunten eerst
            symmetrisch gemaakt (hoofd op de sheet iets gedraaid) en mond/onderste oogleden licht gewogen (glimlach).
            **B11** = kopie van B10 met strakkere wenkbrauwen (`Eyebrows_L_Shaded`, `docs/lookdev/talora_b11_sheet.jpg`).
            Ze ogen in de portretten nog lichtbruin, ook met melanine 0,97; helderheid 0,1 gaf geen zichtbaar verschil
            (weer op 0,5). **Oorzaak gevonden:** de kleur komt goed in het materiaal, maar de haartjes zijn te dun (0,01).
            Met 0,02 zijn ze donker en vol (`docs/lookdev/talora_wenkbrauwdikte.jpg`; `groom_width_preview.py`, tijdelijk).
            **In het spel (B11T = gerigde kopie van B11, build Hoog in `Talora/Build_B11T`, uiterlijk `TaloraTest`):** ze lijkt
            veel meer op de sheet dan in de editor; gekozen dikte **0,016** (`docs/lookdev/talora_b11_in_spel.jpg`).
            Code: `FEWAppearance::EyebrowWidth` (0 = niets doen) en `ew.WenkbrauwDikte` (test). 0,016 staat nu vast
            bij `TaloraTest` (`setup_appearance_add.py --brow`). Glimlach en pratende mond werken
            (`docs/lookdev/talora_b11_gezicht_spel.jpg`). Naast Taro, pratend: **47 fps**, VRAM-piek 6,9 GB (hele pc);
            B5 Hoog zelfde opstelling: 48 fps, 6,9 GB (verschil = ruis). fps boven 30, VRAM boven het doel van ~6,5 GB.
            Rennen, omdraaien, handen (0/0, zoals B5)
            en knipperen zijn goed (`docs/lookdev/talora_b11_bewegen.jpg`). **Nog:** lopen en handen van dichtbij,
            Medium (cards ❓), NPC's (cards), VRAM omlaag, korrelige schaduwrand op kleding van schaduw naar zon
            (verfijnen); ook Jeremy.
            **Kaak en huid vergeleken met de sheet in het spel (2026-11-30, `docs/lookdev/talora_b11_sheet_zon_schaduw.jpg`):**
            huid blijft zo (in de zon warm goudbruin; alleen in de schaduw te donker = belichting). Kaak iets voller, klein
            verschil, niet aangepast (camera dichtbij vertekent). **Gebruiker akkoord (2026-12-01): B11 vervangt B5, kaak is goed**
            (B5-bestanden bewaren). **Gedaan:** `Talora` en `TaloraHoog` gebruiken nu allebei B11T (Hoog);
            `Talora` in het spel bekeken. Een Medium-build van B11 is er nog niet.
      - [x] **Gezichten in de schaduw te donker** (2026-11-30; gezien bij `TaloraTest` aan de Dijkpoort, 10 en 13 uur): eerst bij
            Taro en een NPC nakijken; dan belichting (bijv. indirect licht of zacht invullicht bij close-ups ❓, fps meten),
            niet de huid lichter maken. **Klaar (2026-12-01):** Taro en Ada hadden het ook (zonnige achtergrond). Local
            exposure van de schaduwdelen overdag 0,7 -> 0,5 (`ew.LocalExposureShadowDag`), 's nachts 0,7 gebleven;
            `docs/lookdev/gezichten_schaduw_ab.jpg`. 0,35 werd vlak. Binnen vrijwel gelijk (104 -> 105). 's Nachts in een
            run: dagwaarde 0,5/0,7 geeft 23,48/23,50 (controle nachtwaarde 0,5: 33,9). Geen extra lamp. Ook
            bekeken (`docs/lookdev/gezichten_schemering_regen_ab.jpg`): schemering (zon -1,9 graden) geen verschil, regen het
            gezicht iets beter en nog vrij donker (somber). NPC's (kaasboer, bakker): geen vreemde randen gezien, maar ze
            bewogen tussen de beelden, dus geen eerlijke A/B. Geen aparte fps-meting van deze instelling.
      - [ ] **S** *(2026-12-01)* Bomen aan de overkant van de Dijkpoort soms veel lichter om 23 uur (een keer gezien, kort na
            `ew.Time 13` -> `23`; niet door de dagwaarde hierboven): nakijken of het bij een gewone nacht ook gebeurt.
      - [ ] Talora-vervolg (tekst van vóór B11T): rig, huidtexturen en bouwen in Hoog (B5 blijft tot dan).
      - [ ] Eigen lange krullen (Blender-groom) en kleding van de sheet.
      - [ ] **Jeremy J2 (2026-11-30; gebruiker: "lijkt redelijk op mij", eerste versie, zijfoto's mogen):** begint met Victor 0,6 + Orlando 0,4 (zonder
            Kelvin), daarna de 3D-punten verplaatst (`face_map.py` + `face_sculpt.py`): afwijking van voren 2,9 -> 1,0 % van de
            oogafstand, hooguit 3,5 mm verplaatst. Gezicht natuurlijk, SlickBack-haar en stoppels te zien. ~~Haar donkerder~~ (2026-11-30: bijna
            zwart met `setup_metahuman_haircolor.py`, waarden teruggelezen en op de foto gezien). **J3 (2026-11-30)** = kopie van J2 met
            voorzichtig bijgewerkt profiel (`face_depth.py`, alleen voor/achter, 60 % van het gemeten verschil; vooraanzicht
            hooguit 0,3 mm mee); gebruiker:
            "lijkt nog niet echt". **J4** = kopie van J3 met ander kapsel, vollere wenkbrauwen, zachtere stoppels en lichtere
            huid: beter, nog niet goed. **J5** = kopie van J4 met verbeterde lippen,
            mondhoeken en wenkbrauwrand (`face_depth.py` met [x, y, z]) en `Hair_S_Messy`: duidelijk beter bij hetzelfde
            licht. Kaakbreedte klopte al bijna. **J6** = kopie van J5
            met `Hair_S_Casual` en lichtere huid: weer beter. Haardikte 0,02 maakt ook zijn wenkbrauwen donkerder (alleen
            in de preview). **J7** = kopie van J6 met nettere
            wenkbrauwen (`Eyebrows_M_Thick`, maar ronder; `M_Dense` was te zwaar): **gebruiker koos J7 (2026-12-01) en vindt hem genoeg lijken:
            riggen mag.** **J7T** (kopie) is gerigd en in Hoog gebouwd (`Jeremy/Build_J7T`) en is uiterlijk `JeremyTest`
            (wenkbrauwdikte 0,016; Taro blijft standaard). In het spel stilstaand bekeken, 10 uur: gezicht, glimlach,
            pratende mond en lichaam goed. Rennen, omdraaien, lopen, knipperen en nacht: goed op losse
            foto's. 1440p, stilstaand en pratend aan de Dijkpoort (een meting per uiterlijk): **Jeremy 51 fps, piek 6476 MiB**;
            Taro 45 fps, 7039 MiB; Talora B11 46 fps, 6777 MiB (VRAM van de hele pc). Achterhoofd oogt in de schaduw
            bruiner dan de rest (verfijnen). **Nog testen:** handen van dichtbij, film van de bewegingen, samen met
            Talora (fps en VRAM). **Standaard sinds 2026-12-01 (keuze gebruiker):**
            `setup_default_appearance.py --set JeremyTest`. `BP_EW_NPC` (kind van de speler) houdt 0 = Taro; na een
            herstart zijn alle 38 NPC's gelijk (25 Taro, 13 Ada) en in het spel is alleen de speler Jeremy. **Eerst oplossen:**
            in de zon schijnt van achteren zijn hoofdhuid door zijn haar (gewone spelcamera, Hattem 13 uur; Taro niet). Test
            met `ew.HaarDikte` (tijdelijk): 0,03 cm dekt bijna alles maar is nog vlekkerig, 0,05 is grover, met haarkaarten
            was hij in deze test helemaal kaal (oorzaak onbekend; ook van belang als dit haar voor NPC's wordt gebruikt).
            **Grotendeels opgelost (2026-12-01): 0,03 staat vast bij Jeremy** (`FEWAppearance::HairWidth`,
            `setup_appearance_add.py --hair`). Werkt zonder commando; hoofdhuid in de zon met de spelcamera bijna niet meer
            zichtbaar, haarlijn van voren goed, achterkant en gezicht 's nachts goed. Een meting per dikte (1440p): 0,01 49
            fps, 0,03 50 fps (VRAM-piek hele pc 6139 en 6478 MiB; losse metingen, oorzaak van het verschil onbekend). Nog:
            wat vlekkerige glans in de zon (schaduw overdag nu ook goed), en waarom hij met haarkaarten kaal is. **Nog:** passende kleding en schoenen (hij draagt een T-shirt en korte broek en heeft blote voeten). Later verfijnen:
            vlakke én nette wenkbrauwen, haarlijn bij de slapen (4 kapsels geprobeerd; waarschijnlijk eigen groom ❓),
            mond helemaal dicht; daarna oordeel gebruiker vóór de rig. Niet riggen zolang hij niet lijkt. Nog: neusvleugels (punten 67/45 onzeker, tellen weinig mee), neus/kin/kaak met de zijfoto's, huid.
            Niet riggen vóór akkoord. Dezelfde methode kan daarna bij Talora (B9) en NPC's.
      - [ ] **Jeremy, stand 2026-11-30 (bezig):** `face_fit.py` werkt voor elk personage (controle met J0: 0,01 mm). J0
            (Victor 0,6 + Orlando 0,4) is alleen de controle. **J1** (Kelvin 0,57 + Victor 0,30 + Orlando 0,12) past op de
            punten iets beter (3,4 -> 2,9 % van de oogafstand), maar **lijkt niet genoeg** (ogen, oogleden, neus): afgekeurd,
            niet riggen. Volgende stap: de punten zelf verplaatsen (`translate_face_landmarks`) naar de foto van voren
            en daarna de zijfoto's (neus, kin, kaak); oudere presets niet gebruiken (Jeremy is 23); kapsel
            Hair_S_SlickBack/SweptUp proberen. **Privacy:** foto's, gezichtspunten en portretten van de gebruiker niet in
            git/docs; foto's en punten ook niet in de projectmap (OneDrive). Ze bekijken gaat via Claude: eerst melden.
      - [ ] *(2026-11-30, gebruiker)* **Jeremy naar de foto's van de gebruiker** (`Downloads/Foto's gezicht jeremy`):
            gezichtspunten in de foto's zoeken (`TrackFaceLandmarksFromImage`) en de gezichtscoëfficiënten laten toewerken
            naar dezelfde punten op portretten van de MetaHuman; daarna haar (kort, donker, naar achteren), groengrijze ogen
      - [ ] *(2026-11-30, gevonden bij het onderzoek, in de code nagelezen)* **Economie geschikt maken voor twee regio's**, vóór
            de bouw: (a) voorraad per regio (nu `Economie.<goed>`, dus gedeeld in één save; oude saves moeten blijven
            werken); (b) munt en oogsttijd per regio (nu `DA_Item_Stuiver` en één vaste oogsttijd)
      - [x] *(2026-11-30, idem)* **Verkoper krijgt het geld van de speler** (2026-11-30): `BuyFor` geeft het betaalde bedrag aan
            de beurs van de verkoper (`UEWFeelingsComponent::ReceiveCoins`). In Hattem getest met `ew.Koop`: alle 7 kramers
            krijgen precies de prijs; te weinig geld -> niets; Kaasboer 8 bij opslaan, 10 na nog een koop, weer 8 na laden.
            Niet getest: brood van 2 stuivers (zelfde bedrag in de code), volle tas, gesloten kraam en uitverkocht brood.
      - [ ] Blokmodel van een klein gebied (~500 x 500 m ❓), aparte World Partition-kaart
- [ ] Hoofdverhaal uitschrijven tot het einde
- [ ] Packaging, installer, crash reporting
- [ ] Eventueel: Steam-pagina, trailer
- [ ] **Betaalde-tools-maand** (pas als het spel bijna af is; zie "Betaalde tools — regel" bovenaan sectie 4):
      één maand licenties nemen en in die maand alles uit de lijst hieronder afwerken. Lijst vooraf compleet
      maken, met per taak de bestanden/placeholders die vervangen moeten worden.
  - *(vul aan zodra een taak met een betaalde tool beter kan, bijv. stemmen/SFX via ElevenLabs)*
  - *(2026-11-30, gebruiker)* **Stemmen van het verhaal met AI**, zo menselijk mogelijk (147 scènes in
    `docs/design/verhaal/SCRIPT.md`), pas na de leesronde door kenners. Tot dan gratis/lokale placeholderstemmen.
  - Higgsfield (beeld-/videogeneratie; wens gebruiker 2026-11-11 bij Huizen v3): conceptbeelden van straten en
    huizen als lookdev-doel, en beelden voor de trailer. In sessie 19 niet gebruikt: geen koppeling/account in de
    sessie, en het is een betaalde dienst (regel hierboven).

---

## 5. Blender → Unreal pipeline (detail)

| Stap | Hulpmiddel | Resultaat |
|---|---|---|
| Modelleren | Blender 5.2 (handmatig of via Python) | `Art/Blender/<Era>/<Asset>.blend` |
| Validatie | `Tools/Blender/validate.py` | schaal, transform applied, n-gons, UV-overlap, texel density |
| Bakken | `Tools/Blender/bake.py` | `T_<Asset>_D/_N/_ORM` (4K bron → 2K/1K in Unreal) |
| Export | `Tools/Blender/export.py` (headless) | FBX/USD met `UCX_`-collision en sockets |
| Import | `Tools/Unreal/import_assets.py` | Nanite aan, juiste map, materiaalinstanties aangemaakt |
| Controle | Unreal Python-validator | naamgeving, texturegroottes, triangle-budgetten |

Regel: **elke asset is reproduceerbaar uit git** (bron `.blend` + script), nooit alleen een
geïmporteerde `.uasset`.

## 6. Kwaliteitsrichtlijnen "realisme"
- Echte afmetingen (deuren ~1,8–1,9 m in 1500, mensen gemiddeld kleiner dan nu).
- Geen perfecte rechte lijnen in 1500: verzakte balken, ongelijke stenen, handgemaakt.
- Slijtage waar handen, voeten en weer komen; vuil verzamelt zich onderaan muren.
- Kleuren: natuurlijke verfstoffen (wede, meekrap, wouw). Fel rood/paars = rijkdom.
- Elk materiaal wordt beoordeeld onder minstens 3 lichtsituaties (middag, schemer, kaarslicht).
- Referentiefoto's/bronnen bij elke grote asset in `docs/research/`.
- Zoek eerst op internet naar referentiefoto's ter inspiratie voor Blender en focus op details (gebruiker, 2026-11-04).
- **Procedurele modellen in Blender (gebruiker, 2026-11-04):** echte maten (in Blender 1 BU = 1 m, de export zet om naar cm);
  kleine afschuiningen (Bevel, 2-3 segmenten) + Weighted Normal op harde randen; PBR via Principled BSDF (kleur, ruwheid,
  normal, metallic, AO, hoogte) met variatie/slijtage in ruwheid en kleur, nooit egaal; Subdivision/Displacement als
  modifier in plaats van vast toegepast. Headless Blender (`blender -b -P`) voor generators, batches en exports; een
  live Blender-MCP voor interactief bijstellen van vormen, shaders en licht met directe visuele controle.

## 7. Prestatiebudgetten per scène (startwaarden, worden bijgesteld na metingen)
| Post | Budget (1440p, DLSS Q) |
|---|---|
| GPU frametijd | ≤ 16,6 ms |
| Lumen (GI + reflecties) | ≤ 4 ms |
| Virtual Shadow Maps | ≤ 2,5 ms |
| Nanite basepass | ≤ 3 ms |
| Post/VFX/translucency | ≤ 2 ms |
| Scheur-venster (actief) | ≤ 1,5 ms |
| VRAM totaal | ≤ 6,5 GB |
| Game-thread CPU | ≤ 10 ms |

## 8. Gebruik van bestaande code (GitHub)
We bouwen niet alles zelf. Te onderzoeken bronnen (licentie altijd controleren vóór gebruik):
- Epic's eigen voorbeeldprojecten: Lyra (GAS-architectuur), Game Animation Sample (Motion Matching),
  City Sample (Mass-menigtes en -verkeer), Electric Dreams (PCG)
- Community-plugins voor dialoog/quests, save-systemen en Blender→Unreal-tools
- Elke externe code wordt genoteerd in `docs/DECISIONS.md` met bron en licentie.

## 9. Werkwijze per sessie
1. Lees `CLAUDE.md` → `docs/STATUS.md` → laatste entries van `docs/SESSION_LOG.md` → `git log`.
2. Pak de eerstvolgende taak uit `STATUS.md`.
3. Werk in kleine stappen; commit na elk werkend stuk.
4. Sluit af door `STATUS.md` en `SESSION_LOG.md` bij te werken en te committen.

## 10. Risico's
| Risico | Aanpak |
|---|---|
| Te grote scope | Verticale slice eerst; nieuwe ideeën naar een backlog |
| 16 GB RAM met editor + Blender | Blender headless gebruiken; upgrade naar 32 GB adviseren |
| 8 GB VRAM | Strenge texture-budgetten, streaming pool, DLSS |
| Shader-haperingen | PSO-precaching vanaf fase 4 |
| Contextverlies | Git-geheugen (dit systeem); commit vaak |
| Realisme dat "bijna goed" is (uncanny) | MetaHuman + scan-data, en veel tijd steken in kleding en licht |

## 11. Backlog (ideeën voor later)
- *(2026-11-20, gebruiker: "ook voor later om meer diversiteit bij huizen aan spullen en materialen")* **Huizen: meer
  diversiteit** in spullen rond de huizen (set dressing) en in materialen (meer gevelmaterialen, kleuren, verwering).
- Paarden en karren
- *(2026-11-20, NPC-routines open ruimtes)* **Werkanimaties:** schieten met kruisboog/handboog (schutters), zagen,
  wieden/schoffelen, mortel mengen; **varkens en kippen** als dieren in het varkenshof en de kippenren.
- Boekdrukkunst als kennisbron (pamfletten verspreiden invloed)
- Meerdere scheuren met eigen "tijdsklimaat"
- Een NPC uit 2026 die de omgekeerde reis maakt

*Toegevoegd door Claude (2026-10-31), ideeën die voortbouwen op het speler-werk van fase 1:*
- **Zware voorwerpen dragen:** met twee handen tillen en dragen (langzamer lopen, geen sprinten, niet klimmen),
  neerzetten met dezelfde hurk-overgang. Past bij het inventaris-gewicht.
- **Neerleggen/werpen** vanuit de inventaris, met de oppak-animatie achterstevoren.
- **Zitten op de grond en op randen** (benen over een muur of kade aan de IJssel laten hangen), andere zithoogtes.
- **Vrij klimmen over ruwe muren** (stadsmuur, vakwerk) met handgrepen die per materiaal worden gevonden.
- **Van bovenaf een ladder op** en een losse ladder (zonder muur) met een eigen afstap-animatie.
- **Op één knie** voor voorwerpen die plat op de vloer liggen (mes, munt), in plaats van hurken en ver reiken.
- **Leunen en wachten:** tegen een muur of hek leunen als de speler een tijd stilstaat (idle-gedrag).
- **Kou zichtbaar maken:** adem-wolkjes en rillen bij lage temperatuur, gekoppeld aan het Kou-attribuut.
- **Natte en vuile kleding** na regen, modder of water (materiaalparameters per kledingstuk).
- **Voorwerp bekijken:** opgepakte voorwerpen in de hand draaien en bekijken (de 16e-eeuwse blik op 2026-voorwerpen,
  sluit aan op het Perceptiesysteem).
- **Testcommando's uitbreiden tot automatische tests:** `ew.TestInteract`/`ew.TestClimb` meten nu al
  hand-afstand, voethoogte en clippen; die metingen kunnen als regressietest bij elke build draaien.

## 12. Beslissingen
**Besloten (2026-10-30):** titel **Exoworld** · Zwolle + Hattem, 1535 ↔ 2026 · hoofdpersoon
**Jeremy** (man, 23, reiziger uit de omgeving van Zwolle) · derde persoon · fantasy-gevecht ·
realistisch 1535 met magie, skills en fantasy-architectuur · **magie werkt ook in 2026**, en NPC's
reageren er per tijdperk anders op · private GitHub-repo.

**Besloten (gebruiker 2026-11-27):** magie en superkrachten horen in het spel. **Alleen de hoofdpersoon (Jeremy) heeft
bovenmenselijke krachten, waaronder magie**; niemand anders in de wereld. Er komt een **school met docenten en
leerlingen** (zie fase 6 "Magie en de school"); zij kunnen zelf niet toveren. De visieregel "geen held met
superkrachten" is "de enige met krachten, die hij moet leren beheersen" geworden.

**Nog open (geen haast):**
1. Jeremy's achtergrond: geboorteplek, familie, waarom hij reist.
2. Magiescholen: welke soorten magie (bijv. element, licht/schaduw, tijd)?
3. Oorsprong van de breuk: wat of wie veroorzaakte hem?
