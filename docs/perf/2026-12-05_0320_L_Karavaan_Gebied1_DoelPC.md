# Prestatiemeting 2026-12-05 — L_Karavaan_Gebied1 · DoelPC

- Kaart: `/Game/Exoworld/Maps/Era1500/L_Karavaan_Gebied1` · profiel **DoelPC** · 1600x900 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 1101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 610.88) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 9.18 | 8.37 | 11.76 | 18.60 | 302.68 |
| GPU | 6.90 | 6.82 | 7.47 | 7.72 | 10.91 |
| Game thread (CPU) | 5.74 | 4.80 | 10.81 | 15.47 | 264.27 |
| Render thread (CPU) | 8.51 | 8.27 | 10.22 | 14.32 | 34.72 |
| RHI thread (CPU) | 2.60 | 2.59 | 3.11 | 3.80 | 5.53 |

- Gemiddelde fps: **109** (1% low: 54 fps)
- Frames boven het budget van 16,7 ms (60 fps): 1.2%
- Begrensd door: **CPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4197 MiB**, mediaan 1396 MiB
