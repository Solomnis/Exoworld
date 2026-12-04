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
