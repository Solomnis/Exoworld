# EXOWORLD — context voor Claude (lees dit eerst)

> **Begin met `Tools/Scripts/Start-Sessie.ps1`**, dan `studio/VOORBEREIDING.md` en de actieve order. Exoworld werkt als een studio van
> bestanden (sinds 2026-12-08): de gebruiker is klant en belegger, Claude Code is de maker. Wat de klant wil staat in
> `studio/OPDRACHT.md` en gaat boven alles hieronder.

Titel: **Exoworld**. Realistische fantasy-AAA-RPG in Unreal Engine 5.8, derde persoon.
*(Fictieve namen in spel en blog: Hattem = Hadem, Zwolle = Zwaldor; zie `docs/WORLD.md`.)*
**Hamani** (23), een reiziger uit de omgeving van Zwolle, leeft in 1535. Via een scheur in het
universum raakt zijn wereld verbonden met 2026, en hij maakt het zijn doel die breuk te herstellen.
Setting: Zwolle en Hattem aan de IJssel. 1535 is realistisch, maar met magie, skills en
fantasy-architectuur. Magie werkt in beide tijdperken, en NPC's reageren er per tijdperk anders op.
Details staan in `docs/WORLD.md`.

## Hoe we werken (afspraken met de gebruiker)
- De gebruiker communiceert in het **Nederlands**. Antwoord in het Nederlands.
- De terminal sluit samen met Unreal, waardoor context verloren gaat. **Git is ons geheugen.**
  - **Bij opstarten (zuinig, 2026-12-08):** draai `powershell -ExecutionPolicy Bypass -File Tools/Scripts/Start-Sessie.ps1`
    (actieve order + afdeling, git log -10, open vragen, laatste back-up, weekverbruik) en `git fetch` (vragen/ van de
    klant). Lees daarna **alleen wat nodig is**: de actieve order, zo nodig `studio/VOORBEREIDING.md`, `docs/STATUS.md`,
    van `docs/SESSION_LOG.md` alleen de bovenste entry. `docs/ROADMAP_DETAILS.md` en `docs/VERFIJNEN.md` alleen met grep.
  - Studio: 6 afdelingen VOORBEREIDING > BOUW > TEST > REGISSEUR > OPLEVERING, KOSTEN loopt mee (`studio/`).
  - Push gaat via de pre-push-hook (`Check-Werkwijze.ps1` + `Run-Tests.ps1`; installeren: `Tools/Scripts/Install-Hooks.ps1`).
  - Na elk afgerond stuk werk: update `docs/STATUS.md`, voeg een entry toe aan `docs/SESSION_LOG.md`
    en **commit**. Commit klein en vaak, zodat er nooit werk zonder context verloren gaat.
  - Ontwerpkeuzes gaan in `docs/DECISIONS.md` (met datum en reden).
- **Wat in git staat (afspraak 2026-10-31):** GitHub is voor *context*: `Source/`, `Config/`, `docs/`, `Tools/`
  (alle scripts), `.uproject` en kleine voorbeeldplaatjes. **`Content/` en `.blend`-bestanden staan niet in git**;
  die blijven lokaal in de projectmap (back-up op E:, zie hieronder). Maak assets daarom zoveel mogelijk met een
  script in `Tools/` (dan zijn ze opnieuw te maken) en noteer in STATUS/SESSION_LOG welk script wat maakt.
  Handwerk in de editor bestaat alleen lokaal (en in de back-up): noem het in SESSION_LOG.
- **Wat nu gebeurt bepaalt de studio:** één actieve order tegelijk (`studio/VOORBEREIDING.md`), daarna kiest VOORBEREIDING uit
  `studio/orders/WACHTRIJ.md` wat de speler in de eerste 10 minuten het meest merkt. `docs/ROADMAP.md` is de grote lijn
  (blokken 1-11), `docs/ROADMAP_DETAILS.md` de details en losse punten. Nieuw werk dat onderweg opvalt gaat naar de
  wachtrij of de roadmap, niet "even tussendoor". Bij tegenspraak wint de nieuwste wens van de klant (DECISIONS).
- **Verfijnen (afspraak 2026-11-23):** na elke afgeronde order noem je 1-3 concrete verbeterpunten (wat je zag
  of mat, met een prioriteit hoog/midden/laag) en zet je ze in **`docs/VERFIJNEN.md`** (sinds 2026-12-08 een eigen bestand).
  VOORBEREIDING neemt ze mee bij het kiezen van een order. **Diepte boven breedte:** een order loopt door tot elk rubricpunt
  een 2 is (geen versiemaximum), of tot de stopregel na 3 keurrondes (`werkwijze/WERKWIJZE.md` §4); na 2 andere
  aanpakken zonder vooruitgang gaat hij op GEBLOKKEERD. Alleen de klant pauzeert of hervat een order (GEPAUZEERD). Echte fouten (kapot, crash, veel te weinig fps) worden meteen een order.
- Kwaliteit boven snelheid: neem de tijd voor realistische details in mensen en omgeving.
- Het doel is een AAA-uitstraling, geoptimaliseerd voor de PC van de gebruiker (zie hieronder).

## Omgeving
| Onderdeel | Waarde |
|---|---|
| Project | `C:\Projects\ExoWorld` (git, LFS actief). Het `.uproject` staat in de root |
| Engine | UE 5.8.4: `C:\Program Files (x86)\UE_5.8` |
| Blender | 5.2: `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe` (headless: `blender -b -P script.py`) |
| ImageMagick | 7.1.2 Q16-HDRI: `C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe` (staat in PATH als `magick`; in een oude sessie het volledige pad gebruiken) |
| IDE | Visual Studio Community 2022 |
| GitHub | `gh` ingelogd als `Solomnis`; remote `origin` = `github.com/Solomnis/Exoworld` (main). Commit en push na elk afgerond stuk; grote reorganisaties via een branch + pull request, niet zelf mergen, geen force-push |
| CPU | Intel i7-9700K (8 cores / 8 threads) |
| GPU | NVIDIA RTX 2070 SUPER (8 GB VRAM) |
| RAM | 16 GB |
| Schijven | C: SSD (~35 GB vrij na de verhuizing, 2026-12-08), D: vol, E: trage HDD, alleen back-up (~388 GB vrij) |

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

## AI-team (agents) — afspraak 2026-11-04
De hoofdsessie (Claude) is producer: die volgt de studio (`studio/`), bedient de editor (sluiten/bouwen/openen,
MCP, opnames), controleert het werk van agents en werkt STATUS/SESSION_LOG/ROADMAP bij en commit. Specialisten
staan als agents in `.claude/agents/`:

| Agent | Rol | Werkmappen |
|---|---|---|
| `ew-programmer` | Lead C++ / architectuur, code-review, crashanalyse | `Source/`, `Plugins/*/Source/` |
| `ew-techart` | Blender-generators, Unreal-Python, materialen, terrein, procedurele 3D | `Tools/`, `Art/` |
| `ew-qa` | Prestatiemetingen, logs/crashes, automatiseringstests | `docs/perf/`, `Tools/Scripts/`, `Saved/` |
| `ew-designer` | Historisch onderzoek, levelontwerp, lore | `docs/WORLD.md`, `docs/research/`, `Art/Terrain/` |
| `ew-writer` | Hoofdschrijver: script, dialoog, personages, quests (werkwijze: `docs/research/VERHAAL_SCHRIJVEN.md`) | `docs/design/verhaal/`, `docs/design/personages/` |
| `ew-regisseur` | Creatief directeur: keurt beeld tegen moodboard en rubric (afdeling REGISSEUR); altijd een verse subagent | leest alleen; oordeel in `docs/moodboards/<onderwerp>/` |
| `ew-kleding` | Historische kleding als echt textiel (Blender-stofsimulatie) | `Tools/Blender/kleding/`, `docs/research/kleding/` |
| `ew-componist` | Muziek (ACE-Step, MIDI met echte instrumenten) | `Tools/Audio/`, `docs/design/muziek/` |

Wanneer een agent inzetten (agents kosten extra tokens en beginnen zonder context):
- Wel: losstaand werk dat parallel kan terwijl de hoofdsessie iets anders doet (onderzoek, een script schrijven,
  een code-review, een meting analyseren), of breed zoeken in de engine-bron.
- Niet: kleine aanpassingen, werk dat de draaiende editor nodig heeft, en het bijwerken van de docs (dat doet de
  hoofdsessie zelf aan het eind van elk stuk werk).
- Geef een agent een volledige opdracht (doel, bestanden, hoe te controleren); agents committen niet zelf.
- Algemeen: gebruik de UE 5.8-API (opzoeken in de engine-bron bij twijfel, geen deprecated functies) en pas
  bestanden zelf aan in plaats van de gebruiker te laten kopiëren/plakken.

## Texture-pipeline (Blender + ImageMagick) — afspraak 2026-11-10
Taakverdeling: **Blender maakt de inhoud, ImageMagick doet de nabewerking.** Alles via scripts in `Tools/`,
zodat elke texture opnieuw te maken is (bron in `Art/Textures/`, eindresultaat geïmporteerd in `Content/`).
- **Blender (inhoud):** procedurele shader-nodes (Voronoi, Noise, Musgrave, AO, randslijtage via Pointiness/Bevel)
  headless **baken** naar Albedo/Normal/Roughness/AO/Height. Voor textures die op een model passen altijd op de
  UV's van dat model baken. Dit is de kwaliteitsroute voor props, architectuur en personages.
- **ImageMagick (nabewerking en eenvoudige procedurele maps):**
  - ORM-packing: AO→R, Roughness→G, Metallic→B (`magick ao.png rough.png metal.png -combine T_X_ORM.png`).
  - Normal map uit een heightmap (via Sobel/`-morphology Convolve`, met DirectX-groen voor Unreal: G omdraaien).
  - Naadloos maken (offset ½ + randen blenden), formaat naar machten van 2 (512–4096), 8-bit sRGB voor `_D`,
    lineair voor `_N`/`_ORM`.
  - Varianten in batch (kleur/vuil/vocht per tijdperk), detail-/macro-variatiemaps, decals, UI-iconen.
  - Eenvoudige terrein- en exoplaneet-oppervlakken: gelaagde `plasma:`/`fractal`-noise + kleurcurves (`-clut`).
  - Controle: `magick identify` op formaat/bitdiepte/kanalen vóór import.
- **Niet voor:** fotorealistische detailtextures (gebruik dan gescande materialen, bijv. Megascans via Fab, en
  verwerk/pack die met ImageMagick).
- Naamgeving volgens de conventies hieronder (`T_<Naam>_D/_N/_ORM`); texturebudget: let op VRAM ≤ ~6,5 GB
  (standaard 2K, 4K alleen voor hero-assets).

## Conventies
- **Back-up:** `E:\Backup\ExoWorld` (datum-snapshots, laatste 8; Content/, Art/, Saved/Moodboards/).
  Script: `Tools/Scripts/Backup-Exoworld.ps1` (terugzettest: `-Test`). Draaien **na elke werkdag, met Unreal dicht**.
- De projectmap staat sinds 2026-12-08 op `C:\Projects\ExoWorld` (niet meer in OneDrive: vergrendelingen en
  teruggezette bestanden). De oude OneDrive-kopie verwijdert alleen de klant.
- C++-module `ExoWorld` (template-klassen `AExoWorldCharacter` enz.). Nieuwe eigen klassen krijgen de
  prefix `EW` (bijv. `AEWCharacter`, `UEWCausalitySubsystem`).
- Asset-naamgeving volgens de UE-stijlgids: `SM_`, `SK_`, `M_`, `MI_`, `T_*_D/_N/_ORM`, `BP_`, `ABP_`, `NS_`.
- Content per tijdperk: `Content/Exoworld/Era1500/…`, `Content/Exoworld/Era2026/…`, `Content/Exoworld/Shared/…`.
  Per tijdperk: Architecture, Props, Characters, Vegetation, Materials, Textures, Audio, VFX.
  Shared: Characters, Animation, Materials, Textures, Audio, VFX, UI, Blueprints, Data, Debug.
  Kaarten: `Content/Exoworld/Maps/{Era1500,Era2026,Debug}`.
- Trappen: echte treden voor beeld en voet-IK + een onzichtbare helling door de neuzen van de treden
  (collisionprofiel `InvisibleWall`) waar de capsule over glijdt. Zonder die helling haperen de voeten op de trap.
- Echte schaal: 1 UU = 1 cm. In Blender werken we in meters (1 BU = 1 m); de export zet om naar cm. Z-up, +X forward.

## Vragen op afstand
De gebruiker beantwoordt vragen en zet ideeën in `vragen/` (VRAGEN.md, IDEEEN.md) via GitHub. Elke ronde: `git fetch`,
bij wijzigingen van de gebruiker eerst `git pull --rebase`, dan verwerken (DECISIONS/roadmap) en met ✅ markeren.
