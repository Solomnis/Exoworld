# Prestatiemeting 2026-12-02 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 2560x1440 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1500 gemeten (eerste 1500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 11.77 | 11.73 | 12.72 | 13.20 | 13.93 |
| GPU | 10.70 | 10.60 | 11.37 | 11.74 | 12.20 |
| Game thread (CPU) | 3.59 | 3.55 | 4.03 | 4.36 | 5.51 |
| Render thread (CPU) | 11.76 | 11.72 | 12.70 | 13.16 | 13.85 |
| RHI thread (CPU) | 2.17 | 2.13 | 2.53 | 2.75 | 3.38 |

- Gemiddelde fps: **85** (1% low: 76 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4283 MiB**, mediaan 3632 MiB
