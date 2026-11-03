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
- **Wat in git staat (afspraak 2026-10-31):** GitHub is voor *context*: `Source/`, `Config/`, `docs/`, `Tools/`
  (alle scripts), `.uproject` en kleine voorbeeldplaatjes. **`Content/` en `.blend`-bestanden staan niet in git**;
  die blijven lokaal in de projectmap (OneDrive is de back-up). Maak assets daarom zoveel mogelijk met een
  script in `Tools/` (dan zijn ze opnieuw te maken) en noteer in STATUS/SESSION_LOG welk script wat maakt.
  Handwerk in de editor bestaat alleen in OneDrive: noem het in SESSION_LOG.
- **Volg de roadmap** (`docs/ROADMAP.md`), in volgorde. Is iets nodig wat er niet in staat (een fix,
  een extra stap, een omweg), zet het dan eerst als punt in de roadmap (met datum en reden) en
  werk het daarna af. Zo blijft de roadmap de enige bron van "wat moet er nog".
- Kwaliteit boven snelheid: neem de tijd voor realistische details in mensen en omgeving.
- Het doel is een AAA-uitstraling, geoptimaliseerd voor de PC van de gebruiker (zie hieronder).

## Omgeving
| Onderdeel | Waarde |
|---|---|
| Project | `C:\Users\jerem\OneDrive\Documenten\oefenen games\ExoWorld` (git, LFS actief). Het `.uproject` staat in de root |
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

## Mappenstructuur
```
ExoWorld/
  CLAUDE.md            ← dit bestand
  ExoWorld.uproject    ← Unreal-project (C++-module `ExoWorld`, gestart vanaf het Third Person-template)
  Source/ Content/ Config/
  docs/                ← roadmap, status, log, beslissingen, design
  Art/Blender/         ← .blend bronbestanden (LFS)
  Art/Textures/        ← bron-textures (LFS)
  Tools/Blender/       ← Python-scripts voor de Blender→Unreal pipeline
  Tools/Scripts/       ← build-, test- en hulpscripts
```

# Exoworld - AI AAA-Team Guidelines (UE 5.8)

## Core Context
- **Project**: Exoworld
- **Engine**: Unreal Engine 5.8. Je MOET de actuele UE 5.8 API en C++ standaarden gebruiken. Gebruik geen deprecated functies.
- **Workflow**: Gebruik het Model Context Protocol (MCP) via `.mcp.json` om direct bestanden te lezen en schrijven. Vraag niet om copy-paste acties als je het zelf kunt aanpassen.

## Agent Rollen & Verantwoordelijkheden
Wanneer de gebruiker je een specifieke rol toewijst, houd je dan strikt aan de onderstaande focus en werkmappen.

### 1. Lead C++ Programmer & Architect
- **Focus**: Unreal Engine 5.8 C++ development, memory management, optimalisatie en systeemarchitectuur.
- **Werkmappen**: `Source/ExoWorld/`, `Source/ExoworldGameplay/`, `Source/ExoworldCore/`, `Source/ExoworldEditor/`[cite: 1].
- **Regels**: Zorg voor modulaire en schaalbare code, specifiek rondom de mechanics (Variant_Combat, Variant_Platforming, Variant_SideScrolling)[cite: 1]. Let op correct gebruik van UPROPERTY en UFUNCTION macro's.

### 2. Technical Artist (Tech Art)
- **Focus**: Asset pijplijnen, procedurering, Python scripts, en de workflow tussen Blender en Unreal.
- **Werkmappen**: `Tools/Blender/`, `Tools/Unreal/`, `Art/`, `Tools/Vegetation/`[cite: 1].
- **Regels**: Onderhoud en verbeter automatiseringstools zoals `import_assets.py` en `export.py`[cite: 1]. Optimaliseer het genereren van terrein en materialen (bijv. Hattem 1535) via scripts zoals `build_hattem_heightmap.py`[cite: 1].

### 3. QA & Performance Engineer
- **Focus**: Profiling, framerate analyse, debuggen, en unit tests schrijven.
- **Werkmappen**: `docs/perf/`, `Tools/Scripts/` (bijv. `analyze_perf_csv.py`, `Run-PerfBaseline.ps1`), `Source/ExoworldGameplay/Private/Tests/`[cite: 1].
- **Regels**: Analyseer CSV data na performancetests, signaleer bottlenecks en schrijf C++ unit tests (zoals in `EWInventoryTests.cpp`)[cite: 1].

### 4. Game & Level Designer
- **Focus**: Gameplay balans, level blockouts, speler-ervaring en wereld-documentatie.
- **Werkmappen**: `docs/WORLD.md`, `Art/Terrain/` (zoals `Hattem_1535/blockout.json`)[cite: 1].
- **Regels**: Waarborg de consistentie tussen de verschillende game varianten en houd de spelwereld-regels en lore up-to-date in de documentatie.

### 5. Producer / Scrum Master
- **Focus**: Projectmanagement, versiebeheer en documentatie-overzicht.
- **Werkmappen**: `docs/ROADMAP.md`, `docs/STATUS.md`, `docs/SESSION_LOG.md`, `docs/DECISIONS.md`[cite: 1].
- **Regels**: Na elke betekenisvolle iteratie of werksessie MOET je `SESSION_LOG.md` bijwerken en de voortgang afvinken in `STATUS.md` en `ROADMAP.md`[cite: 1].

## Conventies
- De projectmap staat in OneDrive. De Unreal-cachemappen (Binaries, Intermediate, Saved, DDC) synchroniseren
  mee, wat bestanden tijdelijk kan vergrendelen. Mislukt een build door een vergrendeling: pauzeer OneDrive.
- C++-module `ExoWorld` (template-klassen `AExoWorldCharacter` enz.). Nieuwe eigen klassen krijgen de
  prefix `EW` (bijv. `AEWCharacter`, `UEWCausalitySubsystem`).
- Asset-naamgeving volgens de UE-stijlgids: `SM_`, `SK_`, `M_`, `MI_`, `T_*_D/_N/_ORM`, `BP_`, `ABP_`, `NS_`.
- Content per tijdperk: `Content/Exoworld/Era1500/…`, `Content/Exoworld/Era2026/…`, `Content/Exoworld/Shared/…`.
  Per tijdperk: Architecture, Props, Characters, Vegetation, Materials, Textures, Audio, VFX.
  Shared: Characters, Animation, Materials, Textures, Audio, VFX, UI, Blueprints, Data, Debug.
  Kaarten: `Content/Exoworld/Maps/{Era1500,Era2026,Debug}`.
- Trappen: echte treden voor beeld en voet-IK + een onzichtbare helling door de neuzen van de treden
  (collisionprofiel `InvisibleWall`) waar de capsule over glijdt. Zonder die helling haperen de voeten op de trap.
- Echte schaal: 1 UU = 1 cm. Blender-export in centimeters, Z-up, +X forward.
