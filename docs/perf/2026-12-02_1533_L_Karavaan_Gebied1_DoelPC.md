# Prestatiemeting 2026-12-02 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 2560x1440 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1501 gemeten (eerste 1500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.79 | 10.72 | 11.69 | 12.14 | 13.04 |
| GPU | 9.78 | 9.60 | 10.46 | 10.81 | 11.29 |
| Game thread (CPU) | 3.59 | 3.53 | 4.06 | 4.64 | 5.52 |
| Render thread (CPU) | 10.78 | 10.71 | 11.69 | 12.12 | 13.04 |
| RHI thread (CPU) | 2.06 | 2.01 | 2.41 | 2.75 | 3.83 |

- Gemiddelde fps: **93** (1% low: 82 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4289 MiB**, mediaan 3432 MiB
