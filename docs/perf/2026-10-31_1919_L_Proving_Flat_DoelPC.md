# Prestatiemeting 2026-10-31 — L_Proving_Flat · DoelPC

- Kaart: `/Game/Exoworld/Maps/Debug/L_Proving_Flat` · profiel **DoelPC** · 2560x1440 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 596.49) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 15.35 | 15.11 | 17.82 | 20.24 | 25.09 |
| GPU | 13.77 | 13.67 | 15.54 | 16.69 | 17.34 |
| Game thread (CPU) | 3.89 | 3.67 | 5.41 | 6.86 | 16.28 |
| Render thread (CPU) | 15.34 | 15.10 | 17.79 | 20.24 | 25.26 |
| RHI thread (CPU) | 2.53 | 2.43 | 3.24 | 4.14 | 12.57 |

- Gemiddelde fps: **65** (1% low: 49 fps)
- Frames boven het budget van 16,7 ms (60 fps): 14.9%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4928 MiB**, mediaan 2410 MiB

## Conclusie (mijlpaal M1, vergeleken met M0 van 2026-10-30)
| | M0 | M1 | verschil |
|---|---:|---:|---:|
| Frame (gem.) | 14,09 ms | 15,35 ms | +1,26 |
| GPU (gem.) | 12,95 ms | 13,77 ms | +0,82 |
| Game thread (gem.) | 2,56 ms | 3,89 ms | +1,33 |
| fps (gem. / 1% low) | 71 / 59 | 65 / 49 | |
| Frames > 16,7 ms | 1,3% | 14,9% | |
| Actors op de kaart | 37 | 71 | +34 |

- Nog steeds boven 60 fps gemiddeld op 1440p, en nog steeds **GPU-begrensd**, maar de speelruimte is gekrompen
  van ~3,7 naar ~2,9 ms GPU.
- Waar het vandaan komt (gemiddelden uit de CSV): de kaart heeft twee keer zoveel actors (testopstellingen van
  fase 1: ladder, bank, klimmuur, kisten, oefenpoppen) -> meer geometrie en schaduwen (GPU +0,8 ms). Op de CPU:
  animatie 0,16 -> 0,55 ms (Motion Matching + eigen lichaamslaag), actors ticken 0,40 -> 0,70 ms (EWCharacter,
  EWClimbComponent, EWCameraRigComponent), wachten op physics +0,3 ms. Game thread 3,9 ms is nog ruim binnen budget.
- Aandachtspunt: de p95/p99 van de frametijd (17,8 / 20,2 ms) ligt hoger dan die van de GPU (15,5 / 16,7 ms),
  dus een deel van de pieken komt niet alleen van de GPU (pacing/streaming). Eén meting; bij M2 opnieuw meten en
  bij pieken met Unreal Insights uitzoeken (fase 10). De VRAM-mediaan (2,4 GB) is lager dan bij M0 omdat
  nvidia-smi ook de opstarttijd meetelt; de piek (4,9 GB voor de hele GPU) is de bruikbare waarde.
- Voor M2 (een dorp met echte content) betekent dit: per feature het GPU-budget bewaken; eerste winst blijft
  DLSS i.p.v. TSR, volumetrische wolken en Lumen-instellingen per profiel.
