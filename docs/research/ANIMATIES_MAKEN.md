# Zelf animaties maken voor Exoworld (onderzoek 2026-11-23)

Vraag van de gebruiker: via welke weg kan Claude zelf animaties maken, genereren of ontwikkelen en ze in het spel
zetten waar ze nodig zijn? Gratis, erkende programma's mogen gedownload worden.

## Wat er nu al is
- **Pakketten:** GASP (lopen/rennen, Motion Matching), TavernAnims, Motifect (gebaren), CombatMagicAnims,
  FreeAnimationLibrary; omgezet naar ons skelet met de IK-retargeter (`setup_motifect_retarget.py`).
- **Eigen animaties met rekenwerk (Unreal-Python):** `make_smith_anim.py` (smid hamert) en `make_guard_anim.py` (wacht
  met hellebaard). Basis is de sta-animatie; per beeld nieuwe sleutels voor rug, armen en vingers, met eigen IK. Werkt
  goed voor rustige bewegingen met een voorwerp in de hand. Grote bewegingen van het hele lichaam (zagen met de benen
  erbij, schoffelen, gaan zitten, een kruisboog spannen) zijn zo veel werk en ogen al snel stijf.
- **Wat ontbreekt** (roadmap): zagen, wieden/schoffelen, mortel mengen, schieten met kruisboog/handboog, zitten en eten aan
  tafel, kinderen, later gevecht en magie.

Hardware: RTX 2070 Super (8 GB), i7-9700K, 16 GB werkgeheugen, 173 GB vrij op C:.

## Mogelijke wegen

| Weg | Wat het is | Kosten / licentie | Op deze pc? | Wie doet wat |
|---|---|---|---|---|
| **A. Kimodo (NVIDIA)**, tekst -> beweging | AI-model: "a man saws a plank on a trestle" -> beweging van een heel lichaam | Code Apache-2.0; gewichten `Kimodo-SOMA-SEED-v1.1` / `-RP-v1.x`: NVIDIA Open Model License, "ready for commercial use", bedoeld o.a. voor games. **Niet** de SMPLX-variant (alleen onderzoek) | ~17 GB VRAM standaard; met `TEXT_ENCODER_DEVICE=cpu` < 3 GB -> zou op de 2070 moeten passen (nog testen; getest door NVIDIA op 3090/4090) | Claude alleen |
| **B. MetaHuman Animator Markerless Motion Capture** (Epic, UE 5.8) | Plugin: beweging van lichaam, gezicht en handen uit een gewone video (webcam/telefoon, één camera, één persoon) | Gratis, ook commercieel; Windows; "experimental" in 5.8 | Ja (rekent lokaal) | Gebruiker: plugin op Fab aan de bibliotheek toevoegen (Epic-account) en zichzelf filmen; Claude: verwerken, retargeten, inbouwen |
| **C. Rekenwerk in Unreal-Python** (bestaand) | Zoals smid en wacht | Gratis | Ja | Claude alleen |
| **D. Vrije mocap-bibliotheken** | CMU Motion Capture (vrij te gebruiken), 100STYLE (CC BY 4.0, loopstijlen); Mixamo (gratis, ook commercieel, maar Adobe-account) | Let op: Bandai Namco-dataset en LAFAN1 zijn **niet commercieel** -> niet gebruiken | Ja | Claude (Mixamo: gebruiker logt in) |
| HY-Motion 1.0 (Tencent) | Tekst -> beweging, sterk model | **Licentie geldt niet in de EU** ("does not apply in the European Union") -> voor ons verboden; ook 24-26 GB VRAM | Nee | — |
| Cascadeur | Animatieprogramma met AI-hulp | Gratis versie niet commercieel; Indie betaald | — | Handwerk in een GUI, past niet bij onze scriptaanpak |
| FreeMoCap | Open-source mocap met meerdere camera's | AGPL; kalibratie en meerdere camera's nodig | Ja | Omslachtiger dan B |

## Advies: drie lagen
1. **Kimodo (A) voor werk- en dagelijkse bewegingen**: zagen, schoffelen, wieden, mortel mengen, gaan zitten, eten,
   vegen, tillen, kruisboog spannen. Claude kan dit helemaal zelf: tekst -> beweging (SOMA-skelet, NPZ) -> eigen
   omzetscript naar het UEFN-mannequin-skelet -> AnimSequence in Unreal -> `setup_npcs.py`. Daarna een **laag rekenwerk
   (C)** voor de handen op het voorwerp (zaag, schoffel), met de bestaande IK-functies van `make_smith_anim.py`.
2. **Markerless mocap (B) voor wat echt menselijk moet ogen**: gevecht (zwaard, pareren), magie-gebaren, tussenfilmpjes,
   gezicht en handen. Hiervoor filmt de gebruiker zichzelf of iemand anders (vaste camera, hele lichaam in beeld).
3. **Rekenwerk (C)** blijft voor precieze dingen met rekwisieten en als correctie op A en B.

Bibliotheken (D) alleen als aanvulling (bv. CMU voor iets specifieks); altijd eerst de licentie controleren.

## Stappenplan (roadmap)
1. Kimodo installeren in een eigen Python 3.11-omgeving (los van de rest, met `uv`), test op de RTX 2070:
   past het in 8 GB met de tekst-encoder op de CPU, hoe lang duurt één beweging?
2. Omzetscript SOMA -> UEFN-mannequin (`Tools/Animation/`), getest met een eenvoudige loop- en zitbeweging naast de
   GASP-animatie.
3. Eerste echte inzet: de timmerman zaagt op de werf (vervangt de smidsslag op de zaagbok), daarna schoffelen
   (tuinvrouw) en mortel mengen (metselaar). Elke keer in het spel bekijken en vergelijken.
4. Markerless mocap (B): gebruiker voegt de plugin toe en maakt een testfilmpje; Claude zet de pijplijn op.

## Bronnen
- Kimodo: https://github.com/nv-tlabs/kimodo , https://huggingface.co/nvidia/Kimodo-SOMA-SEED-v1.1 ,
  https://research.nvidia.com/labs/sil/projects/kimodo
- HY-Motion 1.0 licentie: https://github.com/Tencent-Hunyuan/HY-Motion-1.0/blob/master/License.txt
- MetaHuman markerless mocap: https://www.metahuman.com/news/metahuman-5-8-is-now-available ,
  https://dev.epicgames.com/documentation/metahuman/metahuman-animation-from-mono-video-capture-in-unreal-engine ,
  https://www.cgchannel.com/2026/06/get-the-free-metahuman-animator-markerless-mocap-plugin/
- Cascadeur licenties: https://cascadeur.com/plans , https://cascadeur.com/education
- FreeMoCap: https://pypi.org/project/freemocap/
