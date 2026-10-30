# STATUS — waar staan we nu?

**Laatst bijgewerkt:** 2026-10-30
**Huidige fase:** FASE 0 — Fundament (zie `docs/ROADMAP.md`)

## Klaar
- Git-repo `E:\Projects\Exoworld` met LFS
- Context-systeem (CLAUDE.md, STATUS, SESSION_LOG, DECISIONS) + roadmap
- Kernkeuzes vastgelegd: titel Exoworld, Zwolle/Hattem 1535↔2026, Jeremy (23), 3e persoon,
  fantasy-gevecht, magie in beide tijdperken + Getuigensysteem (zie `docs/WORLD.md`)
- Alles hernoemd van Tijdbreuk naar Exoworld (map, project, module, prefix `EW`)
- C++-projectbestanden geschreven: `Unreal/Exoworld.uproject` (plugins), `Source/` (module
  `Exoworld`), `Config/DefaultEngine.ini` (Lumen SW, VSM, Nanite, Substrate, TSR, PSO-precaching)

## Wacht op de gebruiker
- **GitHub-repo aanmaken:** werd door de permissiecontrole geblokkeerd. De gebruiker kan het zelf
  doen met: `! gh repo create Exoworld --private --source "E:\Projects\Exoworld" --remote origin --push`
- **Eerste build:** mislukte omdat de Unreal-editor openstond (Live Coding actief). Build draaien
  met de editor gesloten.

## Eerstvolgende stappen
1. Editor-target bouwen:
   `Build.bat ExoworldEditor Win64 Development -Project=E:\Projects\Exoworld\Unreal\Exoworld.uproject -WaitMutex`
2. Project openen, controleren of plugins laden; DLSS-plugin (NVIDIA) later toevoegen
3. Testkaart `L_Proving_Flat` (2×2 km vlakte + lucht + schaalreferenties)
4. Blender-pipeline v1 (export- en importscripts)
5. Prestatie-baseline vastleggen in `docs/perf/`
