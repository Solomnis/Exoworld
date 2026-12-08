# Order 001 — Muren karavanserai v19

| Veld | Waarde |
|---|---|
| Status | **GEPAUZEERD** (klant 2026-12-08: eerst speelbaar, order 002 voor; niets geblokkeerd) |
| Wens | De buitenmuren van De Drie Lantaarns zien eruit als echte leemmuren van een karavanserai (klant 2026-12-08: regisseur met moodboard tot alle punten gehaald zijn) |
| Speler merkt (VOORBEREIDING) | De serai is het eerste grote gebouw dat je in het karavaanland ziet en waar je binnenloopt: muren vullen een groot deel van het beeld |
| Niveau | B (dichtbij: de speler loopt langs en door de muren) |
| Afdelingen | speeltest (TEST) **nee** (geen gameplay) · REGISSEUR **ja** |
| Huidige afdeling | BOUW (gepauzeerd na v19h) |
| Versie | v19h |
| Gereedschap | Blender-generator `Tools/Blender/generators/karavanserai.py`, materiaal `Tools/Unreal/setup_muur_material.py`, licht `setup_karavaan_licht.py`, foto's `Tools/Scripts/bewijs/muren/` en `bewijs/licht/` |
| Moodboard / rubric | `docs/moodboards/muren/MOODBOARD.md` (M1-M12) |

## Rubric — laatste oordeel regisseur (v18) en wat v19 deed
| # | Punt | v18 | v19 (bouw, nog niet gekeurd) |
|---|---|---|---|
| M1 | Naden | 1 | tegelherhaling gebroken (v19d) |
| M2 | Schaal | 1 | stro + stippelraster aangepakt (v19e) |
| M3 | Herhaling | 1 | regensporen als brede banen in groepjes (v19a), liggende rijen (v19d) |
| M4 | Opbouw | 1 | voet weer ~de helft breuksteen (v19b/c) |
| M5 | Bogen | **2** | ongewijzigd |
| M6 | Oppervlak | 1 | krimpscheurtjes (v19e) |
| M7 | Verwering | 1 | sporen licht en donker, baksteen alleen lichte was (v19a); badhuishoeken rond en uitgesleten (v19g) |
| M8 | Kleur | 1 | leem in de zon 127 -> 149 (+17 %), okergeler (v19f) |
| M9 | Schaduwkant | 1 | verhouding bijna gelijk; badhuis = wachtrij |
| M10 | Aansluitingen | **2** | ongewijzigd |
| M11 | Plek en tijd | 1 | hoogte ~6,7 m: open (zie hieronder) |
| M12 | Maat | 1 | hoogte + foto muurdikte bij de poort: open |

## Open
- **Muur naar ~8 m (M11/M12)** — klant V20 2026-12-08: (A) 8 m bouwen, rubric ongewijzigd. Raakt muurpad, trap,
  poort en torens. *v19h (gebouwd, nog niet nagelopen):* zie "Waar hij staat" hieronder.
- ~~Hoeken uitslijten (extra cam 1, 11)~~ v19g: dat was de badhuishoek; nu 12 cm rond + 0-11 cm afgebrokkeld.
- Foto muurdikte bij de poort in de maatset.

## Bewijs
`docs/lookdev/muren_versies/v19a…v19f(.jpg, _extra.jpg)`, README daar; licht `licht_m19f0/1/2` (scratchpad, getallen in
`setup_karavaan_licht.py`).

## Verbruik
Versies v19a-g: 7 · Sessies: 1 (2026-12-08) · Tokens: zie `studio/KOSTEN.md` · Punten op 2: 2 (uit v18).

## Waar hij staat (gepauzeerd 2026-12-08)
- **v19h gebouwd en in Unreal geïmporteerd:** `DZ = 1.3` in `karavanserai.py`; muur 6,7 -> 8,0 m (extra hoogte in de vlakke
  band tussen nis en dakrand; voet, nis en kroon gelijk), muurpad 5,7 -> 7,0 m, toren 9,96 -> 11,26 m (taps naar H
  geschaald, baksteenband en holle aansluiting +DZ), poort 10,1 -> 11,4 m (pishtaq-rand rond de boog ongewijzigd),
  trap 28 treden / 10 m / 7,0 m (eindigt 0,3 m voor de poort). Foto's `v19h.jpg` en `v19h_maat.jpg`.
- **Bij hervatten eerst (8 m afmaken):** (1) nalopen op de foto's: muurpad, trap-aansluiting en poort/toren-aansluitingen
  (M10 mag niet zakken), lopen over het muurpad; (2) pishtaq-rand van de poort: staat nu onder de muurkroon?
  (3) kamers en hof tegen de hogere muur; (4) foto muurdikte bij de poort in de maatset. Dan TEST en de
  keuring (twee verse regisseurs, `werkwijze/WERKWIJZE.md` §4).

## Volgende stap (oud)
BOUW: hoogte 8 m (V20 nog zonder antwoord; volgende tick beginnen als er dan nog niets staat) + foto muurdikte bij de
poort, dan TEST (was CONTROLE), dan een verse REGISSEUR op v19.
