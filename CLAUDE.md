# EXOWORLD — context voor Claude (lees dit eerst)

Titel: **Exoworld**. Realistische fantasy-AAA-RPG in Unreal Engine 5.8, derde persoon.
**Jeremy** (23), een reiziger uit de omgeving van Zwolle, leeft in 1535. Via een scheur in het
universum raakt zijn wereld verbonden met 2026, en hij maakt het zijn doel die breuk te herstellen.
Setting: Zwolle en Hattem aan de IJssel. 1535 is realistisch, maar met magie, skills en
fantasy-architectuur. Magie werkt in beide tijdperken, en NPC's reageren er per tijdperk anders op.
Details staan in `docs/WORLD.md`.

## Hoe we werken (afspraken met de gebruiker)
- De gebruiker communiceert in het **Nederlands**. Antwoord in het Nederlands.
- De terminal sluit samen met Unreal, waardoor context verloren gaat. **Git is ons geheugen.**
  - Bij opstarten: lees `CLAUDE.md`, `docs/STATUS.md` (huidige stand + volgende stap) en de laatste
    entries van `docs/SESSION_LOG.md`. Daarna `git log --oneline -20`.
  - Na elk afgerond stuk werk: update `docs/STATUS.md`, voeg een entry toe aan `docs/SESSION_LOG.md`
    en **commit**. Commit klein en vaak, zodat er nooit werk zonder context verloren gaat.
  - Ontwerpkeuzes gaan in `docs/DECISIONS.md` (met datum en reden).
- Kwaliteit boven snelheid: neem de tijd voor realistische details in mensen en omgeving.
- Het doel is een AAA-uitstraling, geoptimaliseerd voor de PC van de gebruiker (zie hieronder).

## Omgeving
| Onderdeel | Waarde |
|---|---|
| Project | `E:\Projects\Exoworld` (git, LFS actief) |
| Engine | UE 5.8.4: `C:\Program Files (x86)\UE_5.8` |
| Blender | 5.2: `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe` (headless: `blender -b -P script.py`) |
| IDE | Visual Studio Community 2022 |
| GitHub | `gh` ingelogd als `Solomnis` (nog geen remote; pushen alleen na toestemming) |
| CPU | Intel i7-9700K (8 cores / 8 threads) |
| GPU | NVIDIA RTX 2070 SUPER (8 GB VRAM) |
| RAM | 16 GB |
| Schijven | C: 218 GB vrij, D: vol, E: 566 GB vrij |

## Prestatiebudget (doel-hardware hierboven)
- Doel: **60 fps op 1440p** met upscaling (DLSS/TSR Quality), 1080p native als fallback.
- GPU-frame ≤ 16,6 ms · VRAM ≤ ~6,5 GB · game-RAM ≤ ~10 GB (editor + Blender tegelijk is krap met 16 GB).
- Nanite + Virtual Shadow Maps + **Software Lumen** als basis; hardware-RT alleen waar het meetbaar loont.

## Mappenstructuur (gepland)
```
Exoworld/
  CLAUDE.md            ← dit bestand
  docs/                ← roadmap, status, log, beslissingen, design
  Unreal/              ← het .uproject (C++), Source/, Content/, Config/
  Art/Blender/         ← .blend bronbestanden (LFS)
  Art/Textures/        ← bron-textures (LFS)
  Tools/Blender/       ← Python-scripts voor de Blender→Unreal pipeline
  Tools/Scripts/       ← build-, test- en hulpscripts
```

## Conventies
- C++ modules met prefix `EW` (bijv. `AEWCharacter`, `UEWCausalitySubsystem`).
- Asset-naamgeving volgens de UE-stijlgids: `SM_`, `SK_`, `M_`, `MI_`, `T_*_D/_N/_ORM`, `BP_`, `ABP_`, `NS_`.
- Content per tijdperk: `Content/Exoworld/Era1500/…`, `Content/Exoworld/Era2026/…`, `Content/Exoworld/Shared/…`.
- Echte schaal: 1 UU = 1 cm. Blender-export in centimeters, Z-up, +X forward.
