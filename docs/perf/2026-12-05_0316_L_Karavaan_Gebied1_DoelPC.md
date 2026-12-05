# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 17.07 | 16.70 | 18.61 | 20.53 | 433.49 |
| GPU | 15.40 | 15.40 | 16.86 | 17.83 | 19.85 |
| Game thread (CPU) | 5.14 | 4.86 | 6.85 | 8.58 | 19.06 |
| Render thread (CPU) | 17.06 | 16.70 | 18.58 | 20.17 | 428.15 |
| RHI thread (CPU) | 3.23 | 2.96 | 3.80 | 4.36 | 413.67 |

- Gemiddelde fps: **59** (1% low: 49 fps)
- Frames boven het budget van 16,7 ms (60 fps): 52.4%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4722 MiB**, mediaan 4323 MiB
