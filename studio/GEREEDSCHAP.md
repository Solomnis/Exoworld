# GEREEDSCHAP — testen, niet gokken

BOUW kiest hier vóór het werk; alleen status **WERKT** mag zonder extra test. Nooit WERKT zonder test. Bereikbaarheid in
één keer: `Tools/Scripts/Check-Gereedschap.ps1 [-Mcp]`. Werkt iets niet: één keer herstellen, dan de reserve, en hier noteren.
Zware AI (ComfyUI, ACE-Step, Chatterbox) alleen met Unreal dicht; eerst alles opslaan. Onbekende functie: eerst opzoeken.

| Hulpmiddel | Waarvoor wel / niet | Start | Controle | Reserve | Test | Status |
|---|---|---|---|---|---|---|
| **Unreal MCP** (poort 8000; sinds 2026-12-08 22 toolsets: EditorToolset, LiveCoding, AutomationTest; AllToolsets uit) | kaart, actors, materialen, console, spel starten, Live Coding / niet: zware batch-import | editor openen (`Start-Exoworld.bat`), `python Tools/Scripts/ue_mcp.py list` | `ue_mcp.py list` + `cmd "stat fps"` | headless `UnrealEditor-Cmd -run=pythonscript` (let op: geen botsing) | 2026-12-08: list + console-commando | **WERKT** |
| **C++ bouwen** | code in `Source/` / niet: met editor open (dan Live Coding) | `Build.bat ExoWorldEditor Win64 Development -Project=... -WaitMutex` | "Result: Succeeded" | Live Coding via MCP | 2026-12-08: build geslaagd | **WERKT** |
| **Run-Tests.ps1** | automatiseringstests / niet: beeld | `Tools/Scripts/Run-Tests.ps1 [-Filter ...]` | "N tests, 0 mislukt" | AutomationTestToolset (MCP) | 2026-12-08: Inventory 4/4 | **WERKT** |
| **Blender headless** | gebouwen, exacte vormen, generators, export / niet: organische vormen vanaf nul | `blender -b -P Tools/Blender/...` | `[EW]`-logregels, render | - | 2026-12-08: versie + karavanserai-generator | **WERKT** |
| **Blender MCP** | model bekijken en bijstellen | addon in `E:\blender-mcp`, alleen ingesteld voor een ander project | - | Blender headless + renders | niet getest (niet ingesteld voor Exoworld) | **ONBEKEND** |
| **sketchfab.py** | basis voor dieren/mensen (CC0/CC BY) / niet: eindmodel | `python Tools/Scripts/sketchfab.py zoek/info/haal` | licentie "goed" in de uitvoer | Hugging Face-demo | 2026-12-08: zoek "clay pot" | **WERKT** |
| **Hugging Face-demo** (image-to-3D) | basis voor dieren/mensen | - | - | sketchfab.py | niet getest (niets installeren) | **ONBEKEND** |
| **Pixal3D** (`workflows/pixal3d.json`) | image-to-3D in ComfyUI | bestaat niet; past waarschijnlijk niet in 8 GB | - | sketchfab.py / HF-demo | - | **KAPOT** (ontbreekt) |
| **ComfyUI + SDXL** (`comfy.py`) | concept, icoon, textuurbasis / niet: historische bron; met Unreal open | `python Tools/Scripts/comfy.py start / maak / stop` | png + json in `Art/Reference/AI/` | - | 2026-12-08: `test_kelim_01.png`, 17 s/beeld | **WERKT** |
| `Tools/Concept/concept_beeld.py` | **niet meer gebruiken**: dubbel met comfy.py (gekozen: comfy.py) | - | - | - | - | vervangen |
| **ImageMagick** | textuur nabewerken, ORM, normal uit hoogte | `magick ...` | `magick identify` | Blender bake | 2026-12-08: plasma 64x64 + identify | **WERKT** |
| **ACE-Step 1.5** + `ew-componist` | muziek / niet: met Unreal open | `~/.ew-tools/ACE-Step-1.5/.venv`, `Tools/Audio/muziek_proef3.py` | `Tools/Audio/meet_muziek.py` | MIDI + samples (`midi_proef.py`) | render 2026-12-02 (`Saved/Muziek/proef3`); 2026-12-08 alleen import | **WERKT** (render niet opnieuw getest) |
| **freesound.py** | geluiden (CC0/CC BY) | `python Tools/Scripts/freesound.py zoek/haal` | licentie "goed" | eigen opname/synthese (`Tools/Audio/gen_*.py`) | 2026-12-08: zoek "wind desert" | **WERKT** |
| **Chatterbox** (stem) | NPC-stemmen; meertalig model (nl) staat lokaal / niet: met Unreal open | `~/.ew-tools/tts-venv`, `ChatterboxMultilingualTTS.from_local(<hf-cache>)`, `HF_HUB_OFFLINE=1` | wav + luisteren door klant | VoxCPM2 (wachtrij: blind vergelijken) | 2026-12-08: zin "De veerschuit vertrekt voor het donker." 3,4 s (scratchpad) | **WERKT** |
| **Run-PerfBaseline.ps1** | fps, GPU, VRAM | `Tools/Scripts/Run-PerfBaseline.ps1` | rapport in `docs/perf/` | `stat unit` via MCP | 2026-12-07: kamp 91 fps (`docs/perf/2026-12-07_2227_...`) | **WERKT** |
| **Bewijs-scripts** | vaste foto's per onderwerp | `bash Tools/Scripts/bewijs/<onderwerp>/*.sh` | jpg in `docs/lookdev/` | `ue_mcp.py shot` | 2026-12-08: muren v19f, licht m19f2 | **WERKT** |
| **verbruik.py / statusregel.py** | tokens per dag; weekpercentage | `python Tools/Scripts/verbruik.py [--week]` | tabel | `/usage` door de klant | 2026-12-08: tokens geteld; statusregel aangezet, nog geen percentage gezien | **WERKT** / week **ONBEKEND** |
| **gh** (GitHub CLI) | push, PR / niet: mergen | `gh pr create` | `gh auth status` | git + webpagina | 2026-12-08: ingelogd | **WERKT** |
| **Notion MCP** | *niet gebruiken* (klant 2026-12-08: tool-beschrijvingen en paginaleesacties kosten context) | - | - | `docs/` | - | **NIET GEBRUIKEN** |

## Unreal MCP: voorstel om later uit te zetten (nog niet uitgezet)
Niet gebruikt en niet nodig voor 001/002: FabToolset (risico: kopen; nooit gebruiken), Dataflow, DataRegistry,
GameFeatures, GAS (3), Niagara (5), PCG (2), PhysicsAsset, WorldConditions, ControlRig/Sequencer (8), SlateInspector.
Houden: Editor/Logs, actor/asset/material(-instance)/static mesh/texture/scene, Blueprint, LiveCoding, AutomationTest,
ConfigSettings, Programmatic, UMG/StateTree/BehaviorTree/Conversation (nodig voor HQ01).
