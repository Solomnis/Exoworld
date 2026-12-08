# Muren en texturen in tien versies (speeltest 2026-12-03, groep B)

Zes vaste camera's: de plekken uit de screenshots van de gebruiker (`Saved/Feedback/2026-12-03`, x1154/716/742/472/160)
plus de poortgevel met het kraampje; 10.30 uur. Script: `muur_foto.sh vNN` (scratchpad).

Feedback: kleurverschil op een muur; baksteen-herstelplekken steeds hetzelfde; textuur uitgerekt; texturen lopen in
elkaar; steen loopt onder een ander muurstuk door; overal diepte missen; rasterpatroon (texturen niet naadloos).

**Oorzaak (onderzocht):** `M_EW_Surface` legt de textuur via de UV's van elk los stuk, met per stuk een willekeurige
verschuiving (goed voor losse huizen in Hattem). Op de karavanserai geeft dat naden tussen muurdelen, en op ronde
vormen (torens: lathe-UV's) uitgerekte strepen.

| Versie | Wat veranderd | Grootste zwakte daarna |
|---|---|---|
| v01 | startpunt (`v01.jpg`) | uitgerekte voet van de ronde toren, naden tussen muurdelen, toon-/schaalverschil voet en muur, herhaalde baksteenplekken, weinig diepte |

**Plan v02:** eigen muurmateriaal `M_EW_Muur` met **wereldgebonden projectie (triplanar)**: de textuur wordt vanuit
drie richtingen in echte wereldmaat op elke muur gelegd, dus naadloos over alle stukken en niet uitgerekt.
| v02 | **M_EW_Muur** (`Tools/Unreal/setup_muur_material.py`): wereldgebonden projectie vanuit drie richtingen (kleur, normal in wereldruimte, ARM), tegelmaat leem 2,4 m / kalksteen 1,6 m / baksteen 1,2 m, sterkere normal (1,5-1,8), grote vlekken 7 m, vuil onderaan via vertexkleur; MI_K_Leem/Kalksteen/Baksteen eronder (`--terug` zet het terug) | naden tussen muurdelen en uitgerekte torenvoet weg, voet en muur zelfde schaal; nog: herhaalde baksteenplekken, rasterherhaling van ver, overgang voet-muur scherp |
| v03 | **baksteen-herstelplekken weg**: drie muurvarianten (SM_Serai_Muur10, _B, _C) met elk eigen onregelmatige lemen pleisterplekken (golvende rand, 1,5-3 cm dik, afgeschuind), afgewisseld; nieuw MI_K_Pleister (zelfde muurmateriaal, iets lichter); `--muren` zet alleen de muurdelen opnieuw | natuurlijk en niet meer herhaald; nog: van ver een rasterpatroon (texturen niet naadloos/herhaling), overgang voet-muur scherp, weinig echte diepte (geen uitstekende stenen) |

**Lessen (v03):** M_EW_Muur opnieuw maken wist de eigen waarden van de instanties (tint werd 0: muren zwart/grijs);
texturen daarom uit de oude ouders lezen en de tint vast in het script.
| v04 | landschap: ver weg (vanaf ~180 m) helemaal de gemiddelde kleur (was 80 %) en het reliëf vlak (`setup_karavaan_landscape_material.py`); `v04_bergen.jpg` vanaf de speeltestplek x50566: | het stippenraster in het dal is weg; open: badhuismuur van dichtbij controleren (zag er vlak uit), overgang voet-muur |
| v05 | voet met schuine bovenrand (waterlijst, 6 cm); holtes (AO uit de textuur) ook in de kleur, zodat muren in de schaduw diepte houden; landschap kiest rots op de echte stand van het vlak (per pixel) i.p.v. de uitgesmeerde vertexnormaal | serai-muren in schaduw en zon met diepte; **open:** de badhuismuur bij x19549 blijft vlak bruin (straaltest: het is SM_Badhuis met MI_K_Leem; oorzaak nog niet gevonden: vertexkleur/normalen van het badhuis nakijken) |

**Badhuis nagekeken (2026-12-03):** vertexkleur (verwering R ~0,3) en materialen zijn gewoon zoals bij de serai. Die
muur ligt de hele dag in diepe schaduw; dan verdwijnt het reliëf bijna helemaal. Beter via het licht (meer
hemellicht/terugkaatsing in de schaduw, of een lichtere schaduwkant), niet via het materiaal. Op de lijst.
| v06 | ijkpunt nieuwe werkwijze (moodboard + rubric `docs/moodboards/muren/`), zelfde zes camera's, geen wijziging sinds v05 | volgt uit het oordeel van de regisseur |
| v07mat | **materiaal** (`setup_muur_material.py`): eigen tint per muurdeel (hash van objectplek), regenstrepen (ruis lang in de hoogte), baksteen roder, pleisterplekken lichter (nieuwer) | strepen nog zwak (sterker gezet voor v07), vormen (bogen, dakrand, voet) volgen in v07 |

## v07 (geometrie) — 2026-12-04, na oordeel regisseur v06
Generator `Tools/Blender/generators/karavanserai.py` (ew-techart). Voor/na in Blender (vlakke kleuren, geen Unreal):
`v07_blender.jpg` (nis, poort, dakrand + toren, voet, kamerboog). Materialen, verweringskleur en schaduwkant volgen
in de hoofdsessie.

| Punt | Wat veranderd |
|---|---|
| M5/M11 bogen | Rollaag van losse gebakken stenen (25 x 12 x 5 cm, op z'n kant, radiaal, voeg 1,2 cm terug) met wigvormige sluitsteen en negge (staand verband, strek/kop om en om) om de blinde nis, de poortboog (dubbele rollaag) en de kamerbogen; koppen als dorpel van de nis. Nieuw slot **MI_K_Rollaag** (stenen), voegstrook in MI_K_Pleister. Nis lager gezet (aanzet 3,3 m): de top werd eerst door de dakrand afgesneden. |
| M11 balkkoppen | Houten spuiers weg op muren, poort en toren (Noord-Afrikaans/Sahel). |
| M4 dakrand | Uitkragende baksteenlaag + tandlijst (dandane, stenen op 45 graden) + laag, met daarop een afgeronde afdeklaag die 5 cm overstekt (MI_K_Pleister); afdekrand aan de hofkant van het muurpad, de poort en de kamerdaken; toren: tandlijst, afdeklaag op de borstwering en kapjes op de kantelen. |
| M6 oppervlak | Grote muurvlakken (buiten, binnen, poort-hofkant, torenromp) golven 2-3 cm over ~2,5 m (geen kaarsrechte vlakken); pleisterplekken volgen mee; vlak rond de baksteen en naar 0 aan de uiteinden (naadloos naar het volgende muurdeel). |
| M7/M10 voet | Voet 12 cm de grond in en onderaan 1-7 cm ingesleten (wisselend langs de muur, tot ~0,45 m hoog), ook bij poort en toren; poort-hofhoeken 5 cm afgerond; poortkaders lopen door tot de gevel (zweefden 12 cm ervoor). |

Driehoeken: muur ~8 300 (was 1 472), poort 8 380 (784), toren 4 852 (720), kamer 2 064 (152); Nanite. Botsing
ongewijzigd (zelfde UCX: poortdoorgang en deuren blijven vrij). Open: tandlijst/rollaag in Unreal op 2 m bekijken; de
kamerboog loopt nog steeds tegen het dak (rollaag stopt eronder, vorm vast vanwege de gordijnen).
| v07 | **vormen + materiaal**: baksteenbogen met rollaag en voegen (nis, poort, kamers), dakrand met tandlijst en afdeklaag, houten balkkoppen weg, ingesleten voet, golvende vlakken (techart-agent, `karavanserai.py`); MI_K_Rollaag; eigen tint per muur, regenstrepen, roder baksteen, lichtere pleisterplekken (`v07.jpg`) | schaduwkant (M9) en extra bewijscamera's (close-up, boog 2 m, 20-30 m, badhuis in schaduw) |

**Extra bewijs v07 (`v07_extra.jpg`, script `muur_foto2.sh`):** badhuis-schaduwmuur 10.30 (boven links) en 16.40 (onder
midden), close-up muurvoet op ~1 m, poort met kraampje van dichtbij, lange muur met poort op ~25 m. **Schaduwkant (M9):**
test met `ew.LocalExposureShadowDag` 1,0 / 0,8 en `ew.SkyLeak` 0,3 gaf geen verschil: de badhuismuur blijft vlak bruin. Oorzaak
ligt in het materiaal (leemtextuur heeft weinig kleurcontrast; in de schaduw valt het normaalreliëf weg), niet in het licht.
| v08 | **materiaal**: leem bleker beige (moodboard #10 Kharanaq), pleisterplekken nog lichter, holte-donkering uit de normal map (reliëf zichtbaar los van het licht, ook in de schaduw) (`v08.jpg`, `v08_extra.jpg`) | schaduwmuur badhuis om 10.30 nog vrij vlak; regenstrepen zwak |
| v09 | **materiaal naar Kharanaq (#10)**: leem grotere maat (4 m) en zachter reliëf (glad handwerk i.p.v. rotsnoppen), nieuwe parameter Verzadiging (textuur was oranje; tint werd boven 1 afgekapt), leem bleek beige, baksteen/rollaag bleek geel-roze, holte-donkering zachter. Gemeten cam 2 in de zon: 129/92/64 (v08) → 148/112/82 (verhouding nu als Kharanaq; absolute waarden zijn per camera anders belicht) | schaduwkant badhuis lichter maar nog vlak; muur misschien iets grijs |
| v10 | voet grijs-beige (Kalksteen verzadiging 0,35; #10), leem weer iets meer korrel (maat 3,2 m, reliëf 1,0), regenstrepen sterker; **nieuwe bewijscamera's op de binnenplaats** (dakrand en toren, bogen op ~3 m met figuur, muur-op-muur en poort) in `v10_extra.jpg` | voet nu te koel/wit naast de warme muur (voor v11 warmer gezet); regenstrepen wat regelmatig |
| v11 | voet warmer grijs-beige (past bij de muur, #10); zelfde bewijsset als v10 (`v11.jpg`, `v11_extra.jpg`) | regisseur |
| v12 | tint per muurdeel klein (±1,5 %), regenstrepen onregelmatig (tweede grove ruis) (`v12.jpg`, `v12_extra.jpg`) | op de binnenplaats en de toren blijven rechthoekige lichte vlakken: dat zijn de pleisterplekken (te licht); voor v13 dichter bij de leem gezet |
| v13 | pleisterplekken dichter bij de leem (`v13.jpg`, `v13_extra.jpg`) | toren en kamerwanden houden nog zachte rechthoekige/verticale vlakken |

## v14 (geometrie) — 2026-12-04, na oordeel regisseur v13
Generator `Tools/Blender/generators/karavanserai.py` (ew-techart). Voor/na in Blender (vlakke kleuren, geen Unreal;
links voor, rechts na): `v14_blender.jpg` (dakrand vanaf de grond, voet, toren; muur en toren in strijklicht; hofmuur).
Blend en FBX's zijn al gemaakt (`Art/Export/Era1500/Architecture/SM_Serai_*.fbx`); geen nieuwe materiaalslots.

| Punt | Wat veranderd |
|---|---|
| M1/M3/M6 pleisterplekken | Geen platte plaat met afgeschuinde rand meer: elke plek is een onregelmatige klodder (7 ringen x 40), dikte 1,2-2,5 cm in het midden die zacht naar 0 loopt en aan de rand 4 mm in de muur wegzakt. Buitenste ring in MI_K_Leem (zelfde wereldtextuur, alleen reliëf), kern in MI_K_Pleister; niet over voet, nis, naad of afdeklaag. Op toren en kamerwanden staan **geen** pleisterplekken in de mesh: die rechthoeken komen uit het materiaal (zie onder). |
| M6/M9 reliëf | Grote vlakken (muur binnen/buiten, borstwering, poort-hofkant, torenromp, kamer achter- en zijwanden) op een raster van 14-15 cm: golving (v07) + handgesmeerd op ~0,3 m (5-7 mm) + brede troffelhalen (holte met licht opgestuwde rand, 4-10 mm, 0,7-1,7 m lang). **Zachte normalen** (randen boven 35 graden gesplitst), dus het reliëf leest ook in de schaduw; v07 was vlak gearceerd. Toren: naadloze 3D-ruis rondom. Naar 0 aan de uiteinden (naadloos naar het volgende deel). |
| M6/M7 hoeken | Poort: hofkant-hoeken 9 cm rond (3 segmenten), voorhoeken boven de muur (z > 6,3) 8 cm, borstwering 7 cm, plus onregelmatige erosie (0-1,4 cm, onderaan tot 4 cm extra); kamerplatform voorrand 6 cm rond. De muurdelen zelf hebben geen buitenhoeken (eindigen in toren/poort). |
| M4 dakrand | Afdeklaag nu een dikke lemen broodvorm (38 cm hoog, 10 cm overstek, hoogte/breedte per 25 cm licht ongelijk) zoals Kharanaq #10, op de tandlijst (blijft). Muur en poort. |
| M4/M7 voet | Geen rotsbank: leem (MI_K_Leem) met rijen veldkeien (MI_K_Kalksteen, 13-24 cm, 2-4,5 cm uitstekend, verspringend, soms een gat), onregelmatige bovenlijn 0,95-1,2 m (aan de uiteinden 1,05 m), afgeronde waterlijst, 1-2 baksteenpijlertjes per kant (MI_K_Rollaag), onderaan uitgespoeld. Muur, poort en toren gelijk; romp begint daarachter (0,4 m). |
| M11 kantelen | 8 vierkante blokken met kapje weg; 18 smalle lemen kongere (34 cm breed, 56 cm hoog, ronde top, licht scheef/ongelijk, zachte randen). Bron: moodboard #11 (Rayen, Bam). |

Driehoeken: muur ~48 000 (was 8 300), poort 26 300 (8 380), toren 36 700 (4 852), kamer 12 300 (2 064); Nanite. Botsing
ongewijzigd (UCX gelijk; de afdeklaag steekt 20 cm boven de UCX van 6,2 m uit, niet beloopbaar).

**Unreal (hoofdsessie):** `import_assets.py --filter SM_Serai` (FBX's staan klaar), daarna `setup_karavaan_map.py` hoeft niet
(zelfde namen/oorsprong). Slots per asset: Muur10/_B/_C: MI_K_Kalksteen (nu alleen de keien), MI_K_Leem (ook de voet en
pleisterranden), MI_K_Pleister (kern plekken, afdeklaag, voegen), MI_K_Rollaag (bogen, tandlijst, pijlertjes); Poort +
MI_K_Baksteen, MI_K_Hout; Toren + MI_K_Baksteen (band); Kamer + MI_K_Hout. **Materiaal:** MI_K_Kalksteen draagt nu
losse keien (13-24 cm): textuurmaat kleiner (~0,6 m) en iets bleker/grijzer dan de leem, anders lezen ze als witte
eieren; de rechthoekige vlakken op toren en kamerwanden komen uit M_EW_Muur (regenstrepen-ruis/tint per muurdeel/overgang
van de projectierichtingen), niet uit de mesh.
| v14 | **vormen (techart)**: onregelmatige pleisterplekken met zachte rand, ronde hoeken, dikke lemen afdekrand (Kharanaq), voet van veldkeien in leem met baksteenpijlertjes, ronde Perzische kantelen, cm-reliëf op grote vlakken; nieuwe bewijsfoto's: bovenmuur op 1 m, bewoner tegen de buitenmuur (hoogte), schuin bij de poort (`v14.jpg`, `v14_extra.jpg`) | keien lezen als witte eieren (voor v15 donkerder gezet) |
| v15 | keien donkerder (tint 1,45/1,28/1,06) (`v15.jpg`, `v15_extra.jpg`) | regisseur |

**Schaduwkant via het licht (2026-12-05):** PostProcess_Global `indirect_lighting_intensity` 2,0 gaf op de badhuismuur om
10.30 geen verschil (89/60/42 → 90/61/42). Vermoedelijk stuurt EWTimeWeatherSubsystem de nabewerking elke frame, of de
schaduw komt vooral van de hemel. Kharanaq (#10) heeft schaduw ≈ zon; dat vraagt een gerichte lichtstudie (hemellicht,
terugkaatsing van de bleke grond, belichting) — apart onderwerp. Waarde blijft 2,0 tot die studie (geen effect gezien).

## v16 (geometrie) — 2026-12-05, na oordeel regisseur v15
Generator `Tools/Blender/generators/karavanserai.py` (ew-techart). Voor/na in Blender (vlakke kleuren, geen Unreal; links
voor, rechts na): `v16_blender.jpg` — voet op ~1 m, voet langs de muur, muur in strijklicht, krimpscheur op ~0,7 m, toren,
kantelen. Blend en FBX's opnieuw gemaakt (`Art/Export/Era1500/Architecture/SM_Serai_*.fbx`); geen nieuwe materiaalslots.

| Punt | Wat veranderd |
|---|---|
| M10/M3/M8 keien | Geen bollen meer: **platte veldstenen** 10-20 cm (11-puntsomtrek, soms een rechte breukkant, licht bol, 3 cm diep in de muur). Het midden steekt 3-10 mm uit, de rand ligt 2-5 mm **onder** het leemvlak (leem loopt over de rand). Willekeurig geplaatst (darts met ellips-afstand 1,5-5 cm, eerst grote, dan kleinere in de gaten, grove dichtheidsruis): geen rijen of stippenband. Baksteenpijlertjes nu elke 2,2-3,2 m (vakken zoals #10; muur 3-4 per kant, toren 5). |
| M1/M10 voetbovenlijn | Eén doorlopende zachte lijn: ±4 cm over ~3 m en ±1 cm over ~0,8 m (was ±11 cm over 1,9 m + ±3,5 cm over 0,45 m), uitloop naar 1,05 m aan de uiteinden over 1,5 m. Toren idem. |
| M3/M6 troffelreliëf | Bron van de rijen: ruis van ~0,3 m (7 mm) en golfjes op de assen van het raster. Nu: zelfde lage golving maar in een gedraaid en vervormd domein, golfjes van ~1 m (4 mm) i.p.v. 0,3 m, troffelhalen 60 % minder, breder, 2-5 mm diep, zachte gaussvorm, in willekeurige richting (0-180 graden). Plus groepjes fijne troffelkrassen (3-5 lijnen, 2 mm breed, 1-1,5 mm diep). |
| M6/M7 krimpscheurtjes | Echte groeven in de mesh (`groeven()`: per segment drie sneden, V-groef 3-4 mm breed, 2-4 mm diep, uiteinden lopen naar 0): per muurkant 4-6 netwerkjes (hoofdscheur 0,3-0,9 m + 1-3 zijtakken) bij de voet, bij de uiteinden en op het vlak; poort-hofkant 4. Niet in de nis. |
| M7 uitgesleten | Waterlijst van de voet onregelmatig uitgesleten (0-1,5 cm, fijner raster 12 cm); uitgespoelde voet en ronde poorthoeken blijven (v14). |
| M1 toren | Geometrie nagekeken (normalen als kleur, binnenwaartse vlakken, losse stukken): **geen** losse vlakken of omgeklapte normalen. Wel gevonden: het rompprofiel had knikken op 2 en 5 m (lichtsprong rondom = horizontale banden) en een strook van 1,8 m zonder troffelhalen op de naad (verticale band). Nu één zachte taps (2,30 -> 2,02 m), halen rondom naadloos, romp onderaan dicht (beter distance field voor Lumen). Baksteenband volgt de nieuwe taps. |
| M1 kamerwanden | Geometrie nagekeken: achterwand is één doorlopend vlak met zachte normalen, geen panelen. De vlakke strook langs de zijwanden is smaller (uitloop 0,2 m i.p.v. 0,35 m). De lichte/donkere verticale banen komen dus niet uit de mesh (zie Unreal). |
| M11 kantelen | 22 i.p.v. 18, breder (40 cm), tussenruimte 8-17 cm (was ~30 cm); **getrapt profiel**: volle breedte tot ~0,22 m, trede van 3,5 cm, ronde kop. Bron: lokale foto Rayen (moodboard #11). |

Driehoeken: muur ~74 000 (was 48 000), poort 36 600 (26 300), toren 40 200 (36 700), kamer gelijk; Nanite. Botsing
ongewijzigd. Bekend: rond de uiteinden van scheurtjes kleine schaduwwiggen (lange smalle driehoeken van de sneden), alleen
zichtbaar in vlak strijklicht zonder textuur; 1-7 vlakjes met bijna nul oppervlak per muur (validator: waarschuwing).

**Unreal (hoofdsessie):** `import_assets.py --filter SM_Serai` (FBX's staan klaar; zelfde namen, oorsprong en slots,
`setup_karavaan_map.py` hoeft niet). Daarna controleren: (1) toren en kamerwanden in *Lighting Only* en *Base Color*: zit
het donkere vlak / de banen in de belichting (Lumen/distance field: Distance Field Resolution Scale van SM_Serai_Toren
en _Kamer naar 2) of in de basiskleur (M_EW_Muur: vlek-/tintruis per muurdeel of overgang van de projectierichtingen)?
De mesh is het niet meer. (2) MI_K_Kalksteen draagt nu platte stenen van 10-20 cm: textuurmaat ~0,4-0,6 m, grijs-beige
en net donkerder dan de leem (#10), niet krijtwit. (3) Muur op 1 m in strijklicht: scheurtjes zichtbaar, geen
gewatteerde rijen.
| v16 | **vormen (techart)**: platte keien vlak in de leem in vakken tussen pijlertjes, doorlopende voetlijn, rustig onregelmatig reliëf, krimpscheurtjes, getrapte kantelen dicht op elkaar (Rayen #11); **materiaal**: leem minder oranje (verzadiging 0,32), keien donkerder en fijner; bewoner dichter bij de buitenmuur (`v16.jpg`, `v16_extra.jpg`) | regisseur |

## Open na v16 (muren gestopt op 2026-12-05, zie `docs/moodboards/muren/OORDEEL_v16.md`)
Score regisseur: 2× een 2 (opbouw, bogen), 10× een 1, geen 0 (begon op v06 met 0× een 2 en 3× een 0).
Nog open: vlakken/banen in toren, hofmuur, cam 3 en 5 (eerst Base Color / Lighting Only bekijken); liggende bultrijen op
25 m; muur 15-25 % te donker (licht of belichting, de tint klopt); keien en voet grijswit → grijs-beige; krimpscheurtjes
zichtbaar maken; regensporen; kantelen met ronde kop en smalle tussenruimte (Rayen #11); bewijs: figuur tegen de muur over
de hele hoogte, doorkijk muurdikte, deur op 2 m. **Schaduwkant (M9) en helderheid: aparte lichtstudie** (badhuis ~59 % van
de zon; Kharanaq ≈ 100 %; meer indirect licht in de nabewerking gaf geen verschil).

## v17 — 2026-12-07/08, open lijst v16 na de lichtstudie
| versie | wat | door |
|---|---|---|
| v17a | regensporen opnieuw: smalle, slingerende strepen (41 cm-cellen langs een gebogen as, 150-550 cm lang vanaf de kroon) i.p.v. de blokbalken van 22 cm × 7 m; muurnaad zonder groef (reliëf loopt naar het gemiddelde, `NAAD_W` 1,6) (`v17a.jpg`, `v17a_extra.jpg`) | techart |
| v17d | **lijn cam 5 gevonden**: geen naad of scheur maar de hoektoren, die met zijn romp langs het muurvlak scheerde (Nanite-instanties: muur paars, toren groen). Torens 0,9 m binnen de hoek i.p.v. 2,2 m (`TOREN_IN`, `--torens`): ze staan nu grotendeels buiten de muur, zoals echte hoektorens (`v17d.jpg`) | techart |
| v17e | keien grijs-beige en donkerder: MI_K_Kalksteen tint 0,92/0,88/0,80 (was 1,15/1,03/0,88), verzadiging 0,22 (was 0,35) (`v17e.jpg`) | techart |
| v17f-i | proef muur lichter (doel Kharanaq ~177/141/104, nu ~143/115/93): leem ×1,2 → auto-belichting maakt het weer donker (+2 %); nieuwe kaarttag `EWExposureBias` (C++, alleen overdag) +0,3/0,45/0,55 EV → muur 154/160/167, **maar** lichtstudie zakt: cam 06 schaduwmuur R/B 0,88-0,92, boog 08 tot 2,13, lucht verzadiging 0,18. Niet gezet; tag blijft beschikbaar (sleutel `belichting`) | techart |
| v17j | eindstand: v17a-e, belichting en leem zoals lichtstudie v13c (`v17j.jpg`, `v17j_extra.jpg`). Lichtset gemeten (v13p/q): cam 06 schaduwmuur R/B 0,86 (v13c ~1,0): de nieuwe regensporen haalden donkere banen weg uit het meetvlak; zon_indirect 4,5 hielp niet (terug) | regisseur |

Open na v17: muur ~19 % te donker blijft (alleen op te lossen samen met de lichtstudie, de schaduwkant gaat mee); cam 06
meetvlak opnieuw kiezen of schaduw-R/B anders oplossen; regensporen nu te zwak (M7); kantelen ronde kop (Rayen #11);
harde richel bovenkant voet; cam 3 lichte paneelvlak.

**Oordeel regisseur v17** (`docs/moodboards/muren/OORDEEL_v17.md`): niet af. 3× een 2 (M3, M4, M5), 9× een 1, geen 0
(v16: 2× een 2). Volgorde v18: (1) oppervlak terug: zachte handgolf van 1-3 cm, krimpscheurtjes en stro op 1 m (nu glad
als stucwerk); (2) keien half in de leem, onregelmatiger, kleur dichter bij de leem; (3) torenplint in de kleur van de
muurplint met een afgeronde bovenrand (nu grijs, harde richel); (4) verwering: donkerder regensporen onder de kroon,
uitgespoelde voet en hoeken, rafelige pleisterplekken in plaats van oranje stippen; (5) kantelen in Rayen-vorm + figuur
tegen de buitenmuur; (6) kleur samen met de lichtstudie, badhuis 10.30/16.00 terug in de vaste set (M9 met één maat).

## v18 — 2026-12-08, na oordeel regisseur v17
| versie | wat | door |
|---|---|---|
| v18a | punt 1 (oppervlak): MI_K_Leem tegelmaat 3,2 → 1,8 m, normaal 1,0 → 1,6; regensporen vaker (drempel 0,62 → 0,45) en sterker (0,40 → 0,55). Korrel en scheurtjes op 1 m zichtbaar, maar op 10-25 m liggende rijen (cam 1, extra 4/9) (`v18a.jpg`, `v18a_extra.jpg`) | techart |
| v18b | middenweg 2,5 m / 1,25: korrel op 1 m blijft (extra 2/8), rijen op afstand veel zwakker (`v18b.jpg`, `v18b_extra.jpg`) | techart |
| v18c | punt 3: torenvoet zonder plat randje, nu een afgesleten schuine waterlijst (14 cm terug over 30 cm); punt 2: keien zakken dieper in de leem (uitsteek −1..+5 mm, leem 4-9 mm over de rand) (`v18c.jpg`). Nog open: torenplint iets grijzer dan de muurplint (cam 5), keien nog als stippen verdeeld | techart |
| v18d | punt 4 (verwering): **oorzaak zwakke regensporen gevonden**: `ObjectPositionWS` is het midden van de bounds, niet het draaipunt (Serai_Muur_W0: draaipunt 44,00 m, midden 47,24 m), dus de sporen begonnen sinds v07 ~3 m te hoog. Nu hoogte vanaf het draaipunt (`ActorPositionWS`) en dakrand per object (2 × (midden − voet) − 68 cm: muur ~5,9 m, toren ~8,3 m, poort ~9,3 m; ObjectBounds gaf in de shader onbruikbare waarden). Plus: kroonwas onder de dakrand (zachte rand, grove ruis), spatzone aan de voet (tot ~0,3-0,55 m, donkerder en grauwer), sporen 0,62; geen sporen binnen in de kamers (`STREPEN`, MI_K_LeemBinnen 0). Pleisterplekken: kleurgrens rafelig (per segment tussen ring 2 en 5, `karavanserai.py`) en kleur dichter bij de leem (verz. 0,20, tint 2,36/2,24/2,00): geen oranje stickers meer (`v18d.jpg`, `v18d_extra.jpg`). Les: maskers eerst als kleur tonen (debugbeeld) i.p.v. gokken; zaagtand was de spatzone op halve hoogte. Nog open: hoek toren-muur cam 3 (→ punt 3), badhuishoek (→ werklijst 9) | hoofdsessie |
| v18e | punt 5 (kantelen Rayen, M11/M12): toren met hoge borstwering (0,95 m, loopt licht naar buiten boven de tandlijst) met 8 smalle schietgaten, geen uitstekende afdekplaat meer; 16 brede kongere 62 × 85 cm met rechte flanken en volle ronde kop, tussenruimte ~1/3 (was 22 getrapte van 40 × 60 cm); toren nu 9,97 m. Nieuwe bewijsset `muur_foto3.sh` (`v18e_maat.jpg`): Salim tegen de buitenkant van de westmuur, torentop van buiten en dichtbij. **Gemeten: muur ~6,7 m = ~3,8 × een man; moodboard M11 vraagt ~8 m** → keuze op de werklijst (punt 10). Vaste set `v18e.jpg` | hoofdsessie |
| v18f | restpunten v18c: (1) torenplint = muurplint gemeten (cam 5 R/B 1,38 tegen 1,37; cam 6 1,53/1,52; het verschil was na v18d al weg, beide iets grauwer dan de romp door de spatzone); (2) keien: sterke dichtheidsruis op twee schalen (lege leemvlakken naast groepjes), maat 8-24 cm, 30 % bijna onder de leem, tint warmer en dichter bij de leem (0,84/0,77/0,66), alleen onder de waterlijst; (3) muurplint: schuine afgesleten waterlijst (laatste 0,32 m, 6 cm terug) i.p.v. een afgeronde vlakke bovenkant (rechte lichte lijn cam 3); (4) holle leemvulling (cove, ~17 cm) waar de toren de muren raakt, binnen en buiten, in de torenmesh; torens daarom naar hun hoek gedraaid (yaw 0/90/180/270; let op: `world()` spiegelt plan-y). Muur 62-65k driehoeken (was 74-78k) (`v18f.jpg`, `v18f_maat.jpg`) | hoofdsessie |

**Oordeel regisseur v18** (`docs/moodboards/muren/OORDEEL_v18.md`): niet af, 2× een 2 (M5, M10), 10× een 1, geen 0
(v17: 3× een 2). Beter: handwerk oppervlak, aansluiting toren-muur, Rayen-kantelen, stickers weg. Gezakt: regensporen lezen
als dunne donkere draden in een vast ritme (M3/M7), keienvoet van de muur bijna weg (M4). Volgorde v19: (1) regensporen als
brede zachte banen in groepjes, (2) voet terug als breuksteen (~de helft steen), (3) hoogte ~8 m of bron voor ~6,5 m + foto
muurdikte, (4) krimpscheurtjes/stro/rijen/stippelraster, (5) kleur en schaduwkant met de lichtstudie.

**v19a** (regisseur v18 punt 1, regensporen): sporen opnieuw in `M_EW_Muur` (VLEK): groepjes via grove ruis langs de
muur (~3,2 m, ~60 % leeg), cel 70 cm met brede zachte gauss-banen (10-40 cm), ~1/4 licht (kalkwas); baksteen en
rollaag in baksteenmodus (Strepen 2,8 = alleen lichte was); kroonwas los van de sporen. Geen draden of "kam" meer
(extra cam 9, cam 1). `v19a.jpg`, `v19a_extra.jpg`.

**v19b/c** (regisseur v18 punt 2, voet): keien dichter en groter (darts x1,8, 20-32 cm grote stenen, dichtheidsdrempel
0,38 -> 0,12, voegen 1-3,5 cm): ~de helft steen in groepjes. v19c: keisteen koeler en donkerder (0,74/0,69/0,61) zodat
de voet op 25 m als stenen strook leest (cam 6). Terras rond de serai gemeten: vlak op 44 m, de voet zit niet in de grond.

**v19d/e** (regisseur v18 punt 4, oppervlak): (1) tegelherhaling breken: elke triplanar-richting twee keer bemonsterd
(0,71x maat, verschoven), overvloeiend met grove wereldruis (~5 m), tegen liggende rijen/stippelraster; (2)
krimpscheurtjes: voronoi-randen (cel 11 cm, kromgetrokken), haarfijn met fwidth-uitdoving, onderbroken en in plekken;
(3) stro: korte lichte haalmpjes (cel 5 cm, ~20 %). Param `Krimp` (leem 1, pleister 0,8, binnen 0,5). v19d had
getekende lijnen in cellen van ~1 m (uu = x+y rekt uit op de toren); v19e neemt de as langs de muur via de normaal.

**v19f** (regisseur v18 punt 5, kleur): leemtint x1,17 en okergeler (2,62/2,46/2,10; pleister 2,76/2,58/2,18). De
basiskleur loopt tegen 1,0 aan, dus ook de belichting: kaarttag `EWExposureBias` +0,4, hemel 0,85, local exposure
schaduw 0 (`setup_karavaan_licht.py` HUIDIG; dat script zette eerder de oude leemtint terug, nu gelijk). Leem zon poort
127 -> 149, schaduw/zon-verhoudingen bijna gelijk (01 0,59; 06 0,67 R/B 0,87; 13 0,92). Open: hoogte (punt 3), hoeken.

**v19g** (regisseur v18 M7, "hoek extra cam 1/11 mesrecht"): dat is de westhoek van het badhuis. `badhuis.py` kreeg
`hoeken_rond`: vrije buitenhoeken (kleedruimte west, warme ruimte oost, stookruimte oost; niet waar delen tegen elkaar
staan) 12 cm rond (bevel 4 segm.), `ronde_hoek` van de serai (r 0,2) plus afgebrokkelde plekken 0-11 cm in vlekken van
~0,4-0,8 m hoog en onderaan +4 cm; ook de dakrand erboven. Gemeten inzet op de diagonaal 8,6-16,8 cm (was een rechte
lijn). Badhuis 9.758 driehoeken (was ~8.600). `v19g_extra.jpg` (cam 1, 11).

**v19h** (regisseur v18 punt 3, M11/M12; klant V20 = A, 8 m): `DZ = 1.3` in `karavanserai.py`. Muur 6,7 -> 8,0 m: de
extra hoogte zit in de vlakke band tussen nis en dakrand (voet, nis, rollaag en kroon gelijk; troffelhalen, scheuren,
pleisterplekken en botsvorm lopen mee). Muurpad 5,7 -> 7,0 m. Toren 9,96 -> 11,26 m (taps over de nieuwe hoogte,
baksteenband en holle aansluiting toren-muur +DZ). Poort 10,1 -> 11,4 m (pishtaq-rand rond de boog ongewijzigd). Trap
28 treden van 25 cm over 10 m (35 graden), eindigt 0,3 m voor de poort. Maatfoto: muur ~4,5 x de man (was 3,8)
(`v19h_maat.jpg`, `v19h.jpg`). **Nog niet nagelopen** (order 001 gepauzeerd): lopen over muurpad en trap, aansluitingen
poort/toren, pishtaq-rand tegen de hogere kroon.
