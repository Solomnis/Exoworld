# EXOWORLD — Roadmap (overzicht)

> **Sinds 2026-12-08 bepaalt de studio wat er nu gebeurt** (`studio/PLANNING.md`, één actieve order; wachtrij in
> `studio/orders/WACHTRIJ.md`). Dit bestand is de **grote lijn**: welke blokken er zijn en in welke richting we gaan.
> **HQ01 komt eerder dan blok 6:** order 002 maakt HQ01 speelbaar met simpele vormen (klant 2026-12-08, DECISIONS).
>
> *Oorspronkelijk:* **Dit bestand bepaalt de volgorde: wat doen we nu, en wat komt daarna?** Herzien op 2026-12-01 (wens gebruiker: overzichtelijker, en
> duidelijk wanneer de andere streken, steden en culturen komen). **Volgorde akkoord door de gebruiker (2026-12-01).**
> **Details en alle losse punten:** `docs/ROADMAP_DETAILS.md` (de oude roadmap; niets is verwijderd).
> **Stand van vandaag:** `docs/STATUS.md` · **Keuzes:** `docs/DECISIONS.md` · ❓ = nog te kiezen of te controleren.

## De reis in één oogopslag

| Blok | Wat | Waar | Stand |
|---|---|---|---|
| **1** | **De kerk van Hattem** | Hattem 1535 | Bijna klaar (rest van 1.5 hoort bij blok 4 en 5) |
| **2** | **Eerste stuk karavaanland** | Karavaanland 1535 | **Bezig** (order 001: muren) |
| **3** | Hamani's krachten (proef) | Testkaart | Daarna |
| **4** | De breuk en een eerste stukje 2026 | Hattem 1535 ↔ 2026 | Later |
| **5** | Spelbasis: gevechten, keuzes en quests | Beide streken | Later |
| **6** | **Eerste speelbare deel (M7)**: HQ01-HQ05, 30-60 minuten | Hattem | Later; **HQ01 eerder als order 002** |
| **7** | De reis en het verhaal in het oosten: HQ06-HQ15 | Hattem → Venetië → Aleppo → karavaanland | Later |
| **8** | 2026 en de finale: HQ16-HQ24 | Karavaanland en Hattem | Later |
| **9** | **De hele stad Shekaf**: 9 wijken | Shekaf 1535 en 2026 | Later |
| **10** | **Nieuwe streken, steden en culturen** | Nog te kiezen ❓ | Later |
| **11** | Afronden en uitbrengen | Alles | Laatste |

**Al bereikt:** M0 "Lopen op een vlakte" (2026-10-30) en M1 "Een mens die echt loopt" (2026-10-31). Hattem 1535 bestaat
grotendeels, met dagritmes, markt, winkels, weer, opslaan en 38 NPC's. M2 en M3 zijn nog niet afgerond: de
prestatiemeting van M2, 1535-kleding en een deel van het NPC-gedrag staan nog open (zie Details, fase 2 en 3).

## Regels voor de volgorde

> *(2026-12-08: de regels in dit blok zijn vervangen door de studio. "Tien versies", "niet blijven hangen" en de
> 80 %-regel gelden niet meer: geen versiemaximum, af = elk rubricpunt een 2, na 2 andere aanpakken zonder vooruitgang
> GEBLOKKEERD; zie `werkwijze/WERKWIJZE.md`. De tekst hieronder blijft als geschiedenis.)*
> **Werkwijze vanaf 2026-12-03 (gebruiker): tien versies per onderwerp.** Eén onderwerp tegelijk in tien rondes afmaken
> (elke ronde vaste foto's, grootste zwakte verbeteren, vergelijken met de vorige) in plaats van veel dingen half.
> **Paard: tien versies klaar (2026-12-03)**, zie `docs/lookdev/paard_versies/README.md` en `v01_v10.jpg`. Volgende
> onderwerp: V17 (gebruiker); zonder antwoord het advies **A, de karavanserai**.
> **Paarden ronde 2 (speeltest D, 2026-12-05): v11-v19 met moodboard en regisseur** — echt groom-haar (manen, staart,
> ezelkwast) met simulatie en LOD op afstand, vacht zonder plastic glans, hoofden en halster, staartzwiep. Regisseur:
> 6/18 -> 9 -> 13 -> 13/22 (niet af, plateau); **geparkeerd na v19** met "Open na v19" in `docs/lookdev/paard_versies/README.md`.
> Volgende onderwerp: **lichtstudie** (schaduwzijde >= 70 % van de zon, muren; open punt van muren v16).
> **Lichtstudie af (2026-12-07, v13, regisseur 9×2/11, 29 munten)**: `docs/lookdev/licht_versies/README.md`,
> `docs/moodboards/licht/OORDEEL_v13.md`; open punten naar "Verfijnen". Nu terug naar de open lijsten: **muren v16**, dan paarden v19, bewoners v15.
> **Gebruiker 2026-12-05: diepte boven breedte** ("in ieder punt veel tijd steken"). Tijd is geen reden om te stoppen; bij
> een plateau een andere aanpak kiezen (betere bronmesh, nieuwe techniek, betere bewijsset). Na het licht eerst terug naar de
> open lijsten (muren v16, paarden v19, bewoners v15) voordat er een nieuw roadmap-onderwerp begint.
1. **Een blok tegelijk**, van boven naar beneden. Een blok is klaar als alles onder "Klaar als" klopt.
2. **Hattem houdt de nieuwe wereld niet meer tegen.** Kleine verbeteringen gaan naar "Verfijnen" in Details. De
   verfijnronde blijft **na elke 3-4 afgeronde punten** (afspraak 2026-11-23), maar met **hooguit 5 verbeteringen per
   ronde** (voorstel ❓). Verder komt alleen echt storend werk ertussen (kapot, crash, opvallend lelijk of veel te weinig fps).
3. **Blok 2 is een eerste stuk, geen hele stad.** Zo zien we vroeg of de nieuwe streek mooi is en goed draait, zonder
   Hattem of het eerste speelbare deel te laten vallen.
4. **Elke streek heeft een eigen World Partition-kaart**, zodat Hattem en het karavaanland niet tegelijk in het geheugen staan.
5. **Cultuur is meer dan decor:** eerst bronnen, dan ontwerp. Mensen krijgen eigen werk, karakter en redenen; geen volk
   of geloof is "de slechte". Geloof is nooit een puzzel, gevecht of vloek. Kenners lezen mee ❓. Fantasy noemen we fantasy.
6. **Techniek:** minstens 30 fps op de doel-PC (einddoel 60 op 1440p); VRAM-doel ~6,5 GB. Meten bij elk blok.
7. Er staan bewust **geen einddata** bij: hoe lang een blok duurt, weten we pas als we ermee bezig zijn.

---

## Blok 1 — De kerk van Hattem (bijna klaar; was "NU" tot 2026-12-02)
*Details: fase 2, "Kerk van binnen".*

- [x] Holle kerk met gewelven, gekalkte muren, plavuizen, zerken en werkende deuren (op een testkaart)
- [x] Tijdelijk getest in Hattem (`ew.KerkProef`); **gebruiker akkoord om hem echt te plaatsen (2026-12-01)**
- [x] **1.1 Echt geplaatst in Hattem (2026-12-01)**, met back-up; verder is geen bestaand kaartbestand veranderd; speler
      (20/20 punten) en linkerdeur met E werken. 1440p, 12 uur, een meting per plek: buiten 58 fps (1% laag 51, piek 6065 MiB), binnen 60 fps (1% laag 53, piek 6167 MiB)
- [x] **1.2 Kerkgangers naar binnen** *(klaar 2026-12-01)*: 22 NPC's op eigen plekken, aankomen en weggaan getest (`docs/lookdev/kerkgangers_binnen.jpg`)
- [x] **1.3 Inrichting en licht** *(klaar 2026-12-01; `docs/lookdev/kerk_inrichting_hattem.jpg`)*: hoofdaltaar, zijaltaren, doopvont, kaarsen en een paar losse banken; overdag en 's nachts
- [x] **1.4 Priester en mis:** eerst een achtergrond voor priester en koster (niveau B; **voorstel klaar**: `docs/design/personages/JASPER_EN_DE_PASTOOR.md`); eigen kleding, korte mis met klok en knielen (de metselaar komt nu na het begin van de dienst aan: oplossen), mensen praten zacht voor en na de mis
- [x] **1.4** klaar *(2026-12-02)*: klok, knielen, zacht praten, slottest 2 runs (63/56 fps, 5,1 GB); Jasper is een man en staat bij zijn eigen tafel. **Kleding (e) later, samen met de andere NPC's (V7)**
- [ ] **1.5 Subtiele hints** over het verhaal (`docs/design/verhaal/KERK_HINTS.md`); wat de breuk nodig heeft, volgt in blok 4. *Stap 1 klaar: schrift van de koster om te lezen (hint 2, "41").*
      *Afspraak 2026-12-08 (gebruiker akkoord): **hint 1 (klokkentouw) en hint 4 (zonnestreep) direct na muren v18** (na het
      oordeel van de regisseur, vóór paarden v19). Daarmee is de kerk-kant van 1.5 af. Hint 3 en 6 (breukeffect) staan bij
      blok 4 (4.4), hint 5 en het tonen per quest bij blok 5 (5.5); tot dan staan de hints er altijd.*

**Klaar als:** een zondagse mis werkt van aankomst tot vertrek zonder dat iemand vastloopt (twee runs) en de fps binnen
en buiten minstens 30 is.

**Werkwijze (wens gebruiker 2026-12-02): eerst een conceptbeeld.** Vóór een model, NPC, kleding, huis of stad eerst een
(AI-)conceptbeeld maken als voorbeeld voor Blender, zodat het realistischer en sneller gaat. Lokaal beeldmodel uitzoeken en
proberen (`docs/research/BEELDEN_AI.md`); geen beelden van bestaande games, films of kunstenaars nadoen; elk beeld met
opdracht en seed bewaren. Eerste gebruik: de karavanserai (2.4).

## Blok 2 — Eerste stuk karavaanland (HIERNA)
**Wat is het:** een eigen, verzonnen streek bij het Zagrosgebergte in 1535, op de grens van twee machten (Ottomanen en
Safawiden). Het eerste gebied is ~500 x 500 m ❓, met een karavanserai, een waterhut, een kloof, een rotsgraf en een
roverskamp. De stad **Shekaf** is in de verte te zien ❓; de hele stad komt in blok 9.
**Wens gebruiker (2026-12-01):** een Perzische streek met bandieten. De genoemde games zijn alleen inspiratie voor
sfeer en avontuur; streek, personages, rovers, uiterlijk en plekken zijn van onszelf (zie KRACHTEN_EN_REGIO §3).
*Ontwerp: `docs/design/KRACHTEN_EN_REGIO.md`. Onderzoek (klaar; onzekere bronnen nog nakijken): `docs/research/karavaanland/`.*

- [~] **2.1 Plan op één pagina** *(V8, 2026-12-02: herzien: hoe hoger, hoe rijker; beneden de rovers in een ruiger landschap met duinen)*: plattegrond met maten, de vijf plekken en looproutes, sfeerbeelden en een bronnencheck;
      gebruiker kijkt mee. *Voorstel klaar (2026-12-02): `docs/design/karavaanland/PLAN_GEBIED1.md`; wacht op V8.
      Sfeerbeelden volgen uit het blokmodel.*
- [~] **2.2 Blokmodel op een eigen kaart:** hoogteverschillen, kloof, gebouwen en routes; zelf erdoorheen lopen.
      *Eerste versie (2026-12-02): `L_Karavaan_Gebied1` (landschap 1017 x 1017 m, 44 grijze blokken; `setup_karavaan_map.py`,
      hoogtes uit `Tools/Terrain/karavaan_gebied1.py`), 112 fps / 3,3 GB; `docs/lookdev/karavaan_blokmodel_v1.jpg`. **v2:** rotsrug langs
      de eerste terrasrand met een ~20 m diepe kloof erdoor, stenen langs alle routes (139 blokken;
      `docs/lookdev/karavaan_blokmodel_v2_kloof.jpg`). **Looptest (2026-12-02):** de route liep door de serai en het dorp
      (19% en 0% gehaald); nu langs de zuidkant van de serai met een pad naar de poort en oostelijk om het dorp. Hele klim
      van 13 tot 108 m: elk stuk 86-99% gehaald, niets vast. Nog: echte trappen tussen de terrassen (nu een helling).*
- [~] **2.3 Landschap en licht:** kalkrots, droge aarde, struiken, tuinen met water, stof, hitte en koude nachten. *Stap 1 (2026-12-02): drie CC0-bodems gekozen (`download_ground_textures.py --karavaan`): rots marble_cliff_01, droge grond dry_ground_rocks, duinzand gravelly_sand (afgekeurd: aerial_sand met bandensporen, forrest_sand_01 met dennennaalden, cliff_side te oranje). **Stap 2 (2026-12-02):** `M_Landscape_Karavaan` (`setup_karavaan_landscape_material.py`): rots op steile hellingen (van drie kanten geprojecteerd), zand beneden (< ~20 m), droge grond daarboven; zonder verfwerk (`docs/lookdev/karavaan_grond_v1*.jpg`). **Stap 3 (2026-12-02):** 681 planten (`setup_karavaan_scatter.py`): jeneverbes in groepjes op de droge hellingen (groeit echt in de Zagros; nu de Europese mesh), dorre takken tussen de duinen en in de kloof, gras en riet langs de watergoot en op de akkers (`docs/lookdev/karavaan_planten_v1.jpg`). **Herhaling weg (2026-12-02):** zand en droge grond op twee schalen (1x en 2,7x, gedraaid) gemengd met grote ruis en kleurvariatie (`docs/lookdev/karavaan_grond_v2.jpg`). **Dag en nacht (2026-12-02):** werken op deze kaart (`docs/lookdev/karavaan_dag_nacht_v1.jpg`: 7, 13, 19 en 23.30 uur). Breedtegraad per kaart via een tag `EWLatitude=34` op de zon (`EWTimeWeatherSubsystem`): middagzon half mei 75 graden (Hadem 56,5). **Stof (2026-12-02):** kaarttags op de zon `EWDawnMist=0` (geen rivierochtendnevel) en `EWDust=0.03` (stofwaas, het sterkst rond 15 uur) plus warme mistkleur (`docs/lookdev/karavaan_stof_v1.jpg`: 6.30 en 15 uur). Hadem ongewijzigd. **Bergen (2026-12-02):** landschap 4 x 4 km met bergen tot ~940 m in de hoogtekaart, altijd geladen; 85-93 fps, 4,3 GB (`docs/lookdev/karavaan_bergen_v1.jpg`). **v2 (verfijnronde):** kammen en geulen op drie schalen en meer rots boven ~150 m (`docs/lookdev/karavaan_bergen_v2.jpg`); ze lijken nog op een regelmatig hobbelpatroon en rots en zand verschillen van ver weinig in kleur. Beter later: erosie of een echte DEM-vorm als voorbeeld, donkerder rots. Nog: van ver herhaalt de grond zich; koude nacht (blauwer, sterren); groen in het materiaal bij water.*
      *2026-12-03: koude, heldere nachten per kaart (zontags `EWNightCool=2`, `EWNightEV=0.8`; UEWTimeWeatherSubsystem):
      blauwer en donkerder dan Hadem (`docs/lookdev/karavaan_nacht_voor_na.jpg`, boven oud, onder nieuw). Lantaarns:
      drie bij de poort van De Drie Lantaarns, lampjes achter 1 op 3 dorpsdeuren, licht in de galerij van de rijke huizen
      (`setup_karavaan_lights.py`, `docs/lookdev/karavaan_nacht_lantaarns.jpg`).*
- [~] **2.4 Eerste mooie plek: de karavanserai** met eigen bouwset (leem, baksteen, bogen, hout) en binnenplaats.
      *2026-12-03: stenen trap langs de zuidmuur naar het muurpad (SM_Serai_Trap, 32 graden, `--seraitrap`); als speler
      getest (loopt rechtop omhoog), `docs/lookdev/serai_trap_v1.jpg`. Herstelplekken van baksteen op de muren (om en om
      gespiegeld, `serai_herstel_v1.jpg`). Nog: schaal nakijken.*
      *Stap 1 (2026-12-02): conceptbeeld (SDXL) gekozen; bouwset v1 `Tools/Blender/generators/karavanserai.py` (muur 10 m,
      poort met spitsboog en open deuren, hoektoren, kamer op platform met spitsboog, waterbak); `setup_karavaan_map.py`
      zet 41 stukken neer op een vlak terras (44 m): 4 torens, poort in de zuidmuur, 19 kamers
      (`docs/lookdev/karavanserai_bouwset_v1.jpg`). **Grijze vlakken opgelost:** het waren oude blokken die bleven staan, omdat
      `--rebuild` alleen geladen actors weggooide (World Partition); nu eerst alles laden. Ook eigen materialen
      `MI_K_Leem/Kalksteen/Hout` (`setup_karavaan_materials.py`): de Hadem-materialen lezen natheid uit de kaart van Hattem.
      Nog: baksteen, herstelplekken, schaal, binnenkant poort, trap naar het dak.*
- [~] **2.4b Badhuis** in het rijke deel (wens gebruiker 2026-12-02, vragen/IDEEEN.md): kleedruimte -> bocht -> warme
      ruimte, stookplaats en personeelsgang; mannen en vrouwen op andere tijden ❓ (H 2.5). Eerst conceptbeeld, dan bouwset.
      *v1 (2026-12-02): conceptbeelden (SDXL) gekozen; `Tools/Blender/generators/badhuis.py` (SM_Badhuis 14,5 x 6 m: twee
      koepels met 4 en 6 daklichten, tussenruimte met bocht, stookruimte met schoorsteen en eigen deur, banken; buiten
      MI_K_Leem, binnen MI_K_Baksteen); op een vlak terras (95 m) in het rijke deel (`docs/lookdev/badhuis_v1.jpg`).
      *Dorp v1 (2026-12-02): conceptbeeld `concept/dorpshuis_sdxl_1535.jpg`; `dorpshuis.py`: SM_Dorpshuis_A (2 lagen,
      stal/opslag onder, woonkamer boven, dakterras met rand, buitentrap) en _B (1 laag, arm); 12 huizen op eigen
      terrassen, voorkant de helling af (`docs/lookdev/dorp_v1.jpg`). `setup_karavaan_map.py --dorp` vervangt alleen
      de huizen. Les: FBX spiegelt Y, de voorkant (Blender -Y) is in Unreal +Y.
      **Dorp v2 (2026-12-02, vraag gebruiker "niet wiskundig, zoals echte dorpen"):** onderzoek `docs/research/karavaanland/
      DORPSVORM.md`; getrapte helling (4 terrassen van een verdieping, licht gebogen), 32 huizen in groepjes met de rug tegen de
      rand (dak = terras erboven), 7 trapsteegjes en keermuren (SM_Trap_Steeg, SM_Keermuur_4m). Getest: trapsteeg op tot het
      volgende terras (`docs/lookdev/dorp_v2.jpg`).
      2026-12-03: houten deuren in alle dorpshuizen (planken met dwarslatten, staan naar binnen open langs de muur,
      `docs/lookdev/dorpshuis_deur_v1.jpg`; als speler getest: 7,7 m rechtuit door de deur tot binnen). Later: openen/sluiten
      met E zoals in Hattem (EWDoor). Hooi in de stal nu een hobbelige hoop (`dorpshuis_hooi_v1.jpg`); stal overdag nog
      erg donker en het hooi wat grijs.
      **Rijke huizen v1 (2026-12-02):** conceptbeeld (alleen opbouw; zuilen/pannendaken niet van de streek), `rijkhuis.py`:
      erf 16 x 16 m, poort met bochtportaal, hof met waterbak en boomvakken, achterhuis met galerij op houten palen
      (talar), zijvleugels; 3 stuks op eigen terras bovenaan (`docs/lookdev/rijkhuis_v1.jpg`).*
      Buiten, kleedruimte en warme ruimte goed (eerdere vreemde foto: camera stond in een bank). Binnen te blauw en donker
      (alleen hemellicht door de daklichten). 2026-12-02: `setup_karavaan_lights.py` (3 warme lampjes, tag EWKaravaanLicht):
      kleedruimte nu warm, gloed van de stookplaats zichtbaar door de deur; warme ruimte nog grijsblauw (overdag wint het
      hemellicht). Later: stoom, belichting binnen nakijken. 2026-12-03: vijf olielampjes
      (SM_K_Olielamp, aardewerk + vlam + klein vuurlicht) op de banken (`badhuis_olielampjes_v1.jpg`); vlammetje nog
      vaag (nagemeten: staat wel op de tuit, x 0,08-0,12 m; van boven niet te zien). Roze-paars 's nachts: lampen geler en
      MI_K_Baksteen oker (0,84/0,70/0,52) -> 's nachts bruinbeige (`badhuis_kleur_v2.jpg`); overdag nog blauwig (hemellicht).*
- [~] **2.5 Waterhut en water:** goten, waterkom en de waterbeheerder; het begin van Shekafs waterorde (fantasy)
      *v1 (2026-12-02): conceptbeeld (`concept/waterplaats_sdxl_1535.jpg`); `Tools/Blender/generators/waterplaats.py`:
      SM_Reservoir (rond, binnen 8 m, 2,5 m diep in een kuil in het land, trap tot in het water, lage baksteenkap met
      gat, overloop), SM_Waterhut (leem, plat dak op balken), SM_Goot_2m (12 stuks volgen het land richting dorp);
      MI_K_Water (M_EW_Water). Foto: `docs/lookdev/waterplaats_v1.jpg`. Nog: Yadgar (waterbeheerder) als NPC en
      zijn dagritme, goot verder tot dorp/serai, hut meer karakter, rand van de kuil.*
- [~] **2.6 Mensen en culturen:** *(2026-12-02: 8 achtergronden als voorstel, `docs/design/personages/KARAVAANLAND_BEWONERS.md`, vraag V9)* eerst de achtergronden schrijven, dan pas bouwen; 6-8 eerste bewoners en reizigers met verschillende achtergronden; eigen kleding, rang,
      werk, dagritme, gesprekken en eten. Namen en Perzische woorden eerst laten controleren ❓
      *2026-12-02: eerste bewoner **Yadgar** (waterverdeler) staat op de kaart: `setup_npcs.py --map karavaan`
      (slapen in de hut, 5.30 water meten bij het reservoir, 8.00 goot nalopen en bukken, 11.30 eten, 13.00 weer meten,
      17.00 thuis). Getest in het spel (`docs/lookdev/yadgar_v1.jpg`). Uiterlijk nog Taro (moderne kleding, V7).
      Daarna zes bewoners van De Drie Lantaarns (`serai_npcs`): Mahrokh (poort), Hovsep (voeren), Kamran (vegen, voeren),
      Golnar (weven, nog zonder weefbank), Salim en Ahmed (praten bij de poort); eten rond de waterbak, slapen voor hun
      kamer. Getest om 8 en 12 uur, niemand vast (`docs/lookdev/serai_bewoners_v1.jpg`). Nog: Jalal (akkers), gesprekken,
      bedden, stal en weefbank, eigen kleding. **Jalal** (pachter): werkt op de akkers, eet daar, slaapt voor het eerste
      dorpshuis; woensdag klaagt hij bij Yadgar (getest: hij vertrekt op tijd; de klim duurt ~80 s, dus vertrek 15.15).*
      *2026-12-03: **gesprekken**: de acht bewoners praten (E) met een groet en 3-4 zinnen uit hun achtergrond
      (`Config/EWGesprekken.json`, zinnen ❓, geen verhaalgeheimen); getest met ew.Talk/ew.TestInteract (ondertitels).*
      *2026-12-03: Golnar weeft aan een eigen grondweefgetouw in de hof (SM_K_Weefgetouw, `setup_karavaan_map.py --weefgetouw`),
      voorovergebogen, 7.00 en 13.00 (`docs/lookdev/golnar_weefgetouw_v1.jpg`). MI_K_Kleed nu warm rood (was grijs). Nagekeken: slaapmat in het dorp en kleden in de tenten rood, past.
      Verfijnen: bomen van het getouw te donker, draden dun; later zittend weven (animatie).*
      *Slaapmatten (SM_K_Slaapmat: vilt, kleed, opgerolde deken, kussen) tegen de achterwand van de kamer van elk van de
      zes serai-bewoners (`--bedden`, `docs/lookdev/serai_slaapmat_v1.jpg`). Slapende NPC's worden nog verborgen; later
      liggend op de mat.*
      *Twee voerbakken (SM_K_Voerbak: leem op stenen voet, hooi, paal met ring) aan de westkant van de hof waar Hovsep en
      Kamran voeren (`--voerbakken`, `docs/lookdev/serai_voerbakken_v1.jpg`); dieren zelf na V14.*
- [ ] **2.7 Talora** in haar eigen streek: krullen, hoofddoek en kleding; ook **passende kleding en schoenen voor Hamani**
- [~] **2.8 Eerste dieren:** 2-3 soorten die bij een karavaan passen ❓. Alle andere dieren uit de Bijbel blijven op de
      lijst en worden over blok 7, 9 en 10 verdeeld
      *2026-12-03: **paard** van de gebruiker (Blender, `Downloads/horse+blendfile`; buiten git, bron/licentie V15):
      Rigify-skelet (359 botten), 8,6k quads + multires 2, albedo/ruwheid 2K, haar als Blender-deeltjes, geen animaties
      (`docs/lookdev/paard_bron_blender.jpg`). Plan (wens gebruiker: meerdere soorten en huiden, zo echt mogelijk):
      1) naar echte maat (schoft ~1,5 m) en een spelskelet (alleen DEF-botten) -> SK_Paard in Unreal;
      2) multires-detail bakken naar een normal map; ogen donker; 3) manen/staart als haarkaarten (deeltjeshaar gaat niet
      mee naar Unreal; later evt. Groom); 4) vachten: vos, bruin, zwart, schimmel, valk (albedo omkleuren + aftekeningen);
      5) bouwvarianten (Arabisch/steppe-paard slanker, werkpaard zwaarder) met vormsleutels; 6) animaties: stap, draf,
      staan/grazen (zelf in Blender op het Rigify-skelet). "MetaHuman-niveau" is voor dieren niet haalbaar zonder scans;
      doel: zo echt als dit model toelaat.*
      *Stap 1 klaar: `Tools/Blender/animals/paard_spel.py` -> spelskelet (63 DEF-botten + root), ogen in het lijf, haar
      weg, schoft 1,50 m (2,97 x 0,82 x 2,30 m), `SK_Paard.fbx`; nek/been gebogen in Blender: lijf buigt netjes mee
      (`docs/lookdev/paard_skelet_test.jpg`). Stap 2: `Tools/Unreal/import_paard.py` -> SK_Paard (skeletmesh +
      skelet + physics asset, M_EW_Paard met vachtkleur-parameter, oog- en haarmateriaal); 2 paarden aan de paardenpaal
      in het roverskamp (`setup_karavaan_map.py --paarden`, `docs/lookdev/paard_kamp_v0.jpg`): maat en stand goed. Grijs
      opgelost (nieuwe SkeletalMaterial-lijst + modify): huid, donker oog (`docs/lookdev/paard_kamp_v1.jpg`).
      Stap 3 (bezig): manen, kuif en staart als haarkaarten uit het
      deeltjeshaar (`paard_spel.py hair_cards`: 316 + 300 + 120 strengen, T_Paard_Haar); zichtbaar na een UV-fix (de
      haar-UV's kwamen bij join in een tweede laag): donkere staart, manen en kuif (`docs/lookdev/paard_kamp_v2.jpg`).
      Verfijnen: manen kort en stijf, vallen naar de verre kant; staart meer volume.
      Stap 4: vachten (`Tools/Textures/paard_vachten.py`: helderheid van de bron blijft, kleur per vacht; vos, bruin,
      zwart, appelschimmel + de bronvacht valk; haarkleur per vacht) -> MI_Paard_<Vacht>/MI_Paard_Haar_<Vacht>; vijf
      paarden voor de vijf rovers aan de paal (`docs/lookdev/paarden_vachten_v1.jpg`). Stap 5: animaties
      (`Tools/Blender/animals/paard_anim.py`: AS_Paard_Staan 8 s, AS_Paard_Grazen 6 s, lussen uit langzame golven;
      graaspose gezocht tot de neus ~9 cm boven de grond). Om en om staan/grazen in het kamp (`paarden_animatie_v1.jpg`).
      Lessen: (1) een kring in het skelet gaf twee wortels -> Unreal hield maar 2 botten; (2) mesh en animatie met
      dezelfde schaal exporteren (FBX_SCALE_ALL) en met schaal 100 inlezen, anders is het paard onzichtbaar klein;
      (3) de oude FBX-importeur (`Interchange.FeatureFlags.Import.FBX 0`) geeft duidelijke foutmeldingen.
      AS_Paard_Stappen (viertakt, 1,1 s per pas, ter plekke; `paard_stappen_v1.jpg`):
      voorbenen goed, achterbenen buigen nog te weinig. Nog niet gebruikt (vastgebonden paarden lopen niet); later met een
      lopend paard (rover te paard, karavaan). Bouw v1: per paard een schaal (breedte/lengte/hoogte), schimmel
      slank, zwart zwaarder (`paarden_avond_bouw_v1.jpg`). Manen voller (711 strengen, breder; `paard_manen_v2.jpg`). Volgende: echte bouwvarianten met vormsleutels, draf.*
      *Ezel v1 (geen vrije ezel gevonden): `Tools/Blender/animals/ezel_spel.py` vervormt het paard met het skelet (oren
      1,9x, hoofd groter, onderbenen korter, romp ronder), pose als ruststand, schoft 1,15 m, `SK_Ezel.fbx`
      (`docs/lookdev/ezel_vorm_v1.jpg`). In Unreal: SK_Ezel (eigen skelet, zelfde animaties via
      `paard_anim.py -- --dier Ezel`), vacht Ezel (grijsbruin); 2 ezels (`--ezels`): grazend bij de waterhut van Yadgar
      (`docs/lookdev/ezel_waterhut_v1.jpg`), staand bij de serai-poort. v2: oren 2,3x, lichte snuit/oogringen/buik via
      vertexkleur + 'Lichtheid' in M_EW_Paard (`docs/lookdev/ezels_v2.jpg`). Staart dun (1 op 5 kaarten), kuif weg
      (`docs/lookdev/ezel_staart_v1.jpg`). Verfijnen: staart plat/streperig, kwast aan het eind, losse strengen bij de snuit.*
- [~] **2.9 Eigen economie:** voorraad, geld en oogsttijd per streek; oude saves blijven werken
      *2026-12-03: UEWEconomySubsystem per streek (kaartnaam): eigen voorraad (karavaan: feiten `Economie.karavaan.<goed>`,
      Hattem houdt `Economie.<goed>` = oude saves), oogst Zagros dag 145-205 ❓ / Hattem 196-288, munt shahi ❓ / stuiver
      (winkelteksten). Getest met `ew.Economy` op beide kaarten. Nog: eigen goederen (gerst, nan), omrekenen tussen munten,
      verkopers in de serai.* *Mahrokh verkoopt nu brood bij de poort (6.00 en 13.00, getest: "Dat is 1 shahi", voorraad 20 -> 19).* *Ze verkoopt nu *nan* (Perzisch voor brood ❓; getest: "Alstublieft, nan. Dat is 1 shahi."); voorwerp nog het Hattemse brood.*
      *Productie in karavaanland: Jalal oogst graan (in de oogsttijd), Mahrokh maalt thuis en bakt 10 nan van 2 graan
      bij het begin van het verkopen (getest dag 160: graan 250 -> 249, nan 20 -> 30). Geen molen in de streek.
      Narekening: Jalal oogst 8 zakken per stuk werk (akkers van het hele dorp) = ~1460 per oogst, gelijk aan het verbruik.*
      *Gevonden fout: de sterrenbol had nog botsing en duwde alle NPC's weg; nu profiel NoCollision.*
- [~] **2.10 Kloof, rotsgraf en roverskamp** uitwerken, met **onze eigen roversbende** als belangrijk onderdeel: Ilyas,
      Parvin, Mansur, Murad en Levon krijgen een eigen uiterlijk, dagritme en plek in het kamp, met uitkijkposten en
      routes door de kloof. Rovers hebben verschillende achtergronden en redenen. De gevechten zelf komen in blok 5
      *v1 roverskamp (2026-12-02): conceptbeeld `concept/roverskamp_sdxl_1536.jpg`; `roverskamp.py` (SM_Tent_Zwart,
      SM_Kampvuur, SM_Paardenpaal, SM_Zakken); 3 tenten open naar het vuur in een kuil tussen de duinen, vuurlicht
      (`docs/lookdev/roverskamp_v1.jpg`). 2026-12-03: tenten met scheerlijnen, 2 uitkijkposten (lage stenen kring met
      paal en doek, `--uitkijk`). Achtergronden rovers: `KARAVAANLAND_ROVERS.md` (V13 open). Kamp nu 5 tenten (GV05).
      Rotsgraf v1 (`kloof.py`, 6 m in de wand, `docs/lookdev/rotsgraf_kamp_v1.jpg`). Rotsgraf v2 (2026-12-03): 1,2 m naar de kloof
      en minder diep/hoog (achterkant stak uit de dunne wand); gevel met deur goed, bovenkant steekt achter nog wat uit
      (`docs/lookdev/rotsgraf_v2.jpg`) -> later de wand dikker in de hoogtekaart. Rotstextuur op 3,5 m (TegelX/Y in MI_K_Rots): geen herhaling meer
      (`rotsgraf_v3.jpg`); graf nog wat lichter dan de wand. Nog: rovers als NPC's na V13.* *2026-12-03: tentdaken golvend (doorhangen ook langs de nok tussen de palen, `roverskamp_tenten_v2.jpg`);
      2026-12-03: kampvuur met vijf vlamtongen (MI_Vlam, `docs/lookdev/kampvuur_vlammen_v1.jpg`);
      v2: M_EW_Vlam met zachte randen en bewegende punt (WPO, ook fakkels; `kampvuur_vlammen_v2.jpg`).
      Verfijnen: nog spits; overdag bijna onzichtbaar. Lantaarnvlam (zelfde materiaal) nagekeken: kaarsvlam blijft netjes in het glas en beweegt licht.*
- [~] **2.11 Meten en speeltest:** fps, VRAM en laden tussen de streken; gebruiker loopt rond
      *2026-12-03 meting 1 (serai om 12 uur, 8 bewoners, 1600x900 venster, RTX 2070 Super): 84 fps gemiddeld, 1% low 45,
      VRAM piek 4,2 GB; begrensd door de CPU (render thread 10,7 ms). Rapport `docs/perf/2026-12-03_0458_L_Karavaan_Gebied1_DoelPC.md`.
      Meting 2 (vanaf het dorp over het dal, 12 uur): 90 fps, 1% low 57, VRAM piek 4,4 GB (`docs/perf/2026-12-03_0504_...`).
      Render thread blijft de rem (~10 ms): later kijken naar het aantal draw calls (veel losse kit-stukken).
      Meting 3 (kloof bij het rotsgraf): 104 fps, 1% low 59, VRAM 4,3 GB (`docs/perf/2026-12-03_0510_...`).
      Reizen (console `open`, editor -game, niet gecookt): Hattem -> karavaan 17,6 s, terug naar Hattem 25,7 s (eerste
      start Hattem 57 s). Voorraad per streek blijft goed bij heen en terug reizen (Hattem 396 -> 392 graan door de molen,
      karavaan eigen 250). Laden in een gecookte build later meten (blok 11); laadscherm nodig ❓.
      Meting 4 (roverskamp met 5 geanimeerde paarden + haarkaarten, 12 uur): 101 fps, 1% low 61, VRAM 4,5 GB
      (`docs/perf/2026-12-03_1139_...`): dieren kosten weinig.
      Nog: speeltest door de gebruiker.*

**Klaar als:** Hamani een dag kan rondlopen in een geloofwaardige nieuwe streek, met bewoners die hun eigen leven
leiden, bij minstens 30 fps. Quests zijn nog niet nodig.

**Werkwijze vanaf 2026-12-04:** moodboard + rubric vooraf, regisseur (`ew-regisseur`) achteraf, munten en winkel:
`werkwijze/WERKWIJZE.md`. Eerste toepassing: de bewoners (kleding) — **gestopt op v15** (2026-12-04, V19 optie B: 8
beoordelingen, 3× een 2, vijf keer gelijk; open lijst in `docs/lookdev/bewoners_versies/README.md`). Daarna de muren
(speeltest B): **gestopt op v16** (2026-12-05: 2× een 2, begon op 0; open lijst in `docs/lookdev/muren_versies/README.md`).
**Volgende:** paarden en ezels (speeltest D: echt haar, niet plastic) met moodboard + rubric + regisseur; daarna een
lichtstudie (schaduwkant/helderheid, raakt muren en bewoners).

**Speeltest 2026-12-03 (27 punten):** zie `docs/FEEDBACK_2026-12-03.md`. Volgorde: fouten (A) → kleding met
stofsimulatie (F) → muren en texturen in tien versies (B) → paarden/ezel met echt haar (D) → natuur, water, vuurkorf
(C, E) → grote opzet (G): **V18 beantwoord: hier komt een grote stad** (groter dan Hattem, niet mega; de megastad
is Shekaf in blok 9), rijke en arme wijken, groot badhuis; dorpen ook rijk gevuld; het land wordt open. Eerst een plan + conceptbeeld van de stad en een
prestatieplan (World Partition, HLOD, kits), dan in tien versies.

## Blok 3 — Hamani's krachten (proef op een testkaart)
*Details: fase 6. Ontwerp: `docs/design/KRACHTEN_EN_REGIO.md`.*

- [ ] **3.1 Gedachtenkracht:** luisteren, influisteren, duwen en trekken; energiemeter die door oefenen langer meegaat
- [ ] **3.2 Mensen overnemen:** starten binnen 15 m en doorspringen; nooit dieren, kinderen of Talora. Bewakers elkaar
      laten aanvallen volgt in blok 5. Afstand tijdens het overnemen ❓
- [ ] **3.3 Tijd terugdraaien:** eerst de speler, dan voorwerpen, dan één NPC (**tot 30 s**, keuze gebruiker 2026-12-02); meten (30 s opnemen kost meer geheugen dan 8). In het verhaal krijgt
      Hamani dit pas met het **breukastrolabium** (blok 7)

**Klaar als:** luisteren, influisteren, duwen en trekken, overnemen en de proef met terugdraaien los van elkaar werken
en goed voelen. Deze onderdelen blijven ook na laden goed werken.

## Blok 4 — De breuk en een eerste stukje 2026
*Details: fase 4 en 5. Mijlpaal M4 en het eerste deel van M5.*

- [ ] **4.1** Wisselen tussen 1535 en 2026 op dezelfde plek; scheuren zien en horen (Heaven's Wounds)
- [ ] **4.2** Klein stuk dijk en de Dijkpoort in 2026, met Ruben
- [ ] **4.3** Oorzaak en gevolg: een keuze in 1535 verandert een plek in 2026, ook na opslaan en laden
- [ ] **4.4** Kerk-hints met breukeffect (`docs/design/verhaal/KERK_HINTS.md`): hint 3 (druppel valt even omhoog in de emmer onder de toren, vanaf HQ05) en hint 6 (stof in een zonnestraal hangt even stil, na HQ15); hooguit één effect per bezoek, ~1 s, zonder melding *(uit 1.5, afspraak 2026-12-08)*

**Klaar als:** je heen en weer kunt reizen en een keuze zichtbaar doorwerkt, zonder grote haperingen.

## Blok 5 — Spelbasis
*Details: fase 6. Mijlpaal M6.*

- [ ] **5.1** Gesprekken met echte keuzes, een questsysteem en NPC's die onthouden wat ze zien
- [ ] **5.2** Gevechten en tegenstanders; ook sluipen, praten en vluchten. Bewakers met de krachten tegen elkaar inzetten
- [ ] **5.3** Vaardigheden, reputatie en de kennis die Hamani opdoet
- [ ] **5.4** Kleine test in het karavaanland: één opdracht met minstens twee manieren om hem op te lossen
- [ ] **5.5** Kerk-hints aan het verhaal koppelen: hints 1, 2 en 4 pas vanaf HQ02, hint 3 vanaf HQ05; hint 5 ("wat niet klopt, schrijf ik op") bij ZQ12, met de notitie die Noor in 2026 kan vinden *(uit 1.5, afspraak 2026-12-08)*

**Klaar als:** één korte opdracht van begin tot eind speelbaar is, met gevolgen die na het laden blijven.

## Blok 6 — Eerste speelbare deel (M7, "verticale slice")
*Details: fase 7 en `docs/design/verhaal/QUESTS.md` §7.*

- [ ] **6.1** HQ01-HQ05: veer, krachten, eerste bezoek aan 2026, de schuur (drie uitkomsten) en twee waterstanden
- [ ] **6.2** Wat de slice nog nodig heeft uit M2 en M3 (waaronder 1535-kleding); tussenfilmpjes, muziek, menu's en polish
      *2026-12-02 (V10): proef klonk 8-bit/synthesizerachtig. Agent `ew-componist` maakt muziekbrieven per scène en
      vergelijkt ACE-Step (volle model, meer stappen) met MIDI + echte instrumentopnames (vrije licentie).
      V11: favorieten = AI-route; proef 3 (minder instrumenten, favoriet als voorbeeld). **Muziek staat in het spel:**
      `UEWMusicSubsystem` + `Config/EWMuziek.json` (per kaart dag/nacht/actie, stilte ertussen, `ew.Muziek`); karavaanland:
      dag = 2 favorieten, nacht en actie = proef 3 (V12 open). Nog: Hattem-muziek, actie automatisch bij gevaar.*
      *(Muziek, wens gebruiker 2026-12-02: filmisch met een wereldorkest, bij actie rock met Midden-Oosterse klanken; eigen
      muziek in die richting, geen artiesten nadoen. Onderzoek: `docs/research/MUZIEK_AI.md`, kandidaat ACE-Step 1.5 (MIT).
      Eerst drie proefstukken laten beluisteren.)*
- [ ] **6.3** Speeltest met anderen en verbeteren

**Klaar als:** iemand anders 30-60 minuten kan spelen, met een begin, een keuze en een afgerond einde.

## Blok 7 — De reis en het verhaal in het oosten (1535)
*Details: `docs/design/verhaal/` (VERHAALLIJN, QUESTS, SCRIPT, GEVECHTEN).*

- [ ] **7.1 Afscheid van Hattem:** HQ06-HQ07, met de Latijnse school
- [ ] **7.2 De lange reis, HQ08:** kleine scènes in **Venetië** (havenkamer), **Aleppo** (khan) en op de
      **karavaanweg**. Dit worden in dit verhaal nog **geen hele steden**
- [ ] **7.3 Karavaanland, HQ09-HQ15:** Talora ontmoeten, reddingsplan, roverskamp, rotsgraf, het astrolabium lenen,
      waterakte en de drie stromen. Het verhaal kan ook zonder romantiek en zonder haar charme te gebruiken
- [ ] **7.4** Eerste zijquests uit de aanbevolen volgorde (QUESTS §7) en meer dieren, beroepen, wapens en vermaak

**Klaar als:** het 1535-verhaal van Hattem tot en met HQ15 speelbaar is.

## Blok 8 — 2026 en de finale
- [ ] **8.1** Dezelfde plekken in het karavaanland in **2026**, met het leven van nu (geen lege ruïnes): HQ16-HQ20
- [ ] **8.2** Terug naar Hattem: HQ21-HQ22
- [ ] **8.3** Het Veerhuis, de keuze en **vier eindes**: HQ23-HQ24

**Klaar als:** het hoofdverhaal van begin tot eind speelbaar is, met alle vier eindes.

## Blok 9 — De hele stad Shekaf
De grote stad uit het ontwerp (~900 x 800 m, fantasy) met een bergbron en **zeven waterdeuren**. Wie water afsluit,
verandert het leven in een wijk. De zeven waterdeuren en de hele stad zijn **niet nodig voor het hoofdverhaal** (QUESTS §7).
*Ontwerp per wijk: `docs/research/karavaanland/HUIZEN_RANGEN_KLEDING.md` §4.*

| Stap | Wijken | Wat je er beleeft in 1535 |
|---|---|---|
| **9.1** | Karavaanveld, stadspoort en Trapwijk | Reizigers, werkplaatsen, gedeelde ovens en routes over daken |
| **9.2** | Koopmansterras en Tweeoevers | Bazaar en een gemengde buurt: sjiitische, soennitische, Armeense, Joodse en andere buren |
| **9.3** | Ververswijk en Droge Arm | Ververs, looiers en pottenbakkers; oude graven en richels |
| **9.4** | Vrijdagsterras, Hofterras en Bronrots | Moskee en school (met respect), badhuis, bestuurders en het paleis bij de bron |

- [ ] **9.5** Dezelfde wijken in **2026**: bewoond en modern, met herkenbare oude plekken
- [ ] **9.6** Meer zijquests, beroepen, rangen, feesten en dieren; elke wijk apart meten

**Klaar als:** elke wijk in beide tijden een eigen sfeer en dagelijks leven heeft en minstens 30 fps haalt.

## Blok 10 — Nieuwe streken, steden en culturen
**Langetermijndoel van de gebruiker (2026-12-02, via `vragen/IDEEEN.md`):** uiteindelijk **100+ uur** hoofdverhaal; kaarten van
**Nederland, Perzië, Afrika en Azië**, elk **83-175 km²**; reizen tussen kaarten en snel reizen via **zelfgemaakte breuken bij
havens** (ankers; **V6, 2026-12-02: vaste ankerpunten** die je eerst vindt en opent, Hamani maakt zelf geen nieuwe).
**V4 (2026-12-02):** na het einde blijft reizen tussen beide werelden mogelijk via een easter egg ❓ (uitwerken bij het einde).
Ter vergelijking: Hadem is nu ~5 km² en het script is grofweg 10-20 uur spelen ❓. Dit is dus een
richting voor vele jaren, geen plan voor nu. Elke grote kaart krijgt eerst een plan op één pagina met wat de pc aankan
(8 GB videogeheugen, World Partition, HLOD, procedureel landschap) en wat één persoon met AI-hulp kan vullen.
**Nog niet gekozen; dit zijn ideeën, geen afspraken ❓.** Pas na blok 9, tenzij de gebruiker iets anders kiest. We kiezen
er steeds één en volgen dan: onderzoek en bronnen → plan op één pagina → klein blokmodel → eerste mooie plek →
mensen en cultuur → quests → meten.

| Idee ❓ | Waarom het bij ons verhaal kan passen |
|---|---|
| **Venetië** groter maken | Haven en handel; Hamani komt er al langs in HQ08 |
| **Aleppo** groter maken | Karavaansteden en veel handelaren; Salim komt ervandaan |
| **Zwolle** | Al deel van onze setting, dicht bij Hattem; 1535 en 2026 op dezelfde plek |
| **Noord-Afrika (rond Tunis)** | Karel V, ook heer van Overijssel, verovert Tunis in 1535 |
| **Een heel andere streek** | Keuze van de gebruiker |

- [ ] **10.1** Gebruiker kiest de eerste nieuwe streek (kan op elk moment; dan plannen we hem in)
- [ ] **10.2** De gekozen streek bouwen met de stappen hierboven

## Blok 11 — Afronden en uitbrengen
*Details: fase 10 en 11.*

- [ ] **11.1** Optimaliseren, fouten oplossen, instellingen en toegankelijkheid
- [ ] **11.2** Leesronde door kenners, daarna stemmen; de Betaalde-tools-maand pas als het spel bijna af is
- [ ] **11.3** Installatieprogramma, crashmeldingen en eventueel Steam

---

## Loopt mee tijdens alle blokken
| Onderdeel | Hoe |
|---|---|
| **Feedback van de gebruiker** (`ew.Shot`) | Echt storende fouten meteen; de rest naar "Verfijnen" in Details |
| **Hamani en Talora** | Gezichten zijn klaar voor gebruik; kleding en haar in blok 2, daarna per blok verfijnen |
| **Achtergrond van mensen** | Wens gebruiker (2026-12-01): iedereen met een rol krijgt vóór zijn of haar quest een complete achtergrond (`docs/design/ACHTERGROND_PERSONAGES.md`; onderzoek `docs/research/WAT_VORMT_EEN_MENS.md`) |
| **Verhaal en script** | Wens gebruiker (2026-12-01): schrijversagent `ew-writer` heeft het script herzien; **goedgekeurd 2026-12-02 (V1)**: de herziene versie is nu `SCRIPT.md` (oude versie in `docs/design/verhaal/archief/`) |
| **Dagelijkse blog** | Wens gebruiker (2026-12-01): korte TikTok-video's. **Het spel gaat voor:** hooguit één per dag, ~10 minuten, gratis en alleen met nieuws. Claude maakt de video, de gebruiker plaatst hem (`docs/SOCIAL_MEDIA.md`) |
| **NPC's** | Gedrag, gesprekken en animaties groeien mee met het blok dat ze nodig heeft |
| **Geluid, UI en prestaties** | Per blok het nodige; de grote afronding in blok 6 en 11 (Details, fase 8-10) |

## Waar is het oude plan gebleven?
In `ROADMAP_DETAILS.md` staan de oude fases en punten nog precies zo. De volgorde van de blokken hierboven gaat voor.

| Oud (Details) | Nieuw |
|---|---|
| Fase 0 en 1: fundament en speler | Bereikt (M0 en M1); het enige open punt uit fase 0 (DLSS) komt in blok 11 |
| Fase 2 en 3: Hattem en mensen | Kerk: blok 1 · nodig voor de slice: blok 6 · de rest: verfijnen, of het blok dat het nodig heeft |
| Fase 4 en 5: breuk en 2026 | Eerste deel: blok 4 · de rest: blok 8 tot en met 10 |
| Fase 6: gameplay | Krachten: blok 3 · spelbasis: blok 5 · school: blok 7 · overige punten: het blok dat ze nodig heeft, anders blok 9 of 10 |
| Fase 7: verticale slice | Blok 6 |
| Fase 8, 9 en 10: geluid, UI en optimalisatie | Loopt mee; grote afronding in blok 6 en 11 |
| Fase 11: karavaanland (stond na M7) | **Blok 2**, daarna blok 7, 8 en 9 |
| Fase 11: meer gebieden | Blok 9 en 10 |
| Fase 11: uitbrengen | Blok 11 |
| Feedback, Verfijnen en de achtergrondlijsten (§5-§12) | Blijven in Details |
