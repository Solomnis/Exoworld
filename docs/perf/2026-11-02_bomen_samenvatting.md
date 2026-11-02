# Bomen: prestaties en wind (2026-11-02)

Plek: weiland bij de boerderij in L_Hattem_1535 (`ghost`, `BugItGo -46000 0 727 -6 -129.8 0`), profiel DoelPC, 2560x1440,
met Landscape Grass. Bomen tijdelijk geplaatst met `ew.TestTrees <n> 20 150 1535 50 <modus>` (20-150 m voor de camera,
eik/beuk/berk/hazelaar/meidoorn gemengd). Medianen (gemiddelden zijn vertekend door een eenmalige hapering van ~2,5 s bij het plaatsen).

| Opzet | GPU | Render thread | Game thread | Wind | Rapport |
|---|---:|---:|---:|---|---|
| geen bomen | 15,5 ms | 16,4 ms | 5,4 ms | - | `2026-11-02_1324_..._bomen0.md` |
| 40 x losse SkeletalMeshActor | 15,8 ms | 16,9 ms | 7,2 ms | nee | `..._1325_..._bomen40.md` |
| 100 x losse SkeletalMeshActor | 15,9 ms | 16,8 ms | 7,2 ms | nee | `..._1327_..._bomen100.md` |
| 100 x InstancedSkinnedMesh + DynamicWind | 18,1 ms | 19,3 ms | 6,0 ms | ja | `..._1331_..._bomen100_isk_wind.md` |
| idem, wind op 0 (`DynamicWind.OverrideAmplitude 0`) | 18,1 ms | 19,3 ms | 5,2 ms | stil | `..._1333_..._bomen100_isk_windstil.md` |
| 100 x InstancedStaticMesh (SM_-varianten) | 17,2 ms | 18,3 ms | 6,1 ms | nee | `..._1343_..._bomen100_sm.md` |

## Conclusies
- **Wind werkt alleen via een InstancedSkinnedMeshComponent met transformprovider `UDynamicWindData`** (voorbeeld:
  `/ProceduralVegetationEditor/SampleAssets/Materials/GlobalFoliageActor/Wind_TransformProvider`). Een gewone
  SkeletalMeshActor beweegt niet. Er is geen windactor nodig (`UDynamicWindSubsystem` draait altijd; standaard +X, snelheid 15).
  Gecontroleerd met twee opnames met 1 s ertussen: alleen de kronen bewegen.
- De kosten zitten in het **skinned-instancingpad zelf, niet in de windbeweging**: met wind op 0 is de GPU-tijd gelijk.
- 100 bomen in beeld kosten statisch ~1,7 ms GPU, skinned met wind ~2,6 ms GPU en ~3 ms render thread.
- De losse SkeletalMeshActors waren op de GPU het goedkoopst maar kosten ~1,8 ms game thread en bewegen niet; die
  vorm valt af. (Waarom ze op de GPU goedkoper zijn dan statische instanties is nog niet verklaard.)
- Het weiland zat zonder bomen al op 15,5 ms GPU: met bomen gaan we over het budget van 16,6 ms. Optimaliseren hoort bij
  M2 (gras lichter, schaduwafstand, voxelafstand van Nanite-foliage, dichtheid).

## Besluit voor het verspreiden
- **Dichtbij (tot ~50-60 m van de speler, en bij paden/erven): skinned met wind (SK_*)**; **verder weg: statisch (SM_*)**.
  Beide varianten worden gemaakt door `setup_trees_pve.py` (`--static` voor SM_).
- De windprovider kopieren naar ons project en wind (richting/sterkte) koppelen aan het weer (roadmappunt tijd van de dag + weer).
