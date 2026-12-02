# Prestatiemeting 2026-12-02 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 2560x1440 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1501 gemeten (eerste 1500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 9.51 | 9.48 | 10.47 | 10.94 | 12.31 |
| GPU | 8.55 | 8.56 | 9.13 | 9.44 | 10.12 |
| Game thread (CPU) | 3.26 | 3.19 | 3.75 | 4.23 | 4.84 |
| Render thread (CPU) | 9.50 | 9.47 | 10.45 | 10.93 | 12.25 |
| RHI thread (CPU) | 2.05 | 2.01 | 2.41 | 2.62 | 3.41 |

- Gemiddelde fps: **105** (1% low: 91 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **3508 MiB**, mediaan 2670 MiB
