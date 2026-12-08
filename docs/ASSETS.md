# Externe assets (Fab)

Deze pakketten staan **niet** in git (ze zijn opnieuw te downloaden en samen ~1,7 GB, boven de gratis
GitHub-LFS-limiet van 1 GB). Op een nieuwe pc: via Fab / de Epic Games Launcher aan het project toevoegen.
Eigen assets die ernaar verwijzen werken pas als deze pakketten aanwezig zijn.

| Map in het project | Inhoud | Gebruikt voor |
|---|---|---|
| `Plugins/Marketplace/OverAnim` | Plugin OverAnim 0.2.0 (DynaMax, beta, 5.8) met 8-richtingen loop/jog-sets (unarmed/pistol/rifle) en Motion Matching-voorbeelden | Basis voor Motion Matching |
| `Content/FreeAnimationLibrary` | Klimmen, hurken, dekking, counters/finishers, e.d. | Klimmen/ladders, sluipen |
| `Content/FreeAnimationSet` | Diverse animaties (Manny + UEFN) | Nog te bekijken |
| `Content/FreeAnimationsPack2` | Diverse animaties | Nog te bekijken |
| `Content/GameAnimsPack` | Diverse game-animaties (o.a. zitten) | Zitten, interacties |
| `Content/CombatMagicAnims` | Gevecht en spreuken | Fase 3 (gevecht/magie) |
| `Content/LookWindowPack01` | Uit het raam kijken (in-place en root motion) | NPC-gedrag |
| `Content/LocomotionAnimPack` | **Onvolledig binnengekomen** (alleen de demokaart); opnieuw toevoegen | — |

## Game Animation Sample (Epic, 5.8)

Apart project in `oefenen games\GameAnimationSample`. De Motion Matching-AnimBP `SandboxCharacter_CMC_ABP`
met alle afhankelijkheden (UEFN-mannequin, ~900 animaties, PoseSearch-databases, choosers, foley) wordt
gemigreerd met `Tools/Unreal/migrate_gasp.py` naar `/Game/Blueprints`, `/Game/Characters/UEFN_Mannequin`,
`/Game/Audio` en `/Game/Misc` (~1 GB, niet in git). Plugins daarvoor staan aan in `ExoWorld.uproject`.

## Opmerking

Alle pakketten gebruiken het UE5-mannequinskelet; elk heeft een eigen kopie van `SK_Mannequin`.

## Bodemtexturen (Poly Haven, CC0)

Niet in git als bron (`Art/Textures/Shared/Landscape/`, opnieuw te downloaden met
`Tools/Terrain/download_ground_textures.py`); de geïmporteerde assets staan in `/Game/Exoworld/Shared/Textures/Landscape`.
Licentie CC0 (https://polyhaven.com/license), geen naamsvermelding verplicht. Auteurs en maten in `sources.json`.

| Laag | Poly Haven-id |
|---|---|
| Gras | leafy_grass |
| Modder | brown_mud_02 |
| Zand | sand_01 |
| Bosgrond | forrest_ground_01 |
| Pad | brown_mud_dry |

## Basismodellen (Sketchfab / Fab)

Gedownload als basis om om te bouwen tot eigen assets (`docs/werkwijze/MODELLEN_ALS_BASIS.md`). Bestanden staan niet
in git (`Art/Reference/Basis/`). Naamsvermelding (CC BY) komt in de aftiteling.

| Model | Maker | Licentie | Bron | Map | Gebruikt voor |
|---|---|---|---|---|---|
| Church Bell (PBR) | tylukex | CC Attribution | https://sketchfab.com/3d-models/church-bell-pbr-da3aadf646234afb81ca503b1cc840de | `Art/Reference/Basis/Sketchfab/Church_Bell_PBR_da3aadf6` | Test van de werkwijze (2026-12-08); basis voor een klok in de kerktoren (nog niet gepland) |

## Geluiden (Freesound)

Gedownload als basis voor eigen geluid (bewerken, mengen, inkorten). Bestanden staan niet in git
(`Art/Reference/Geluid/`). Naamsvermelding (CC BY) komt in de aftiteling.

| Geluid | Maker | Licentie | Bron | Map | Gebruikt voor |
|---|---|---|---|---|---|
| Church Bells | tripjazz | CC0 | https://freesound.org/people/tripjazz/sounds/509104/ | `Art/Reference/Geluid/Freesound/509104_Church_Bells` | Test van de werkwijze (2026-12-08); mogelijk klok van de Klearstkerk |
