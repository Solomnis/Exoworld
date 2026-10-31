# STATUS — waar staan we nu?

**Laatst bijgewerkt:** 2026-10-31
**Huidige fase:** FASE 1 — De speler (M0 bereikt 2026-10-30) (zie `docs/ROADMAP.md`)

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
- **C++-modules** `ExoworldCore/Gameplay/World/Editor` gebouwd en geladen (2026-10-30).
  Renderingprofielen *Ultra / Hoog / DoelPC* in `Config/DefaultGame.ini`, commando `ew.RenderProfile [naam]`.
  Getest 2026-10-30: de lijst verschijnt en `ew.RenderProfile DoelPC` past 11 cvars toe zonder waarschuwingen.
- `L_Proving_Flat` is een World Partition-kaart (2026-10-30). Let op: `setup_proving_ground.py --rebuild-map`
  is geschreven voor een gewone kaart en is nog niet getest op de WP-versie.
- **Motion Matching**: GASP-AnimBP op het personage (UEFN-mannequin); Alt = wandelen, Shift = sprinten,
  C = hurken (getest door de gebruiker: "het werkt goed"; hurken/trap/hellingen nog niet).
- **Opslaan/laden**: F5/F9 (slot 'Quick'), `ew.Save`/`ew.Load [slot]`, wereldfeiten `ew.Fact naam [waarde]`.
- **Inventaris**: riem/buidel/rug met gewicht, overbelast > 25 kg; console `ew.Inventory`; tests `Tools/Scripts/Run-Tests.ps1`.
- **Interactie**: E / X-knop; deur in de schaalmuur en een kistje op L_Proving_Flat (getest via screenshot).
- **AEWCharacter** (ExoworldGameplay): speler met GAS-attributen (gezondheid, uithoudingsvermogen, honger,
  kou, angst), camera-rig, sprinten met uithoudingsvermogen. BP_ThirdPersonCharacter erft hiervan.
- **Derdepersoonscamera** getest en goedgekeurd door de gebruiker.
- **Prestatie-baseline M0** (`docs/perf/2026-10-30_2004_L_Proving_Flat_DoelPC.md`): DoelPC 1440p ~71 fps,
  GPU-begrensd (12,7 ms), CPU ruim (2,5 ms), ~2,7 GB VRAM. Meetscript `Tools/Scripts/Run-PerfBaseline.ps1`.
- Rennen: Shift / linkerstick-klik, 3,5 -> 6,5 m/s (getest 2026-10-30).
- Belichting testkaart: zon 100.000 lux, vaste belichting EV 14,6 (sunny 16), CachedLightingPreExposure=8.
- Contentmappen `Era1500/Era2026/Shared` + `Maps/Era1500|Era2026` aangemaakt (indeling in CLAUDE.md).
- Editor-build met GAS/PCG/Python/StateTree enz. werkt; Lumen, VSM, Nanite en Substrate zijn actief.

## Wacht op de gebruiker
- **Neerleggen** (nieuw): pak iets op (kistje, zak meel, mes, stuiver) en druk op **G**: hij hurkt en legt het
  voor zijn voeten neer. Dan kun je het weer oppakken met E. Let op: neergelegde voorwerpen worden nog niet opgeslagen.
- **Wegduwen** (nieuw): duwbare kist op L_Proving_Flat bij x=-600, y=450 (vlak voor de start). Loop ertegenaan:
  twee handen op de kist, licht voorover, kist schuift langzaam mee. Voelt de snelheid goed?
  Opgelost (2026-10-31): hij duwde met de rug van zijn handen; nu met de handpalmen (gemeten). Ook bij de muur-hand.
  Opgelost (2026-10-31): kist kwam amper vooruit; nu vaste duwsnelheid op gewicht (30 kg ~ 1,2 m/s), ook bij elke framerate.
- **Schouder-botsing** (nieuw): ren rakelings langs een muur of de deurpost; de romp moet kort wegdraaien.
- Oppakken testen op L_Proving_Flat (kistje, zak meel, mes, stuiver): E bij het voorwerp -> hurken, hand op het
  voorwerp, opstaan met het voorwerp in de hand. Melden hoe het eruitziet en voelt.
- **Ladder nakijken**: ladder tegen de klimmuur van 3 m (x=-47, y=2650; rechts achteraan). E = erop,
  W = omhoog (bovenaan klimt hij vanzelf over de rand), S = omlaag en onderaan eraf, C = loslaten.
  Gebruiker: "werkt goed". Opgelost (2026-10-31), nog even nakijken: geen haperend frame meer bijna bovenaan,
  arm rustig bij onderaan loslaten, Shift = sneller klimmen.
- Klimmen nakijken: schuifstappen vloeien nu in elkaar over, en ook bij het optrekken blijft het lichaam uit de muur.
- Klimmen testen bij de bakstenen muur van 3 m (rechts achteraan): spatie ervoor = grijpen, A/D = schuiven,
  W of spatie = optrekken, C = loslaten. Melden hoe de handen op de rand zitten.
- LocomotionAnimPack opnieuw toevoegen (kwam onvolledig binnen; mogelijk de oppak-animaties).

## Eerstvolgende stappen (volgorde van ROADMAP fase 1)
1. Contextuele animaties: oppakken (nog neerleggen en zwaar tillen), zitten (bank klaar en goedgekeurd;
   nog op de grond en andere hoogtes), ladders (op en over de rand werkt; van bovenaf opstappen nog niet).
2. Daarna: neergelegde voorwerpen opslaan (save), dan mijlpaal M1 (prestatiemeting + afronding fase 1).
(DLSS-plugin uit fase 0: wanneer de gebruiker hem van NVIDIA downloadt.)
