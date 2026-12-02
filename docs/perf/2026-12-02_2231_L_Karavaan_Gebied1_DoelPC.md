# Prestatiemeting 2026-12-02 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 901 gemeten (eerste 600 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.52 | 10.15 | 14.45 | 17.19 | 23.48 |
| GPU | 7.15 | 6.98 | 7.94 | 8.29 | 8.74 |
| Game thread (CPU) | 5.36 | 5.06 | 7.55 | 9.36 | 17.61 |
| Render thread (CPU) | 10.51 | 10.14 | 14.15 | 17.06 | 23.01 |
| RHI thread (CPU) | 2.80 | 2.74 | 3.63 | 4.19 | 7.03 |

- Gemiddelde fps: **95** (1% low: 58 fps)
- Frames boven het budget van 16,7 ms (60 fps): 1.8%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4541 MiB**, mediaan 1593 MiB
