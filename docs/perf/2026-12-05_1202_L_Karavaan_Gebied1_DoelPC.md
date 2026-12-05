# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2501 gemeten (eerste 3500 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 10.07 | 9.98 | 11.02 | 11.57 | 104.03 |
| GPU | 8.14 | 8.14 | 8.33 | 9.19 | 10.05 |
| Game thread (CPU) | 5.91 | 5.76 | 7.08 | 8.22 | 103.56 |
| Render thread (CPU) | 10.02 | 9.96 | 11.01 | 11.55 | 12.43 |
| RHI thread (CPU) | 2.99 | 2.96 | 3.42 | 3.59 | 4.00 |

- Gemiddelde fps: **99** (1% low: 86 fps)
- Frames boven het budget van 16,7 ms (60 fps): 0.1%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4294 MiB**, mediaan 4139 MiB
