# 3D-workflow (gebruiker, 2026-12-08)

**Kies eerst de route:**
- **Organisch of complex** (personage, dier, plant, beeld): ComfyUI, dan Blender.
- **Strak of met exacte maten** (gebouw, meubel, machine): direct in Blender (eigen generators in `Tools/Blender/`).

## Route ComfyUI
1. **Conceptafbeelding maken** (`Tools/Scripts/comfy.py maak`): één object, helemaal in beeld, 3/4-aanzicht, egale
   achtergrond. **Niet wachten op akkoord van de gebruiker** (update 2026-12-08); wel bewaren en tonen.
2. **Image-to-3D:** `workflows/pixal3d.json` naar `http://127.0.0.1:8188/prompt` sturen. Alleen de afbeelding en de
   seed aanpassen. **Geen betaalde API-nodes.**
3. **3 varianten** met verschillende seeds, renderen, en de **regisseur kiest** welke aan de meeste moodboardpunten
   voldoet.
4. De gekozen GLB in Blender importeren (`Tools/Blender/basis_import.py`); **het origineel bewaren**.
5. Afwerken: schaal, oorsprong, losse stukjes weg, retopologie, textuur opnieuw baken, licht.
6. Renders voor, zij, achter en 3/4; vergelijken met het concept.

**Klopt de basisvorm niet?** Opnieuw genereren in ComfyUI, niet in Blender repareren.

## Stand (2026-12-08)
- ❓ `workflows/pixal3d.json` bestaat nog niet, en ComfyUI heeft nog geen image-to-3D-nodes (alleen SDXL). Nodig:
  een gratis lokaal image-to-3D-model dat in 8 GB videogeheugen past, plus de bijbehorende nodes. Wordt opgezet
  zodra de route voor het eerst nodig is (eerstvolgende: paarden of bewoners).
- Regels uit `MODELLEN_ALS_BASIS.md` en `AI_BEELDEN.md` blijven gelden (geen stijl van bestaande games/kunstenaars,
  herkomst noteren in `docs/ASSETS.md`).
