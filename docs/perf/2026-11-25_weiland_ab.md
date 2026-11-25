# Weiland L_Hattem_1535: A/B opnieuw (2026-11-25)

Camera `ew.Cam -46000 0 727 -6 -129.8 75`, 12:00, helder, DoelPC, 2560x1440, vaste schermresolutie 58 %, 12 s per stuk,
`Tools/Scripts/Run-ABTest.ps1` (alle varianten in één run).

| Variant | GPU ms | frame ms | ShadowDepths | VolumetricCloud |
|---|---|---|---|---|
| basis | 18,80 | 20,1 | 2,99 | 1,14 |
| zonder landschapsgras (`grass.Enable 0`) | 18,76 | 20,1 | 2,97 | 1,07 |
| zonder volumetrische mist | 18,54 | 19,9 | 2,96 | 1,06 |
| zonder volumetrische wolken | 16,92 | 18,1 | 2,90 | - |
| VSM zon LodBias 0,5 | 18,18 | 19,5 | 2,53 | 0,92 |
| VSM zon LodBias 1 | 17,79 | 19,1 | 2,24 | 0,92 |

Op 4 november was het hier 20,0 ms (en eerder 22,6). Gras kost nu bijna niets (lichtere grasmeshes/dichtheid sindsdien),
mist 0,3 ms. Grootste posten: ShadowDepths 3,0, NaniteVisBuffer 2,8, TSR 2,4, NaniteBasePass 2,4, Lumen 1,7, wolken 1,1-1,9.
**Gedaan:** `r.Shadow.Virtual.ResolutionLodBiasDirectional 0.5` in DoelPC (-0,5 ms; schaduwen iets zachter).
**Nog ~1,7 ms boven budget:** kandidaten voor de prestatiemeting M2: wolken (1,9 ms; bv. VolumetricRenderTarget-instellingen
per profiel of goedkopere wolken op afstand), WPO-bomen en VSM-paginacache (schaduw), Nanite-pixels (DicingRate al 8).
