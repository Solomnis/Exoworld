# Tools: Blender → Unreal pipeline (v1)

Regel: **elke asset is reproduceerbaar uit git**. De bron is een `.blend` (of een generatorscript);
`Art/Export/` wordt niet gecommit en kan altijd opnieuw worden gemaakt.

## Stroom
```
Art/Blender/<Era>/<Categorie>/<Bestand>.blend
   │  Tools/Scripts/Export-BlenderAssets.ps1   (Blender headless: validate + export)
   ▼
Art/Export/<Era>/<Categorie>/<Asset>.fbx + <Asset>.json (manifest)
   │  Tools/Unreal/import_assets.py           (in de editor of als commandlet)
   ▼
/Game/Exoworld/<Era>/<Categorie>/<Asset>
```
`<Era>` is `Era1500`, `Era2026` of `Shared`.

## Conventies in een .blend
| Wat | Regel |
|---|---|
| Asset | Collectie `SM_<Naam>[_<Variant>]`, PascalCase. Eén `.blend` mag meerdere assets bevatten |
| Draaipunt | `collection.instance_offset` (Collection-eigenschappen → Instancing → Offset). Meestal onderaan in het midden |
| Render-meshes | Alle zichtbare meshes in de collectie, samengevoegd tot één mesh. Modifiers worden toegepast |
| Collision | Meshes `UCX_*`, **convex**, eenvoudige vormen. Worden hernoemd naar `UCX_<Asset>_NN` |
| Sockets | Empties `SOCKET_<Naam>` |
| Materialen | Slotnamen `M_*`/`MI_*`. Unreal koppelt een slot aan een bestaand asset met dezelfde naam |
| Eenheden | Meters in Blender; de export zet dit om naar cm (1 UU = 1 cm). +X vooruit, Z omhoog |
| Nanite | Standaard aan. Uitzetten met custom property `ew_nanite = 0` op de collectie |
| Vertexkleur | Het actieve kleurattribuut gaat als eerste FBX-laag mee, als sRGB (materialen rekenen met gamma 2,2). Gebouwen: attribuut `Verwering` (R vuil/vocht, G mos, B roet, A ouderdom; zie `generators/hattem_houses.py`) |

## Validatie (`Tools/Blender/validate.py`)
- **Fout:** verkeerde naam, geen render-mesh, geen UV-map, leeg materiaalslot, afmeting > 200 m of
  < 0,5 cm, socket die geen empty is, bestand buiten `Art/Blender/<Era>/<Categorie>/`
- **Waarschuwing:** negatieve schaal, materiaal zonder `M_`/`MI_`, geen materiaal, degenerate vlakken,
  niet-convexe collision, texeldichtheid buiten 256–8192 px/m (bij 2K)
- **Info:** niet-toegepaste transforms, n-gons (worden bij de export getrianguleerd), draaipunt niet
  onderaan, geen collision
- Nog niet in v1: UV-overlap, LOD-check (Nanite maakt LOD's grotendeels overbodig), bakken (`bake.py`)

## Commando's
```powershell
# alles valideren + exporteren
.\Tools\Scripts\Export-BlenderAssets.ps1
# één bestand, alleen valideren, waarschuwingen tellen als fout
.\Tools\Scripts\Export-BlenderAssets.ps1 -Path Art\Blender\Shared\Debug\ScaleRefs.blend -ValidateOnly -Strict
# generator voor de schaalreferenties opnieuw draaien
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup -P Tools\Blender\generators\scale_refs.py
```
In de Unreal-editor (Output Log → Python):
```
py "C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Tools/Unreal/import_assets.py"            # alleen gewijzigde assets
py "C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Tools/Unreal/import_assets.py" --all
py "C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Tools/Unreal/import_assets.py" --filter ScaleRef
```
Het importscript zet de SHA-1 van de FBX als metadata (`EW.SourceSha1`) op de asset en controleert
na de import het aantal collision-hulls, de sockets en de afmetingen tegen het manifest.

### Testomgeving (fase 0)
```
py "C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Tools/Unreal/setup_proving_ground.py"                 # materialen + import + kaart
py "C:/Users/jerem/OneDrive/Documenten/oefenen games/ExoWorld/Tools/Unreal/setup_proving_ground.py" --rebuild-map   # kaart opnieuw opbouwen
```
Maakt `M_Debug_Grid/_Neutral/_Brick/_Wood` (wereld-uitgelijnd raster: dunne lijn per 1 m, dikke lijn
per 10 m) en draait daarna de import, zodat de materiaalslots gekoppeld worden. Bouwt tot slot
`L_Proving_Flat`: een vlakte van 2×2 km met zon, atmosfeer, wolken, mist, skylight (real-time capture),
een globaal post-process-volume, een PlayerStart en de drie schaalreferenties. Dit is de opstartkaart.
