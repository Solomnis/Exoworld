# Prestatiemeting 2026-11-06 — L_Proving_Flat · DoelPC

- Kaart: `/Game/Exoworld/Maps/Debug/L_Proving_Flat` · profiel **DoelPC** · 2560x1440 volledig scherm · VSync uit
- Build: editor-build met `-game` (Development, niet gecookt) — een gecookte build is meestal iets sneller
- Frames: 2101 gemeten (eerste 900 overgeslagen als warm-up)
- Hardware: NVIDIA GeForce RTX 2070 SUPER (driver 596.49) · Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz

| ms | gemiddeld | mediaan | p95 | p99 | max |
|---|---:|---:|---:|---:|---:|
| Frame | 19.07 | 18.99 | 20.32 | 21.04 | 75.15 |
| GPU | 17.41 | 17.25 | 18.58 | 18.81 | 19.05 |
| Game thread (CPU) | 5.03 | 4.88 | 5.85 | 7.08 | 47.90 |
| Render thread (CPU) | 0.17 | 0.00 | 0.00 | 0.00 | 53.73 |
| RHI thread (CPU) | 0.26 | 0.22 | 0.38 | 0.49 | 2.80 |

- Gemiddelde fps: **52** (1% low: 48 fps)
- Frames boven het budget van 16,7 ms (60 fps): 99.7%
- Begrensd door: **GPU** (op basis van mediaan GPU-tijd t.o.v. frametijd)
- VRAM (hele GPU, nvidia-smi): piek **4868 MiB**, mediaan 4273 MiB
