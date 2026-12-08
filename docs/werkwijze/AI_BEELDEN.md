# AI-beelden met ComfyUI (2026-12-08)

**Toegevoegd op verzoek van de gebruiker.** Lokaal op de eigen pc, gratis, geen account.

## Wat er staat
- ComfyUI v0.47 portable (NVIDIA) in `E:\ComfyUI_windows_portable` (E: omdat C: vol raakt; laden is daar wat trager).
- Model: **SDXL base 1.0** (Stability AI), licentie CreativeML Open RAIL++-M: commercieel gebruik mag, met de
  gebruiksbeperkingen van die licentie.
- Pc: RTX 2070 Super, 8 GB videogeheugen, 16 GB werkgeheugen. SDXL op 1024 × 1024 past; zware modellen (Flux e.d.)
  niet of erg traag. Unreal en ComfyUI delen het videogeheugen: niet tegelijk zwaar gebruiken.
- Script: `python Tools/Scripts/comfy.py start | maak "<prompt>" [--tegel] | stop`. Uitvoer in `Art/Reference/AI/`
  (niet in git) met een .json per beeld (prompt, seed): elk beeld is opnieuw te maken.
- Met de hand: `E:\ComfyUI_windows_portable\run_nvidia_gpu.bat` opent de webpagina (http://127.0.0.1:8188).

## Getest (2026-12-08)
- Eerste beeld `test_kelim_01.png` (seed 1535): bruikbaar kelimpatroon, verbleekt rood en indigo. **1,8 stappen/s =
  ~17 s per beeld, maar alleen met Unreal dicht**; met de editor open zakte het naar 190 s per stap (8 GB vol).
  Eerste keer laden van E: ~2 min.
- `--tegel` geeft geen harde naden, wel een zachte wazige band waar de helften overvloeien. Verbeteren ❓: een
  custom node met "circular padding" (het model tekent dan zelf naadloos) via ComfyUI-Manager.

## Waarvoor wel
| Doel | Hoe | Let op |
|---|---|---|
| **Iconen** (inventaris, kaart, UI) | `maak "... icon, simple, centered, plain background"`, daarna bijwerken en verkleinen | in één stijl houden: vaste stijlwoorden en seed |
| **Textuurbasis** (stof, kelim, hout, leem) | `maak "... top view, flat, even light" --tegel` | wordt bewerkt tot een eigen textuur (kleur meten, normal map maken); nooit los als eindtextuur zonder controle |
| **Conceptschetsen** | snel ideeën laten zien voor een plek of figuur | alleen om te praten en te kiezen |

## Waarvoor niet
- **Geen historische bron.** Moodboards en de regisseur meten tegen echte foto's en bronnen; een AI-beeld bewijst
  niets over 1535 of over Rayen (het verzint details).
- Geen beelden "in de stijl van" een bestaande kunstenaar of game, geen echte personen.
- Geen tekst in beelden (SDXL maakt er onzin van); tekst komt uit het spel.

## Zo werkt een textuur
1. `comfy.py maak "<materiaal>, top view, flat even lighting, seamless" --tegel --n 4`.
2. Het beste kiezen; kleur meten tegen de echte referentie (zoals bij de muren) en bijstellen.
3. Normal/ruwheid afleiden (zoals de bestaande textuurscripts), importeren als `T_*`, gebruiken in een `MI_*`.
4. In de bron-json en `docs/ASSETS.md` noteren dat de basis AI is (prompt en seed).
