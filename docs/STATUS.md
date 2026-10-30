# STATUS — waar staan we nu?

**Laatst bijgewerkt:** 2026-10-30
**Huidige fase:** FASE 0 — Fundament (zie `docs/ROADMAP.md`)

## Klaar
- Git-repo in `OneDrive\Documenten\oefenen games\ExoWorld` (het echte project, Third Person-template), met LFS.
  Samengevoegd: plugins, renderinstellingen, projectnaam, GAS-modules in `ExoWorld.Build.cs`.
  `E:\Projects\Exoworld` is de oude opzet: niet meer gebruiken.
- Context-systeem (CLAUDE.md, STATUS, SESSION_LOG, DECISIONS) + roadmap
- Kernkeuzes vastgelegd: titel Exoworld, Zwolle/Hattem 1535↔2026, Jeremy (23), 3e persoon,
  fantasy-gevecht, magie in beide tijdperken + Getuigensysteem (zie `docs/WORLD.md`)
- Alles hernoemd van Tijdbreuk naar Exoworld (map, project, module, prefix `EW`)
- Private GitHub-repo: https://github.com/Solomnis/Exoworld (remote `origin`, branch `main`).
  Push na elke commit-reeks. Let op de LFS-limiet (1 GB gratis) zodra er assets komen.
- Renderinstellingen in `Config/DefaultEngine.ini`: Software Lumen (mesh-SDF's), VSM, Nanite, Substrate,
  TSR, PSO-precaching; hardware-RT uit

- **Blender-pipeline v1** (`Tools/README.md`): validatie + headless FBX-export met manifest
  (`Tools/Blender/`), wrapper `Tools/Scripts/Export-BlenderAssets.ps1`, Unreal-importscript
  `Tools/Unreal/import_assets.py` (Nanite, UCX-collision, sockets, materiaal op slotnaam, SHA-check).
  Getest in Blender: export + round-trip (maten, namen, sockets kloppen) en een negatieve
  validatietest. Het Unreal-importscript werkt in UE 5.8 (Interchange); zie de lessen in SESSION_LOG sessie 4.
- Schaalreferenties via generator: `Art/Blender/Shared/Debug/ScaleRefs.blend`
  (kubus van 1 m, muur met deur van 0,85×1,85 m, persoon van 1,70 m)

- **Testomgeving-script** `Tools/Unreal/setup_proving_ground.py`: debug-materialen met
  wereldraster (1 m / 10 m), daarna de import, daarna de kaart `L_Proving_Flat` (2×2 km, zon, atmosfeer,
  wolken, mist, skylight, PlayerStart, schaalreferenties). De opstartkaart blijft `Lvl_ThirdPerson`.
  **Getest en werkend** (2026-10-30): materialen met raster, collision (UCX), socket `EyeLevel`,
  maten kloppen, en de kaart staat in `Content/Exoworld/Maps/Debug/L_Proving_Flat`.
  Opnieuw draaien: `py "<repo>/Tools/Unreal/setup_proving_ground.py" [--reimport] [--rebuild-map]`
- Editor-build met GAS/PCG/Python/StateTree enz. werkt; Lumen, VSM, Nanite en Substrate zijn actief.

## Wacht op de gebruiker
- Niets.

## Eerstvolgende stappen
1. In `L_Proving_Flat` even zelf rondlopen (Play vanaf de PlayerStart): klopt de schaal van de deur
   en de persoon van 1,70 m ten opzichte van het Third Person-personage? Collision testen.
2. Belichting: de kleuren ogen flets (auto-exposure, zon op 10 lux). Belichting instellen
   (zon ~75.000-100.000 lux of exposure vast) zodat 1535 er realistisch uitziet.
3. Prestatie-baseline vastleggen in `docs/perf/` (`stat unit`, `stat gpu`, 1440p + TSR).
4. DLSS-plugin (NVIDIA) later toevoegen.
5. Daarna fase 1 volgens `docs/ROADMAP.md`.
