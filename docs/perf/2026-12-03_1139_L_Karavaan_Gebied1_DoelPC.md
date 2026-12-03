# Prestatiemeting 2026-12-03 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 9.88 | 9.26 | 12.14 | 16.44 | 609.58 |
| GPU | 7.41 | 7.28 | 8.09 | 8.45 | 10.80 |
| Game thread (CPU) | 5.42 | 5.06 | 6.88 | 11.95 | 33.33 |
| Render thread (CPU) | 9.77 | 9.23 | 11.78 | 15.38 | 609.40 |
| RHI thread (CPU) | 2.90 | 2.57 | 3.26 | 3.79 | 598.43 |

- Gemiddelde fps: **101** (1% low: 61 fps)
- Frames boven het budget van 16,7 ms (60 fps): 1.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4514 MiB**, mediaan 3464 MiB
