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
