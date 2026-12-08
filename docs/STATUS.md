# STATUS — waar staan we nu?

**Laatst bijgewerkt:** 2026-12-08
**Nu:** blok 1 (kerk) klaar op twee wachtpunten na (kerkkleding later met alle NPC's, V7; hints die het verhaal nodig
hebben, blok 4). **Bezig: blok 2, karavaanland** (2.1-2.4). Details en losse punten:
`docs/ROADMAP_DETAILS.md`. De regel "Huidige fase" hieronder hoort bij de oude indeling.
**Huidige fase:** FASE 2 — De wereld van 1500 (M1 bereikt 2026-10-31; kernpanden en rekwisieten v1 klaar) (zie `docs/ROADMAP.md`)

## Werklijst (afgesproken 2026-12-08) — één punt tegelijk
Regel: alleen het punt met **▶ NU** wordt gedaan. Wat onderweg opvalt, komt als nieuw punt op deze lijst of in de roadmap,
niet "even tussendoor". Een punt is af als het getest is, afgevinkt, gecommit en gepusht; dan schuift ▶ NU één punt op.

1. [x] Muren v18 punt 4: verwering *(klaar 2026-12-08, v18d: regensporen stonden sinds v07 ~3 m te hoog, nu goed; kroonwas, spatzone, rafelige pleisterplekken)* — (uitgespoelde voet en hoeken, regensporen onder de kroon, rafelige pleisterplekken)
2. [x] Muren v18 punt 5: kantelen in Rayen-vorm + figuur tegen de buitenmuur *(klaar 2026-12-08, v18e: 16 brede ronde kongere, hoge borstwering met schietgaten; `v18e_maat.jpg`)*
3. [x] Muren v18 restpunten v18c (ook de rechte hoek toren-muur cam 3) *(klaar 2026-12-08, v18f: plintkleur gelijk gemeten, keien in groepjes, schuine waterlijst muurplint, leemvulling toren-muur)*: torenplint = kleur muurplint, keien minder als stippen verdeeld
4. [x] Muren v18: oordeel regisseur (+ status, logboek) *(2026-12-08: niet af, 2× een 2; `OORDEEL_v18.md`; v19-lijst → punt 11)*
5. [x] Kerk-hint 1: versleten klokkentouw + zin koster *(2026-12-08: touw met knopen/rafels in de kerk, zin bij de koster; `kerk_hints/touw_b.jpg`)*
6. [x] Kerk-hint 4: zonnestreep naast pijler + zin koster *(2026-12-08: kraslijn bij de derde pijler, om 12:00 valt het licht ~30 cm ernaast; `kerk_hints/streep_e.jpg`)*
7. [ ] **▶ NU** Muren v19: verbeterlijst regisseur v18 (regensporen als brede banen in groepjes, keienvoet terug, kleine artefacten); toegevoegd 2026-12-08 na het oordeel; gebruiker 2026-12-08: direct na kerk-hint 4, regisseur met moodboard tot alle punten gehaald zijn
8. [ ] Paarden v19: open lijst (`docs/lookdev/paard_versies/README.md`)
9. [ ] Bewoners v15: open lijst (bewoners-README)
10. [ ] Badhuis: vormen zoals de serai (uitgesleten hoeken, reliëf op de muren; regisseur v17 M7 "hoek extra cam 1 mesrecht"). Toegevoegd 2026-12-08 tijdens punt 1
11. [ ] Muurhoogte: gemeten ~6,7 m (figuur, `v18e_maat.jpg`), moodboard M11 ~8 m. Hoger maken raakt muurpad, trap en poort; regisseur v18: ~8 m of moodboard aanpassen met een echte bron voor ~6,5 m. Toegevoegd 2026-12-08 tijdens punt 2

## Nieuw 2026-12-08 — muren v17 (oordeel) en v18 (bezig)
- **Muren v17** bij de regisseur: niet af, 3× een 2 / 9× een 1 / geen 0 (v16: 2× een 2). `docs/moodboards/muren/OORDEEL_v17.md`.
  Opgelost: lijn cam 5 was de hoektoren die langs het muurvlak scheerde (torens nu 0,9 m binnen de hoek, `--torens`);
  keien grijs-beige; regensporen smal en slingerend. Proef muur lichter via nieuwe kaarttag `EWExposureBias` (C++):
  werkt, maar de lichtstudie zakt (cam 06 schaduw R/B 0,88), dus niet gezet.
- **Muren v18** (bezig, `docs/lookdev/muren_versies/README.md`): v18b leem fijner met meer reliëf (korrel op 1 m), sterkere
  regensporen; v18c torenvoet met schuine waterlijst, keien dieper in de leem. Volgende: verwering voet/hoeken en pleisterplekken
  (punt 4), kantelen Rayen-vorm + figuur tegen de muur (punt 5), dan regisseur v18.
  Daarna (afspraak 2026-12-08): **kerk-hints 1 (klokkentouw) en 4 (zonnestreep)**, dan paarden v19. Hints 3/6 -> blok 4 (4.4),
  hint 5 + koppelen aan quests -> blok 5 (5.5).
- Dagvideo `Saved/Social/2026-12-08/exoworld_2026-12-08.mp4` (11,6 s, toren op de hoek + keien; zinnen wat snel, zin 1
  "forcing EOS": eerst luisteren).

## Nieuw 2026-12-07 (avond) — lichtstudie AF (v13)
- **Licht karavaanland af** bij de regisseur in v13: 9× een 2 van 11 (82 %, krap), **29 munten** (eerste munten,
  `werkwijze/winkel/MUNTEN.md`). Versies v06-v13 in `docs/lookdev/licht_versies/README.md`, oordelen `docs/moodboards/licht/`.
- Belangrijkste stappen: eigen binnenleem `MI_K_LeemBinnen` voor kamerwanden en -vloer; kaatslampen per vleugel, warmer en
  sneller zwakker bij lage zon (C++ `ew.KaatsWarmK`, `ew.KaatsExp` 0,8); hofvloer serai grauwer; rotsrug golvend (geen
  rechte horizonlijn), kloof zachter met uitlopende mond, rotsgraf mee en rug erachter dikker; landschapsmateriaal: bredere
  rotsgrens (zaagtand weg), zachte rotsfade aan de bergvoet (vlekken weg), detailcontrast 55 %. 91 fps.
- Open lijst licht staat in "Verfijnen" (`docs/ROADMAP_DETAILS.md`).
- **Volgende:** open lijsten muren v16, paarden v19, bewoners v15.

## Nieuw 2026-12-07 — lichtstudie v04 en v05
- **Licht karavaanland** (`docs/lookdev/licht_versies/README.md`): v04 regisseur 5× een 2 (v03 4×). Kaatslampen op de
  hofvloer volgen de zonkleur (C++, meetpunten op de echte vloer), kaarttags `EWSkyWarm` en `EWDaySaturation`, bergen
  blauwgrijs (Mie minder rood), diepblauwe lucht terug (stof lager), donkerder gesteente, luchtperspectief 3.
- **Bergvoet:** buiten het speelvierkant puinwaaiers en een geleidelijke helling i.p.v. een liniaalrechte rand
  (`karavaan_gebied1.BERGVOET`, nieuw `Tools/Unreal/update_karavaan_heights.py`). Speelgebied ongewijzigd.
- **Gereedschap:** meet-/fotoscripts in `Tools/Scripts/bewijs/licht/` (`licht_zet.sh`, `licht_foto.sh`, `licht_berg.sh`,
  `meet4.sh`), `ew.KaatsDebug 1`. Kamp 91 fps (gelijk).
- **Volgende:** oordeel regisseur v05; daarna open lijsten muren v16, paarden v19, bewoners v15.

## Nieuw 2026-12-05 — muren v16 gestopt, paarden v11-v19
- **Paarden (speeltest D):** echt groom-haar (Alembic uit `paard_haar.py`, plugin AlembicHairImporter), simulatie, staartzwiep
  en hoofdschudden (`paard_anim.py`), halster strak (`halster.py`), vacht als Substrate-slab zonder glansvlek, zwarte benen bij
  bruin, ezel grijsbruin met touwstaart + kwast. Nieuw C++: `UEWGroomLODSubsystem` (sim < 3-8 m, minder haren op afstand).
  Haarvoxels licht (`DefaultEngine.ini`). Kamp ~92 fps, 1% low ~80. Regisseur 6 -> 9 -> 13 -> 13/22: geparkeerd na v19
  (open lijst in `docs/lookdev/paard_versies/README.md`). Groom-crash: Content Browser niet op de groommap laten staan.
- **Meetscript:** `Run-PerfBaseline.ps1` warmt nu langer op (6000/3500 frames), anders valt de camerasprong in de meting.
- **Video 2026-12-05:** `Saved/Social/2026-12-05/` (echt haar voor paarden en ezels).
- **Volgende:** lichtstudie (schaduwzijde, muren).

## Nieuw 2026-12-04 (avond) — nieuwe werkwijze, bewoners v15
- **Werkwijze** (gebruiker): moodboard + rubric vooraf, strenge regisseur (`ew-regisseur`) achteraf, munten/winkel
  (`werkwijze/`). Bewoners in 15 versies: genaaide kleding, stof per soort (CC0-scans), tulbanden om kalotjes,
  vrouwendoek volgens Tahmasp-Shahnama; regisseur: 3× een 2 van 13, geen 0; gestopt (V19 optie B), open lijst in de README.
- **Gereedschap:** `ew.Opstellen` (bewoners op een rij, lopen/draaien, animatie), vaste bewijsset
  `Tools/Scripts/bewijs/bewoners_bewijs.sh`; voorwerpen in de hand zweefden (fix `UEWHeldPropComponent`).
- **Video 2026-12-04:** `Saved/Social/2026-12-04/` (bewoners in echte kleding).
- **Volgende:** muren (speeltest B) met de nieuwe werkwijze.

## Nieuw 2026-12-04 (nacht) — speeltest verwerkt
- **Speeltest 2026-12-03 (27 punten):** `docs/FEEDBACK_2026-12-03.md`. Gedaan: niet meer op water staan, hogere deuren
  en tenten, kamers in, kraampje vlak; muren naadloos (M_EW_Muur, wereldgebonden), pleisterplekken i.p.v. herhaalde
  baksteen, waterlijst, diepte in de schaduw; geen raster in het verre landschap; ezelpoten even lang.
- **Kleding als textiel:** nieuwe agent `ew-kleding` en `Tools/Blender/kleding/patroon.py` (patroonstukken, naaien,
  laten vallen). Alle acht bewoners genaaide kleding, hoofddoek als patroon, schoenen/laarzen voor de mannen.
  Mahrokh/Golnar/Yadgar staan in het spel; de vijf andere mannen en de schoenen wachten op import.
- **V18:** hier een grote stad (niet mega; megastad = Shekaf, blok 9).
- **Open:** Unreal hing bij het starten (wacht op zenserver); gevraagd aan de gebruiker om af te sluiten.

## Nieuw 2026-12-03 (middag) — tien versies
- **Paard in 10 versies** klaar (`docs/lookdev/paard_versies/`, v01_v10.jpg): fijner haar, normal map, glans, halster,
  touw, zwiepende staart; 113 fps.
- **Serai De Drie Lantaarns in 10 versies** klaar (`docs/lookdev/serai_versies/`, v01_v10.jpg): verwering, kleine
  spullen, schaduwbomen, avondlicht (lantaarns, vuurkorf, kamerlampjes, fakkels), doeken in de kamerbogen, handelaar
  bij de poort, versierde poortnis, ronde hoektorens en muurnissen.
- **Mahrokh in 10 versies** klaar (`docs/lookdev/mahrokh_versies/`, v01_v10.jpg): eigen uiterlijk met meekraprode mantel
  uit Blender op het MetaHuman-skelet, witte hoofddoek op maat, sjerp met knoop en sleutelbos, geborduurde banden
  (zoom, mouwen, voorkant), weefselmateriaal, looptest (rok volgt de benen), leren schoenen. Nog: eigen gezicht (48 jaar).

## Nieuw 2026-12-03 (ochtend)
- **Paarden (2.8):** jouw paardmodel omgebouwd (spelskelet, echte maat, haarkaarten voor manen/staart, 5 vachten: vos,
  bruin, zwart, appelschimmel, valk; bouw per paard) en **animaties** staan, grazen en stappen. Vijf paarden aan de paal
  in het roverskamp. Werkmodel tot de licentie bekend is (V15).
- **Ezels:** gemaakt uit het paard (lange oren, kortere benen, lichte snuit/buik, dunne staart); een bij de waterhut, een
  bij de serai-poort. Kameel: geen vrije versie gevonden (**V16**).
- **Serai ingericht:** slaapmatten in de kamers, voerbakken (Hovsep, Kamran), grondweefgetouw (Golnar). Dorpshuizen met
  houten deuren en hooihopen; olielampjes in het badhuis; kleden warm rood.
- **Economie:** Mahrokh verkoopt *nan* en bakt het zelf; Jalal oogst graan voor het dorp (jaarbalans klopt).
- **Blogvideo** `Saved/Social/2026-12-03/exoworld_2026-12-03.mp4` (24 s, bewegend beeld): eerst luisteren.

## Nieuw 2026-12-03 (vroege ochtend)
- **Economie per streek (2.9):** karavaanland heeft een eigen voorraad, oogsttijd (eind mei-juli ❓) en munt (*shahi* ❓);
  Hattem blijft zoals het was (oude saves werken). **Mahrokh verkoopt brood** bij de serai-poort (getest: "Dat is 1 shahi").
- **Fout opgelost:** de sterrenbol botste nog en duwde alle bewoners weg uit de serai; nu zonder botsing.
- **Metingen (2.11):** serai 84 fps, dorp 90, kloof 104 (1600x900 venster); VRAM ~4,2-4,4 GB; rem = CPU (veel losse stukken).
  Reizen Hattem -> karavaan 17,6 s, terug 25,7 s (editor); voorraad per streek blijft goed.
- **Kampvuur met vlammen** (bewegend, zachte randen; zelfde materiaal als fakkels/lantaarns, nagekeken).
- **Dieren (V14):** onderzoek naar pakketten en Fab-licentie in `docs/research/karavaanland/DIEREN_BRONNEN.md`.
- Open vragen: **V12** (muziek proef 3), **V13** (rovers), **V14** (dieren).

## Nieuw 2026-12-03 (nacht)
- **Dorp v2** op een getrapte helling (onderzoek `docs/research/karavaanland/DORPSVORM.md`, vraag gebruiker): 32 huizen in
  groepjes, dak = terras erboven, trapsteegjes en keermuren; als speler een steeg op getest. **Rijke huizen** (erf met
  bochtportaal, hof met waterbak en fruitbomen, galerij op houten palen). **Roverskamp** (5 zwarte tenten rond het vuur,
  scheerlijnen, uitkijkposten als lage stenen kring). **Rotsgraf** in de kloofwand (zelfde rots als de wand).
- **Muziek in het spel:** `UEWMusicSubsystem` + `Config/EWMuziek.json` (dag = jouw 2 favorieten, nacht/actie proef 3,
  stilte ertussen, `ew.Muziek`). Componist-agent: proef 2 en 3 (V11 verwerkt, **V12 open**).
- **Nachten:** per kaart koeler en donkerder (`EWNightCool`, `EWNightEV`); De Drie Lantaarns bij de poort, lampjes in
  dorp en rijke huizen.
- **Rovers:** achtergronden geschreven (`KARAVAANLAND_ROVERS.md`, **V13 open**); als NPC's pas na jouw antwoord.
- **Meting:** 95 fps (1600x900 venster), VRAM-piek 4,5 GB; meetscript kan nu in een venster (`-Windowed`).
- **Later in de nacht:** echte bergen (Perlin-graten), geen textuurherhaling meer, paden in de grond, sterrenhemel, gelere
  lantaarns, warme badhuisruimte, trap + herstelplekken in de serai, rotsgraf in de rots van de wand. Hele kaart opnieuw
  opbouwen: **`setup_karavaan_alles.py`** (8 stappen, ~3,5 min, getest).

## Nieuw 2026-12-02
- **Antwoorden V1-V9 verwerkt** (`docs/DECISIONS.md`): herzien script is nu `SCRIPT.md`; stem Chatterbox; vaste ankerpunten;
  karavaanland loopt omhoog (hoe hoger hoe rijker, beneden rovers en duinen). Open: **V10** (proefmuziek beluisteren).
- **Kerk afgerond (blok 1.4):** klok (eigen geluid), knielen, zacht praten, zondagsrust smidse, Jasper is een man en staat
  bij zijn eigen tafel, schrift van de koster (eerste hints). Smidse/herberg: thuisplek voor de gevel (minder vastlopen).
- **Karavaanland (blok 2):** plan v2 en 8 bewoners (voorstel, akkoord V9); eigen kaart `L_Karavaan_Gebied1`: landschap
  4 x 4 km met bergen tot ~950 m (altijd geladen), grond op helling/hoogte (rots, zand, droge grond), 684 planten, stof
  in de middag, breedtegraad 34 graden (tags op de zon), hele klim beloopbaar. **Karavanserai De Drie Lantaarns** uit een
  eigen bouwset (`karavanserai.py`, `MI_K_*`) op een vlak terras; 85-93 fps, ~4,4 GB. Nog grijze blokken: dorp,
  waterhut, rijke huizen, rovers.
- **Nieuwe hulpmiddelen (lokaal, buiten OneDrive):** ACE-Step 1.5 voor muziek (MIT), SDXL voor conceptbeelden
  (`Tools/Concept/concept_beeld.py`; eerst een beeld, dan bouwen). Conceptbeelden: karavanserai en badhuis.
- **Avond 2026-12-02:** badhuis (koepels met daklichten, bocht, stookruimte, warme lampjes), waterplaats (half verdiept
  reservoir met trap, waterhut, goot zonder gaten), dorp (12 huizen type A/B op eigen terrassen, deur de helling af) en
  **8 bewoners** met dagritme: Yadgar (water), Mahrokh, Hovsep, Kamran, Golnar, Salim, Ahmed (serai) en Jalal (akkers,
  woensdag klagen bij Yadgar). Alles eerst als conceptbeeld (SDXL). Snelle opties: `setup_karavaan_map.py --goten/--dorp`.
- **Blog:** eerste video met bewegend beeld (`ew.CamTo`, `ew.Record`; `make_clip.py` kan filmpjes), 36 s, stem Chatterbox;
  staat in `Saved/Social/2026-12-02/`; **de gebruiker luistert eerst**. Losse clips morgen weg.
- **Muziek (V10):** proef klonk 8-bit; nieuwe agent `ew-componist` probeert ACE-Step beter en MIDI met echte
  instrumentopnames (bezig).
- **Open:** trap dorpshuis A (speler klimt i.p.v. loopt), dorp te regelmatig, badhuis binnen te blauw, iedereen nog in
  proefkleding.
- **Lessen:** `--rebuild` moet eerst alle World Partition-actors laden en WorldDataLayers laten staan; Hadem-materialen
  lezen natheid uit de kaart van Hattem (andere kaarten: eigen kopieën).

## Nieuw 2026-11-30
- **Verhaal, namen en regio (optie B) akkoord; nog niets gebouwd:** gedachtenkracht (o.a. NPC's overnemen tot 10 m), tijd terugdraaien en
  een tweede regio (karavaanland). Zie `docs/design/KRACHTEN_EN_REGIO.md` en roadmap fase 6 en 11.
- Verhaalidee van de gebruiker (voorwerp uit 1535, schurk in 2026, breuk door technologie) staat in §5 (akkoord).
  Motief van de schurk gekozen: de dood van zijn jeugdvriendin ongedaan maken.
- **Agents:** onderzoek -> `docs/research/karavaanland/` (alle vier klaar en op hoofdlijnen nagelopen);
  verhaal klaar in `docs/design/verhaal/` (werktitel "Twee oevers": 24 hoofd-, 20 zijquests, 4 eindes; open keuzes in
  ORIGINALITEIT_EN_OPEN_VRAGEN.md §6).
- **Metgezel Talora** (gebruiker: naam, romantiek, charme, oprecht tegen Jeremy): `docs/design/METGEZEL.md`; schrijver weet het.
- **MetaHuman:** Core Data geïnstalleerd (5,8 GB). Nieuwe scripts: `setup_metahuman_mix.py` (eigen gezicht door presets
  te mengen + huid/ogen), `metahuman_portraits.py` + `Tools/Scripts/metahuman_shots.py` (portretten via de MCP-viewport).
  Talora A/B/C staan in `/Game/Exoworld/Shared/Characters/MetaHumans/Talora` (`docs/lookdev/talora_v1_gezichten.jpg`).
  Gebruiker koos B, jeugdiger/vriendelijker: B4/B5 in `talora_v2_jeugdiger.jpg`; **gebruiker koos B5**, gerigd en
  gebouwd (`Talora/Build`, BP_MHC_Talora_B5). Haar opgelost (fout zat in de opnameopstelling, niet in de build). Twee
  builds: `Talora/Build` (Medium) en `Talora/Build_High` (mooier haar). In het spel getest en gemeten
  (`ew.Appearance Talora` / `TaloraHoog`): Medium 55, Hoog 48, Taro 45 fps. Advies: Medium in het spel, Hoog in
  tussenfilmpjes; **keuze gebruiker open**. Rennen en handen in rust goed;
  **mond beweegt nu via RigLogic** (`UEWFaceAnimInstance`, Medium en Hoog; test: `ew.TalkMouthHold 0..1` + `ew.Praat`,
  -1 = normaal). **Glimlach** werkt ook (`ew.Glimlach 0..1`; `docs/lookdev/talora_glimlach_v1.jpg`). Opnieuw gebouwde Medium in het spel bekeken: goed. Daarna gemeten:
  54 fps neutraal, 53 fps met praten en glimlach (was 55; verschil kan toeval zijn). Nog: draaien/stoppen, gebaren, 15 m, en als metgezel naast de speler. Jeremy: gegevens van het gemaakte gezicht mogen naar Epic (foto's niet). Maximaal één MetaHuman tegelijk in de editor (geheugencrash). Foto's voor Jeremy van de gebruiker: `Downloads/Foto's gezicht jeremy` (5 kanten).
- Keuzes 30-11 (DECISIONS): Latijnse school; overnemen start binnen 15 m, doorspringen naar anderen, geen dieren; kus;
  einde 4 blijft; namen blijven; breuk = "Heaven's Wounds"; leesronde + AI-stemmen.
- **Jeremy:** J1 afgekeurd; **J2 is veel beter** (3D-punten verplaatst) en volgens de gebruiker een goede eerste versie. Haar is nu
  bijna zwart. Daarna de zijkant (neus, kin, kaak; zijfoto's mogen bekeken worden). Portretten lokaal:
  `Saved/MetaHuman/jeremy_J2_donker2/`. **Zolang er geen antwoord is:** verder met roadmappunten zonder keuze.
- **Winkels:** de verkoper krijgt nu het geld van de speler (7 kramers + opslaan/laden getest).
  Geen foto's/punten/portretten van de gebruiker in git (zie roadmap).
- **Filmpjes van Talora** (lokaal `Saved/MetaHuman/film/`: `talora_gezicht.mp4`, `talora_rennen_v2.mp4`): praten, glimlach,
  rennen, omdraaien en stoppen goed. **Knipperen werkt** (`talora_knipperen.mp4`, `ew.Knipperen 0/1`).
  **Gezicht dichter bij de sheet:** B7/B8/B9 gemaakt naast B5
  (`docs/lookdev/talora_gezicht_sheet_v3.jpg`, advies B9); **gebruiker koos B9**; daarvan is **B10**
  gemaakt (`docs/lookdev/talora_b10_sheet.jpg`, nog wenkbrauwen/kaak/huid). B5 blijft in het spel tot B10 af is.
  Jeremy's profiel is bijgewerkt in **J3** (ongerigd; portretten lokaal: `Saved/MetaHuman/jeremy_J3/`), de
  gebruiker vindt J3 nog niet lijken. **J4** (haar/wenkbrauwen/stoppels/huid) is beter en **J5** (lippen, mondhoeken,
  wenkbrauwrand) duidelijk beter . **J6** (haar, huid) is weer beter
  (`Saved/MetaHuman/jeremy_J6/`, lokaal); nog: slapen en wenkbrauwvorm, daarna wacht hij op het oordeel van de gebruiker. **Nacht van 2026-11-30:** gebruiker slaapt en gaf akkoord op open vragen; bij een crash
  opnieuw starten. Foto's blijven buiten Epic en git. Talora **B11** = B10 met strakkere wenkbrauwen (leken te licht
  door te dunne haartjes; 0,02 i.p.v. 0,01 lost het op in de editor, nog niet in het spel). Ook bij
  Jeremy. **B11 als test in het spel** (`TaloraTest`, kopie B11T,
  Hoog): erg goed, `docs/lookdev/talora_b11_in_spel.jpg`; B5 (Talora/TaloraHoog) en Taro (standaard) ongewijzigd.
  Dikte 0,016 staat vast; glimlach en
  praten werken; 47 fps naast Taro (B5 Hoog: 48), VRAM-piek 6,9 GB (doel ~6,5). Rennen, omdraaien en knipperen zijn
  goed (`Saved/MetaHuman/film/talora_b11_*.mp4`, lokaal). Kaak en huid vergeleken met de sheet: niet
  aangepast; B11 wacht op het oordeel van de gebruiker. **VRAM:** ~1,5 GB is Windows/andere
  programma's; Nanite-voorraad 256 MB (spel zelf ~80-125 MB minder, fps en
  beelden gelijk); spel zelf ~5,0 GB, piek hele pc met TaloraTest 6,62 GB. **Volgende stap:** gezichten in de schaduw zijn
  overdag beter zichtbaar (`ew.LocalExposureShadowDag` 0,5; nachten ongewijzigd); Jeremy **J6 of J7** (alleen andere
  wenkbrauwen; `Saved/MetaHuman/jeremy_J7/`, lokaal) -> **gebruiker koos J7** (2026-12-01).
- **Slagboom** bij de poorten draait (`AEWTurnBar`, `ew.Slagboom open|dicht`); begint open, opent zelf voor
  lopende NPC's; E werkt en de crash bij uitladen (commit 5c04036) is opgelost.
- **Opslagfout opgelost (2026-12-01):** bij `ew.Load` overschreef de oude kaart de geladen stand van geplaatste actors
  (slagboom en een deur getest; bewaard als open, daarna gesloten, na laden weer open) (`LoadingFromWorld` in `UEWSaveSubsystem`).
- **Dubbele koppelingen opgelost (2026-12-01):** na snel weggaan en terugkomen telden E of NPC-detectie soms dubbel
  (`AddUniqueDynamic` in alle 14 `BeginPlay`-koppelingen). Winkels/praten hebben dit niet (NPC's altijd geladen).
- **Deuren (2026-12-01):** een door een NPC geopende deur sluit nu ook na laden; een door de speler geopende blijft open.
- **Boer van Zandkamp (2026-12-01):** liep vast onder de dakrand van het waakhuis; dakbotsing aangepast, loopt nu door.
  Slagboom gaat eerder open. Open slagbomen liggen bij alle drie de poorten naast de
  weg. **Open:** navmesh-hoogte 144 cm tegen NPC 180 cm
  (beginmeting met 144 klaar: 10 vastloopregels bij 3 NPC's in
  2 runs, geen "geen pad" na de start; proef met 180 staat op de roadmap). Herhaling: dezelfde drie NPC's;
  Tuinvrouw en Dienstmeid op vaste plekken na hun vertrek. Bekeken: een half open
  tuinhekje, en minstens 4 kerkgangers op hetzelfde punt (ze staan door elkaar). Tuinhekje opgelost
  (naar buiten en naar binnen getest). Kerkgangers (22) hebben nu elk een eigen plek en staan niet meer
  door elkaar. Verdeeld op aankomst: 17/17 komen aan (2 runs).
  **Keuzes 2026-12-01:** Jeremy = J7 (riggen mag), B11 vervangt B5, slagboom is goed (blijft aan het begin open).
  `Talora`/`TaloraHoog` zijn nu B11 (Hoog) en Jeremy J7T is het uiterlijk `JeremyTest` (gezicht goed, nog niet
  standaard). Jeremy beweegt goed: 51 fps (Taro 45, Talora 46; een meting elk). **Jeremy is het standaarduiterlijk van de
  speler** (NPC's ongewijzigd; terug: `setup_default_appearance.py --set Taro`). Kerk: ruimteproef in Blender en in Unreal
  (`L_Test_Kerk`) geslaagd voor speler en een NPC. Jeremy's haar is nu dikker
  (0,03 staat vast; ook goed in de schaduw). Kerkvoorstel en subtiele hints (`docs/design/verhaal/KERK_HINTS.md`):
  kerk akkoord, invulling van de hints is een voorstel. **Holle kerk v1** getest op de losse kaart
  `L_Test_Kerk_Hol` (`docs/lookdev/kerk_hol_unreal_v1.jpg`): lopen, botsing en licht door de ramen werken. Nog niet in
  Hattem (eerst foto's laten zien en vragen). **Gewelven, gekalkte muren en vloer met zerken** op de
  testkaart (`docs/lookdev/kerk_vloer_v1.jpg`). **Deuren** werken voor zes NPC's
  tegelijk en voor de speler (ook opslaan/laden; `docs/lookdev/kerk_deuren_v1.jpg`). Huisdeur nagetest. **Tijdelijk in Hattem
  geprobeerd** (`ew.KerkProef nieuw`, niets opgeslagen): speler loopt overal door, buiten 1-2 fps langzamer dan de oude
  kerk, binnen 53 fps (`docs/lookdev/kerk_in_hattem_proef.jpg`). **De nieuwe kerk staat sinds 2026-12-01 echt in Hattem** (blok 1.1 klaar; terug kan met
  `setup_hattem_church.py --oud`). **Blok 1.2 is klaar:** kerkgangers staan binnen
  (`docs/lookdev/kerkgangers_binnen.jpg`), NPC's zweven niet meer na het laden en staan niet meer lang klem bij de kerkdeur.
  **Script:** de herziene versie van `ew-writer` is **goedgekeurd (V1, 2026-12-02)** en is nu `SCRIPT.md`; de oude
  staat in `docs/design/verhaal/archief/`. Besluiten V1-V9 in `docs/DECISIONS.md`. **De hoofdpersoon heet nu Hamani** (was Jeremy; bestandsnamen en
  oude regels houden de oude naam). Kerk, blok 1.3: de inrichting en het kaarslicht **staan in Hattem**
  (`docs/lookdev/kerk_inrichting_hattem.jpg`; nacht ongeveer 1 fps verschil); zondagstest goed: **blok 1.3 klaar**. Nu blok 1.4
  (plan a-f in ROADMAP_DETAILS; profielen van Jasper en de pastoor zijn een voorstel). Mis op tempo 30: stad 12/12 op tijd,
  pastoor bij het altaar (`docs/lookdev/mis_pastoor_altaar.jpg`); om 9.00 luidt de klok (eigen geluid) en om 10.00 knielen de kerkgangers
  (`docs/lookdev/mis_knielen.jpg`); met bruggen altijd geladen komen ook de dorpelingen (16/16, enkelen
  nog iets te laat). Fictieve namen in spel en blog (Hadem, Zwaldor, Ielse; zie `docs/WORLD.md`). Blog: `docs/SOCIAL_MEDIA.md` (proefvideo klaar, niets geplaatst). **Nu:** **de kerk van binnen** (roadmap, XL): onderzoek afmaken (mis, priester; zie
  `docs/research/KERK_INTERIEUR_1535.md`), daarna een eenvoudige binnenkant om lopen te testen.
- **Talora naast de speler** (`ew.TestMetgezel Talora 80 praat`): Taro alleen 50 fps, + Medium 48-50, + Hoog 45-47 (verschil
  van ~2 fps kan toeval zijn). VRAM is ook zonder Talora krap. De echte metgezel (volgen, AI) bestaat nog niet.
- Open vragen: welke Lego Indiana Jones-locatie als sfeer; tijdslimiet/afstand tijdens een overname.

## Nieuw 2026-11-28
- **Feedback 2026-11-26 afgerond** op wat op de gebruiker wacht na (slagboom Dijkpoort; ridders in harnas = kledingpakket).
- **Kasteel de Dikke Tinne bereikbaar en bewoond:** brug over de kasteelgracht, Poortwachter_Kasteel, Drost, Knecht_Hertog.
- **Handen natuurlijker:** ontspannen vingers in alle Kimodo-bewegingen. **Bomen op de pleinen** in de stad.
- **Zinnenbank compleet:** 3 handgeschreven zinnen per beroep x gevoel (1054). Weergang-treden bij de Molentoren.
- Open vragen aan de gebruiker: slagboom Dijkpoort; tempo/gevolgen/zichtbaarheid van honger en kou.

## Nieuw in sessie 45 (2026-11-25/26, nacht)
- **Feedbackronde 2026-11-27 (bijna alles af):** huisje bolwerk (dak-UCX), bus bedienbaar + gedetailleerd (AEWCannon),
  handen vrouwen (Ada FK), glas-in-lood half doorzichtig, licht binnen (oogaanpassing/mist), staldeuren + hekje als
  AEWDoor, leuningen hoftrappen, smid-werklus (Kimodo), zitten op 602 banken/krukken, haard (warmen, eten uit de pot),
  mond beweegt bij praten, praten met alle NPC's (27 profielen), tolcontrole + tol kost een stuiver, keien met reliëf,
  kerktoren zonder facetten, houtschuurtje waakhuis. Prestatie 58 fps (GPU 15,9 ms; glas hooguit 0,2 ms).
  Nieuwe testopdrachten: ew.Koop, ew.Geld, ew.Kanon, ew.Haard, ew.Praat, ew.Trace, ew.TalkMouth, ew.CamNPC [hoogte].
- **Kopen op de markt (2026-11-27):** [E] Kopen bij 7 kramers (`UEWShopComponent`, `Config/EWWinkels.json`), startbeurs 10
  stuivers, testopdrachten `ew.Koop <kramer>` en `ew.Geld <n>`.
- **Feedback 2026-11-26 verwerkt (H vrijwel klaar):** muur, licht, deuren/ramen (ook vakwerk), botsing, hoogtekaart, weg door
  water; controles (`audit_*.py`, `Tools/Terrain/audit_heightmap.py`) en rondgang (`Tools/Unreal/tour.py`); testcommando's
  `ew.ShotLoaded`, `ew.WalkTest`, `ew.Cam ... vrij`, cvar `ew.KitDoorCollision` (standaard 0).
- **Controle stadsmuur** (`Tools/Unreal/audit_wall.py`, rapport docs/audit/): 0 kieren na muurstukken als gladde ketting (2026-11-26).
- **Slapen in de eigen bedstee:** alle bewoners met een bedstee liggen er 's avonds echt in (NavLink per voordeur,
  AEWSeat-ligplek met SeatTag/ApproachOffset, BED_YAW -90 gemeten, SeatedUpShift; opstaan -> aanloopplek).
- **Kimodo T-pose-fix:** Unreal nam beeld 0 als referentiehouding (liggen/bukken kwam rechtop uit de retarget);
  bvh_to_fbx.py zet een T-pose-beeld vooraan, setup_kimodo_retarget.py haalt het weg (sporen herschrijven + finalize).
- **Behoeftes met voorwerpen:** brood en stuivers per NPC, kopen aan de kraam (keuze als de voorraad laag is), eten
  met een broodje in de hand, loon voor werk, "bakt_zelf" voor boeren/bakker; gedachtenlogboek (`ew.NPCThoughts`).
- **Eigen routes:** stratengraaf (`build_hattem_stratengraaf.py`) + `UEWStreetGraphSubsystem` (A*, dagvariatie);
  noodgrepen tegen vastlopen (onbegaanbare plek, herhaald vast buiten beeld). Ochtendtest: 29 aangekomen, 0 stil.
- **Non-verbaal:** 6 gebaren x 2 (Kimodo) naar de laagste behoefte (`MaybeGesture`, `ew.NPCGesture`), werken in beeld.
- Testcommando's: `ew.NavCheck`, `ew.Route`, `ew.NPCGesture`, `ew.NPCThoughts`; diagnose `Tools/Unreal/dump_navlinks.py`.
- Economie stap 1 (graan -> meel -> brood) staat (`ew.Economy`).
- **NPC-zinnen (zinnenbank):** Qwen3 4B maakte ~2500 kandidaten per beroep x gevoel, Claude koos er 404 + 17 antwoorden
  (`Config/EWZinnenBank.json`, `Tools/AI/npc_zinnenbank.py` + `zinnenbank_keur.py`); eigen beroep eerst. Onderzoek en
  proeven: `docs/research/NPC_TAALMODEL.md` (kleine modellen live te zwak; llama.cpp in `C:/ExoTools/llama`).
- **Praatjes en groeten:** twee NPC's die vlakbij op hun plek iets doen praten soms (zin + antwoord, draaien naar
  elkaar, handgebaar + knik), lopende NPC's groeten elkaar; gezelschap omhoog (`ew.NPCChat 0/1/2`, log `[EW] praatje`).
- **Warmte buiten:** vuurkorf achter elke poortwacht, voetstoof naast elke kramer (tag EW_Warmte); NPC's warmen er op.
- **Gedachtenlogboek** ook voor kou/eenzaam/verveeld (1x per speldag, met namen): zo kwamen praatjes en warmte op de lijst.
- **Alle 244 huizen van binnen:** bewoonde huizen een brandende schouw, de 214 andere een koude (geen licht). Markt 60 fps.
- **Economie:** broodmanden op de kramen tonen de voorraad, broodprijs naar de voorraad, oogst alleen in de oogsttijd,
  de bakker krijgt de omzet (`ew.Economy [brood]`).
- **Koude start:** bij een nieuw spel staan NPC's meteen op de stop van het uur (binnen: lopen erheen) (`ew.NPCColdStart`).
- **Fakkels:** NPC's dragen 's nachts buiten lopend een fakkel (`ew.NPCTorch`); eigen eetlus en zuchtgebaar (Kimodo).
- **Zinnen per situatie** (regen/nacht/werk/markt/thuis) + weerfilter; binnen = dak boven de NPC.
- Testhulp: `ew.CamFollow <naam>` (meelopende camera), `ew.NPCInfo [naam]` (met naam en stophoogte).
- **Feedback van de gebruiker:** `ew.Shot <opmerking>` maakt een screenshot (zonder UI) in `Saved/Feedback/<datum>/`
  (naam: tijd_dag_speltijd_plek_opmerking.png) en schrijft een regel in `Saved/Feedback/<datum>/lijst.md` met speltijd,
  dag, weekdag, weer, camera als `ew.Cam`-commando en de NPC's binnen 15 m met hun activiteit. Claude leest die lijst.

## Klaar
- Git-repo in `OneDrive\Documenten\oefenen games\ExoWorld` (het echte project, Third Person-template), met LFS.
  Samengevoegd: plugins, renderinstellingen, projectnaam, GAS-modules in `ExoWorld.Build.cs`.
  `E:\Projects\Exoworld` is de oude opzet: niet meer gebruiken.
- Context-systeem (CLAUDE.md, STATUS, SESSION_LOG, DECISIONS) + roadmap
- Kernkeuzes vastgelegd: titel Exoworld, Zwolle/Hattem 1535↔2026, Jeremy (23), 3e persoon,
  fantasy-gevecht, magie in beide tijdperken + Getuigensysteem (zie `docs/WORLD.md`)
- Alles hernoemd van Tijdbreuk naar Exoworld (map, project, module, prefix `EW`)
- Private GitHub-repo: https://github.com/Solomnis/Exoworld (remote `origin`, branch `main`).
  Push na elke commit-reeks. **Sinds 2026-10-31 alleen context in git** (code, Config, docs, scripts);
  `Content/` en `.blend` blijven lokaal in OneDrive. Alles wat scripts maken staat in `Tools/` (zie README's).
- Renderinstellingen in `Config/DefaultEngine.ini`: Software Lumen (mesh-SDF's), VSM, Nanite, Substrate,
  TSR, PSO-precaching; hardware-RT uit

- **Blender-pipeline v1** (`Tools/README.md`): validatie + headless FBX-export met manifest
  (`Tools/Blender/`), wrapper `Tools/Scripts/Export-BlenderAssets.ps1`, Unreal-importscript
  `Tools/Unreal/import_assets.py` (Nanite, UCX-collision, sockets, materiaal op slotnaam, SHA-check).
  Getest in Blender: export + round-trip (maten, namen, sockets kloppen) en een negatieve
  validatietest. Het Unreal-importscript werkt in UE 5.8 (Interchange); zie de lessen in SESSION_LOG sessie 4.
- Schaalreferenties via generator: `Art/Blender/Shared/Debug/ScaleRefs.blend`
  (kubus van 1 m, muur met deur van 0,85×1,85 m, persoon van 1,70 m)

- **Testomgeving-script** `Tools/Unreal/setup_proving_ground.py`: debug-materialen met
  wereldraster (1 m / 10 m), daarna de import, daarna de kaart `L_Proving_Flat` (2×2 km, zon, atmosfeer,
  wolken, mist, skylight, PlayerStart, schaalreferenties). De opstartkaart blijft `Lvl_ThirdPerson`.
  **Getest en werkend** (2026-10-30): materialen met raster, collision (UCX), socket `EyeLevel`,
  maten kloppen, en de kaart staat in `Content/Exoworld/Maps/Debug/L_Proving_Flat`.
  Opnieuw draaien: `py "<repo>/Tools/Unreal/setup_proving_ground.py" [--reimport] [--rebuild-map]`
- **C++-modules** `ExoworldCore/Gameplay/World/Editor` gebouwd en geladen (2026-10-30).
  Renderingprofielen *Ultra / Hoog / DoelPC* in `Config/DefaultGame.ini`, commando `ew.RenderProfile [naam]`.
  Getest 2026-10-30: de lijst verschijnt en `ew.RenderProfile DoelPC` past 11 cvars toe zonder waarschuwingen.
- `L_Proving_Flat` is een World Partition-kaart (2026-10-30). Let op: `setup_proving_ground.py --rebuild-map`
  is geschreven voor een gewone kaart en is nog niet getest op de WP-versie.
- **Motion Matching**: GASP-AnimBP op het personage (UEFN-mannequin); Alt = wandelen, Shift = sprinten,
  C = hurken (getest door de gebruiker: "het werkt goed"; hurken/trap/hellingen nog niet).
- **Opslaan/laden**: F5/F9 (slot 'Quick'), `ew.Save`/`ew.Load [slot]`, wereldfeiten `ew.Fact naam [waarde]`.
- **Inventaris**: riem/buidel/rug met gewicht, overbelast > 25 kg; console `ew.Inventory`; tests `Tools/Scripts/Run-Tests.ps1`.
- **Interactie**: E / X-knop; deur in de schaalmuur en een kistje op L_Proving_Flat (getest via screenshot).
- **AEWCharacter** (ExoworldGameplay): speler met GAS-attributen (gezondheid, uithoudingsvermogen, honger,
  kou, angst), camera-rig, sprinten met uithoudingsvermogen. BP_ThirdPersonCharacter erft hiervan.
- **Derdepersoonscamera** getest en goedgekeurd door de gebruiker.
- **Prestatie-baseline M0** (`docs/perf/2026-10-30_2004_L_Proving_Flat_DoelPC.md`): DoelPC 1440p ~71 fps,
  GPU-begrensd (12,7 ms), CPU ruim (2,5 ms), ~2,7 GB VRAM. Meetscript `Tools/Scripts/Run-PerfBaseline.ps1`.
- Rennen: Shift / linkerstick-klik, 3,5 -> 6,5 m/s (getest 2026-10-30).
- Belichting testkaart: zon 100.000 lux, vaste belichting EV 14,6 (sunny 16), CachedLightingPreExposure=8.
- Contentmappen `Era1500/Era2026/Shared` + `Maps/Era1500|Era2026` aangemaakt (indeling in CLAUDE.md).
- Editor-build met GAS/PCG/Python/StateTree enz. werkt; Lumen, VSM, Nanite en Substrate zijn actief.

- **Contextuele animaties (2026-10-31, alles getest door de gebruiker):** oppakken (hurken + opstaan, rug buigt mee,
  voorwerp in de hand), neerleggen (G), zitten op een bank (`AEWSeat`), ladders (`AEWLadder`, W/S, Shift sneller,
  bovenaan over de rand), klimmen zonder clippen (schuiven vloeit in elkaar over), schouder-botsing, wegduwen
  (`AEWPushable`, eigen duw op gewicht, twee handpalmen op de kist).
- **Kerk Sint-Andreas (1535) v1** (2026-11-01): basiliek met tufstenen romaanse toren (zadeldak), koor en kapellen op de
  BAG-plattegrond, echte vensteruitsparingen met maaswerk, leien. `Tools/Blender/generators/hattem_church.py`, geplaatst door
  `setup_hattem_blockout.py` (alles: `setup_hattem_town.py`). Gecontroleerd met opnames in het spel.
- **Dijkpoort (1535) v1** (2026-11-01): op het echte BAG-pand, doorgang met valhek, uitkraging met kantelen, tentdak;
  `Tools/Blender/generators/hattem_dijkpoort.py`. Door de poort gelopen met `ew.TestWalk`.
- **Herberg en smidse (1535) v1** (2026-11-01): bij de Dijkpoort, als rol in de huizengenerator (uithangbord met krans,
  open smidse met haard, luifel en hoefstal).
- **Tegen herhalende patronen** (2026-10-31): per huis eigen verschuiving/tint/vlekken; landschap met gedraaide tweede laag.
- **Huizen van Hattem v1** (2026-10-31): 270 echte huizen op de BAG-percelen (houten voorgevels en trapgevels,
  riet/pannen, kruiskozijnen met glas-in-lood en luiken), eigen 1535-texturen (baksteen staand verband, riet,
  holle pannen). Opnieuw maken: zie roadmap (bouwkit) en `Tools/Unreal/setup_hattem_town.py`.
- **Landschapsmateriaal v1** (2026-10-31): gras/modder/zand/bosgrond/pad met een berekend masker (oevers,
  uiterwaard, hoge grond, straten, oude routes). Zie roadmap voor wat nog ontbreekt.
- **Blokmodel binnenstad Hattem** (2026-10-31): 278 huizen op de echte percelen, muur, 6 poorten, 10 torens,
  kasteel, kerk. Gecontroleerd met opnames vanuit de lucht, bij de Dijkpoort en in een straat; door alle zes
  poorten gelopen met `ew.TestWalk` (na de fix van de dichte poorten en het vallen door het landschap).
- **Landschap Hattem 1535** (2026-10-31): kaart `Maps/Era1500/L_Hattem_1535` (World Partition), 2,5 × 2 km echte
  AHN4-hoogtes zonder kanaal/jachthaven/nieuwbouw, dageraadlicht. Script: `Tools/Terrain/` (README). Nog zonder
  materiaal (rastermateriaal) en zonder water.
- **Metselwerk 1535 uitgezocht**: staand verband (kruisverband pas ~1550), platvolle voegen, rode rivierklei.
- **M2-gebied gekozen** (2026-10-31, gebruiker): Hattem met de hele ommuurde binnenstad + de IJsselkant, ~2×1 km.
- **Referentieboek 1535 v1** (2026-10-31): `docs/research/REFERENTIEBOEK_1500.md`: politiek, Hattem, Zwolle,
  bouwen, landschap, voorstel M2-gebied, open vragen, 20 bronnen.
- **Mijlpaal M1 bereikt** (2026-10-31): prestatiemeting `docs/perf/2026-10-31_1919_L_Proving_Flat_DoelPC.md`:
  65 fps (M0: 71), GPU 13,8 ms, game thread 3,9 ms; de kaart heeft 2x zoveel actors. Nog binnen budget, minder marge.
- **Neergelegde voorwerpen worden opgeslagen** (2026-10-31): gespawnde actors gaan als klasse + plek + SaveGame-velden
  in de save (versie 2) en worden bij laden teruggezet. Headless getest, beide richtingen.
- **`ew.Cam <x> <y> <z> <pitch> <yaw> [fov]`** (2026-11-13): losse camera voor opnames, speler verborgen; `ew.Cam` zonder
  argumenten = terug. Met `slomo 0.1` en een reeks `HighResShot` is een beweging beeld voor beeld te volgen.
- **Testcommando's** (zonder toetsen, in een spelvenster; zie SESSION_LOG sessie 9): `ew.TestInteract <naam> [updown]`,
  `ew.TestClimb <x> <y> <yaw>`, `ew.TestWalk <x> <y> <yaw> <s> [walk|run]`, `ew.TestPutDown <itempad>`, `ew.ListPickups`, `ew.After <s> <commando>` (wacht, ook over laden heen; om tests
  achter elkaar te zetten in -ExecCmds), met
  `ew.InteractDebug 1` voor metingen en screenshots.

- **Tijd en weer** (2026-11-04): `UEWTimeWeatherSubsystem` (ExoworldWorld): zonnestand, maan, weertypes met overgangen,
  wolken, mist, belichting, wind (DynamicWind), donkere nachten met nachtzicht, regen v1 (regenkoker + natte oppervlakken via
  `MPC_EW_Weer`/`MF_EW_Nat`, script `Tools/Unreal/setup_weather_assets.py`), tijd/weer in de save (versie 3).
  Commando's: `ew.Time <uur> [tempo]`, `ew.Day`, `ew.Weather <Helder|Bewolkt|Mist|Regen|Storm|auto>`, `ew.Wet`, `ew.TimeInfo`,
  cvars `ew.ExposureMinEV` (-1,5), `ew.NightSaturation` (0,4).
- **AI-team** (2026-11-04): agents in `.claude/agents/` (ew-programmer, ew-techart, ew-qa, ew-designer); zie CLAUDE.md.
- **Markt 1535** (2026-11-07): 8 kramen (3 met linnen luifel), waterput, waagbalk, manden/kaas/vis/aardewerk/laken;
  `market_1535.py` + `setup_hattem_market.py` (onderzoek: `docs/research/MARKT_1535.md`).
- **Biodiversiteit v2** (2026-11-07): heide met donkere struikhei en jeneverbes, enk met akkerstroken (voren, akkerrand),
  654 keien, struiken bij erven/beek/houtwallen; wilde flora in juiste kleur (sRGB-vertexkleur).
- **Huizen van Hattem v2** (2026-11-07): 271 huizen met variatie (vakwerk, trapgevels, uitkraging, stoepjes, luifels,
  kelderluiken, goten), fotoscan-texturen en verwering (vuil, mos, roet, ouderdom); geen grasrand meer langs gevels.
- **Open ruimtes 1535** (2026-11-20): stadswerf achter de Waterpoort (loods, balken, baksteen, leien, kalk, kraan, steiger
  tegen de Bourgondische toren), stadshof bij de Verkentoren (boomgaard met 7 appelbomen, moestuin met vlechtheg, putwip,
  bijenschans, kippenren), varkenshof en wal, schuttersdoelen tussen de grachten bij de Dorppoort (2 banen, doelheuvels,
  keet, papegaaistang). Scripts: zie "Eerstvolgende stappen".
- **NPC/wereld-techniek** (2026-11-07): NPC-LOD, `UEWWaterSubsystem`, `UEWPopulationSubsystem` (NPC's onthouden hun plek,
  ook in de save, versie 5), dagritme zonder haperingen, zon/schaduw-cache, klok loopt ook zonder zon.

## Wacht op de gebruiker
- (2026-11-25) **[beantwoord 2026-11-25, zie DECISIONS] Keuze: 60 fps of beeldkwaliteit (prestatiemeting M2)?** Op de RTX 2070 SUPER (1440p, DoelPC): Markt 52 fps,
  weiland 50 fps, straat bij dageraad 61 fps. Alles wat zonder zichtbaar verlies kon is gedaan. Opties voor de laatste ~3 ms:
  (a) dynamische resolutie mag verder zakken (58 % -> 50 %: iets zachter beeld, vooral in beweging);
  (b) zonneschaduwen een stap grover (-0,3 ms, zachtere schaduwranden);
  (c) 50-55 fps accepteren voor nu en later optimaliseren (Mass-NPC's, HLOD voor verre gebouwen);
  (d) een combinatie. Zeg welke; ik meet het daarna opnieuw.
- (2026-11-25) **Wind op doek** (zie `docs/lookdev/wind_op_doek.jpg`): was aan de lijn op de erven en de luifels van de
  kramen bewegen in de wind, sterker bij storm (`ew.Weather Storm`). Kijk bij een waslijn bij Zandkamp.
- (2026-11-25) **[beantwoord 2026-11-25, zie DECISIONS] Keuze: hoe donker mag een regennacht zijn?** In straten zonder fakkel is het bij regen (of nieuwe maan)
  's nachts nu pikzwart (`docs/lookdev/regennacht_ev.jpg`): de wolken houden het weinige maanlicht tegen. Opties:
  (a) zo laten: historisch echt, de speler krijgt later een lantaarn of fakkel om te dragen;
  (b) een zwakke "nachtgloed" (wolken die wat licht verstrooien), zodat je de straat en gevels vaag ziet;
  (c) alleen bij regen iets lichter dan nu, nieuwe maan bij helder weer wel heel donker.
- (2026-11-25) **Dijken 1535** (zie `docs/lookdev/dijken_1535.jpg` en `docs/research/DIJKEN_1535.md`): de Gelderse Dijk (van de
  Dijkpoort naar het noordwesten), de Hoenwaardse dijk (zuidoost) en de Schellerdijk (overkant IJssel) zijn ~1,5 m lager
  en smaller, zoals rond 1535 (kruin ~NAP +4 m; de precieze hoogte is niet bekend). Het jaagpad en een steenoven-terrein
  (19e eeuw) zijn weg. Loop eens over de Gelderse Dijk naar buiten.
- (2026-11-25) **Regen binnen** (zie `docs/lookdev/regen_binnen_voor.jpg` en `_na.jpg`): binnen een boerderij regent het
  niet meer en blijven vloer en wanden droog; buiten (straat, Markt, daken) wordt alles gewoon nat. Loop eens bij regen
  (`ew.Weather Regen`) een poort of boerderij in.
- (2026-11-25) **Verfijnronde 5** (zie `docs/lookdev/verfijnronde5.jpg`): graan in de open zak heeft nu losse korrels, de
  omgevallen kom op de aardewerkkraam ligt schuin met de opening zichtbaar. Gemeten: de wisselende kramer-animaties
  kosten niets meetbaars.
- (2026-11-25) **Schaapskooi op de heide** (zie `docs/lookdev/schaapskooi_spel.jpg`): in de zuidwesthoek, tussen de heide en
  de Molecatense beek (referentieboek: heideschapen sliepen in een schaapskooi). Nog zonder schapen en pad (verfijnpunten).
- (2026-11-25) **Gebouwen v2 afgesloten** (zie `docs/lookdev/gebouwen_v2_controle.jpg` en `muurankers_rij.jpg`): bijna alles
  was al gedaan in de v3-rondes; nieuw zijn rijen muurankers op balkhoogte langs vrije zijgevels. Vind je dat de huizen
  realistisch genoeg zijn, of mis je iets?
- (2026-11-25) **Aardewerk v2** (zie `docs/lookdev/aardewerk_v2.jpg`): potten, kruiken en kommen zijn niet meer perfect rond
  (scheef, ongelijke rand, schilfers), met glazuurdruppels; de stapel op de Markt is rommeliger. Kijk bij de aardewerkkraam
  aan de westrij van de Markt.
- (2026-11-25) **Inhoud in rekwisieten** (zie `docs/lookdev/rekwisieten_inhoud.jpg`): karren op de erven met een lading hooi,
  open zakken met graan, kuipen met water (ook het bluswater bij de smidse). Het graan is nog te glad (verfijnpunt).
- (2026-11-25) **Verfijnronde 4:** de kramers op de Markt wisselen nu ongeveer elke 25 s van houding (praten, knikken,
  uitleggen, armen over elkaar), en de keien hebben rondere randen (zie `docs/lookdev/keien_zacht_laag.jpg`). Kijk op een
  werkdag rond 10 uur op de Markt (`ew.Weekday maandag`, `ew.Time 10`): ziet het wisselen er natuurlijk uit (geen schok)?
- (2026-11-24) **Markerless mocap** (roadmap "Eigen animaties maken", laatste stap): voeg de mocap-plugin van Epic via Fab toe
  en maak een kort testfilmpje (bv. iemand die zwaait of een zwaard heft, telefoon op statief, heel lichaam in beeld).
  Daarna zet ik de pijplijn op.
- (2026-11-24) **Schemering** (zie `docs/lookdev/schemering_uit_aan.jpg`, links oud, rechts nieuw): de straten kleuren na
  zonsondergang niet meer lila/roze, de lucht wel. Kijk eens op een herfstdag (`ew.Day 290`, `ew.Time 17.3`). Te grijs?
  `ew.TwilightSaturation 0.8` (1 = oud), magenta-correctie `ew.TwilightDemagenta` (0 = uit).
- (2026-11-24) **Straatvuil** (zie `docs/lookdev/straatvuil_v1.jpg`): stro, mest en plassen in de goot, op de Markt, bij de
  putten, mesthopen en deeldeuren. Plassen worden groter als het regent. Kijk eens bij de put op de Markt en in de straat
  naar de Dijkpoort. Mest is nog zwak (verfijnpunt).
- (2026-11-24) **3D-grond** (zie `docs/lookdev/grond_3d_uit_aan.jpg`, links uit, rechts aan): de keien op de Markt en in
  de straten zijn nu echt 3D (elke steen steekt uit, voegen diep), ook modder, paden, akkervoren, karrensporen en de goot.
  Kost ~1 ms op de Markt; daarvoor tekent DoelPC Nanite iets grover (`r.Nanite.DicingRate 8`). Loop eens over de Markt:
  mooi genoeg? Vergelijken: `r.Nanite.Tessellation 0` / `1`.
- (2026-11-23) **Verfijnronde 1:** op de werf ligt geen tweede zaag of schop meer, en zagen, schoffelen en mortel mengen
  zijn nu naadloze lussen (geen sprong meer om de 8 s). NPC's stoppen nu echt op hun werkplek (eerst ~50 cm ervoor). Kijk
  op een werkdag rond 7.30 uur op de werf (`ew.Weekday maandag`, `ew.Time 7.5`; ze lopen ~3 minuten vanaf de Markt).
- (2026-11-23) **NPC's goedkoper:** NPC's verder dan 12 m werken nu hun gezicht en kleding in hetzelfde ritme bij als hun
  lichaam en hun haar beweegt niet meer mee; uit beeld wordt hun haar niet bijgewerkt. Op de Markt: ~3 ms minder op de
  processor en ~1 ms minder op de grafische kaart. Van dichtbij (< 12 m) verandert er niets. Let eens op als iemand naar
  je toe loopt: verspringt de kleding rond 12 m? Vergelijken: `ew.NPCBodyLOD 0` (oud) / `1` (nieuw).
- (2026-11-23) **Gehuchten buiten de stad** (zie `docs/lookdev/gehuchten_spel.jpg` en het plan `gehuchten_plan.jpg`): 23 nieuwe
  erven, los om elkaar heen, met de deeldeuren naar de weg. **Zandkamp 40** staat op het adres (boerderij met hooiberg,
  moestuin, put, kar; een pad naar de Dorpsweg). Verder: Het Dorp (lint langs de Dorpsweg), Gaedsberg (west), Duister
  (zuidwest, aan de akkers), Zwijnenberg, Molecaten, Nieuwstad en buiten de Dijkpoort. Zes bewoners werken op hun erf
  (mest scheppen, hout, water, schoffelen); op zondag gaan die van Zandkamp en Het Dorp naar de kerk. Kijk op een werkdag
  rond 8 uur bij Zandkamp 40 (`ew.Weekday maandag`, `ew.Time 8`). Klopt de sfeer, en zijn het genoeg huizen?
- (2026-11-23) **Werkanimaties van Kimodo:** naast de timmerman (zagen) nu ook de **tuinvrouw** (schoffelt in de moestuin
  van de stadshof) en de **metselaar** (mengt mortel op de werf), zie `docs/lookdev/kimodo_werk_spel.jpg`. Kijk op een
  werkdag rond 7-9 uur (`ew.Weekday maandag`, `ew.Time 7.2`). Herken je wat ze doen?
- (2026-11-23) **De timmerman zaagt** (eerste zelfgemaakte animatie met Kimodo, zie `docs/lookdev/kimodo_zagen_spel.jpg`):
  kijk op de stadswerf op een werkdag rond 7-9 uur (`ew.Weekday maandag`, `ew.Time 7`). Ziet het eruit als zagen?
- (2026-11-23, gedaan) ~~**Hugging Face-token voor Kimodo**~~ (zelf animaties maken): account, toegang aanvragen tot
  meta-llama/Meta-Llama-3-8B-Instruct, leestoken in `C:/Users/jerem/.cache/huggingface/token` (Kladblok, "Alle bestanden").
  Daarna: `C:/ExoTools/kimodo/.venv/Scripts/python.exe Tools/Animation/kimodo_make.py --all` -> `blender -b --factory-startup
  -P Tools/Animation/bvh_to_fbx.py -- Saved/Kimodo` -> editor `setup_kimodo_retarget.py`.
- (2026-11-23) **Drukke Markt:** zeven kramers staan achter (of naast) hun kraam en kopers lopen van kraam naar kraam
  (zie `docs/lookdev/markt_mensen_spel.jpg`). Kijk op een werkdag rond 9-10 uur op de Markt (`ew.Weekday maandag`,
  `ew.Time 9.5`). Staan de kramers goed, en is het druk genoeg? Het kost ~4 fps op de Markt (64 -> 60 bij de meting).
  Iedereen heeft nog moderne kleding en er zijn maar twee gezichten (Taro en Ada): dat komt met het kledingpakket.
- (2026-11-22) **NPC's op afstand lopen vloeiender:** NPC's verder dan 12 m werden 30 of 15 keer per seconde
  bijgewerkt en stonden daartussen stil, waardoor hun voeten even meeschoven en terugsprongen. Nu schuift de pose er
  vloeiend tussendoor (gemeten: voeten glijden 6-8 keer minder, zelfde kosten). Kijk vanaf de Markt rond 7.30 uur naar NPC's
  op 15-40 m afstand. Zie je verschil? Vergelijken: `ew.NPCAnimInterp 0` (oud) / `1` (nieuw); het wisselt pas als een NPC
  van detail verandert (even wegkijken en terug).
- (2026-11-22) **Biodiversiteit klaar** (zie `docs/lookdev/biodiversiteit_heide_vlier_spel.jpg` en `knotwilg_voor_na.jpg`):
  **knotwilgen** in rijen langs de sloten en de beek (west/zuidwest van de stad), **vlier** bij erven en oevers, **jeneverbes**
  in groepjes op de heide (zuidwest) en de **heide van ver** is nu donker paarsbruin in plaats van bleek. Loop eens over de
  heide en langs een sloot: zijn de knotwilgen goed (scheuten zonder veel blad, het is november), en de groepjes jeneverbes
  groot genoeg? Te bleek/donker van ver: `Tint_HeideVer` in het landschapsmateriaal.
- (2026-11-21) **NPC's lopen rustiger:** ~140 cm/s (was 200, dat was 7,2 km/u) met passen van ~85 cm; elke NPC iets anders.
  Kijk eens bij de Markt rond 7.30-8 uur. Te traag of te snel? Live aanpassen met `ew.NPCWalkScale` (nu 0,7; 1 = als de
  speler). Trippelen is gemeten weg (`ew.NPCGait`).
- (2026-11-21) **Uit het water komen:** zwem naar een oever en loop eruit (bijv. de Streng bij de Dijkpoort of de IJssel).
  Zwemmen stopt nu zodra je voeten de bodem raken, en steile randjes aan de waterlijn zijn flauwer gemaakt. Lukt het
  ergens niet, maak dan een BugIt-opname op die plek.
- (2026-11-21) **Zwemmen v2** (zie `docs/lookdev/zwemmen_voor_na.jpg`, boven voor, onder na): je ligt nu lager en schuiner in
  het water (hoofd net erboven), armen en benen slaan in hetzelfde ritme, met Shift zwem je sneller en de slag versnelt
  mee. Probeer het in de gracht of de Streng. Te plat of te rechtop? Pas live aan met `ew.SwimLean` (nu 15) en
  `ew.SwimLift` (nu -30). Let ook op: kom je bij een steile oever het water nog uit (springen)?
- (2026-11-21) **Minder bloom** (zie `docs/lookdev/toren_bloom_voor_na.jpg`, boven voor, onder na): de felle lichtbollen in de
  torens waren bloom en lensflares. Bloom staat nu op 0,2 (was 0,675), lensflares uit. Kijk 's avonds of fakkels, het
  smidsvuur en kaarsen achter de ramen nog genoeg gloeien (`ew.Time 22`). Te vlak? Probeer `ew.BloomIntensity 0.4` in de
  console en zeg welke waarde je mooi vindt.
- (2026-11-21) **Rond over de stadsmuur** (zie `docs/lookdev/weergang_rond_spel.jpg`): via elke torentrap kom je op de
  weergang, en je kunt van poort tot poort lopen, door de torens heen. Bij de poorten en het kasteel houdt de weergang op
  (eindpijler). Opgelost onderweg: de Bolwerkstoren lag 0,4 m naast de weergang, een steiger van de werf stond voor de
  deur van de Bourgondische toren (nu 6 m verderop tegen de muur), een huisje stond tegen de deur van de Nyentoren (nu
  kleiner) en een smal pand bij de Vryentoren is weg. De stadsmuur liep dwars door de grote kasteeltoren; nu stopt hij
  tegen het kasteel. Loop eens een stuk: voelt het goed, en mis je een doorgang bij de poorten?
- (2026-11-21) **Torentrap naar de weergang** (zie `docs/lookdev/torentrap_spel.jpg`): in elke muurtoren loopt nu een houten
  trap langs de binnenmuur van de deur (stadskant) naar de balklaag op 5,2 m; daar ga je door een zijdeur de stadsmuur op.
  Probeer de Knoekertstoren (noordmuur, achter de huizen bij de Markt): voelt de trap goed (hij is vrij steil, ~33 graden)?
  Bekend: in de toren zweven nog felle witte vlekken (het oude punt "lichtplekken in de toren").
- (2026-11-20) **Smid aan het werk** (zie `docs/lookdev/smid_aambeeld_spel.jpg`): de smid bleef al een tijd op de Markt staan
  (hij verscheen bovenop een marktkraam). Nu staat hij om 7 uur aan het aambeeld te slaan, met de knecht ernaast; het
  aambeeld staat aan de andere kant van de werkplaats dan de hoefstal. Ook staan alle NPC's nu echt bij hun werk- of
  praatplek in plaats van 1,5 m ervoor. `ew.Time 7.5` bij de smidse.
- (2026-11-20) **Leven in de open ruimtes** (zie `docs/lookdev/npc_open_ruimtes_spel.jpg`): zes nieuwe NPC's. Op de **werf**
  mengt de metselaar mortel en pakt stenen, de timmerman slaat op de zaagbok, en de wachter van de **Waterpoort** opent de
  poort om 6 uur, staat overdag bij de kraan en sluit om 21.30 uur. Om 12 uur houden ze pauze bij de tonnen. In de
  **stadshof** wiedt de tuinvrouw en hoedt een man de varkens. Om **10 en 16 uur** praten ze met de buurvrouw bij de
  putwip achter het varkenshof. Op **zondag** gaan de metselaar en de timmerman na de kerk naar de **schuttersdoelen**;
  de smidsknecht en de koopman kijken toe. Probeer: `ew.Weekday zondag` + `ew.Time 12.5` (lopen duurt even), of door de
  week `ew.Time 10`. Nog zonder echte schiet-, zaag- en wiedanimaties, en zonder varkens (staat in de backlog).
- (2026-11-20) **Erven** (zie `docs/lookdev/erfregel_spel.jpg`): kale zij- en achtergevels hebben nu houtstapels en
  regentonnen; 15 achtererven hebben een kippenren, waslijn of mesthoop, met hier en daar een putwip (4 in de stad). De
  erven zijn vertrapt gras. Te veel, te weinig, of klopt het zo?
- (2026-11-20) **Open ruimtes** (zie `docs/lookdev/open_ruimtes_spel.jpg`): de kale zandvlakte in de zuidoosthoek is nu
  een **stadswerf** (achter de Waterpoort), een **boomgaard + moestuin** met put en bijen, een **varkenshof** en de aarden
  **wal** bij de Verkentoren. Tussen de grachten bij de Dorppoort liggen de **schuttersdoelen** (twee schietbanen met
  doelheuvels, keet met bogen, papegaaistang, bier op schragen). Loop er eens langs: klopt de sfeer? Twee dingen die ik
  zelf nog niet perfect vind: de appelbomen hebben wat ijl blad, en de doelheuvels (plaggen) zijn vrij donker gestreept.
- (2026-11-20) **Keuze fps (roadmap "Stap 3 naar 60 fps los"):** lopend door de stad nu **57 fps** (was 53-55), stilstaand
  60. De 3D-baksteen is goedkoper gemaakt zonder zichtbaar verschil. Verder kan het alleen met een kleinere minimum-
  resolutie (58 -> 50 %, iets zachter beeld in beweging), met DLSS (moet nog gedownload worden), of we accepteren 57.
  Wat kies je? Zie `docs/perf/2026-11-13_noodstop_10fps.md` stap 3d.
- (2026-11-20) **Kerkhof** (zie `docs/lookdev/kerkhof_7d_spel.jpg`): rond de Sint-Andreaskerk ligt nu een kerkhof met gras,
  houten kruizen en grafplanken, verse graven, een paar zerken en een stenen kruis, een vlechthek en twee hekpoorten (aan
  de Markt en bij het zuidportaal). Een muur kwam pas rond 1600 (zie `docs/research/KERKHOF_1535.md`). Klopt het beeld?
- (2026-11-20) **Markt diverser** (zie `docs/lookdev/markt_7a2_waren.jpg`): nieuw zijn een kruidenkraam (hangende kruiden,
  uienstrengen, koperen pannen), pluimvee (kippenkooien, manden eieren), fruit (appels, handkar), klompen, manden en touw.
  Genoeg variatie, of mis je nog iets (bv. vlees/worst, wol, ijzerwaren)?
- (2026-11-20) **Regenstrepen v2** (zie `docs/lookdev/regenstrepen_v2_spel.jpg`): per raam anders (8 soorten: zwak, eenzijdig,
  groen van algen, breed, witte kalkuitslag ...), per huis meer of minder verweerd, soms geen streep. Divers genoeg?
- (2026-11-20) **Hoofdroute** (zie `docs/lookdev/hoofdroute_7c_spel.jpg`): loop van de Dijkpoort naar de Markt. Huizen aan
  die route en rond de Markt hebben vaker een luifel, uithangbord, stoep, ton, houtstapel of bank. Te druk of goed?
- (2026-11-20) **Herberg** (zie `docs/lookdev/herberg_7b_spel.jpg`): voor de herberg staan nu tonnen, een tafel met twee
  banken, een drinkbak en een paal met ring voor paarden. Om ~19.30 uur zitten de smid, de knecht en een derde NPC er
  te drinken (`ew.Time 19.5`, ~1 minuut wachten). De kar van de smidse staat niet meer voor de herbergdeur. Goed zo?
- (2026-11-20) **Markt voller** (zie `docs/lookdev/markt_7a_spel.jpg`): 19 kramen in vier rijen (ook een rij voor de kerk),
  verkopers op een kleed op de grond, modderplekken rond put en paden, een tweede kar. Loop over de Markt: te vol of
  juist nog te leeg? Gemeten op de Markt: 54 fps (eerste meting met deze camera, dus geen vergelijking).
- (2026-11-20) **Set dressing rond de huizen** (zie `docs/lookdev/set_dressing_spel.jpg`): voor de huizen staan nu tonnen,
  bankjes, houtstapels (met hakblok), plukjes onkruid langs de voet en vertrapte modder voor de deur. De houtstapel heeft
  schors en kopse kanten met jaarringen en scheuren. Loop door een paar straten: te vol, te leeg, of goed? Zijn de kopse
  kanten van het hout niet te licht? (kleur: `CELLS` in `Tools/Textures/gen_kopshout.py`, tint `Kopshout` in
  setup_building_materials.py; hoeveelheden: `dress()` in hattem_houses.py)
- (2026-11-19) **Stenen dorpels en plinten** (zie `docs/lookdev/trim_steen_spel.jpg`): de zandstenen dorpels bestaan nu uit
  blokken met voegen en afgesleten, hier en daar geschilferde randen. Ook de zoutrand onderaan de muren is rustiger
  gemaakt. Goed zo, of moeten de schilfers/voegen sterker of zwakker?
- (2026-11-19) **Roet, vochtrand en herstelplekken** (zie `docs/lookdev/decals_v2_spel.jpg`): roet boven deuren
  (herberg en smidse zwaar, verder bij ~1 op 3 huizen), een vochtrand met witte zoutuitslag aan de voet van alle muren, en
  donkerdere herstelplekken boven bakstenen vensters. De regenstrepen op baksteen zijn nu ook beter zichtbaar (ze zakten
  weg achter de 3D-baksteen). Te sterk, te zwak of goed? (sterktes: `Verwering_Vocht` in setup_building_materials.py,
  texturen in `Tools/Textures/make_decals.py`).
- (2026-11-19) **Regenstrepen onder de vensters** (zie `docs/lookdev/regenstrepen_v1_voor_na.jpg`): onder elke vensterdorpel
  loopt nu een vuile streep met druiplijnen over de gevel (4135 stuks). Op baksteen subtiel, op witte kalk duidelijker.
  Te zwak, te sterk of goed? (sterkte: `DECALS` in `Tools/Unreal/setup_decals.py`).
- (2026-11-19) **Kerk: BugIt-fouten gerepareerd** (zie `docs/lookdev/kerk_bugit_voor_na.jpg`): de vensters en het portaal
  hadden onzichtbare zijkanten (je keek de kerk in) en de steunberen een losse schuine strook. Kijk op je twee BugIt-plekken
  of het nu goed is, en maak gerust nieuwe BugIts als je meer ziet.
- (2026-11-19) **Bouwset ronde 2 en shaders v2** (zie `docs/lookdev/bouwset_v2_shaders_v2_spel.jpg`): loop door een
  straat met vakwerkhuizen. Nieuw: muurankers, korbelen onder de uitkragingen, balkkoppen, schoorsteenkoppen met
  afdekplaat, luifels met schoren; voegen en pannendalen zijn donkerder/vuiler, en het glas verschilt per ruitje. Te veel
  of juist goed?
- (2026-11-18) **Kerk v3** (zie `docs/lookdev/kerk_v3_voor_na.jpg` en `kerk_v3_spel.jpg`): loop om de Sint-Andreaskerk.
  Nieuw: plint, gootlijst, schuine vensterdagkanten met ijzeren staven, plankendeuren met hengsels, ruwe tufsteen en
  steigergaten in de toren, galmborden, een dakruiter met klokje op het schip, kruisen en een haan. Past de dakruiter
  (een aanname, niet uit een bron), en is de toren niet te 'pokdalig' door de uitstekende tufblokken?
- (2026-11-17) **Scherpere textures in de hele stad** (zie `docs/lookdev/streaming_put_voor_na.jpg`): een engine-fout liet
  textures van huizen, muren en rekwisieten soms op een lage resolutie staan (de roze put op de Markt). Opgelost met
  `ew.StreamAudit`. Merk je dat gevels of daken nu scherper zijn, of zie je ergens nog een wazige vlek? Zeg waar.
- (2026-11-16) **Rekwisieten v3 op de Markt** (zie `docs/lookdev/rekwisieten_v3_spel.jpg` en `_voor_na.jpg`): de put
  (scheve bakstenen schacht, losse zandstenen rand, touw op de windas, plankendak met latten), tonnen/kuipen/haringvaten
  uit losse duigen, kramen met kromme palen en ongelijke planken met spijkers, manden met vlechtwerk. Loop over de Markt:
  te rommelig of juist goed?
- (2026-11-16) **Bruggen en beschoeiing v3** (zie `docs/lookdev/bruggen_v3_spel.jpg` en `bruggen_v3_voor_na.jpg`): loop
  over de Dorppoortbrug en kijk langs de beschoeiing bij een brug. Planken zijn ongelijk met kieren en spijkers, het dek zakt
  iets door, de leuning is niet meer strak, en de beschoeiing heeft drie varianten. Te rommelig of juist nog te netjes?
- (2026-11-16) **Leven in het hofje van de Dijkpoort** (zie `docs/lookdev/dijkpoort_hof_gameplay.jpg`): loop overdag van de
  brug naar binnen. De wacht spreekt je aan (ondertitel), met **E** praat je met hem of met de tolgaarder ("Tol betalen"),
  en het plakkaat naast de stadsboog kun je lezen (E, sluiten met E/Esc). Om 21.30 uur gaan ook de deuren van de voorpoort
  dicht. Zijn de teksten goed (toon, lengte)? Ze staan in `Config/EWGesprekken.json`, wijzigen mag (daarna `ew.ReloadGesprekken`).
- (2026-11-16) **Bolwerk bij de Dijkpoort** (zie `docs/lookdev/dijkpoort_bolwerk_spel.jpg`): een halfrond bolwerk in de
  gracht naast de oprit. Ga op de oprit door het hekje links (oostkant), de trap op naar het dek met de bus, en via het
  huisje de keldertrap af naar de geschutkelder met drie schietgaten. Is het niet te groot naast de voorpoort, en is de
  kelder licht genoeg (één lantaarn)?
- (2026-11-16) **Oprit bij de Dijkpoort** (zie `docs/lookdev/dijkpoort_oprit_spel.jpg`): de steile helling (36 %) van de
  voorpoort naar de brug is nu een bestrate oprit van 8 % tussen bakstenen keermuurtjes; de brug begint aan de stadskant
  0,9 m hoger en loopt flauw af naar het veld. Loop van het veld over de brug de stad in: voelt de overgang brug -> keien
  goed, en zijn de muurtjes niet te hoog (0,6 m)? Door Claude getest: hof -> brug -> veld en terug, geen haperingen.
  Ook nieuw: het bodemmasker wordt nu altijd volledig geladen; daardoor groeit er geen riet meer op plekken waar het
  niet hoort (zag je ergens riet/gras op een pad? Kijk of het nu weg is).
- (2026-11-15) **Voorpoort van de Dijkpoort** (zie `docs/lookdev/dijkpoort_voorpoort_spel.jpg` en `_blender.jpg`): kom
  vanaf de brug binnen: twee ronde torens, een hofje met keien, trappen naar de weergangen (oost en NW), lantaarn.
  Getest door Claude: van de brug tot in de stad (14 s lopen) en de oosttrap op tot de weergang (4,5 m). Klopt de maat
  van het hofje, en vind je de torens niet te hoog/dik naast de Dijkpoort? Het talud naar de brug is nog steil.
- (2026-11-15) **Feedback slagboom + traplopen verwerkt** (zie `docs/lookdev/feedback_slagboom_watertrap.jpg`): de
  slagboom is nu een draaiboom (horizontaal langs de berm, dicht in de gaffel aan de overkant); bij de Hoenwaardsche
  poort en de Dorppoort lag hij eerst naar de stad/over de brug. De watertrap heeft nu een onzichtbare helling: loop
  hem op en af en zeg of het nu menselijk oogt. Er groeit geen riet meer op de treden.
- (2026-11-15) **Slotpoort en Dorppoort** (zie `docs/lookdev/poorten_v4_slot_dorp.jpg`): de Slotpoort heeft de nok nu
  langs de muur, een wapensteen boven de boog en een vlaggetje; het valhek is weg (stak door het lagere dak). De
  Dorppoort heeft de trapgevel alleen nog aan de stadszijde; aan de veldzijde een borstwering met kantelen. Leest de
  Slotpoort nu als poort (en niet als kapel)? Mis je het valhek daar?
- (2026-11-15) **Waterpoort** (oost, zie `docs/lookdev/waterpoort_trap_steiger.jpg`): smallere doorgang (2,0 m) met
  eigen deurtjes, daarachter een pad naar een stenen trap de oever af en een steiger in de Streng. Loop de trap af tot
  op de steiger: lopen de treden prettig (24 treden, tot 21 cm hoog)? Is de steiger groot genoeg (3 x 8 m)?
- (2026-11-15) **Poortdoorgangen** (zie `docs/lookdev/poorten_v4_doorgang.jpg`): loop door de Dijkpoort en de
  Hoenwaardsche poort. Nieuw: gewelf met zandstenen kruisribben en sluitsteen, een deur naar de trap, een nis met een
  bank en schietgaten in de zijwanden. Voelt de doorgang nu als een plek waar je even blijft staan? Zijn de consoles
  (de stenen blokken onder de ribben) niet te groot? De deur naar de trap gaat nog niet open.
- (2026-11-14) **Rond de poorten** (zie `docs/lookdev/poorten_v4_omgeving.jpg`): waakhuisjes met lantaarn bij de
  Dorppoort (buitenste brug), Hoenwaard en Dijkpoort, slagbomen, schampstenen bij de bruggen, keien door de poorten,
  geen fakkelpalen meer. Kijk ook 's nachts (`ew.Time 22`): is één lantaarn per poort genoeg licht?
  Open punt: in één nachtopname vanuit het bolwerk stond een rooster boven het dak van de Nieuwstadpoort; de meting
  (`ew.Gates`) zegt dat het valhek goed onderin staat en van opzij was het niet te zien. Zie je het zelf? Zeg het.
- (2026-11-14) **Nieuwstadpoort v4 + bolwerk** (zuid): loop vanaf het veld over het bolwerk en de brug de stad in.
  Zie `docs/lookdev/poorten_v4_nieuwstad_bolwerk.jpg` (spel) en `_nieuwstad_blender.jpg` (stadszijde met traptoren).
  Bekend: de aarden kruin van het bolwerk (`MI_Leem`) oogt nog te glad en grijs (moet gras/aarde worden), het afdak
  boven de toegang is fors en de slagboom staat bijna rechtop. Vind je de houten weergang en het huisje passend?
- (2026-11-14) **Scherpte (TSR):** op advies van een agent (`docs/perf/2026-11-14_tsr_advies.md`) kiest het spel nu zelf
  tussen 58% en 67% (alleen in het losse spel). Zie je in de stad korrel of glinstering bij gras/bladeren in beweging? Zeg het.
- (2026-11-14) **Nieuwe stadspoorten:** loop langs de Hoenwaardsche poort (oost), Waterpoort, Nieuwstadpoort (zuid),
  Slotpoort (bij het kasteel) en Dorppoort (west). Zie ook `docs/lookdev/poorten_v3_veldzijde.jpg` en `_stadszijde.jpg`.
  Wat oogt nep of te nieuw? (Ze zijn nog strak: geen verwering zoals de muur v3.)
- (2026-11-14) **Bruggen en kades:** loop over een poortbrug (bv. Dorppoort, west). De bruggen zijn korter en lager
  (dek 0,75 m boven het water) en lopen van kade tot kade. Is het hoogteverschil van de kade naar de weg goed te lopen?
  (Door Claude getest: de boer loopt om 6.6 uur van zijn erf over beide Dorppoortbruggen naar de Markt, 9 min spel.)
  Ook nieuw: een pad van elke poort over de brug het veld in (de ronde vlekken voor de poorten zijn weg).
- (2026-11-13) **Prestatie:** druk op Play (start nu als apart venster) of dubbelklik `Speel Exoworld.bat` in de projectmap
  (zonder editor = snelst). Hoeveel fps heb je nu? Gemeten los: 57-58 fps op 1440p op de Markt (videogeheugen 5,1 GB);
  in de editor-viewport was het ~10 fps. NPC-haar is nu 'kaarten' i.p.v. losse haren: zie je verschil? Wil je toch in de editor spelen: kies dat via het pijltje naast Play.
- (2026-11-13) **Zijstraten:** nieuwe aangestampte aarde (grijsbruin met stro, geen hoefpatroon meer). Loop door een
  zijstraat bij de herberg en zeg of het te licht/droog is (`Tint_Pad` in het materiaal). Zie `docs/lookdev/grond_aangestampt.jpg`.
- (2026-11-13) **Stadspoorten 's nachts dicht:** `ew.Time 21.4 20` bij de Dijkpoort (stadszijde): de deuren draaien dicht,
  daarna valt het valhek. `ew.GateForce 1`/`0` om het meteen te zien, `ew.Gates` voor de stand. Kijk of het tempo goed voelt
  (deuren 6 s, valhek 8 s) en of de deuren niet te schoon zijn.
- (2026-11-13) **Drinken bij de herberg:** NPC's zitten nu te drinken en te proosten op de bank (vanaf ~18.30 uur, smid en
  knecht). In Hattem nog niet door Claude bekeken; op de testkaart: `ew.Time 12.5`, bank bij (-1500, 1650).
- (2026-11-13) **Smid:** `ew.Time 7.5` in Hattem bij de smidse of `ew.Time 6.5` op `L_Proving_Flat` (Testboer). Bekend:
  ook met Taro komt de hamer nu op het aambeeld. Let bij lopen/klimmen/zitten op vreemde armen: de handen volgen sinds
  vandaag de mannequin (`setup_metahuman_hands.py --off` zet het terug).
- (2026-11-12) **In het spel bekeken (sessie 20, door Claude):** huizen ronde 3 (265 assets, 0 mislukt), muurvarianten
  (135 stukken en torens, sluiten aan; één dunne naad tussen twee stukken gezien), kasteel (op maaiveld 4,10 m, in zijn
  gracht), 13 NPC's. Loop zelf langs: de westmuur bij de Dorppoort, het kasteel (Tinneplein), en volg de boer
  (`ew.Time 6.6`, hij loopt van zijn erf over de brug door de Dorppoort naar de Markt).
- (2026-11-12) **Nog niet gezien:** de krimpscheuren in de kalk vallen op loopafstand niet op (van dichtbij bekijken);
  een volledige dag van alle 13 NPC's; de laatste speltest (boerin vanaf het erf) werd na 6 minuten gestopt door
  geheugentekort, tot dan toe goed (beide over de brug en door de poort).
- (2026-11-12) **Beoordelen:** `docs/lookdev/` (huizen ronde 3, muur/toren v2 boven en v3 onder, kasteel, kalk met
  krimpscheuren). Het kasteel is grotendeels een keuze: alleen twee grote torens, 1404 en de dikke muren zijn bekend.
- (2026-11-11) **Huizen v3, ronde 1:** bekijk de voor/na-vellen in `docs/lookdev/` (links v2, rechts v3) en loop door
  Hattem. Zeg wat nog nep oogt. Zelf een foto van een oud Hattems huis maken helpt: goede vrije foto's zijn schaars.
- (2026-11-11) Sluisbrug bij de Dijkpoort: grond langs de gevel en zwemmen in de Streng (geen zweven meer). Fundering
  bij 009385: moestuin weg (pas na het importeren van de 23 huizen).
- (2026-11-08) Feedback 7-11: zie `Feedback/7-11-2026/_STATUS.txt` (8 punten opgelost maar graag zelf controleren; 10 al in `Feedback/klaar`).
- (2026-11-07) Beeld in beweging na de prestatie-instellingen (TSR High i.p.v. Episch): flikkeren dakpannen, vakwerk of bladeren nu meer?
- (2026-11-07) **Nieuwe huizen** in Hattem: loop door de straten en over de Markt. Zeg wat te nep, te vies, te schoon
  of te groen is. De boer loopt nu ook 's ochtends van zijn erf naar de Markt (west van de stad).
- (2026-11-07) Beoordeel op `L_Hattem_1535`: de **Markt** (overdag), de **heide** in het zuidwesten (paarsbruine hei,
  jeneverbes, keien), de **enk** bij de boerderijen west van de stad (akkerstroken met voren), en of het weiland nu niet
  te donker is (de wilde bloemen kregen een kleurcorrectie). Fakkels 's nachts: vlam weer geel (`ew.Time 22`).
- (2026-11-07) NPC's: `ew.NPCInfo`, `ew.Population`; ew.Save/ew.Load -> ze staan na het laden op hun plek.
- MetaHuman voor de speler (2026-11-06): druk op Play; de speler is nu Taro (Epic MetaHumans-sample). Wisselen met de
  console (F10 of `/`): `ew.Appearance` (volgende), `ew.Appearance Ada`, `ew.Appearance Speler`, `ew.Appearance -1`
  (mannequin). De eerste keer dat een uiterlijk verschijnt, is het even grijs (shaders compileren). Beoordeel lopen,
  rennen, klimmen, ladders, zitten en zwemmen.
- Prestatie (2026-11-06, L_Proving_Flat, DoelPC 1440p): Taro 48 fps (GPU 19,1 / GT 7,4 ms), mannequin 52 fps
  (GPU 17,4 / GT 5,0 ms; editor stond open tijdens deze meting). Een MetaHuman kost ~1,7 ms GPU + ~2,4 ms CPU.
- Na de reviews (2026-11-06) graag beoordelen: NPC-lopen (geen trippelpasjes meer?), zwemmen (beenslag), nieuwe modder,
  heide/weiland met wilde flora, lantaarns 's avonds, baksteen op de stadsmuur, horizon zonder 'zee'.
- NPC's (2026-11-06): in Hattem lopen 4 NPC's (smid, marktvrouw, boer, koster) een dagritme; begin op de Markt en
  zet de tijd met `ew.Time` (bv. 12 = middageten). `ew.NPCInfo` toont waar ze zijn. Ze doen nog niets op hun plek.
- Nacht (2026-11-06): fakkelpalen met vlam bij de poorten, smidsvuur en kaarslicht achter ~1/3 van de vensters
  (`ew.Time 22`, loop door een poort de stad in). Zeg of het te rood/donker/fel is.
- Heide (2026-11-06): zand is ~22% donkerder; kijk of het nu goed is in de ochtend (`ew.Time 7`, heide in het zuidwesten).
  Te donker/groen? Pas `Tint_Zand` aan of zeg het.
- Kerk (2026-11-06): loop op `L_Hattem_1535` langs de steunberen; je zou er nu niet meer doorheen moeten lopen.
- (2026-11-04) Nacht, regen, gras en toetsen getest door de gebruiker: "het werkt goed".
- Optioneel: loop door het blokmodel van Hattem (Play op `L_Hattem_1535`) en zeg wat er niet klopt of ontbreekt.
  In de editor zie je het landschap pas na *Load Region* (World Partition-venster).
- Optioneel: zelf proberen in PIE: G (neerleggen), F5, F9 -> het voorwerp ligt er nog (headless al getest).
- LocomotionAnimPack opnieuw toevoegen (kwam onvolledig binnen; mogelijk de oppak-animaties).
- DLSS-plugin van NVIDIA downloaden (fase 0), wanneer het uitkomt.

## Eerstvolgende stappen (fase 2)
**Stand 2026-11-25 (sessie 45, bedstee):** NPC's lopen hun huis in (NavLink per voordeur) en gaan in hun eigen bedstee
(AEWSeat-ligplek, SeatTag, ApproachOffset); alle 16 bewoners met een bedstee liggen er 's avonds in (echt liggend sinds de T-pose-fix in de Kimodo-retarget). Nieuw: `ew.NavCheck <x> <y> <z>`, `ew.CamNPC`. **Volgende:** lighouding
in beeld bijstellen (BED_PELVIS/BED_YAW in setup_hattem_deco.py), dan instap met MotionBricks; daarna roadmap: behoeftes
met voorwerpen (brood).
Nieuw (2026-11-26): NPC's hebben brood en stuivers, kopen brood, eten een broodje (in de hand), verdienen loon;
gedachtenlogboek (`ew.NPCThoughts`, Saved/EWGedachten.json). Open vragen voor de gebruiker: mocap-pakketten kopen?

**Stand 2026-11-25 (sessie 45, MotionBricks):** MotionBricks werkt lokaal (C:/ExoTools/motionbricks, `motionbricks_make.py`)
en de keten tot de mannequin werkt (`AS_KM_mb_test_walk`). Alle 25 bewoonde huizen hol + ingericht, Markt 52 fps.
**Volgende:** Kimodo-sleutelhoudingen (zitten op een bank, liggen in de bedstee) + MotionBricks-overgangen -> NPC gaat
echt zitten/liggen; daarna in het spel beoordelen. Vraag mocap-pakketten blijft open (minder dringend met MotionBricks).

**Stand 2026-11-25 (sessie 45, inboedel):** 3 proefhuizen ingericht (schouw met haardvuur, bedstee, kist, kruk, tafel/banken).
Keten: Blender `props_1535.py` -> export Props -> `hattem_houses.py -- --only '<ids>' --out ...Proef.blend` (deco-lijst) ->
editor `import_assets.py --filter SM_Prop_;setup_hattem_deco.py;QUIT_EDITOR`. **Volgende:** alle 25 bewoonde huizen
(INTERIOR_HOUSES uit bewoners.json) + prestatiemeting; daarna NPC's die in de bedstee gaan liggen (animatie nodig: zie de
vraag over mocap-pakketten).

**Stand 2026-11-25 (sessie 45, huizen binnen):** prototype 3 holle huizen werkt (vloer, plafond, open deur, collision met
deurgat); bewonersregister slaat weggelaten en poort-blokkerende panden over. **Volgende:** inrichting van die 3 huizen
(bedstee, schouw/haard met haardvuur, tafel/bank, kist, krukken) als rekwisieten + plaatsingsscript uit een kamerplan;
dan meten en uitbreiden.

**Stand 2026-11-25 (sessie 45, bewoners):** bewonersregister klaar (`build_hattem_bewoners.py` -> bewoners.json; setup_npcs.py
gebruikt het). **Volgende:** inrichting van één huis per soort (bedstee, tafel/bank, haard, kist; werkplek) + begaanbare
deur, opnames; daarna alle huizen. Vraag mocap-pakketten staat nog open.

**Stand 2026-11-25 (sessie 45, grip):** vingergrip klaar (SetHandGrip/ApplyGrip, pols rechtop bij vasthouden), fakkel
nu met dichte hand. **Volgende:** "Huizen toewijzen en inrichten" (stap 1: bewoners.json uit blockout.json). Vraag aan de
gebruiker over mocap-pakketten staat nog open.

**Stand 2026-11-25 (sessie 45, animatiebronnen):** onderzoek `docs/research/ANIMATIE_BRONNEN.md` klaar. **Vraag aan de
gebruiker:** mocap-pakketten kopen op Fab (voorstel: MC Village Life, MC Blacksmith, MetaHuman/Xsens motion library) of
alleen zelf opnemen met video-naar-mocap? Tot dan verder met wat geen aankoop nodig heeft: vingerkromming (grip fakkel/
rekwisieten), daarna "Huizen toewijzen en inrichten".

**Stand 2026-11-25 (sessie 45, fakkel):** "Fakkel in de hand" v1 werkt (T / D-pad omhoog, `ew.Torch`): model, licht, arm
via SetHandHoldIK. Opnieuw maken: Blender `props_1535.py` -> `Export-BlenderAssets.ps1 -Path Art\Blender\Era1500\Props\Props_1535.blend`
-> editor `py @Tools/Unreal/import_assets.py --filter SM_Prop_Fakkel_Hand;py @Tools/Unreal/setup_torch_input.py;QUIT_EDITOR`.
Open: grijphouding vingers (H), arm, lichtsterkte, regen, NPC-fakkels. **Volgende:** onderzoek animatiebronnen (internet),
de grijphouding kan daarin meegenomen worden.

**Stand 2026-11-25 (sessie 45, nieuwe wensen gebruiker):** vier nieuwe roadmappunten in fase 3 (huizen toewijzen en
inrichten; behoeftes met echte voorwerpen; zelf de route bepalen; non-verbaal gedrag + realistische animatie-varianten
met onderzoek op internet). **Volgorde (voorstel Claude):** (1) Fakkel in de hand (must, fase 2); (2) onderzoek
animatiebronnen (internet) - bepaalt hoe alle volgende animaties gemaakt worden; (3) huizen toewijzen + één huis per soort
inrichten; (4) behoeftes met voorwerpen (brood kopen/eten, slapen in bed); (5) eigen routes; (6) non-verbaal gedrag en
varianten; (7) economie met productieketens (eerst graan -> meel -> brood -> eten; per keten huis/NPC/animatie/asset); daarna "Werklus per werk-activiteit". Nieuw ook: NPC's praten onderling (taalmodel) en een gedachtenlogboek -> wensenlijst (stap 1 regelgebaseerd kan vroeg, bij de behoeftes met voorwerpen). De gebruiker zegt voortaan "/loop ga verder": alles staat hier en in de roadmap.

**Stand 2026-11-25 (sessie 45, keuzes gebruiker):** de vier open keuzes zijn beantwoord (DECISIONS 2026-11-25): (1) nacht
mag donker, **fakkel in de hand is een must** (nieuw roadmappunt, fase 2); (2) **>= 30 fps is voorlopig goed**, geen
kwaliteit inleveren; (3) **belichting fotorealistisch**; (4) **NPC's maken uiteindelijk zelf zinnen met een taalmodel**
(nieuw roadmappunt, eerst onderzoek). **Volgende:** "Fakkel in de hand", daarna de herberg/avond opnieuw beoordelen.

**Stand 2026-11-25 (sessie 45, einde loop):** verfijnronde 7: haardvuur in de herberg geplaatst, maar 's avonds is het hele
beeld zwart (algemene nachtbelichting) -> **de keuze "hoe donker mag een nacht zijn" blokkeert nu ook het beoordelen van
binnenlicht en avondanimaties.** Wacht op de gebruiker: (1) nacht/regennacht, (2) 60 fps vs kwaliteit, (3) belichting,
(4) speeltest NPC-zinnen. Zonder keuze verder met: "Werklus per werk-activiteit" (stap 1: tabel activiteit -> lus).

**Stand 2026-11-25 (sessie 45, vervolg 7):** animaties groep G/H opgenomen (`ew.CamNPC <naam>`, contactbladen in
docs/lookdev/animaties_*). Belangrijkste: werk zonder passende lus (nieuw roadmappunt "Werklus per werk-activiteit"),
herberg 's avonds binnen pikzwart (H). **Volgende:** "Werklus per werk-activiteit" stap 1 (tabel activiteit -> lus uit
setup_npcs.py, gaten), of eerst een verfijnronde (teller 3, H-punt herberglicht).

**Stand 2026-11-25 (sessie 45, vervolg 6):** animaties groep A (lopen/stilstaan) gemeten en beoordeeld (zie het verslag).
**Volgende:** groep G (werk: zagen/mortel/smid/vegen) en H (markt/herberg): opnames + metingen; daarna stemming in houding
via de bestaande lichaamslaag van UEWAnimInstance (vooroverhangen) gevoed door de gevoelens.

**Stand 2026-11-25 (sessie 45, vervolg 5):** "Animaties herzien" stap 1 (inventaris) klaar: `docs/reviews/2026-11-25_animaties.md`.
**Volgende:** stap 2-3 voor groep A (lopen/stilstaan van NPC's en speler): opnames met `ew.Cam`/`slomo`, voetglijden en
trippelen meten, trap/helling/hurken beoordelen, cijfer + prioriteit.

**Stand 2026-11-25 (sessie 45, vervolg 4):** roadmappunt "Gevoelens voor NPC's" **afgesloten** (stap 1-5; verslag
`docs/reviews/2026-11-25_gevoelens_test.md`). Verfijn-teller 3. **Volgende:** "Animaties herzien (groot project)", stap 1:
inventaris van alle animaties en waar ze gebruikt worden (`docs/reviews/<datum>_animaties.md`); daarna (na 3-4 punten)
een verfijnronde. Voor de gebruiker: de drie fase-2-keuzes (regennacht, 60 fps, belichting) en een speeltest van de
NPC-zinnen langs de Markt.

**Stand 2026-11-25 (sessie 45, vervolg 3):** gevoelens stap 4 (deels): wandeltempo naar energy/stemming, korte zinnen bij
langslopen (`Config/EWGevoelensZinnen.json`, `ew.NPCBark`). Houding/animatie per stemming hoort bij "Animaties herzien".
**Volgende:** stap 5: test met smid, marktvrouw en koster over een paar speldagen (`ew.NPCFeelSim`, keuzes, zinnen), daarna
het punt gevoelens afsluiten en een verfijnronde (teller 2 -> 3). Voor de gebruiker: langs de Markt lopen en de zinnen beoordelen.

**Stand 2026-11-25 (sessie 45, vervolg 2):** gevoelens stap 3 klaar: NPC's kiezen in hun vrije tijd met utility-scores
(`ChooseStop`, `ew.NPCWhy`, `ew.NPCChoose 0` = uit); persoonlijkheden in `setup_npcs.py`. **Volgende:** stap 4: zichtbaar maken
(houding/looptempo per stemming, korte zinnen per kwadrant, `ew.NPCFeel` bestaat al), daarna stap 5 (test smid, marktvrouw,
koster over een paar speldagen). Fase-2-keuzes (regennacht, 60 fps, belichting) wachten nog op de gebruiker.

**Stand 2026-11-25 (sessie 45):** fase 3 "Gevoelens NPC's" stap 2 klaar: C++ `UEWFeelingsComponent` (needs, factoren,
mood/energy, dopaminegeheugen, in de save v6), op alle 35 NPC's in Hattem, `ew.NPCFeel [naam]`, tests Exoworld.Feelings.*.
Verfijn-teller 2. De drie keuzes voor fase 2 (regennacht, 60 fps, belichting) wachten nog op de gebruiker. **Volgende:** stap 3:
dagritme kiest stops met utility-scores (Es: druk² x winst + 0,5 x verwachte dopamine; Über-Ich-regels; Ich: haalbaar,
+15 % volhouden, top 3 gewogen), uitgaande van de vaste stops als "plicht"-opties; daarvoor eerst het verfijnpunt
`ew.NPCFeelSim` (gevoelens doorrekenen zonder te lopen) om te kunnen tunen. *(Gedaan, vervolg: `ew.NPCFeelSim <uren> [naam]`;
tussendoor eten in eetvakken; 120 uur: mood gem. 0,49-0,70 voor alle 35 NPC's. Volgende is nu stap 3.)*

**Stand 2026-11-25 (sessie 44, einde; gebruikslimiet):** fase 2 wacht op drie keuzes van de gebruiker (regennacht, 60 fps
vs kwaliteit, belichting); de rest van fase 2 staat op 'later'. **Volgende:** fase 3 "Gevoelens NPC's" stap 2: C++
`UEWFeelingsComponent` (ExoworldGameplay) volgens GEVOELENS_NPC.md §3.1-3.4: factoren hunger/rest/calm/company/new/make +
joy-voorraad, needs, mood/energy per speluur (uur = DayOfYear*24 + GetTimeOfDay), dopaminegeheugen (sleutel need+handeling+
zone+gezelschap, m = 1-(6/7)(1-e^(-h/5)), h halveert per 72 u, 2x origineel na 168 u, geschaald met calm), activiteit uit
UEWDailyRoutineComponent::GetActivity() (Slapen/Werken/Eten/Drinken/Kerk/Praten/Markt/Thuis ...), getallen als UPROPERTY,
`ew.NPCFeel`. Daarna in de save (population-record).
**Stand 2026-11-25 (sessie 44, vervolg 10):** wind op doek klaar (C++ MPC Wind; editor `setup_weather_assets.py --materials --quit`,
dan `setup_wapper_materials.py`; Blender market/erf/doelen -> export -> import). Regennacht wacht op de keuze van de gebruiker.
Verfijnronde 6 klaar (landmask + groundmask3 -> editor landschapsmateriaal, scatter). Verfijn-teller 0.
**Stand 2026-11-25 (sessie 44, vervolg 8):** "Landschap" af (dijkvorm, zie roadmap voor de keten). Verfijn-teller 3.
**Volgende:** het eerstvolgende open punt van fase 2 (of eerst een verfijnronde na het volgende punt).
**Stand 2026-11-25 (sessie 44, vervolg 7):** "Regen onder daken" klaar (C++ EWTimeWeatherSubsystem; `build_hattem_groundmask3.py`
-> editor `setup_landscape_material.py`, dan apart `setup_weather_assets.py --rebuild --materials --quit`). Dijkonderzoek klaar
(`docs/research/DIJKEN_1535.md`). **Volgende:** "Landschap: dijkvorm" volgens dat voorstel. Verfijn-teller 2.
**Stand 2026-11-25 (sessie 44, vervolg 6):** water-punt afgesloten (plassen op paden nagekeken; grond onder daken droog:
`build_hattem_groundmask3.py` -> editor `setup_landscape_material.py`). Onderzoek dijken 1535 loopt (ontwerper-agent ->
`docs/research/DIJKEN_1535.md`), daarna "Landschap: dijkvorm". Open: "Regen onder daken" (a-c).
**Stand 2026-11-25 (sessie 44, vervolg 5):** verfijnronde 5 klaar (C++ cvar `ew.NPCAltAnims`; graan: `gen_materials_1535.py
Graan` -> editor `reimport_gen_textures.py Graan;setup_prop_materials.py`; markt: `market_1535.py` -> export -> `import_assets.py
--filter SM_Markt_Aardewerk`). Verfijn-teller 0. **Volgende:** het eerstvolgende open punt van fase 2 in de roadmap.
**Stand 2026-11-25 (sessie 44, vervolg 4):** "PCG-regels" af (schaapskooi). Opnieuw: Blender `hattem_farm.py` -> export
`Hattem_Boerderijen.blend` -> `build_hattem_blockout.py` -> `build_hattem_landmask.py` -> `build_hattem_groundmask3.py` ->
`build_hattem_scatter.py` -> editor apart: `import_assets.py --filter SM_Schaapskooi;setup_hattem_blockout.py --landmarks-only`,
`setup_landscape_material.py`, `setup_hattem_scatter.py`. Verfijn-teller 4: **volgende is een verfijnronde** (H/M-punten).
**Stand 2026-11-25 (sessie 44, vervolg 3):** "Gebouwen realistischer (v2)" afgesloten (muurankers). Opnieuw: `hattem_houses.py
--kit all` (2,5 min; alleen huizen_kit.json verandert, huismeshes gelijk -> geen export nodig) -> editor
`setup_hattem_kit.py;QUIT_EDITOR`. Verfijn-teller 3. **Volgende:** het eerstvolgende open punt van fase 2
("PCG-regels: bosrand, hagen, ..."), of eerst een verfijnronde als de teller 4 wordt.
**Stand 2026-11-25 (sessie 44, vervolg 2):** rekwisieten v2 d klaar, daarmee "Rekwisieten realistischer (v2)" af. Opnieuw:
Blender `props_1535.py` en `market_1535.py` -> Export beide .blend -> editor `import_assets.py --filter SM_Prop_;
import_assets.py --filter SM_Markt_`. Textuur: `python Tools/Textures/gen_materials_1535.py Aardewerk` -> editor
`reimport_gen_textures.py Aardewerk`. Verfijn-teller 2. **Volgende:** "Gebouwen realistischer (texturen en detail, v2)".
**Stand 2026-11-25 (sessie 44, vervolg):** rekwisieten v2 c (inhoud) klaar. Opnieuw: Blender `props_1535.py` ->
`Export-BlenderAssets.ps1 -Path Art\Blender\Era1500\Props\Props_1535.blend` -> editor `setup_prop_materials.py;import_assets.py
--filter SM_Prop_` -> `python Tools/Terrain/build_hattem_blockout.py` -> editor `setup_hattem_blockout.py --props-only;
setup_hattem_market.py --no-import`. Verfijn-teller 1. **Volgende:** rekwisieten v2 d (aardewerk en manden v2, rommelige plaatsing).
**Stand 2026-11-25 (sessie 44):** verfijnronde 4 klaar (C++ EWDailyRoutineComponent AltAnimations; editor apart
`setup_landscape_material.py` en `setup_npcs.py --map hattem --quit`). Verfijn-teller 0. **Volgende:** het eerstvolgende
open punt van fase 2 in de roadmap.
**Stand 2026-11-23 (sessie 42, vervolg 2):** visuele review c1 (middengoot) klaar: `build_hattem_groundmask3.py` -> editor
`setup_landscape_material.py`. **Volgende:** c2 (mest, stro, plassen bij putten), dan d/e. Verfijn-teller 3 (na het volgende
afgeronde punt een verfijnronde).
**Stand 2026-11-23 (sessie 42, vervolg):** visuele review a (landschap altijd geladen: editor `setup_hattem_horizon.py --quit`)
en b (`Tint_Keien`: editor apart `setup_landscape_material.py`, opslaan, sluiten; C++ `ew.LocalExposureHighlight/Shadow`) klaar.
Verfijn-teller 3. **Volgende:** visuele review c (straten: goot, mest, stro, plassen), dan d/e (avond, pop-in nakijken).
**Stand 2026-11-23 (sessie 42):** NPC's goedkoper stap 3 (alleen C++: EWDailyRoutineComponent `SetAnimSingle`/`RefreshAnimSingle`,
cvar `ew.NPCAnimSingle`; `ew.NPCInfo` toont "alleen lus"). Animation op de Markt -1,1 ms. Verfijn-teller 2. **Volgende:** het
eerstvolgende open punt van fase 2 in de roadmap (rest van "NPC's goedkoper" = EndOfFrameUpdates/Mass staat als later).
**Stand 2026-11-23 (sessie 41, vervolg 3):** NPC's goedkoper stap 2 (alleen C++: EWDailyRoutineComponent `SleepMovement`/
`RefreshMoveSleep`/`SetAnimFrozen`, cvar `ew.NPCMoveSleep`; `ew.NPCCost` 32-256; `ew.NPCInfo` toont beweging/modus/bezig;
csv_segments.py `--gt N`). Meten in de stabiele toestand: 8 opwarmstukken vóór nieuw/oud (zie SESSION_LOG). **Volgende:** rest
van "NPC's goedkoper" (mannequin-AnimBP bij staand werk) of het volgende open punt van fase 2.
**Stand 2026-11-23 (sessie 41, vervolg 2):** verfijnronde 1 klaar. Lussen: `python Tools/Animation/make_loop.py
Saved/Kimodo/<x>/<naam>.bvh` -> `bvh_to_fbx.py` -> editor `setup_kimodo_retarget.py --only <naam>L` -> `kimodo_grip.py --anim
AS_KM_<naam>L [...]`. C++: precieze plekken zonder overlap-stop. **Volgende:** roadmap "NPC's goedkoper op de game thread",
rest (mannequin/GASP-AnimBP).
**Stand 2026-11-23 (sessie 41, vervolg):** "NPC's goedkoper op de game thread" stap 1 klaar (alleen C++: EWAppearanceComponent
`CollectExtras`/`ApplyBodyDetail`, cvar `ew.NPCBodyLOD`, meetcommando `ew.NPCCost <masker>|list`; csv_segments.py toont nu GT/RT).
Meten: `Run-ABTest.ps1 -Cam "5500 1200 700 -8 -90 75" -Time "9.5 0" -Variants "nieuw=ew.NPCBodyLOD 1|oud=ew.NPCBodyLOD 0|..."`.
Verfijn-teller 3: **volgende is een verfijnronde** (H-punten eerst: losse schop/zaag op de werf, naadloze werklussen), daarna
de rest van "NPC's goedkoper" (mannequin/GASP).
**Stand 2026-11-23 (sessie 41):** **Meer huizen en gehuchten** klaar (stap e, Melatenhuis/versterkt huis/veerhuis, staat
als 'later'). Opnieuw, in volgorde: `blender -b --factory-startup -P Tools/Blender/generators/hattem_farm.py` -> `Export-BlenderAssets.ps1
-Path Art\Blender\Era1500\Architecture\Hattem_Boerderijen.blend` -> `python Tools/Terrain/build_hattem_gehuchten.py` (schrijft
gehuchten.json en werkt blockout.json bij) -> `build_hattem_landmask.py` -> `build_hattem_groundmask3.py` -> `build_hattem_scatter.py`
-> editor `import_assets.py --filter SM_Boerderij_;setup_hattem_blockout.py --farms-only;setup_hattem_blockout.py
--props-only;setup_hattem_market.py --no-import` -> apart `setup_landscape_material.py` (opslaan, sluiten) -> `setup_hattem_scatter.py;
setup_npcs.py --map hattem`. Opnames: `Saved/ew_cams_gehuchten.txt` (`-ExecCmds`). Verfijn-teller 2. **Volgende:** het eerstvolgende
open punt van fase 2 in de roadmap.
**Stand 2026-11-23 (sessie 40, vervolg 5):** Kimodo-inzet klaar (zagen, schoffelen, mortel). C++: UEWHeldPropComponent
hangt een voorwerp met steel aan de onderste hand. `setup_hattem_erven.py`: hekje telt niet mee voor de navmesh.
`kimodo_grip.py --hand both --wrist 0` voor gereedschap in twee handen. Opnieuw: zie vervolg 3 + `props_1535.py` (schoffel)
-> export -> `import_assets.py --filter SM_Prop_Schoffel`. Verfijn-teller 1. **Volgende:** roadmap "Meer huizen en
gehuchten buiten het centrum" (markerless mocap wacht op de gebruiker).
**Stand 2026-11-23 (sessie 40, vervolg 3):** eerste Kimodo-animatie in het spel: **timmerman zaagt**. Keten:
`C:/ExoTools/kimodo/.venv/Scripts/python.exe Tools/Animation/kimodo_make.py --all [--only naam]` -> `blender -b
--factory-startup -P Tools/Animation/bvh_to_fbx.py -- Saved/Kimodo/<naam>` (kiezen: `preview_motion.py`) -> editor
`setup_kimodo_retarget.py --only <naam>;kimodo_grip.py --anim AS_KM_<naam>_NN;setup_npcs.py --map hattem`.
**Volgende:** schoffelen (tuinvrouw, schoffel nog maken) en mortel mengen (metselaar, schop bestaat).
**Stand 2026-11-23 (sessie 40, vervolg 2):** Kimodo geïnstalleerd (`C:/ExoTools/kimodo`), pijplijn BVH -> FBX -> UEFN
getest. Wacht op het Hugging Face-token (zie boven). Intussen verder met de roadmap ("Meer huizen en gehuchten").
**Stand 2026-11-23 (sessie 40, vervolg):** onderzoek **eigen animaties maken** (`docs/research/ANIMATIES_MAKEN.md`),
nieuw roadmappunt vóór "Meer huizen en gehuchten". **Volgende:** Kimodo installeren en testen.
**Stand 2026-11-23 (sessie 40):** **Markt mooier** afgevinkt (meer mensen: 7 kramers, 3 marktgangers, marktbezoeken
verdeeld over 34 koperplekken). Opnieuw: editor `setup_npcs.py --map hattem` (kramen: `setup_hattem_market.py --no-import`,
opstelling in `Tools/Unreal/market_layout.py`). C++: `ew.NPCHideTag <tag> [1|0]` (A/B-meting; de nieuwe NPC's hebben tag
`EWMarktExtra`). Nieuw roadmappunt "NPC's goedkoper op de game thread". **Volgende:** roadmap fase 2, volgend open punt na
"Markt mooier" ("Meer huizen en gehuchten buiten het centrum").
**Stand 2026-11-22 (sessie 39, vervolg):** **NPC-animatie op afstand vloeiender** klaar (alleen C++: EWAppearanceComponent
`TickAnimRate`/`ew.NPCAnimInterp`, aangeroepen vanuit AEWCharacter::Tick; `ew.NPCGait` meldt nu "pose bevroren %" en "extern").
Test: zie SESSION_LOG. **Volgende:** roadmap "Markt mooier" (vooral meer mensen).
**Stand 2026-11-22 (sessie 39):** **Biodiversiteit** klaar (knotwilg, vlier, jeneverbes-groepjes, donkere heide van ver).
Opnieuw: `python Tools/Vegetation/make_leaves.py` -> `twigs_1535.py` + export -> editor `setup_trees_pve.py --only
SK_Vlier_A,SK_Vlier_B --quit`; `blender -b --factory-startup -P Tools/Blender/generators/knotwilg_1535.py` ->
`Export-BlenderAssets.ps1 -Path Art\Blender\Era1500\Vegetation\Knotwilg_1535.blend` -> editor `import_assets.py --filter
SM_Knotwilg_ --quit`; `python Tools/Terrain/build_hattem_scatter.py` -> editor `setup_hattem_scatter.py --quit`; editor apart
`setup_landscape_material.py` (zonder --quit: daarna opslaan en sluiten). **Volgende:** roadmap "NPC-animatie op afstand
vloeiender", daarna "Markt mooier" (vooral meer mensen).
**Stand 2026-11-21 (sessie 38, vervolg 5):** "Alle modellen v3" nagelopen: inhoudelijk klaar (Poorten v4 en 3D-baksteen
afgevinkt; open zijn alleen beoordelingen door de gebruiker en stap 8 als keuze). **NPC-loopanimatie** klaar (alleen C++:
`ew.NPCGait` in EWDailyRoutineComponent.cpp, `ew.NPCWalkScale` 0,7 in EWCharacter.cpp). **Volgende:** roadmap
"Biodiversiteit" (bezig, rest: jeneverbes in groepjes, donkerdere heidebodem, knotwilg/vlier) of het nieuwe punt "NPC-animatie
op afstand vloeiender"; daarna "Markt mooier" (vooral meer mensen).
**Stand 2026-11-21 (sessie 38, vervolg 4):** **uit het water komen** klaar. C++ (EWCharacter: `SwimGroundContact`,
`SwimStartDepth` 150) + hoogtekaart stap 4f (`BANK_LIMIT_*`). Opnieuw: `python Tools/Terrain/build_hattem_heightmap.py` ->
`build_hattem_water.py` -> editor `update_hattem_heights.py --quit` en `setup_hattem_water.py --quit` (begroeiing hoeft niet:
geen exemplaar op opgehoogde grond). Test: zie SESSION_LOG (drie `ew.TestRoute`-routes). **Volgende:** roadmap "Alle
modellen v3" (lopende reeks) / de rest van fase 2 in volgorde.
**Stand 2026-11-21 (sessie 38, vervolg 3):** **zwemanimatie** klaar (alleen C++: EWCharacter, EWAnimInstance, `ew.Cam ... show`
in EWTestCommands). Testplek: oever bij de Streng, route en camera's in SESSION_LOG. **Volgende:** roadmap "Uit het water
komen bij steile oevers" (net toegevoegd), daarna "Alle modellen v3" (lopende reeks) / de rest van fase 2 in volgorde.
**Stand 2026-11-21 (sessie 38, vervolg 2):** **Toren: belichting** klaar (`ew.BloomIntensity` 0,2, `ew.LensFlare` 0 in
EWTimeWeatherSubsystem.cpp; alleen C++, geen assets). **Volgende:** roadmap "Zwemanimatie verfijnen".
**Stand 2026-11-21 (sessie 38, vervolg):** **weergang rond** klaar. Opnieuw (volgorde!): `python Tools/Terrain/build_hattem_walls.py`
(torenvloer = weergang, kasteelonderbreking) -> `build_hattem_heightmap.py` (deurpaden lezen de torenhoogte) -> nog eens
`build_hattem_walls.py` (stabiel, < 1 cm) -> `hattem_walls.py` + export -> editor apart `update_hattem_heights.py --quit`
en `setup_hattem_walls.py --walls-only --quit`. Huizen: `hattem_houses.py --kit all` -> export -> editor `import_assets.py
--filter SM_Huis_;remove_dropped_houses.py;setup_hattem_kit.py;setup_hattem_deco.py;setup_hattem_erven.py
--no-import;setup_npcs.py --map hattem`. Test: `python Tools/Scripts/weergang_routes.py --exec 35 40` -> `-game
-ExecCmds="ew.After 22 walk,<Saved/ew_weergang_exec.txt>"` -> `--check <log>`. **Volgende:** roadmap "Toren: belichting"
(witte lichtplekken in de toren), daarna zwemanimatie.
**Stand 2026-11-21 (sessie 38):** **torentrap** klaar (roadmap "Trap naar de weergang"), plus torendeuren in de hoogtekaart.
Opnieuw: `blender -b --factory-startup -P Tools/Blender/generators/hattem_walls.py` -> `Export-BlenderAssets.ps1 -Path
Art\Blender\Era1500\Architecture\Hattem_Muren.blend` -> editor `setup_hattem_walls.py --walls-only --quit`; hoogtes:
`python Tools/Terrain/build_hattem_heightmap.py` -> editor `update_hattem_heights.py --quit`. Nieuw testcommando
`ew.TestRoute x0 y0 x1 y1 ... [walk] [shots]` (loopt langs punten, logt hoogte per punt; na `BugItGo` eerst `walk`, want
BugItGo zet ghost aan). **Volgende:** roadmap "Weergang rond lopen" (van toren naar toren over de muur).
**Stand 2026-11-20 (sessie 37, vervolg 3):** smid staat weer aan het aambeeld (Markt-punt, aankomststraal 20 cm voor
werkplekken, aambeeld weg van de hoefstal). Opnieuw: editor `setup_npcs.py --map hattem`. Let op: E: is een trage HDD,
zet daar geen Unreal-caches neer. **Volgende:** het eerstvolgende open punt van fase 2 in de roadmap.
**Stand 2026-11-20 (sessie 37, vervolg 2):** **NPC-routines open ruimtes** klaar (C++: weekdagen + `Days` per stop,
`ew.Weekday`). Opnieuw: build -> editor `setup_hattem_gates.py` (Waterpoort met wachter) en `setup_npcs.py --map hattem`.
Droogtest zonder Unreal: zie SESSION_LOG (nep-`unreal` + `hattem_npcs()`). **Volgende:** roadmap "Smid vindt geen pad
naar het aambeeld", daarna het volgende open punt van fase 2.
**Stand 2026-11-20 (sessie 36):** roadmap 6 (set dressing) **klaar** en in het spel bekeken; houtstapel v2 (schors,
kopshout-atlas). Opnieuw: `python Tools/Textures/gen_kopshout.py` -> `kit_houses_1535.py` + `props_1535.py` -> export
(Kit_Huizen_1535.blend, Props_1535.blend) -> editor `py @Tools/Unreal/setup_building_materials.py` (apart) -> `import_assets.py
--filter SM_Kit_Brandhout` + `--filter SM_Prop_Hakblok` -> `setup_decals.py;setup_hattem_deco.py`. GPU 15,07 ms, 60 fps.
**Volgende:** roadmap 7 (detail naar de hoofdgebouwen: Markt, kerk, herberg, hoofdroute).
**Stand 2026-11-20 (sessie 36, vervolg):** stap 7 opgedeeld in 7a-7d; **7a Markt** klaar. Opnieuw: `market_1535.py` ->
`Export-BlenderAssets.ps1 -Path Art\Blender\Era1500\Props\Market_1535.blend` -> editor `py @Tools/Unreal/setup_hattem_market.py
--quit`. Opnames van de Markt op ooghoogte: `ew.Cam <x> <y> 700 -8 <yaw> 75` (maaiveld ~5,3 m). **Volgende:** 7b herberg.
**Stand 2026-11-20 (sessie 36, vervolg 2):** **7b herberg** klaar. Opnieuw: `kit_houses_1535.py` -> export bouwset ->
`import_assets.py --filter SM_Kit_Paal_Ring` / `SM_Kit_Drinkbak`; `hattem_houses.py --kit all` (schrijft huizen_deco.json)
-> editor `setup_hattem_deco.py;setup_npcs.py --map hattem`; rekwisieten: `python Tools/Terrain/build_hattem_blockout.py`
-> editor `setup_hattem_blockout.py --props-only;setup_hattem_market.py --no-import`. Camera's: `Saved/ew_cams_herberg.py`.
**Volgende:** 7c hoofdroute.
**Stand 2026-11-20 (sessie 36, vervolg 3):** **7c hoofdroute** klaar (`main_street()` in hattem_houses.py). Opnieuw:
`hattem_houses.py --kit all` -> `Export-BlenderAssets.ps1 -Path Art\Blender\Era1500\Architecture\Hattem_Huizen.blend` (~16 min)
-> editor `import_assets.py --filter SM_Huis_;setup_hattem_kit.py;setup_hattem_deco.py;setup_npcs.py --map hattem`.
**Volgende:** 7d kerkomgeving (kerkhof).
**Stand 2026-11-20 (sessie 36, vervolg 4):** feedback verwerkt: 7a3 regenstrepen v2 en 7a2 Markt diverser klaar. Opnieuw markt:
`market_1535.py` -> export Market_1535.blend -> editor `setup_hattem_market.py --quit`. Snel een model bekijken zonder Unreal:
`Tools/Scripts/render_collection.py` (Blender Workbench-render van één collectie). **Volgende:** 7d kerkomgeving.
**Stand 2026-11-20 (sessie 36, vervolg 5):** **7d kerkhof** klaar; daarmee is stap 7 af. Opnieuw: `python
Tools/Terrain/build_hattem_blockout.py` -> `build_hattem_landmask.py` + `build_hattem_groundmask3.py` -> `kerkhof_1535.py` ->
export Kerkhof_1535.blend -> editor apart `setup_landscape_material.py`, dan `setup_hattem_kerkhof.py --quit`.
**Stand 2026-11-20 (sessie 37, vervolg):** **Erfregel** klaar. Opnieuw: `python Tools/Terrain/build_hattem_erven.py`
(erven.json + erven_preview.png) -> `build_hattem_landmask.py` -> editor apart `setup_landscape_material.py`, dan
`setup_hattem_erven.py --no-import`. **Volgende:** roadmap "NPC-routines open ruimtes".
**Stand 2026-11-20 (sessie 37):** **Open ruimtes invullen** klaar (roadmap). Opnieuw, in volgorde: `python
Tools/Terrain/build_hattem_heightmap.py` (OPEN_FILL) -> `build_hattem_blockout.py` (OPEN_SPACES/OPEN_PATHS) ->
`build_hattem_landmask.py` + `build_hattem_groundmask3.py` -> `build_hattem_scatter.py` (categorie tuin) -> Blender
`erf_1535.py` + `doelen_1535.py` -> export Erf_1535.blend / Doelen_1535.blend -> appelboom: `make_leaves.py`, `twigs_1535.py`
+ export, editor `setup_trees_pve.py --only SK_Appel_A,SK_Appel_B --quit` -> editor **elk apart**:
`update_hattem_heights.py`, `setup_landscape_material.py`, `setup_hattem_scatter.py`, `setup_hattem_erven.py` (maakt ook
MI_Moppen/Lei/Mest/Verf_*). **Volgende:** roadmap "Erfregel" (rest van open ruimtes), daarna de NPC-routines.
**Stand 2026-11-20 (sessie 36, vervolg 6):** fps stap 3d: Nanite-instellingen in DoelPC, lopend 57 fps; rest is een keuze
(zie Wacht op de gebruiker). Gereedschap: `Tools/Scripts/Run-ABTest.ps1` + `csv_segments.py`.
**Volgende (eerder):** roadmap stap 8 van de huizen ("laatste 10 %": Fab-kit of handwerk) is een keuze; het eerstvolgende open
punt bovenaan fase 2 is "Stap 3 naar 60 fps los" (uitgesteld tot na de modulaire huizen, die nu klaar zijn).
**Stand 2026-11-20 (sessie 35, vervolg):** roadmap 6 (set dressing) half: generator + `setup_hattem_deco.py` klaar,
eerste plaatsing in het spel bekeken. **Nog draaien:** editor `py @Tools/Unreal/setup_decals.py;py
@Tools/Unreal/setup_hattem_deco.py` (grotere onkruidplukjes, sterkere modder, onkruid als instanties), dan opnames
(`Saved/ew_cams_deco.py` -> `Saved/ew_cams_deco.txt`) en een meting. De vorige poging bleef hangen op "Waiting for
ZenServer" (geheugendruk; Claude Code stopte de wachttaak).
**Stand 2026-11-19 (sessie 35, vervolg):** roadmap 4c klaar: zandsteen-trim-sheet (`gen_trim_steen.py`) op dorpels,
plinten en afdekplaten (`trim_uv` in hattem_houses.py, MI_ZandsteenTrim, `VerschuifV` 0,5 tegen de V-omkering van de FBX).
Opnieuw: `python Tools/Textures/gen_trim_steen.py` -> editor `setup_building_materials.py` -> `hattem_houses.py --kit all`
-> export -> `import_assets.py --filter SM_Huis_`. Unreal start ik nu via WMI (los van de shell; Claude Code stopte bij
geheugendruk anders ook de editor). **Volgende:** roadmap 6 (set dressing rond de huizen).
**Stand 2026-11-19 (sessie 35):** **decals v2** (roadmap 4b): roet boven deuren en herstelplekken als vlakjes, vochtrand
in de muur-shader; M_EW_MeshDecal schuift vlakjes 6 cm naar de camera (3D-baksteen stak erdoorheen). GPU 15,00 ms.
Opnieuw: `python Tools/Textures/make_decals.py` -> editor `py @Tools/Unreal/setup_building_materials.py` (apart) ->
`py @Tools/Unreal/setup_decals.py` -> `kit_houses_1535.py` -> `hattem_houses.py --kit all` -> export bouwset ->
`import_assets.py --filter SM_Kit_` + `setup_hattem_kit.py` (19.220 onderdelen).
**Volgende:** roadmap 4c (trim sheet voor lijsten/dorpels/balkranden), daarna 6 (set dressing rond de huizen).
**Stand 2026-11-19 (sessie 34):** kerkfouten uit BugIt gerepareerd; **decals v1** (regenstrepen, roadmap 4a) in het spel.
Opnieuw: `python Tools/Textures/make_decals.py` -> editor `py @Tools/Unreal/setup_decals.py` (vóór de bouwset-import) ->
`kit_houses_1535.py` -> `hattem_houses.py` -> export bouwset -> `import_assets.py --filter SM_Kit_` + `setup_hattem_kit.py`.
**Volgende:** roadmap 4b (roet, vochtrand, herstelvlakken), 4c (trim sheet), 6 (set dressing).
**Stand 2026-11-19 (sessie 33):** bouwset ronde 2 (muurankers, korbelen, balkkoppen, schoorsteenkoppen, luifels; 14.556
instanties) en shaders v2 (holtes uit de hoogtekaart, glas per ruit) in het spel; GPU gelijk. Roadmap 3f/3g/4 klaar.
Opnieuw: `kit_houses_1535.py` -> `hattem_houses.py --kit all` -> `Export-BlenderAssets.ps1` -> editor `import_assets.py
--filter SM_Kit_` + `--filter SM_Huis_` + `setup_hattem_kit.py`; daarna apart `setup_building_materials.py`.
**Volgende:** roadmap stap 4-6 van de huizen (trim sheet voor lijsten, decals: scheuren, regenstrepen, roet; set dressing).
**Stand 2026-11-19 (sessie 32):** 3D ook voor tufsteen, zandsteen, pannen en leien (M_EW_Surface: DiepteMidden/
DiepteMinNz/DiepteMaxNz, zie DISP in setup_building_materials.py). **Volgende (opdracht gebruiker, in volgorde):**
bouwset-onderdelen (roadmap 3f), daarna shaders verbeteren (3g), daarna het volgende roadmappunt.
**Stand 2026-11-18 (sessie 31):** bouwset op **alle huizen** (9083 onderdelen, `KIT_HOUSES = {"all"}`) en **3D-baksteen**
(Nanite-displacement in M_EW_Surface, Diepte 2) voor alle baksteen; in het spel bekeken, geen GPU-kosten gemeten. Opnieuw:
`python Tools/Textures/make_displacement.py` -> editor `py @Tools/Unreal/setup_building_materials.py` (eerst alleen dit,
dan de rest: een fout halverwege laat anders een half materiaal achter dat later wordt opgeslagen). **Volgende:**
gebruiker beoordeelt; daarna 3D voor tufsteen/zandsteen/pannen en de volgende bouwset-onderdelen.
**Stand 2026-11-18 (sessie 30):** fps uitgesteld (gebruiker). **Huizen half-modulair, proef klaar** (DECISIONS 2026-11-18):
bouwset `kit_houses_1535.py` (60 onderdelen) -> proefhuizen 005835/005886/005829/005939 met `AEWModularBuilding`
(`HuisKit_<id>`) in L_Hattem_1535, in het spel bekeken. Opnieuw: `kit_houses_1535.py` -> `hattem_houses.py --only <ids> --out
Art/Blender/Era1500/Architecture/Hattem_Huizen_KitProef.blend` -> `Export-BlenderAssets.ps1` (beide .blend) -> editor
`-EWExec="py @Tools/Unreal/import_assets.py --filter SM_Kit_;py @Tools/Unreal/import_assets.py --filter SM_Huis_;py
@Tools/Unreal/setup_hattem_kit.py;QUIT_EDITOR"`. **Volgende:** gebruiker beoordeelt de proef; daarna alle huizen met de
bouwset (`hattem_houses.py --kit all`) en de volgende onderdelen (korbelen, schoorstenen, dakkapellen ...).
**Stand 2026-11-18 (sessie 29):** stap 5 **watermolen v3** klaar en in het spel bekeken (SESSION_LOG sessie 29); daarmee is
het blok "Bruggen, beschoeiing, rekwisieten, kerk en molen v3" af. Opnieuw: `hattem_watermill.py` ->
`Export-BlenderAssets.ps1 -Path Art\Blender\Era1500\Architecture\Hattem_Watermolen.blend` -> editor
`-EWExec="py @Tools/Unreal/import_assets.py --filter SM_Watermolen_;QUIT_EDITOR"`.
Daarna **generators gerepareerd na kerk v3**: oudere generators importeren `church_kit_v1.py` (bevroren v1-bouwdoos) i.p.v.
`hattem_church.py`; nagerekend met `Tools/Scripts/regen_compare.py` (alles gelijk). **Volgende:** keuze van de gebruiker
tussen het eerste open punt van fase 2 ("Stap 3 naar 60 fps los", prestatie-noodstop) en de v3-reeks (stap 2 modulaire kit).
**Stand 2026-11-18 (sessie 28):** stap 4 **kerk v3** klaar en in het spel bekeken (SESSION_LOG sessie 28). Opnieuw:
`hattem_church.py` -> `Export-BlenderAssets.ps1 -Path Art\Blender\Era1500\Architecture\Hattem_Kerk.blend` -> editor
`-EWExec="py @Tools/Unreal/import_assets.py --filter SM_Kerk_;QUIT_EDITOR"` (de actor blijft staan). Volgende: stap 5
**watermolen v3** (`hattem_watermill.py`).
**Stand 2026-11-17 (sessie 27):** roadmap 3b **texture streaming** klaar (engine-fout, oplossing `EWStreamingAudit.cpp`,
zie SESSION_LOG sessie 27). Volgende: stap 4 **kerk v3** (`hattem_church.py`), dan 5 watermolen v3.
**Stand 2026-11-16 (sessie 26):** stap 3 **rekwisieten v3** klaar en in het spel bekeken (SESSION_LOG sessie 26).
Opnieuw: `props_1535.py` + `market_1535.py` -> `Export-BlenderAssets.ps1 -Path Art\Blender\Era1500\Props\<bestand>.blend`
-> editor `-EWExec="py @Tools/Unreal/import_assets.py --filter SM_Prop_;py @Tools/Unreal/setup_hattem_market.py --quit"`.
Volgende: roadmap 3b (texture streaming bij nieuwe meshes), dan stap 4 **kerk v3** (`hattem_church.py`) en 5 watermolen v3.
**Stand 2026-11-16 (sessie 25):** "Bruggen, beschoeiing, rekwisieten, kerk en molen v3" opgedeeld in 5 stappen; stap 1
**bruggen v3** en stap 2 **beschoeiing v3** klaar en in het spel bekeken (SESSION_LOG sessie 25). Opnieuw:
`hattem_bridges.py` -> `Export-BlenderAssets.ps1 -Path ...Hattem_Bruggen.blend` -> `setup_hattem_walls.py --bridges-only`.
Volgende: stap 3 **rekwisieten v3** (`props_1535.py`, `market_1535.py`), dan kerk v3 en watermolen v3.
**Stand 2026-11-16 (sessie 24):** Dijkpoort vervolg (a) **oprit** klaar en in het spel getest (SESSION_LOG sessie 24).
Gras-maps: `setup_landscape_material.py` bouwt ze nu zelf opnieuw (`RebuildLandscapeGrassMaps`), maskers `never_stream`.
(b) **bolwerk** ook klaar en in het spel getest (`dijkpoort_bolwerk.py`, `DIJK_BOLWERK` in de heightmap, kelderlantaarn). Opnieuw: `build_hattem_heightmap.py` -> `build_hattem_water.py` -> `build_hattem_bridges.py` -> landmask/groundmask3/
scatter -> `dijkpoort_voorpoort.py` + `hattem_bridges.py` -> export -> editor: `setup_gate_materials.py`, `import_assets.py
--filter SM_Poort_Dijkpoort`, `update_hattem_heights.py`, `setup_hattem_walls.py --bridges-only`, apart `setup_landscape_material.py`.
(c) hofje ook klaar (dialoog-v0, voorpoortdeuren, tolgaarder, plakkaat). Volgende: "Bruggen, beschoeiing, rekwisieten, kerk en molen v3".
**Stand 2026-11-14 (sessie 22, prestatie stap 3):** loopmeting door de stad (`ew.TestWalk ... noshot`); de logspam van de
GASP-AnimBP (71.000 regels `DDCvar.*` in 2 min) is weg (`EWGaspCVars.cpp`). GPU-varianten getest: alleen TSR 58% helpt
(keuze gebruiker). Lopend ~52-58 fps, GPU-begrensd (~17 ms). Meetruis tussen runs tot 7 fps: altijd A-B-A in één run.
Daarna **poorten v3**: de vijf blokmodel-poorten zijn echte modellen (`hattem_gates_1535.py`, zie roadmap), in Unreal
gezet en van beide kanten bekeken (`docs/lookdev/poorten_v3_*.jpg`; op het veldzijde-vel heeft de Waterpoort nog een
valhek, dat is daarna weggehaald). Opnieuw: generator -> `Export-BlenderAssets.ps1` -> `import_assets.py --filter SM_Poort_`
-> `setup_hattem_blockout.py --gates-only` -> `setup_hattem_walls.py --walls-only` -> `setup_hattem_gates.py`.
Daarna **kades en beschoeiing** bij de vijf houten bruggen (hoogtekaart + hogere beschoeiing, bruggen korter en op
kadehoogte; voor/na `docs/lookdev/beschoeiing_kade_voor_na.jpg`). Unreal-keten gedraaid: `update_hattem_heights.py`,
`setup_hattem_water.py`, `setup_landscape_material.py`, `setup_hattem_scatter.py`, `setup_hattem_walls.py --bridges-only`
(elk in een eigen run: in één run gaf het landschapsmateriaal een GPU-hang).
Volgende: pad brug -> poort, kerk/molen v3; 60 fps los alleen nog met een goedkoper wolkenmateriaal.
**Stand 2026-11-13 (sessie 21, prestatie):** de ~10 fps kwamen van spelen in de editor (GPU 35 ms, VRAM 7,3/8 GB); Play start
nu het spel als apart proces, plus `Speel Exoworld.bat`. Los: 48-50 fps (7-11: 59). Volgende: lichtere NPC-AnimBP, Mass,
wolken, VRAM (`docs/perf/2026-11-13_noodstop_10fps.md`), daarna poorten v3.
**Stand 2026-11-13 (sessie 21):** eigen textuur **aangestampte aarde** (stro, mest, grind) in de zijstraten, in het spel
bekeken; **smid hamert** op het aambeeld (`AS_EW_Smid_Hameren`, `make_smith_anim.py`); nieuw testcommando `ew.Cam x y z
pitch yaw [fov]` (losse camera, speler verborgen) voor opnames. **Handen op het MetaHuman-lichaam** staan nu op de plek
van de mannequin-handen (`setup_metahuman_hands.py`): de hamer komt op het aambeeld, ook met Taro. **Zittend drinken**
op de bank (proosten en drinken met een kroes, `SeatedAnimation` per stop). **Stadspoorten gaan 's avonds dicht**
(`AEWGate`, `setup_hattem_gates.py`): deuren en valhek, bij Dijkpoort en Hoenwaard alleen als de wacht er staat.
**Poortwachters** staan met een hellebaard opzij van de weg; de moestuin die de straat voor de Dijkpoort blokkeerde
is weg (tuinen blijven nu van straten en poorten af). Volgende: poorten v3 (5 blokmodel-poorten echt bouwen).
**Stand 2026-11-12 (sessie 20, vervolg 5):** rekwisiet in de hand (`UEWHeldPropComponent`: bezem, hamer, kroes);
Motifect-animaties hersteld (wortelbot) en opnieuw omgezet; drinken staand. Testkaart `L_Proving_Flat` heeft twee
test-NPC's met rekwisieten (`ew.Time 8` vegen en hamer, `ew.Time 12.05` drinken). Volgende: eigen textuur voor de
aangestampte grond, slaan-animatie voor de smid, poorten v3.
**Stand 2026-11-12 (sessie 20, vervolg 4):** Motifect-animaties omgezet (26 stuks, `AS_MF_*`); markt: vijf
praatgebaren; dienstmeid veegt 9-11 uur voor de herberg (zonder bezem, alleen van ver gezien). Volgende: rekwisiet in
de hand (bezem, hamer), eigen textuur voor de aangestampte grond, poorten v3. (Opgelost 2026-11-13: moestuin op straat.) Gezien in een opname: zandkleurige vlakke
platen (omheining?) in de straat bij de herberg rond (5700, -9900) -> uitzoeken.
**Stand 2026-11-12 (sessie 20, vervolg 3):** nieuwe animaties (TavernAnims: waard/dienstmeid tappen, praten op de
markt) en **grond v2** (straatkeien op Markt en hoofdstraten, karrensporen op alle wegen, rafelige padranden). Bekeken
in het spel: markt, zijstraat, weg buiten de Dorppoort. Nog niet: sporen bij regen, de Motifect-animaties (eerst
retargeten), zittende herberg-animaties (tafel nodig). Volgende: eigen textuur voor de aangestampte grond, poorten v3.
**Stand 2026-11-12 (sessie 20, vervolg 2):** NPC's zitten op banken bij de herberg (`AEWSeat` + `bUseSeat`), aambeeld
voor de smidse, smid en knecht staan ernaar gekeerd. Nog niet bekeken: de smid aan het aambeeld (opname was te vroeg),
opstaan en weglopen, de tweede bank. Volgende: werk-animaties (ontbreken in de pakketten), poortwachters.
**Stand 2026-11-12 (sessie 20, vervolg):** alle vijf ketens zijn klaar en bekeken. NPC's: zweefstand buiten het geladen
gebied, tussenpunten (Via) per stop, erf-stops buiten het gebouw. Volgende NPC-punten: werk-animaties en Smart Objects,
uiterlijk per rol (wacht op kleding), poortwachters die de poort sluiten; daarna poorten/bruggen/kerk/molen v3.
**Stand 2026-11-12 (sessie 20):** huizen v3 ronde 3, stadsmuur v3 (varianten), torens v3 (3 varianten), een echt
kasteel (`hattem_castle.py`) en 13 NPC's met dagritme zijn gemaakt en gecommit. Unreal: vier ketens achter elkaar
(huizen -> muren -> kasteel -> NPC's), logs in de scratchpad van de sessie (`v3c_log.txt`, `m3_log.txt`, `k3_log.txt`,
`n3_log.txt`); uitkomst in SESSION_LOG sessie 20. Handmatig opnieuw: `import_assets.py --filter SM_Huis_ --max 28`
(herhalen tot 0), `setup_hattem_walls.py --walls-only`, `setup_hattem_castle.py`, `setup_npcs.py --map hattem`.
Ronde 1+2 van Huizen v3 staan in Unreal (245 huizen, 0 mislukt, in het spel bekeken). Opdracht gebruiker: eerst huizen, muren, torens en kasteel afmaken (v3), daarna NPC's (volgorde in de roadmap).
**Stand 2026-11-11 (sessie 19): Huizen v3 begonnen** (roadmap: "Alle modellen v3", voortgangslijst daar).
Lookdev: `blender -b <huizen.blend> --factory-startup -P Tools/Blender/lookdev_houses.py -- --houses <ids> --tag v3`,
daarna `python Tools/Scripts/lookdev_compare.py Saved/Lookdev v2 v3`. Volgende: ronde 2 (baksteen bonter, minder
vensters, deuren terug in de muur, grijzer eiken), daarna de modulaire kit. De editorketen van sessie 18 is afgemaakt
(hoogtes, water, materiaal, scatter, 23 huizen).
**Stand 2026-11-11 (sessie 18):** feedback 8-11: grond tegen de brug, zweven bij de brug en meshes bij de fundering opgelost.
**Eerst afmaken in Unreal** (editorketen werd gestopt door geheugentekort): hoogtes/water/materiaal/scatter opnieuw
(doorvaart sluis) en de 23 gewijzigde huizen importeren: 005832 005835 005845 005849 005897 005903 005943 005965 005973 006048
006056 006058 006081 006202 006260 006392 006430 006450 006479 008328 008655 009387 014522 (zie SESSION_LOG sessie 18).
Daarna: lichtbollen op de armen in de toren (testscript in SESSION_LOG), zwemanimatie verfijnen.
**Stand 2026-11-09 (sessie 17):** feedback 8-11 grotendeels verwerkt (zie SESSION_LOG). Graag testen door de gebruiker:
klimmen aan een dakrand (Spatie = op of los, S = los), of de melding 'Missing Project Settings' weg is, en de muurhoek.
Nog open uit 8-11: lichtplekken op de armen in de toren, zwemmen/zweven bij de brug, grond tegen de brug, meshes bij fundering.
**Stand 2026-11-07 (sessie 15, eind):** huizen v2, biodiversiteit v2, markt, code-review, boer-NPC klaar.
1. Prestatie-vervolg (roadmap): Markt nu 59 fps / GPU 15,4 ms na TSR High + wolkenschaduw 256 in DoelPC; de huizen
   kosten maar ~3 ms (Nanite). Nog meten in het weiland, wolkschaduw-extent, logspam van de GASP-AnimBP.
2. Roadmap: **Meer huizen en gehuchten buiten het centrum** (Zandkamp 40, `docs/research/GEHUCHTEN_1535.md`).
3. Kleine punten: NPC's altijd geladen, geen navmesh in het water, SM_Huis_015191 herimport, jeneverbes in groepjes.

**Let op (2026-11-04):** bronbestanden NIET met PowerShell `Get-Content`/`Set-Content` aanpassen: PS 5.1 leest UTF-8
als ANSI en schrijft dubbel gecodeerd terug ("vÃ³Ã³r"). Gebruik Python of de Edit-tool.

**Werkwijze die goed ging (sessie 11-12):**
- Scripts in een draaiende editor starten kan niet via de MCP (geen console-tool): editor starten met
  `-EWExec="py @Tools/Unreal/<script>.py ..."`; opnames uit de editor: `python Tools/Scripts/ue_mcp.py shot x y z pitch yaw uit.png`.
- Opnames: `ue_mcp.py shot` rendert eerst 15 opwarmbeelden. Een editor op de achtergrond rendert alleen bij een opname en
  Nanite laadt pas detail tijdens het renderen; zonder opwarmen lijken bomen voxelblokjes.
- In het spel testen zonder de kaart te veranderen: `ew.TestTrees <n> [min_m] [max_m] [zaadje] [hoek] [isk|skel|sm]`;
  weilandcamera: `ew.After 18 ghost,ew.After 19 BugItGo -46000 0 727 -6 -129.8 0`.
- Console-commando's in de draaiende editor: `python Tools/Scripts/ue_mcp.py cmd "<commando>"` (bestand Saved/EWCommands.txt).
- De gebruiker mag de editor laten sluiten/openen (toestemming 2026-11-01); scripts via
  `UnrealEditor.exe <uproject> -ExecutePythonScript=<script>`, opnames via een los `-game`-proces met
  `ew.After`/`BugItGo`/`HighResShot` (posities uitrekenen vanuit RD-coördinaten, straten zijn smal).
- Patches met veel quotes als .py in de scratchpad schrijven (bash-heredocs braken soms).
- Na een `py ...` van de gebruiker in het log controleren of de run er echt is (`[EW] ...`-regels).

Ideeën voor later staan in de backlog en in de nieuwe roadmappunten (gebouwen/rekwisieten realistischer v2,
glas-in-lood, poortwachters, kroegen/bars, betreedbare huizen, MotionBricks).
