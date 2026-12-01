# Prestatiemeting 2026-12-01 — L_Test_Kerk_Hol · DoelPC

- Kaart: `/Game/Exoworld/Maps/Debug/L_Test_Kerk_Hol` · profiel **DoelPC** · 2560x1440 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2001 gemeten (eerste 2500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 13.33 | 13.13 | 14.54 | 15.06 | 58.04 |
| GPU | 12.08 | 11.93 | 13.05 | 13.39 | 13.68 |
| Game thread (CPU) | 4.11 | 4.02 | 4.96 | 6.12 | 57.44 |
| Render thread (CPU) | 13.29 | 13.24 | 14.84 | 16.03 | 22.68 |
| RHI thread (CPU) | 2.70 | 2.72 | 3.33 | 3.61 | 4.19 |

- Gemiddelde fps: **75** (1% low: 66 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.1%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **5172 MiB**, mediaan 4347 MiB
