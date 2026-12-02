# Luisterlijst proef 2 (2026-12-02, avond)

Na V10 ("klinkt 8-bit en synthesizerachtig"). Alle bestanden staan in `Saved/Muziek/proef2/` (niet in git). Claude kan
niet luisteren: de cijfers hieronder zijn gemeten met `Tools/Audio/meet_muziek.py`, het oordeel over de klank is aan jou.
Brieven: `BRIEF_A_THEMA_HAMANI_KARAVAANLAND.md`, `BRIEF_B_ACTIE_KARAVAANLAND.md`, `BRIEF_C_NACHT_HATTEM_1535.md`.

## Wat is er anders dan proef 1
- **Route A, muziek-AI (ACE-Step 1.5) beter ingesteld** (`Tools/Audio/muziek_proef2.py`):
  - `ace_sft_*`: het grotere **sft-model** (meer detail, volgt de opdracht beter), **60 stappen** i.p.v. 8, guidance 7.
  - `ace_turbo_*`: hetzelfde snelle model als proef 1, maar met de goede instelling (shift 3 i.p.v. 1).
  - Beide: groter taalmodel (1,7B i.p.v. 0,6B), opdracht met "live acoustic recording, real musicians", een lijst met
    wat **niet** mag (synth, chiptune, 8-bit, electronic, drum machine ...) en een opbouw per deel (intro, solo, opbouw,
    hoogtepunt, uitloop).
  - Technisch: op jouw videokaart rekent ACE-Step standaard in float16; dat gaf bij het sft-model alleen ruis/fouten. Nu in
    bfloat16. Mogelijk klonk proef 1 ook daardoor dun ❓.
- **Route B, eigen compositie + opnames van echte instrumenten** (`Tools/Audio/midi_proef.py`): brief A als eigen melodie
  in MIDI, gespeeld met losse opnames van echte muzikanten (vrije CC0-bibliotheken, zie onder). Geen synthesizer, geen AI.

## Luister in deze volgorde
| # | Bestand | Route | Brief | Waar op letten |
|---|---|---|---|---|
| 1 | `midi_a_thema_hamani.wav` | B (MIDI + echte opnames) | A | Klinken de instrumenten echt (strijkers, hoorns, trommels)? Is de melodie mooi en herkenbaar? De "duduk" is hier een **lage klarinet** (er is geen vrije duduk-opname): stoort dat? Hoor je naden (tikjes) in lange tonen? Opbouw: 0-13 s bourdon + tokkel, 13-27 s solo, 27-40 s strijkers + Midden-Oosterse wending, 40-53 s hoogtepunt, daarna rustig einde |
| 2 | `ace_sft_a_thema_hamani_72.wav` | A (sft) | A | Nog synthesizerachtig of nu echt orkest? Is er een duduk te horen? Mooie opbouw: zacht begin (-26 dB), sterk vanaf ~30 s |
| 3 | `ace_sft_a_thema_hamani_1535.wav` | A (sft) | A | Zelfde opdracht, andere variant. **Stopt al na ~51 s** (daarna stilte) |
| 4 | `ace_turbo_a_thema_hamani_1535.wav` | A (turbo) | A | Vergelijk met 2-3: hoor je verschil tussen het snelle en het grote model? |
| 5 | `ace_sft_b_actie_karavaanland_160.wav` | A (sft) | B | Rock met oud/duduk en trommels? Zin om in actie te komen? Overal even hard (weinig opbouw) |
| 6 | `ace_sft_b_actie_karavaanland_7.wav` | A (sft) | B | Zachter begin (-33 dB) en meer opbouw; stopt bij ~55 s. Zijn de gitaren "echt"? |
| 7 | `ace_turbo_b_actie_karavaanland_7.wav` | A (turbo) | B | Heeft een korte stilte bij 8,5 s (misschien de "abrupte stop") |
| 8 | `ace_sft_c_nacht_hadem_2026.wav` | A (sft) | C | Luit, blokfluit, gamba: klinkt het oud en houtachtig? Korte stilte bij 43 s |
| 9 | `ace_sft_c_nacht_hadem_54.wav` | A (sft) | C | Stopt bij ~53 s; stilte rond 39-40 s |
| 10 | `ace_turbo_c_nacht_hadem_2026.wav` | A (turbo) | C | Vergelijk met 8-9 |

Ter vergelijking blijven de oude stukken staan in `Saved/Muziek/proef/`.

## Metingen
| Bestand | Duur s | Luidheid LUFS | Piek dBFS | Overstuurd | dB per 10 s (opbouw) | Stilte |
|---|---|---|---|---|---|---|
| midi_a_thema_hamani | 62,0 | -15,0 | -1,0 | nee | -23 / -20 / -19 / -17 / -16 / -19 / -35 | alleen laatste 1,5 s |
| ace_sft_a_thema_hamani_72 | 60,0 | -16,5 | -1,0 | nee | -26 / -22 / -22 / -17 / -16 / -18 | laatste 3 s |
| ace_sft_a_thema_hamani_1535 | 60,0 | -14,1 | -1,0 | nee | -13 / -17 / -19 / -14 / -20 / -44 | vanaf 51 s |
| ace_turbo_a_thema_hamani_1535 | 60,0 | -13,7 | -1,0 | nee | -20 / -19 / -19 / -14 / -15 / -17 | laatste 1,5 s |
| ace_sft_b_actie_karavaanland_160 | 60,0 | -13,3 | -1,0 | nee | -15 / -14 / -15 / -15 / -14 / -17 | laatste 3 s |
| ace_sft_b_actie_karavaanland_7 | 60,0 | -20,5 | -1,0 | nee | -33 / -26 / -23 / -22 / -23 / -28 | vanaf 55,5 s |
| ace_turbo_b_actie_karavaanland_7 | 60,0 | -14,5 | -1,0 | nee | -27 / -18 / -16 / -16 / -17 / -20 | 8,5-9,5 s en vanaf 54,5 s |
| ace_sft_c_nacht_hadem_2026 | 60,0 | -15,5 | -1,0 | nee | -17 / -19 / -20 / -21 / -26 / -23 | 43,5-44,5 s |
| ace_sft_c_nacht_hadem_54 | 60,0 | -12,9 | -1,0 | nee | -17 / -17 / -15 / -18 / -16 / -22 | 39-41 s en vanaf 53 s |
| ace_turbo_c_nacht_hadem_2026 | 60,0 | -13,6 | -1,0 | nee | -16 / -17 / -17 / -18 / -20 / -22 | vanaf 56 s |

Alle stukken: 48 kHz stereo, piek precies -1 dBFS (genormaliseerd), geen clipping. Bijna geen energie boven 8 kHz (0-0,8 %):
eerder zacht en donker dan scherp. Een te dun, "piepend" 8-bitgeluid zou juist veel hoge energie geven; dat zie ik niet.
Wel is dat geen bewijs dat het organisch klinkt.

## Bronnen en licenties (zelf gelezen)
- ACE-Step 1.5 code en modellen: MIT; modelkaart: "You can strictly use the generated music for commercial purposes".
  Nieuw gedownload: `acestep-v15-sft` (4,8 GB) — https://huggingface.co/ACE-Step/acestep-v15-sft (licentie: MIT).
- VSCO 2 Community Edition, CC0 1.0 (publiek domein): https://github.com/sgossner/VSCO-2-CE
- Versilian Community Sample Library (VCSL), CC0 1.0: https://github.com/sgossner/VCSL ("you can do whatever you want
  with these sounds (even make commercial software), no royalties, no credit").
- Lokaal: `C:/Users/<naam>/.ew-tools/samples/` (~1 GB, alleen de gebruikte instrumenten), eigen venv `~/.ew-tools/midi-venv`.

## Wat ik van je wil horen
1. Welke route komt het dichtst bij wat je wilt: **B (eigen melodie + echte opnames)** of **A (AI)**, of allebei
   (AI voor sfeer, B voor thema's)?
2. Klinkt een van de AI-stukken nog synthesizerachtig? Zo ja: welk nummer en waar (seconde)?
3. Bij route B: is de klarinet als "duduk" goed genoeg, of zoeken we een echte duduk-opname (dan misschien een opname
   met een andere licentie, of een muzikant)?
