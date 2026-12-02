# Prestatiemeting 2026-12-02 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 2560x1440 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1501 gemeten (eerste 1500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 11.65 | 11.61 | 12.60 | 13.16 | 14.39 |
| GPU | 10.49 | 10.50 | 11.28 | 11.75 | 13.01 |
| Game thread (CPU) | 4.74 | 4.74 | 5.53 | 6.01 | 7.24 |
| Render thread (CPU) | 11.65 | 11.60 | 12.59 | 13.15 | 14.38 |
| RHI thread (CPU) | 2.67 | 2.64 | 3.07 | 3.68 | 4.16 |

- Gemiddelde fps: **86** (1% low: 76 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4401 MiB**, mediaan 3529 MiB
