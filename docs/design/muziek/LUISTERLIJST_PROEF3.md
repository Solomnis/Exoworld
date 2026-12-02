# Luisterlijst proef 3 (2026-12-02, laat)

Na V11: je favorieten waren `ace_sft_a_thema_hamani_72` en `ace_turbo_a_thema_hamani_1535`. Bij de rest leek het alsof
"de muzikanten de context vergeten" zodra er te veel instrumenten spelen. Bestanden: `Saved/Muziek/proef3/` (niet in git).
Script: `Tools/Audio/muziek_proef3.py`. Claude kan niet luisteren: de cijfers zijn gemeten, het oordeel is aan jou.

## Wat is er anders dan proef 2
- **Minder instrumenten:** 3-4 per stuk, één hoofdstem (duduk), en "the same theme repeated" in de opdracht. "Busy
  arrangement, many instruments" staat nu op de lijst met wat niet mag.
- **Vaste, eenvoudige opbouw:** 3-4 delen (intro, thema, thema iets voller, einde).
- **Je favorieten zijn het vertrekpunt:**
  - (a) is **echt het favoriete stuk, verlengd.** De eerste 50 s zijn precies je favoriet (gemeten: identiek). Daarna
    maakt het model 60 s nieuw, met de favoriet als context. Totaal 110 s.
  - (b) en (c) gebruiken de favoriet als **referentie-audio**: het model krijgt 3 stukjes van 10 s uit de favoriet mee
    als voorbeeld voor de klank.
- Het taalmodel kiest voorzichtiger (temperatuur 0,7 i.p.v. 0,85), zodat het minder snel halverwege iets nieuws bedenkt.
- Per stuk 2 varianten: een "sft"-versie (op basis van de sft-favoriet) en een "turbo"-versie (op basis van de turbo-favoriet).

## Luister in deze volgorde
| # | Bestand | Wat het is | Waar op letten |
|---|---|---|---|
| 1 | `ace3_sft_a_thema_verlengd_1535.wav` | Je favoriet `ace_sft_..._72`, verlengd tot 110 s | **Rond 50 s begint het nieuwe deel**: hoor je de naad? Blijft het thema hetzelfde, of loopt het weg? Instrumenten: duduk, cellobourdon, santur, zachte strijkers |
| 2 | `ace3_turbo_a_thema_verlengd_1535.wav` | Je favoriet `ace_turbo_..._1535`, verlengd tot 110 s | Hetzelfde: naad bij ~50 s, en blijft het één stuk? |
| 3 | `ace3_sft_b_actie_7.wav` | Actie (132 bpm) met de klank van favoriet 1 | Lijsttrommels en darbuka, een korte cello-ostinato met één vervormde gitaar, de duduk met het thema. Spannend genoeg? Niet te vol? Klinkt het als dezelfde wereld? |
| 4 | `ace3_turbo_b_actie_7.wav` | Actie met de klank van favoriet 2 | Hetzelfde |
| 5 | `ace3_sft_c_nacht_2026.wav` | Rustig nachtstuk met de klank van favoriet 1 | Duduk, santur, cellobourdon, veel ruimte. **Stopt al bij ~46 s** (daarna stilte). Erg laag van klank (zwaartepunt 100 Hz): is de bourdon te zwaar? |
| 6 | `ace3_turbo_c_nacht_2026.wav` | Nachtstuk met de klank van favoriet 2 | Rustiger en lichter dan 5? Stopt bij ~52 s |

## Metingen
| Bestand | Duur s | LUFS | Piek dBFS | Overstuurd | dB per 10 s | Stilte aan het eind |
|---|---|---|---|---|---|---|
| ace3_sft_a_thema_verlengd_1535 | 110 | -15,4 | -1,0 | nee | -26 / -22 / -22 / -17 / -16 / **-16 / -17 / -17 / -14 / -14** / -21 | vanaf 105 s |
| ace3_turbo_a_thema_verlengd_1535 | 110 | -14,4 | -1,0 | nee | -21 / -19 / -20 / -15 / -16 / **-17 / -19 / -15 / -15 / -20** / -27 | vanaf 105 s |
| ace3_sft_b_actie_7 | 60 | -16,5 | -1,0 | nee | -23 / -19 / -19 / -18 / -17 / -23 | vanaf 57,5 s |
| ace3_turbo_b_actie_7 | 60 | -16,6 | -1,0 | nee | -20 / -17 / -19 / -20 / -16 / -20 | vanaf 55 s |
| ace3_sft_c_nacht_2026 | 60 | -13,1 | -1,0 | nee | -18 / -14 / -15 / -14 / -16 / -64 | vanaf 46 s |
| ace3_turbo_c_nacht_2026 | 60 | -15,6 | -1,0 | nee | -16 / -20 / -20 / -17 / -20 / -37 | vanaf 52,5 s |

Vet = het nieuwe deel van de verlengingen. Rond de naad (46-56 s) zakt het volume niet en schiet het niet omhoog
(per seconde -12 tot -20 dB). Het nieuwe deel is even luid als het hoogtepunt van het origineel. Alles is 48 kHz stereo,
piek -1 dBFS en zonder clipping. Opvallend: het nachtstuk (5) is luider dan het actiestuk. Dat moet bij het mixen in het
spel omlaag.

## Wat ACE-Step kan om samenhang vast te houden (gelezen in de code)
| Functie | Wat het doet | Waar | Gebruikt? |
|---|---|---|---|
| **Repaint / verlengen** | Maakt een deel (3-90 s) opnieuw met de rest als context. Met een eindtijd voorbij het einde wordt het stuk **verlengd**; dat kan herhaald worden voor langere stukken. Werkt met turbo en sft | `GenerationParams(task_type="repaint", src_audio, repainting_start/end, chunk_mask_mode="explicit")`; aanvullen met stilte in `core/generation/handler/padding_utils.py`; plakken in `repaint_waveform_splice.py` | Ja, (a) |
| **Referentie-audio** | Klank en stijl van een bestaand stuk (3 x 10 s eruit) als extra conditie bij tekst-naar-muziek | `reference_audio`; `core/generation/handler/io_audio.py: process_reference_audio` | Ja, (b) en (c) |
| **Cover** | Houdt de **opbouw en melodie** van een bron en verandert de klank/stijl; `audio_cover_strength` 0-1 bepaalt hoe streng | `task_type="cover"`, `src_audio`, `audio_cover_strength` (ook `cover_noise_strength`) | Nog niet. Geschikt om **hetzelfde thema** in een andere bezetting te maken (bijv. de favoriet als nachtversie) |
| **Audiocodes vastleggen** | Een stuk omzetten in "semantische codes" (5 per seconde) en die opnieuw als plan gebruiken: dan liggen de structuur en melodie vast | `handler.convert_src_audio_to_codes()` (`core/generation/handler/audio_codes.py`), daarna `GenerationParams(audio_codes=...)` | Nog niet |
| **Melodie kopiëren via het taalmodel** | Volgens de README kan het taalmodel een melodie "kopiëren": 0,6B zwak, 1,7B matig, 4B goed. 4B past niet in 8 GB | README, tabel "LM Models" | 1,7B wordt gebruikt |
| Lego / complete / extract | Een instrumentspoor toevoegen of eruit halen | Alleen het **base**-model (niet gedownload) | Nee |

## Vragen aan jou
1. Hoor je bij de verlengingen (1-2) de naad rond 50 s, en blijft het thema hetzelfde stuk?
2. Klinken de actie- en nachtstukken (3-6) als dezelfde wereld als je favorieten, of weer "verzonnen"?
3. Zal ik als volgende stap de **cover**-functie proberen: je favoriete thema in een actieversie en een nachtversie,
   met dezelfde melodie? Dat houdt het thema het strakst vast.
