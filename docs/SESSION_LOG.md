# Sessielogboek

Nieuwste bovenaan. Per sessie: wat er gedaan is, wat er geleerd is en waar we gebleven zijn.

---

## 2026-10-30 — Sessie 3: testomgeving voorbereid
- De build is nog steeds geblokkeerd: de editor van `OneDrive\...\oefenen games\ExoWorld` staat
  open met Live Coding (4 GB), en er is maar 0,4 GB RAM vrij. Die editor niet zelf gesloten
  (mogelijk niet-opgeslagen werk).
- `Tools/Unreal/setup_proving_ground.py` geschreven (stappen 3 en 4 van de oude lijst in één script).
  Het raster is een Custom-HLSL-node met `fwidth` voor anti-aliasing; de as langs de normaal is
  uitgeschakeld, anders kleurt een vlak op een hele meter volledig als lijn.
- **Verhuisd:** volgens de gebruiker is `OneDrive\Documenten\oefenen games\ExoWorld` het echte project
  (Third Person-template met C++-module `ExoWorld`, eigen aanpassingen in `Lvl_ThirdPerson`, Unreal-MCP).
  De gebruiker koos ervoor alles naar OneDrive te verplaatsen. `.git` is gekopieerd (geschiedenis intact),
  het `.uproject` staat nu in de root en de map `Unreal/` is vervallen. Samengevoegd: plugins,
  renderinstellingen (hardware-RT uit, mesh-SDF's aan), projectnaam, GAS-modules in Build.cs.
  De opstartkaart blijft `Lvl_ThirdPerson`.

---

## 2026-10-30 — Sessie 2: Blender-pipeline v1
- De build opnieuw geprobeerd. Hij is geblokkeerd door Live Coding van een andere open editor
  (`OneDrive\...\oefenen games\ExoWorld`). UBT blokkeert op de `UnrealEditor.exe` van de engine en
  dus voor elk project. Er was ook weinig vrij RAM (1,9 GB), waardoor UBT met maar 1 taak draait.
- Pipeline v1 gebouwd: `Tools/Blender/ew_pipeline.py` (vinden, valideren, exporteren),
  `validate.py`, `export.py`, `generators/scale_refs.py`, `Tools/Scripts/Export-BlenderAssets.ps1`
  en `Tools/Unreal/import_assets.py`. Documentatie staat in `Tools/README.md`.
- De export voegt de render-meshes samen (bmesh), trianguleert n-gons, bakt de transforms in ten
  opzichte van het draaipunt (`instance_offset`) en hernoemt collision naar `UCX_<Asset>_NN`.
- Les: tijdelijke export-objecten met dezelfde naam als een bronobject krijgen `.001`, en dan herkent
  Unreal de collision niet. De bronobjecten worden tijdens de export nu tijdelijk hernoemd.
- Les: na wijzigingen door een script is `matrix_world` pas actueel na `view_layer.update()`.
- Round-trip gecontroleerd: kubus 1,00 m, muur 2,40×0,33×2,60 m, persoon 1,70 m, socket op 1,58 m.

---

## 2026-10-30 — Sessie 1 (deel 3): Exoworld
- Titel **Exoworld**. Hoofdpersoon **Jeremy** (man, 23, reiziger uit de omgeving van Zwolle).
  Magie werkt ook in 2026; NPC's reageren per tijdperk anders. Dat is uitgewerkt als
  **Getuigensysteem** (`UEWWitnessSubsystem`) in WORLD.md en ROADMAP.
- Alles hernoemd: map `E:\Projects\Tijdbreuk` → `E:\Projects\Exoworld`, het .uproject, de module
  `Exoworld` en het C++-voorvoegsel `TB` → `EW`. De git-geschiedenis is intact.
- Les: `[IO.File]`-aanroepen in PowerShell gebruiken de proces-cwd (de enginemap), niet
  `Set-Location`. Gebruik altijd absolute paden.
- Het build-cachebestand `Unreal/Intermediate` is gewist (oude namen); bij de eerste build wordt
  het opnieuw aangemaakt.

## 2026-10-30 — Sessie 1 (deel 2)
- Keuzes van de gebruiker: Zwolle + Hattem, de Reiziger, derde persoon, fantasy-gevecht,
  realistisch 1535 met magie. `WORLD.md` geschreven (IJssel als grens Habsburg/Gelre,
  wederdopers 1535, ankergebouwen Sassenpoort/Peperbus/Dijkpoort).
- C++-project opgezet. De eerste build faalde: de editor was open (Live Coding). Er was weinig
  vrij RAM (2,2 GB), dus de build draait met maar 1 taak tegelijk.
- `gh repo create` geblokkeerd door de permissiecontrole; de gebruiker voert dit zelf uit.
- DLSS-plugin zit niet in de engine; die moet van NVIDIA komen. Tot die tijd TSR.

## 2026-10-30 — Sessie 1 (deel 1): start
- Systeem geïnventariseerd: UE 5.8.4, Blender 5.2, VS 2022, git 2.56 + LFS, gh (Solomnis).
  Hardware: i7-9700K, RTX 2070 SUPER 8 GB, 16 GB RAM. D: is vol, dus het project staat op E:.
- Repo aangemaakt (toen nog `E:\Projects\Tijdbreuk`), met context-systeem en een uitgebreide
  roadmap.
