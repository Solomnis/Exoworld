# STATUS — waar staan we nu?

**Laatst bijgewerkt:** 2026-10-30
**Huidige fase:** FASE 0 — Fundament (zie `docs/ROADMAP.md`)

## Klaar
- Git-repo `E:\Projects\Tijdbreuk` met LFS
- Context-systeem (CLAUDE.md, STATUS, SESSION_LOG, DECISIONS) + roadmap
- Kernkeuzes vastgelegd (Zwolle/Hattem 1535↔2026, Reiziger, 3e persoon, fantasy) + `docs/WORLD.md`
- C++-projectbestanden geschreven: `Unreal/Tijdbreuk.uproject` (plugins), `Source/` (module
  `Tijdbreuk`), `Config/DefaultEngine.ini` (Lumen SW, VSM, Nanite, Substrate, TSR, PSO-precaching)

## Wacht op de gebruiker
- **GitHub-repo aanmaken:** werd door de permissiecontrole geblokkeerd. De gebruiker kan het zelf
  doen met: `! gh repo create Tijdbreuk --private --source "E:\Projects\Tijdbreuk" --remote origin --push`
- **Eerste build:** mislukte omdat de Unreal-editor openstond (Live Coding actief). Build draaien
  met de editor gesloten.

## Eerstvolgende stappen
1. Editor-target bouwen:
   `Build.bat TijdbreukEditor Win64 Development -Project=E:\Projects\Tijdbreuk\Unreal\Tijdbreuk.uproject -WaitMutex`
2. Project openen, controleren of plugins laden; DLSS-plugin (NVIDIA) later toevoegen
3. Testkaart `L_Proving_Flat` (2×2 km vlakte + lucht + schaalreferenties)
4. Blender-pipeline v1 (export- en importscripts)
5. Prestatie-baseline vastleggen in `docs/perf/`
