# TSR-advies DoelPC: 67% of 58%? (2026-11-14)

Vraag: moet DoelPC (RTX 2070 SUPER, 1440p, doel 60 fps) van `r.ScreenPercentage 67` naar `58`?
Uitgangspunt: de metingen van stap 3a/3b in `2026-11-13_noodstop_10fps.md` (niet opnieuw gemeten).

## Wat is TSR (zonder jargon)
Het spel tekent elk beeld op een kleiner formaat dan je scherm (nu 67% van de breedte en hoogte) en TSR vergroot het
daarna slim naar 2560x1440. Het "slimme" zit erin dat TSR de vorige beelden onthoudt en de details daaruit aanvult.
Stilstaand is dat bijna niet van echt te onderscheiden; in beweging moet TSR die details steeds opnieuw opbouwen, en dan
zie je soms wat korrel, flikkering of een lichte veeg (bij gras, bladeren, dakpannen en dunne lijnen).
Hoe lager het percentage, hoe sneller het spel, maar hoe meer TSR moet "raden".

## Wat we zien
- Opnames 67% (`HighresScreenshot00781`) vs 58% (`00776`), 1:1 uitsneden: dakpannen kerk, verre gevels, keien,
  vakwerk: **geen zichtbaar verschil**. Boom links: bij 58% iets zachter (randenmaat ~9% lager). Verschil in de dakpannen
  komt van ander wolkenlicht, niet van TSR.
- Een stilstaande opname zegt niets over beweging. Epic: hoe lager de resolutie, hoe trager TSR nieuw beeld "bijleert"
  (bij 50% ~4 beelden i.p.v. 1), dus juist na draaien/lopen (achter een hoek vandaan, door bladeren) wordt het verschil
  zichtbaar. Gebruikers melden bij lagere TSR-schaal vooral **glinsterend gebladerte/gras in beweging**.
- 67% en 58-59% zijn de bekende standen "Kwaliteit" en "Gebalanceerd". Epic raadt alleen af onder 50% te gaan.
- Winst 58%: +4 fps lopend (52 -> 56), +11 fps stilstaand. Haalt lopend nog steeds geen 60 (GPU 15,7 ms + rest).

## Advies: dynamische resolutie tussen 58 en 67%
Niet vast 58%. Laat het spel **zelf** kiezen: 67% waar de GPU het aankan, en alleen omlaag (tot minimaal 58%) als het
beeld onder 60 fps dreigt te zakken. UE 5.8 ondersteunt dit op Windows/DirectX 12 (`GRHISupportsDynamicResolution = true`
in `WindowsD3D12Device.cpp`; sinds 5.7 ook op pc) en TSR is erop gebouwd (consoles doen dit standaard).
Wat je merkt: op rustige plekken (velden, binnen) het scherpste beeld; in de drukke stad zakt het stil naar ~58-62% en
blijft de framerate stabieler. Eerlijk: lopend door Hattem zit de GPU nu op ~17 ms, dus daar zal het meestal bij ~58%
liggen; het verschil met vast 58% is vooral dat de rest van de wereld scherp blijft. Het lost de korte haperingen bij
het laden van stukken stad (1% low) **niet** op; dat zijn CPU-pieken.
Later: in het instellingenmenu een keuze "Kwaliteit (67%) / Gebalanceerd (58%) / Automatisch" (Automatisch = standaard).

Risico's: (1) werkt niet in Play-in-Editor, alleen in `-game`/Standalone; (2) het reageert met een paar beelden
vertraging; (3) heen-en-weer schakelen kan TSR onrustig maken (daarom min 8 beelden tussen wisselingen = standaard);
(4) bij grote sprongen kunnen render-targets opnieuw worden aangemaakt (hapering) - bereik daarom klein houden (58-67).

### Voorstel (nog NIET ingevoerd) - toevoegen aan de CVars van DoelPC in `Config/DefaultGame.ini`
```
"r.DynamicRes.OperationMode 2"                 ; aan, los van GameUserSettings (later 1 + menukeuze)
"r.DynamicRes.FrameTimeBudget 16.67"           ; doel 60 fps
"r.DynamicRes.MinScreenPercentage 58"          ; ondergrens = Gebalanceerd
"r.DynamicRes.MaxScreenPercentage 67"          ; bovengrens = Kwaliteit (bepaalt ook het VRAM)
"r.DynamicRes.TargetedGPUHeadRoomPercentage 5" ; standaard 10 (= mikt op 15 ms, zakt dan te snel)
```
`r.ScreenPercentage 67` blijft staan als terugval wanneer dynamische resolutie uit staat.

### Hoe meten
1. `-game`, 1440p, zelfde loopmeting als 3a (`ew.After 18 ew.TestWalk 5205 -12600 87 22 run noshot`), A-B-A in één
   run: `r.DynamicRes.OperationMode 0` (vast 67) / `2` / `0`. Vergelijk gem. fps, 1% low, GPU-tijd, en in de CSV de
   kolom met het gekozen schermpercentage (categorie DynamicResolution; live: `stat Unit` + `r.DynamicRes.*`-log).
2. Kijken in beweging: korte video (bv. Windows Game Bar, Win+Alt+R) van draaien bij de boom op de Markt en lopen langs
   gras, met 67 / auto / 58. Let op glinsteren van bladeren en vegen achter personages.
3. Let op haperingen bij het wisselen (CSV: pieken op het moment dat het percentage verandert). Zijn die er: bereik
   kleiner maken of terug naar vast 67/58 via het menu.

## Bronnen
- Epic, Temporal Super Resolution: https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-in-unreal-engine
- Epic, Dynamic Resolution: https://dev.epicgames.com/documentation/en-us/unreal-engine/dynamic-resolution-in-unreal-engine
- Epic-forum, dynamische resolutie op pc (DX12/Vulkan): https://forums.unrealengine.com/t/changes-needed-to-support-dynamic-resolution-for-windows-d3d12-vulkan-on-5-6/2724675
- Epic-forum, TSR feedback (gebladerte): https://forums.unrealengine.com/t/tsr-feedback-thread/883977
- Gebruikerservaring 67 = Quality, 59 = Balanced: https://reddit.rtrace.io/r/OptimizedGaming/comments/18ttiuu/ue45_improved_upscaling_fsr_dlss_taau_tsr/kfg2u3p/
- Engine-bron: `Engine/Source/Runtime/Engine/Private/DynamicResolution.cpp`, `UnrealEngine.cpp` (r.DynamicRes.OperationMode)
