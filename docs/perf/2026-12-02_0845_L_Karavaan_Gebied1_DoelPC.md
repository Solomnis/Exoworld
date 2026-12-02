# Prestatiemeting 2026-12-02 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 2560x1440 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1501 gemeten (eerste 1500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 8.95 | 8.97 | 9.74 | 10.13 | 10.98 |
| GPU | 8.01 | 8.16 | 8.39 | 8.73 | 8.96 |
| Game thread (CPU) | 3.14 | 3.08 | 3.57 | 3.96 | 4.45 |
| Render thread (CPU) | 8.94 | 8.96 | 9.72 | 10.09 | 10.97 |
| RHI thread (CPU) | 1.95 | 1.91 | 2.23 | 2.42 | 2.92 |

- Gemiddelde fps: **112** (1% low: 99 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.0%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **3308 MiB**, mediaan 2473 MiB
