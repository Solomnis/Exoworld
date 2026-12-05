# Echt haar voor paard en ezel: Blender-curves -> Unreal Groom (2026-12-05, speeltest D)

Doel: manen en staart als losse haren (strands) in plaats van haarkaarten, en een vacht die niet als plastic oogt
(rubric P1-P6 in `docs/moodboards/paarden/MOODBOARD.md`). Scripts: `Tools/Blender/animals/paard_haar.py` (curves + abc),
`Tools/Unreal/setup_paard_groom.py` (import, binding, materiaal, plaatsen), `Tools/Unreal/import_paard.py` (vacht v11).

## Bronnen
- Epic: [Importing Grooms](https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-grooms-into-unreal-engine)
  (importopties: Conversion Rotation/Scale, gidsen, interpolatie; groom aan een skeletmesh hangen).
- Epic: [Alembic for Grooms](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-alembic-for-grooms-in-unreal-engine)
  (schema: ICurves, breedte per curve of per punt, `groom_*`-attributen, zonder breedte valt Unreal terug op 1 cm).
- Forum: [Blender to Unreal Groom](https://forums.unrealengine.com/t/blender-to-unreal-groom/2693465) en
  [Groom Exporter from Blender](https://forums.unrealengine.com/t/groom-exporter-from-blender-free-addon/686778)
  (praktijk: schaal x100 gaf soms problemen, modifiers vóór export toepassen, curves fijn genoeg exporteren).
- Engine-bron UE 5.8 (lokaal): `Engine/Plugins/Importers/AlembicHairImporter/.../AlembicHairTranslator.cpp`
  (conversie = Scale x Rotation, géén eigen as-omzetting; breedte x |Scale.X|), `HairStrandsCore/Public/GroomBlueprintLibrary.h`
  (`CreateNewGroomBindingAssetWithPath(pad, groom, skelmesh, NumInterpolationPoints=100, bronmesh, sectie)`),
  `GroomSettings.h` (`FGroomConversionSettings`: Rotation standaard 0, Scale 1).

## Wat we eruit halen
1. **Export uit Blender.** Blender 5.2 exporteert `Curves`-objecten (nieuw haarsysteem) als Alembic ICurves met `radius`
   (getest: terug-importeren geeft dezelfde punten en stralen). Curve-type op POLY zetten. Blender schrijft Y-op
   (x, z, -y); Unreal draait niet zelf om. Daarom zet `paard_haar.py` de punten vóór de export zo om dat de abc al in
   **Unreal-ruimte in cm** staat (Unreal (X, Y, Z) = 100 (x, -y, z), zoals de FBX-import van SK_Paard: hoofd op +Y).
   Importeren dus met **Rotation (0,0,0), Scale (1,1,1)** (standaard). Staat de groom gespiegeld of gedraaid naast
   het paard: dan Rotation (90,0,0) en/of Scale Z -1 proberen en in `export_abc` vastleggen.
2. **Import.** `AssetImportTask` met `GroomImportOptions` (conversion_settings); bij twijfel de factory
   `HairStrandsFactory` expliciet zetten (anders kan de gewone Alembic-importeur het bestand pakken). Gidsen:
   standaard (Generated Guides) is goed; interpolatie Medium.
3. **Binding.** Groom Binding Asset (type Skinning) op `SK_Paard`/`SK_Ezel`: elke wortel hangt aan de dichtstbijzijnde
   driehoek van de skeletmesh en volgt die; `NumInterpolationPoints` (RBF) voor de vervorming van de rest.
   De wortels moeten in de ruststand op of vlak bij de mesh liggen (zelfde ruststand als in Blender: daarom genereert
   `paard_haar.py` op `Paard_spel.blend` / `Ezel_spel.blend`, dezelfde bron als de FBX).
4. **Botten volgen.** Manen: wortels op de halskam, de hals-driehoeken hangen aan DEF-neck.* -> volgt vanzelf.
   Staart: één wortelrij op de staartwortel volgt het zwiepen van DEF-tail.002-004 niet. Oplossing hier: de lange
   staartharen hebben hun wortels langs de bovenste 55 % van de staart, op de **onzichtbaar gemaakte haarkaarten**
   (die zitten nog in SK_Paard en zijn per hoogte gewogen aan DEF-tail.001-004, `paard_spel.py staartbotten`).
   Dus: de kaarten niet uit de mesh halen, alleen vak 1 een onzichtbaar materiaal geven. Nabewegen (P5): groom-
   natuurkunde (Niagara hair solver, `enable_simulation`) aan; desnoods botsing met capsules op de staartbotten in het
   physics asset. Alternatief voor later: "Rigged Guides" (gidsen als botketens, via Control Rig/Deformer).
5. **Prestaties (RTX 2070 SUPER, ≥ 60 fps).** Strands kosten vooral per zichtbaar punt en per pixel. Paard nu ~9.600
   haren / 145k punten, ezel ~6.900 / 52k; vijf paarden + twee ezels ≈ 830k punten (een MetaHuman-kapsel is 50-150k
   curves). Maatregelen: LOD's in het groom-asset (LOD1 Curve Decimation 0,5 vanaf schermgrootte ~0,5; LOD2 0,2;
   onzichtbaar onder ~0,05), natuurkunde alleen dichtbij (of uit voor paarden verder weg), Lumen/schaduw van strands
   via Deep Shadow (standaard). Op afstand kunnen de oude kaarten terugkomen (later: groom-kaarten-LOD). Meten met
   `stat GPU` (HairStrands-regels) in het roverskamp: budget ~1,5 ms voor alle haren.

## Vacht (P1/P2) - wijziging in `import_paard.py` (v11)
- **Glans van kort haar:** shading model **Cloth** (met Substrate aan wordt dat een Slab met Fuzz): Fuzz Color = vachtkleur
  x 'FuzzHelderheid' 1,8, Cloth = 'Fuzz' 0,6 (ezel 0,35). Zachte, brede glans op de spieren in plaats van een spiegelende
  vlek; de oude Fresnel-truc ('Glans') staat standaard op 0.
- **Fijne haarstructuur:** tegelende detail-normal `T_Paard_HaarDetail` (paard_haar.py `--detail`, korte haartjes) met
  48x tegeling over de gebakken spier-normal ('HaarDetail' 0,35, whiteout-menging).
- **Stof:** onder 'StofHoogte' (75 cm paard, 55 cm ezel, ruststand via PreSkinnedPosition) mengt de kleur naar
  'StofKleur' (stoffig bruin) en wordt de ruwheid 1; sterkte 'Stof' 0,35 (ezel 0,5).
- Niet gedaan: echte anisotropie langs de haarrichting (vraagt een tangent-map in haarrichting; de UV's van het model
  lopen niet mee met de haren). Eventueel later een korte "fur shell"-laag is te duur voor zeven dieren.
