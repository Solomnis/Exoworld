# Roadmap-audit fase 0-2 + AI-team (2026-11-06)

Opdracht: alle open punten (`- [ ]`, ook geneste) in de AI-team-sectie, FASE 0, 1 en 2 nalopen. Per punt:
**kan afgevinkt** (al gedaan, met bewijs), **nu doen** (geen afhankelijkheid; schatting + concreet werk) of
**wacht op** (afhankelijkheid). Gecontroleerd tegen `Source/`, `Tools/`, `docs/` (STATUS, SESSION_LOG sessie 13-14,
perf, research) en `git status`/`git log`. Niets gewijzigd behalve dit verslag; Unreal niet gestart.

FASE 1 heeft geen open punten meer. FASE 0 heeft er één (DLSS).

---

## 1. Kan afgevinkt

| Punt (regel in ROADMAP.md) | Bewijs |
|---|---|
| **Bomen en hagen via de Procedural Vegetation Editor** (r. 417, ouderpunt) | Alle zes deelpunten staan op `[x]` (exportroute, Nanite-foliage, soorten v1, vorm, wind/prestaties, meidoorn). Daarnaast: verspreiding (`build_hattem_scatter.py` + `setup_hattem_scatter.py`) en stambotsing klaar. Het ouderpunt is vergeten. |
| **Water: rivier, gracht, regenplassen** (r. 510, "bezig") | Alle tien deelpunten `[x]` (IJssel, grachten, Streng, beek + molenkolk, inkeping, opruimen, waden, zwemmen v1, regenkringen). Regenplassen: `MF_EW_Nat` maakt plassen op vlakke delen, en het landschapsmateriaal zet ze op modder/pad (`setup_landscape_material.py` r. 310-332). Enige rest: één opname van plassen op een pad bij `ew.Weather Regen` + `ew.Wet 1` (zie "nu doen" #3). Daarna afvinken; zwemmen-benen staat al apart in de prioriteitenlijst. |
| **Gedownloade systemen in `E:/System weer` beoordeeld** (r. 500) | Het punt vraagt een *beoordeling*, en die is er voor alle zes (zie SESSION_LOG sessie 14: "Andere systemen beoordeeld"). De drie open deelpunten zijn geen beoordelingen maar vervolgstappen voor later. Voorstel: ouderpunt afvinken en de vervolgen verplaatsen: MLDeformer -> FASE 3 "Protagonist", HyperAttributeManager -> FASE 8 "Voetstappen per ondergrond" (als naslag), Voyager -> FASE 6 "Vijanden"/backlog 2026. |
| **Controle van eerdere roadmappunten** (r. 293) | Dit verslag. Afvinken zodra de hoofdsessie het heeft verwerkt. |
| *Deels:* **Regenpakket: Niagara-regen laten meewaaien bij storm** (helft van r. 480) | `EWTimeWeatherSubsystem.cpp` r. 515-520: het Niagara-systeem staat bovenwinds en is gedraaid naar de valrichting (`LeanP` uit `WindSpeed`, storm = 28 -> ~35 graden). Wel nog in beeld controleren (de code-opmerking zegt "werkt als het emitter in lokale ruimte rekent"). Voorstel: het punt splitsen; de materiaalfuncties blijven open. |
| *Deels:* **Landschap ~2x1 km**: oevers IJssel + kribben (r. 305) | Klaar: `IJSSEL_BANK_FIX` (r. 528-533) en de kribben (`build_hattem_heightmap.py` r. 181). Zandpaden bestaan als padlaag op 19 oude routes (`build_hattem_landmask.py`, `OLD_ROADS`). Open blijven: dijkprofiel, enken/akkers en heide (zie "nu doen" #9). Voorstel: de tekst "Nog:" inkorten. |

---

## 2. Nu doen (gesorteerd op waarde per moeite)

Schatting: **klein** = < een halve sessie, **middel** = ongeveer een sessie, **groot** = meerdere sessies.

| # | Punt | Moeite | Wat er concreet moet gebeuren |
|---|---|---|---|
| 1 | **NPC-loopanimatie** (prio, r. 282) | klein | **Al half gedaan, nog niet gecommit:** `EWDailyRoutineComponent.cpp` zet `bUseAccelerationForPaths` + `bRequestedMoveUseAcceleration` (Motion Matching ziet bij AI-paden anders versnelling 0 -> trippelen). Bouwen, in `-game` op `L_Hattem_1535` met `ew.Time 12` + opname/`ew.NPCInfo` controleren, committen. Zo nodig `MaxAcceleration`/`BrakingDecelerationWalking` op de BP_EW_NPC-CDO gelijk aan de speler zetten. |
| 2 | **Modder zonder schoenafdrukken** (prio, r. 279) | klein | In `Tools/Terrain/download_ground_textures.py` `"Modder": "brown_mud_02"` vervangen door een Poly Haven-modder zonder zolen (eerst de preview op polyhaven.com nakijken, bv. `mud_forest`, `brown_mud_leaves_01`, `muddy_ground`-achtige sets). Ook `"Pad": "brown_mud_dry"` nakijken op afdrukken. Daarna downloaden en `setup_landscape_material.py` draaien (eigen editorrun). Alternatief: procedurele modder in `Tools/Textures/gen_materials_1535.py` met hoef- en klompsporen. |
| 3 | **Water afvinken: regenplassen op een pad controleren** (r. 510/549) | klein | Eén opname met `ue_mcp.py shot` (of `-game` + `ew.Weather Regen`, `ew.Wet 1`) op een padpixel; bij goed resultaat het ouderpunt afvinken. |
| 4 | **QA-meting na grote wijzigingen** (AI-team, r. 134) | klein | Sinds de laatste Hattem-meting (2026-11-04) zijn er NPC's, vuurlicht, fakkels, kaarslicht en een MetaHuman-speler bijgekomen. `Run-PerfBaseline.ps1` op `L_Hattem_1535` (vaste weilandcamera + Markt 's avonds) + `analyze_perf_csv.py`, verslag in `docs/perf/` (ew-qa-agent). Het punt zelf is doorlopend: voorstel om het als vaste regel in CLAUDE.md ("Hoe we werken") te zetten en dan af te vinken. |
| 5 | **Zwemmen: benen** (prio, r. 281) | middel | `AEWCharacter` speelt `anim_Swim_Surface_Fwd` op `DefaultSlot` (EWCharacter.cpp r. 625-629). Waarschijnlijke oorzaak: de GASP-AnimBP zet de slot alleen op het bovenlichaam of de voet-IK/benen-laag (of `UEWAnimInstance`) draait na de slot. Onderzoeken met een Unreal-Python-script dat de AnimGraph-volgorde logt; daarna voet-IK uit bij `MOVE_Flying`/zwemmen, of een eigen slot `FullBody` vóór de IK. Gelijk meenemen: `anim_Swim_Surface_Left/Right` staan al klaar in `Content/FreeAnimationLibrary/Animations/Swim` (roadmap r. 546 "links/rechts-anims"). |
| 6 | **Meer verlichting in en rond de stad** (prio, r. 285) | klein-middel | `Tools/Unreal/setup_hattem_lights.py` uitbreiden: lantaarn bij de deur van de herberg (en het uithangbord), fakkels/lantaarns bij de boerderij-erven (`FARMS`) en de molen, een paar huislantaarns aan gevels langs de hoofdstraten (1535: geen straatverlichting, wel lantaarns bij deuren en de wacht). Lantaarn als prop in `props_1535.py`. Eerst ew-designer laten bevestigen wat er in 1535 brandde. |
| 7 | **Glas-in-lood voor de kerk** (r. 383; door de gebruiker gekoppeld aan "huizen herzien") | middel | Nieuwe textuurgenerator in `Tools/Textures/gen_materials_1535.py` (loodnet + gekleurde vlakken per venstertype: ornament, wapen, heilige als silhouet) en een `M_EW_GlasInLood_Kerk` (doorschijnend, emissief bij kaarslicht) in `setup_building_materials.py`; materiaalslot voor de kerkvensters in `hattem_church.py`. Gekleurd binnenlicht pas bij een kerkinterieur. |
| 8 | **Wind op doek** (r. 489) | klein-middel | Er is al doek: het linnen zeil van `SM_Prop_Marktkraam` (en het uithangbord van de herberg). Zonder Chaos Cloth kan het als World Position Offset in het linnenmateriaal, gestuurd door een windwaarde in `MPC_EW_Weer` (toevoegen in `setup_weather_assets.py`, vullen vanuit `UEWTimeWeatherSubsystem`). Het uithangbord schommelen kan met een eenvoudige rotatie in C++ of WPO. Echte vlaggen/was komen pas met Chaos Cloth (FASE 3). |
| 9 | **Landschap: dijk, enken, heide** (r. 305 + "meer bos/heide", r. 444) | middel | Het referentieboek §5 vraagt in 1535 *meer heide en minder bos*, enken die hoger liggen, schaapskooi, en een lagere/smallere dijk. Nu: alleen een zandlaag op de hoge grond (`build_hattem_landmask.py` r. 71-75) en geen heidevegetatie. Doen: (a) ew-designer bepaalt waar heide/enk/bos ligt; (b) heideplant (struikheide) als grassoort/scatter (`download_vegetation.py`/`vegetation_polyhaven.py` of eigen generator), (c) enk-verhoging + verlaagd dijkprofiel in `build_hattem_heightmap.py`, (d) keten opnieuw (hoogtes, masker, materiaal, scatter in aparte editorruns). |
| 10 | **Biodiversiteit** (prio, r. 284) | middel | Meer soorten in `Tools/Terrain/download_vegetation.py` (Poly Haven CC0: meer grassen, bloemen zoals klaproos/margriet/korenbloem, distels, riet langs het water) -> `vegetation_polyhaven.py` -> `setup_vegetation.py`; nieuwe Landscape Grass-typen (bv. `GT_Oever`, `GT_Akkerrand`) in `setup_landscape_material.py` en stenen/struikgroepen in `build_hattem_scatter.py`. Let op het grasbudget (#11): lichtere meshes eerst of tegelijk. Gaat goed samen met #9. |
| 11 | **Prestaties weiland** (r. 551) | middel | Volgende stappen staan al in `docs/perf/2026-11-04_weiland_ab_samenvatting.md`: gras (~4 ms: lichtere grasmeshes, nu ~100k driehoeken per pol; dichtheid/afstand per profiel in `Config/DefaultGame.ini`), verspreiding (~3 ms: skinned-afstand verkleinen in `setup_hattem_scatter.py`, HLOD/cull distance), volumetrische mist (~3 ms). ew-qa meet, ew-techart past aan. Voor #10 doen helpt: biodiversiteit kost anders weer budget. |
| 12 | **Markt mooier** (prio, r. 287) | middel-groot | Nieuwe props in `props_1535.py`: kraam met luifel, manden, kisten, emmers, waren (kaas, vis, groente, laken), weegschaal/waag, pomp. Plaatsing in `build_props` (`build_hattem_blockout.py` r. 78-107) naar meer kramen + losse rommel. Eerst ew-designer: had Hattem een waag en een pomp op de Markt in 1535? Meer mensen = extra NPC's in `setup_npcs.py` (marktvrouw bestaat al). |
| 13 | **Meer huizen en gehuchten buiten het centrum** (prio, r. 290) | middel (onderzoek klein) | Stap 1 kan direct parallel: ew-designer zoekt plekken van 1535 (Van Deventer, TMK 1850, buurtschappen Molecaten/Veen/Hoenwaard, Zandkamp 40) -> `docs/research/GEHUCHTEN_1535.md` met RD-coördinaten. Stap 2: `FARMS`/nieuwe lijst in `build_hattem_blockout.py`, losse plaatsing met `hattem_farm.py` + kleine keuterhuisjes (nieuw generatortype). NPC's die er wonen: via `setup_npcs.py` met dagritme. |
| 14 | **Regen v2 + regenpakket-materiaalfuncties** (r. 480, r. 484) | middel | `AnimatedPuddleNormalMapMF`, `PuddleMF`, `WetMaterialWithSlidingDropsMF` staan lokaal in `Content/WeatherSystem/Materials/MaterialFunctions`. In `setup_weather_assets.py` aan `MF_EW_Nat` koppelen (kringen in plassen, druppels op verticale vlakken). Begroeiing nat: `M_EW_Foliage` in `setup_vegetation.py`; glas nat: `M_EW_GlasInLood`. Regen 's nachts en storm-zonvlekken: twee opnames (`ew.Time 23` + `ew.Weather Regen`; `ew.Weather Storm` midden op de dag), bij harde vlekken de wolkenschaduw/`SunScale` bij Storm aanpassen (EWTimeWeatherSubsystem.cpp r. 95-97). |
| 15 | **Alle huizen herzien / Gebouwen realistischer v2** (prio r. 288 + r. 397) | groot | Kan nu (geen afhankelijkheid), maar is het grootste stuk. Werk in `hattem_houses.py` (bevels, doorzakkende lijnen, dikkere kozijnen, beslag, goten, variatie in gevelhoogte/dakhelling), vertex colors voor verwering, en in `gen_materials_1535.py`/`setup_building_materials.py` (hogere resolutie, Substrate-lagen mos/roet). Voorstel: per stap opleveren (eerst één huistype als proef, gebruiker beoordeelt) en vóór de M2-meting. |
| 16 | **Rekwisieten realistischer v2** (r. 393) | groot | Samen met #15 en #12: `props_1535.py` (afgeronde randen, ongelijke duigen, inhoud), gebruikssporen via vertex colors, rommelige plaatsing in `build_props`. Logisch om met de markt-props (#12) te beginnen. |
| 17 | **Tijd/weer-toetsen vervangen door rusten/wachten** (r. 475) | klein-middel | Kan als v1 op de bestaande bank (`AEWSeat`/`UEWSitComponent`): zittend een toets "wachten" die `UEWTimeWeatherSubsystem` laat versnellen tot een gekozen uur. Bed/kampvuur bestaan nog niet; keuzemenu hoort bij FASE 9. Lage waarde nu; de toetsen werken. |

---

## 3. Wacht op

| Punt | Wacht op |
|---|---|
| **DLSS-plugin van NVIDIA** (FASE 0, r. 148) | De download van de gebruiker; NVIDIA moet een versie voor UE 5.8 uitbrengen. Tot die tijd TSR. |
| **Speler als MetaHuman** (r. 490) + deelpunt "Gebruiker beoordeelt de animaties" (r. 498) | Oordeel van de gebruiker (STATUS "Wacht op de gebruiker"). Basiskleur huid / vaste lichaamstypen wachten op MetaHuman Optional Content. |
| **Belichting: donkere nachten, vuur- en kaarslicht** (r. 555) + "Gebruiker beoordeelt fakkels, vensters en nachtkleur" (r. 566) | Oordeel van de gebruiker. Daarna kan het ouderpunt af (alle andere deelpunten zijn `[x]`). Uitbreiding van het licht zelf staat onder "nu doen" #6. |
| **MLDeformerSample** (r. 503) | De protagonist (FASE 3); verplaatsen (zie afvinken). |
| **HyperAttributeManager** (r. 505) | Alleen naslag bij "Voetstappen per ondergrond" (FASE 8); verplaatsen. |
| **Voyager Cover System** (r. 507) | Gevechten in 2026 (FASE 6); verplaatsen. |
| **PCG-regels** (ouderpunt r. 406) | De deelpunten "meer bos/heide" (nu doen #9) en de akkerranden (bestaan pas als er enken/akkers zijn, #9). Opmerking: de verspreiding is nu een Python-berekening, geen PCG-framework; als dat zo blijft, het punt hernoemen of in DECISIONS vastleggen. |
| **Prestatiemeting M2 en optimalisatie** (r. 567) | Gebouwen v2 (#15) en de prioriteitenlijst; tussentijdse metingen kunnen wel (#4, #11). |
| *Wind op echte vlaggen/was aan de lijn* (deel van r. 489) | Chaos Cloth / kledingpakket (FASE 3). Het zeil en het uithangbord kunnen nu al (#8). |
| *Gekleurd licht door de kerkramen naar binnen* (deel van r. 383) | Kerkinterieur ("Huizen betreedbaar", FASE 3). Het glas zelf kan nu (#7). |

---

## Opmerkingen voor de hoofdsessie
- `git status` toont naast de NPC-fix ook gewijzigde `water.json`/previews, een ongetrackte `scatter.json` en
  `Config/DefaultEditor.ini` (die laatste is eerder al eens teruggezet, commit 293634b: "niet bedoeld voor git").
  Even nakijken vóór de volgende commit.
- Voorgestelde volgorde (waarde per moeite + de prioriteitenlijst van de gebruiker): 1-4 in één editorsessie
  (klein, alle vier zichtbaar of afvinkbaar), dan 5 en 6, daarna 9+10+11 als één landschapsblok, dan 12/13
  (met designer-onderzoek parallel, dat kan nu al starten) en tenslotte 15/16 als groot blok vóór M2.
