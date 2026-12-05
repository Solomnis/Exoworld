# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 12.63 | 11.39 | 13.69 | 29.05 | 615.63 |
| GPU | 8.32 | 8.43 | 8.76 | 9.23 | 9.78 |
| Game thread (CPU) | 8.78 | 7.48 | 12.60 | 17.94 | 583.06 |
| Render thread (CPU) | 4.09 | 0.00 | 12.42 | 15.72 | 33.64 |
| RHI thread (CPU) | 1.28 | 0.18 | 3.33 | 4.11 | 5.72 |

- Gemiddelde fps: **79** (1% low: 34 fps)
- Frames boven het budget van 16,7 ms (60 fps): 2.3%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4349 MiB**, mediaan 1544 MiB
