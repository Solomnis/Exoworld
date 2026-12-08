# Sessielogboek

Nieuwste bovenaan. Per sessie: wat er gedaan is, wat er geleerd is en waar we gebleven zijn.
Bij opstarten alleen de **bovenste entry** lezen. Alles tot en met 2026-11-30: `docs/archief/SESSION_LOG_tot_2026-11.md`.

---

## 2026-12-08 (avond) — Verhuizing uit OneDrive + aanvulling werkwijze
- Deel B: robocopy naar `C:\Projects\ExoWorld` (bron = doel, zonder DDC), oud pad vervangen, back-up op E: met
  hardlink-snapshots + terugzettest. OneDrive-kopie blijft staan (de klant verwijdert hem).
- Pre-push-hook ving direct een oude fout: `Feelings.NeedAlwaysFilled` faalde sinds 2026-11-26 (test van vóór brood en
  stuivers); test hersteld, 8/8 groen.
- Aanvulling: onderbouwing (`docs/research/WERKWIJZE_ONDERBOUWING.md`), Check-Werkwijze, hook, Start-Sessie,
  Build-Week; Unreal-toolsets 57 -> 22; regisseur-ijking 9/11 gelijk; 6 afdelingen.
- Les: na de verhuizing hing de editor zonder venster op een dialoog ("Waiting for ZenServer", 0 % CPU); met
  `-unattended` startte hij in ~1,5 min.

---

## 2026-12-08 (avond) — Muren v19h (8 m), daarna werkwijze-opdracht van de klant (deel A)
- v19h: muur 8,0 m, muurpad 7,0 m, toren 11,3 m, poort 11,4 m, trap 28 treden (`DZ` in `karavanserai.py`); export,
  headless import, maatfoto's. Niet nagelopen: order 001 daarna GEPAUZEERD (klant), 002 HQ01 ACTIEF.
- Deel A: V20 beantwoord (8 m), GEPAUZEERD als status, keuring met 2-3 regisseurs + vergelijking + stopregel, munten en
  winkel naar het archief, SESSION_LOG tot 2026-11-30 en "Verfijnen" (`docs/VERFIJNEN.md`) uit de opstartcontext.

---

## 2026-12-08 (avond, loop) — Order 001 v19g
- V20 (muurhoogte) nog zonder antwoord, dus eerst het losse punt: hoeken uitslijten. "Hoek extra cam 1/11" bleek de
  badhuishoek. `badhuis.py` `hoeken_rond` (bevel 12 cm + uitgesleten + afgebrokkeld), export, headless import, `muur_foto2.sh`.
- Les: Workbench-render recht op de hoek toont slijtage niet; kijk langs de muur (silhouet) of meet de inzet per hoogte.

---

## 2026-12-08 (avond) — Studio v1 (branch `studio-v1`)
- Op verzoek van de klant: Exoworld ingericht als studio van bestanden in `studio/` (afdelingen, orders 001 muren v19
  en 002 HQ01, wachtrij met alle werklijstpunten + "stemmen: VoxCPM2 blind vergelijken met Chatterbox").
- Gereedschap getest (`studio/GEREEDSCHAP.md`): Unreal MCP (69 toolsets), build, Run-Tests (4/4), Blender, sketchfab,
  freesound, ImageMagick, gh, Chatterbox (nl-zin offline) WERKT; Blender MCP, HF-demo, Notion ONBEKEND; Pixal3D KAPOT
  (ontbreekt). Nieuw: `Check-Gereedschap.ps1`, `verbruik.py`, `statusregel.py` (statusregel aangezet, lokaal).
- Af = elk rubricpunt een 2 (80 %-regel weg), STATUS ingekort (oude in `docs/archief/`), CLAUDE.md en ROADMAP bijgewerkt.
- Geleerd: `setup_karavaan_licht.py` zette de leemtint van `setup_muur_material.py` terug (nu gelijk); de basiskleur
  van de leem zat al bijna op 1,0, lichter op beeld kan alleen via de belichting.

## 2026-12-08 — Werklijst, muren v18d (verwering)
- Afspraak met de gebruiker: werklijst bovenaan STATUS, één punt tegelijk (▶ NU); kerk-hints 1 en 4 na muren v18,
  hints 3/6 → blok 4 (4.4), hint 5 + questkoppeling → blok 5 (5.5).
- **Muren v18d:** regensporen waren sinds v07 bijna onzichtbaar omdat `ObjectPositionWS` het midden van de bounds is (niet
  het draaipunt); nu vanaf `ActorPositionWS`. Kroonwas, spatzone, geen sporen binnen, rafelige pleisterplekken.
- Geleerd: (1) een masker eerst als kleur tonen (debugbeeld spat/kroon/spoor) — drie gokrondes (ruis, max(), Lumen)
  waren mis; (2) ObjectBounds gaf in de Custom-node onbruikbare waarden, ActorPosition + ObjectPosition wel;
  (3) een instantie-override (Strepen 0 voor een test) blijft staan na het opnieuw maken van M_EW_Muur: altijd terugzetten;
  (4) commentaar na een dict-regel slokt de rest van de regel op (KeyError MI_K_Rollaag).
- Unreal headless: `UnrealEditor-Cmd ... -run=pythonscript -script=<windows-pad>` (POSIX-pad laadt niet).
- **Muren v18e:** torentop naar Rayen (#11): 16 brede ronde kongere, borstwering 0,95 m met schietgaten. Nieuwe
  bewijsset `muur_foto3.sh` (figuur tegen de buitenmuur): muur ~6,7 m, moodboard ~8 m → werklijst punt 10.
- **Muren v18f:** keien in groepjes, schuine waterlijst muurplint, leemvulling toren-muur (torens gedraaid). Les:
  `world()` in setup_karavaan_map spiegelt plan-y; eerste poging zette de vullingen als vinnen in de lucht.
- **Regisseur muren v18:** niet af (2× een 2); regensporen als dunne draden, keienvoet bijna weg → werklijst 11 (v19).
- **Kerk-hint 1 (klokkentouw):** `church_furniture.klokkentouw()` (3 strengen hennep, 2 knopen, rafels boven de tweede
  knoop, gesplitst stuk, uitgeplozen staart, donker waar de handen trekken) + gladde stukken tot het gewelf (16,4 m) +
  touwgat; geplaatst door `setup_church_koster.py` (u -20,8 v -0,6). Koster: "Het klokkentouw? Rustig meegeven...".
  Foto's `docs/lookdev/kerk_hints/touw_a/b.jpg` (a: hoekig en zwart, strengen als kettingschakels bij de knoop).
- **Kerk-hint 4 (zonnestreep):** eerst gemeten waar de zon om 10-16 uur valt (`zon_a.jpg`, van boven `zon_b`): om 12:00
  een vlek oostelijk van de derde pijler. Streep eerst onder een zerk (zerken 4 mm boven de botsing), dan onder de
  plavuizen (zichtbaar ~6 mm boven de botsing) en zwart op rood onzichtbaar; nu licht, 8 mm boven de botsing, ~30 cm
  naast het licht (`streep_e.jpg`). Twee editorruns hingen op "Waiting for ZenServer": runs bewaken en na 3 min opnieuw.
- Ook vandaag (op verzoek): Unreal MCP + All Toolsets + Live Coding via MCP, `Start-Exoworld.bat`; Sketchfab en
  Freesound (zoeken/downloaden met licentiecheck); ComfyUI + SDXL op E: (17 s per beeld, alleen met Unreal dicht);
  Notion-MCP toegevoegd (gebruiker moet nog inloggen).
- Geleerd: **headless (`-run=pythonscript`) heeft de kerk geen botsing** (sporen gaan door muren; ook `-ExecutePythonScript`
  te vroeg en sluit dan af). Wel goed: `UnrealEditor.exe <map> -ExecCmds="ew.After 60 py <wrapper.py>"` met
  `quit_editor()` in de wrapper (zie docstring setup_church_koster.py). Één run hing op "Waiting for ZenServer": opnieuw.

## 2026-12-08 — muren v17 afgerond, v18a-c
- v17: torens naar buiten (lijn cam 5), keien grijs-beige, kaarttag EWExposureBias (proef, niet gezet: lichtstudie zakt). Regisseur v17: 3×2, 9×1.
- v18a (leem 1,8 m/1,6: rijen op afstand) → v18b (2,5 m/1,25) ; v18c torenvoet schuine waterlijst, keien dieper.
- Dagvideo 2026-12-08 gemaakt; ruwe stembestanden 12-05 en tmp 12-07 weg.

---

## 2026-12-07 — Lichtstudie karavaanland v06-v13: af
- Elf beoordelingen door de regisseur; v13 af (9×2/11, 29 munten). Per ronde de grootste zwakte, vaste fotoset van 20
  opnames, metingen met `meet4.sh`, perf per versie (89-92 fps).
- Geleerd: (1) eerst de oorzaak zoeken met aan/uit-proeven (AO/GI/schaduw/nevel/unlit, LOD, Nanite) i.p.v. aan knoppen
  draaien: de "rechte lijn" was een rechte rug, de zaagtand en de vlekken zaten in het grondmateriaal, de strepen in de
  textuur zelf; (2) materiaal boven licht: de kamers werden warm en licht door een eigen binnenleem, niet door lampen;
  (3) één vaste lampkleur kan middag en avond niet tegelijk goed krijgen: laat kleur/sterkte met de zonshoogte meelopen;
  (4) `ue_run.sh`-eindtekst moet uniek zijn (anders loopt het volgende script te vroeg).
- Gebleven: open lijst licht in Verfijnen; volgende = muren v16.

---

**Ouder (tot en met 2026-11-30):** `docs/archief/SESSION_LOG_tot_2026-11.md`.
