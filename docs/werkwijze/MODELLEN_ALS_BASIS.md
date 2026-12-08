# Modellen van Sketchfab of Fab als basis (2026-12-08)

**Afspraak met de gebruiker:** modellen van anderen zijn een **basis**, nooit het eindresultaat. We maken er altijd een
eigen asset van in onze stijl, met onze materialen en via een script in `Tools/Blender` (te herhalen en aan te passen).

## Stappen
1. **Zoeken**
   - Sketchfab: `python Tools/Scripts/sketchfab.py zoek <woorden>` toont alleen modellen met een bruikbare licentie
     (zie onder). `info <uid>` geeft details.
   - Fab: via de Unreal MCP (editor open, Claude Code gestart in de projectmap): `SearchFabListings`. Gratis of eigen
     modellen kunnen als glb/fbx worden geïnstalleerd; betaalde koopt alleen de gebruiker zelf.
2. **Kiezen**: past het bij 1535 en de plek (moodboard)? Liefst een echte scan of een model met goede maten; het aantal
   vlakken maakt niet uit, het wordt toch omgebouwd.
3. **Downloaden**: `python Tools/Scripts/sketchfab.py haal <uid>` (token nodig). Komt in `Art/Reference/Basis/` (niet in
   git) met `bron.json`, en een regel in `docs/ASSETS.md` → "Basismodellen".
4. **Naar Blender**: `blender -b --factory-startup -P Tools/Blender/basis_import.py -- <model.glb> --hoogte <m>` →
   `Art/Blender/Basis/<naam>.blend`, op z 0 en op de juiste maat; bron en licentie blijven in de .blend.
5. **Eigen maken** in een generator (`Tools/Blender/generators/...`), op één van twee manieren:
   - **Natekenen**: maten, verhoudingen en silhouet overnemen, de vorm zelf opbouwen (zoals de karavanserai naar
     Rayen). Het eindmodel bevat dan niets van het origineel.
   - **Ombouwen**: de basis-mesh inladen en bewerken: vereenvoudigen of opnieuw opbouwen, eigen UV's en materialen
     (`MI_*`, `M_EW_*`), verwering en schade in onze stijl, onderdelen weg of erbij. Dit is een afgeleid werk: de
     licentie van het origineel blijft gelden (naam vermelden).
6. **Gewoon verder** zoals elke eigen asset: export, import, plaatsen, foto's, regisseur.

## Licenties
| Licentie | Mag het? | Wat moet |
|---|---|---|
| CC0 | ja | niets |
| CC BY | ja | naam maker + titel + link in de aftiteling (register in `docs/ASSETS.md`) |
| CC BY-SA | alleen na overleg | onze aangepaste versie van dát model moet onder dezelfde licentie |
| CC BY-ND, BY-NC(-SA/-ND), Editorial | **nee** | niet aanpassen of niet verkopen |
| Fab Standard License | ja, ook aanpassen | alleen in een spel, niet los doorverkopen of delen |

Bij twijfel niet gebruiken, of alleen als **referentie** (bekijken en meten, niets overnemen).

## Token voor Sketchfab
Alleen nodig om te downloaden (zoeken werkt zonder). Op sketchfab.com: inloggen → Settings → Password & API →
API token kopiëren. Zet het in `C:\Users\<naam>\Exoworld_geheim\sketchfab_token.txt` (alleen het token; die map
staat buiten OneDrive en de repo), of als omgevingsvariabele: `setx SKETCHFAB_TOKEN "<token>"` en daarna Claude Code
opnieuw starten. Nooit in een bestand in de repo zetten.
