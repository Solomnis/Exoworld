# Order 001 — Muren karavanserai v19

| Veld | Waarde |
|---|---|
| Status | **ACTIEF** (werklijst STATUS punt 7, overgenomen 2026-12-08 vanaf de huidige stand) |
| Wens | De buitenmuren van De Drie Lantaarns zien eruit als echte leemmuren van een karavanserai (klant 2026-12-08: regisseur met moodboard tot alle punten gehaald zijn) |
| Speler merkt (SPELREGIE) | De serai is het eerste grote gebouw dat je in het karavaanland ziet en waar je binnenloopt: muren vullen een groot deel van het beeld |
| Niveau | B (dichtbij: de speler loopt langs en door de muren) |
| Afdelingen | SPEELTEST **nee** (geen gameplay) · REGISSEUR **ja** |
| Huidige afdeling | BOUW (v19g klaar; open: hoogte, wacht op V20, zonder antwoord 8 m) |
| Versie | v19g |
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
- **Hoogte (M11/M12):** ~8 m maken (raakt muurpad, trap, poort, torens) of een echte bron voor ~6,5 m. Bronnen
  zoeken (2026-12-08): Mian Katal "rampart ~5 m, toren ~6 m" (alleen via een samenvattingssite; pagina's gaven 403).
  Rubric veranderen = vraag aan de klant; zonder antwoord wordt het 8 m.
- ~~Hoeken uitslijten (extra cam 1, 11)~~ v19g: dat was de badhuishoek; nu 12 cm rond + 0-11 cm afgebrokkeld.
- Foto muurdikte bij de poort in de maatset.

## Bewijs
`docs/lookdev/muren_versies/v19a…v19f(.jpg, _extra.jpg)`, README daar; licht `licht_m19f0/1/2` (scratchpad, getallen in
`setup_karavaan_licht.py`).

## Verbruik
Versies v19a-g: 7 · Sessies: 1 (2026-12-08) · Tokens: zie `studio/KOSTEN.md` · Punten op 2: 2 (uit v18).

## Volgende stap
BOUW: hoogte 8 m (V20 nog zonder antwoord; volgende tick beginnen als er dan nog niets staat) + foto muurdikte bij de
poort, dan CONTROLE, dan een verse REGISSEUR op v19.
