# Conceptbeelden met lokale AI (voorstel 2026-12-02)

**Wens gebruiker (vragen/IDEEEN.md, 2026-12-02):** "als je images kan genereren doe dit voordat je modellen, npc's, kleding,
huizen, steden etc. maakt zodat je het in blender hierop gedetailleerder kan maken."

## Kan het?
Claude kan zelf geen beelden maken, maar wel een **lokaal beeldmodel** op deze pc aansturen (zoals de stem met Chatterbox)
en de uitkomst bekijken. Het model draait buiten Unreal (videogeheugen: 8 GB, niet tegelijk).

## Kandidaten ❓ (nog niet nagekeken; eerst de licentie en modelkaart lezen)
| Model | Licentie (uit het geheugen, **nakijken**) | Past op 8 GB? |
|---|---|---|
| FLUX.1 [schnell] | Apache 2.0 | Alleen gekwantiseerd (bijv. 4- of 8-bit) |
| Stable Diffusion XL | CreativeML OpenRAIL++ | Ja |
| Stable Diffusion 3.5 Medium | Stability Community License (omzetgrens) | Waarschijnlijk |

## Regels
- Alleen als **voorbeeld voor Blender** (vorm, verhoudingen, materialen, kleuren); het beeld zelf gaat niet het spel in.
- Geen bestaande games, films, kunstenaars of merken nadoen; geen echte personen. Historische juistheid komt uit het
  onderzoek (bijv. `HUIZEN_RANGEN_KLEDING.md`), niet uit het beeld: AI maakt fouten (verkeerde eeuw, windtorens, glas).
- Per beeld bewaren: model, versie, opdracht, seed en datum (in `Saved/Concept/`, niet in git; een keuze kan naar `docs/`).

## Volgende stap
1. Licenties en modelkaarten lezen, één model kiezen, installeren buiten OneDrive.
2. Eerste proef: de karavanserai De Drie Lantaarns (2.4) in vier varianten; vergelijken met het onderzoek; gebruiker kiest.
