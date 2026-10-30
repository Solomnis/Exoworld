# STATUS — waar staan we nu?

**Laatst bijgewerkt:** 2026-10-30
**Huidige fase:** FASE 0 — Fundament (zie `docs/ROADMAP.md`)

## Klaar
- Git-repo `E:\Projects\Exoworld` met LFS
- Context-systeem (CLAUDE.md, STATUS, SESSION_LOG, DECISIONS) + roadmap
- Kernkeuzes vastgelegd: titel Exoworld, Zwolle/Hattem 1535↔2026, Jeremy (23), 3e persoon,
  fantasy-gevecht, magie in beide tijdperken + Getuigensysteem (zie `docs/WORLD.md`)
- Alles hernoemd van Tijdbreuk naar Exoworld (map, project, module, prefix `EW`)
- Private GitHub-repo: https://github.com/Solomnis/Exoworld (remote `origin`, branch `main`).
  Push na elke commit-reeks. Let op de LFS-limiet (1 GB gratis) zodra er assets komen.
- C++-projectbestanden geschreven: `Unreal/Exoworld.uproject` (plugins), `Source/` (module
  `Exoworld`), `Config/DefaultEngine.ini` (Lumen SW, VSM, Nanite, Substrate, TSR, PSO-precaching)

- **Blender-pipeline v1** (`Tools/README.md`): validatie + headless FBX-export met manifest
  (`Tools/Blender/`), wrapper `Tools/Scripts/Export-BlenderAssets.ps1`, Unreal-importscript
  `Tools/Unreal/import_assets.py` (Nanite, UCX-collision, sockets, materiaal op slotnaam, SHA-check).
  Getest in Blender: export + round-trip (maten, namen, sockets kloppen) en een negatieve
  validatietest. Het Unreal-importscript is nog **niet** getest (wacht op de build).
- Schaalreferenties via generator: `Art/Blender/Shared/Debug/ScaleRefs.blend`
  (kubus van 1 m, muur met deur van 0,85×1,85 m, persoon van 1,70 m)

- **Testomgeving-script** `Tools/Unreal/setup_proving_ground.py`: debug-materialen met
  wereldraster (1 m / 10 m), daarna de import, daarna de kaart `L_Proving_Flat` (2×2 km, zon, atmosfeer,
  wolken, mist, skylight, PlayerStart, schaalreferenties). Ingesteld als opstartkaart. **Nog niet
  getest** (wacht op de build).

## Wacht op de gebruiker
- **Eerste build:** nog steeds geblokkeerd. Er staat een Unreal-editor open met een ánder project
  (`OneDrive\Documenten\oefenen games\ExoWorld\ExoWorld.uproject`) en Live Coding actief. UBT weigert
  dan elke build, ook voor dit project. Sluit die editor, of druk daar op Ctrl+Alt+F11.

## Eerstvolgende stappen
(Gecontroleerd op 2026-10-30, sessie 3: de andere editor stond nog open, met maar 0,4 GB vrij RAM.)

1. Editor-target bouwen (editor dicht):
   `Build.bat ExoworldEditor Win64 Development -Project=E:\Projects\Exoworld\Unreal\Exoworld.uproject -WaitMutex`
2. Project openen en de plugins controleren. Daarna `setup_proving_ground.py` draaien (materialen,
   import, kaart) en de schaalreferenties controleren (afmetingen, collision, socket `EyeLevel`,
   raster). Fouten in de Python-API direct herstellen; het script is nog ongetest.
3. Prestatie-baseline vastleggen in `docs/perf/`; de DLSS-plugin (NVIDIA) later toevoegen
