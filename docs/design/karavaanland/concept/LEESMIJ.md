# Conceptbeelden karavaanland (AI, alleen als voorbeeld)

Gemaakt met SDXL 1.0 (lokaal, `Tools/Concept/concept_beeld.py`), wens gebruiker 2026-12-02: eerst een beeld, dan bouwen.
**Dit zijn AI-beelden.** Ze gaan niet zelf het spel in; ze helpen bij vorm en verhoudingen in Blender. Wat historisch klopt,
komt uit `docs/research/karavaanland/HUIZEN_RANGEN_KLEDING.md`, niet uit het beeld.

| Bestand | Wat | Opdracht en seed |
|---|---|---|
| `karavanserai_sdxl_v2_vier.jpg` | Vier varianten (ronde 2) | zie `concept_beeld.py` (ONDERWERPEN["karavanserai"] v2), seeds 1535-1538 |
| `karavanserai_sdxl_1538.jpg` | **Gekozen als voorbeeld** ❓: één vierkante hof, kamers achter spitsbogen rondom, platte daken, geen windtorens, koepels of glas | seed 1538, 40 stappen, cfg 7 |

**Wat we niet overnemen:** de poort is op het beeld niet goed te zien (plan: één grote spitsboogpoort, H 2.5); het gebouw
lijkt groter dan 40 x 40 m; alles is egaal leem: wij mengen kalksteen onder en baksteen boven, met herstelplekken.
Ronde 1 (lemen klompen, opdracht te lang voor SDXL) staat alleen lokaal in `Saved/Concept/karavanserai/v1/`.

## Badhuis (roadmap 2.4b, wens gebruiker 2026-12-02)
| Bestand | Wat | Opdracht en seed |
|---|---|---|
| `badhuis_sdxl_acht.jpg` | Vier keer buiten (boven), vier keer binnen (onder) | `concept_beeld.py` ONDERWERPEN["badhuis"] en ["badhuis_binnen"], seeds 1535-1538 |
| `badhuis_sdxl_1535.jpg` | **Voorbeeld buiten** ❓: twee lage koepels, rond daklicht, dikke gepleisterde muren, eenvoudige boogdeur | seed 1535 |
| `badhuis_binnen_sdxl_1537.jpg` | **Voorbeeld binnen** ❓: tongewelf, stenen banken, gedempt licht | seed 1537 |

**Niet overnemen:** ramen met glas en roeden (onderzoek: geen grote glazen ramen); licht komt door kleine ronde
openingen in het dak. Ook toevoegen wat de beelden missen: stookplaats en personeelsgang aan de achterkant, een bocht
tussen kleedruimte en warme ruimte (H 2.5). Baksteengewelven binnen, gepleisterd buiten.
