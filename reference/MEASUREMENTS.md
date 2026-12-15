# Measurements — @youmadeit3d shorts

Source: 1080×1920, 60 fps, analysed at 30 fps (2,113 frames each).
Scripts: `_temp/measure_ref.py`, `_temp/bins_sync.py`. Raw data per video: `<id>/measure/` (per_frame.csv, per_second.csv, moves.csv, cuts.csv, palette.csv, summary.json).

Units:
- Motion comes from a similarity transform fitted to tracked features between frames, with the caption band masked out.
- **Pan** is image translation (pan or truck), in % of frame width per second. **Tilt** is in % of frame height per second.
- **Scale** is the image-scale rate in % per second, which comes from a push-in or pull-out (dolly or zoom).
- **Rot** is image rotation in degrees per second, from a roll or an orbit.
- A frame counts as "moving" if pan or tilt is ≥4%/s, scale ≥2%/s, or rot ≥1.5°/s.
- Luma is Rec.709, 0–255.

| | Cu Chi (7J2V-np5Bks) | Cave (0qy8Q1-CGaA) |
|---|---|---|
| Duration | 70.43 s | 70.43 s |
| **Hard cuts** | **0** | **0** |
| Exposure flashes (explosions) | 2 (0.733 s, 11.233 s; luma −16.5, −42.4 in 1 frame) | 0 |
| In-camera transitions | 36.667 s smoke fills frame (+23 luma); 38.100 s dip-to-dark (−24 luma); 38.800–38.867 s 2-frame whip out of ground (+24, +37 luma) | 0 |
| Longest continuous shot | 70.43 s | 70.43 s |

## Camera

| | Cu Chi | Cave |
|---|---|---|
| Frames moving | 80.5% | 94.4% |
| Move segments | 38 | 35 |
| Moves per 10 s | 5.4 | 5.0 |
| Move duration mean / median | 1.49 s / 0.90 s | 1.92 s / 1.27 s |
| Holds (static runs) | 12, longest 2.17 s | 5, longest 1.5 s |
| Mean abs pan | 16.6 %W/s | 17.7 %W/s |
| Mean abs tilt | 6.4 %H/s | 2.3 %H/s |
| Mean abs scale | 24.1 %/s | 17.6 %/s |
| Mean abs rot | 2.96 °/s | 5.23 °/s |
| Push-in: count / total time | 9 / 16.5 s | 11 / 39.8 s |
| Pull-out: count / total time | 13 / 27.6 s | 6 / 9.8 s |
| Pan/truck: count / total time | 9 / 7.1 s | 5 / 5.9 s |
| Tilt: count / total time | 2 / 1.2 s | 0 |
| Rotation: count / total time | 5 / 4.3 s | 13 / 11.9 s |
| Fastest moves | push-in 294.9 %/s peak (33.7–38.7 s tunnel fly-through); pan 177.5 %W/s (24.0 s) | pan 161.5 %W/s (2.1–3.4 s through wall); push-in 157.2 %/s (34.8–38.6 s drain glide); pull-out 149.3 %/s (64.8–67.1 s) |
| Longest single move | pull-out 11.5 s (45.3–56.8 s), mean 15.8 %/s | push-in 9.27 s (3.4–12.6 s), mean 9.2 %/s |
| Move starts within 0.3 s of a clause start | 21% (median offset 0.49 s) | 23% (median offset 0.69 s) |

The full move-by-move timelines are in `<id>/measure/moves.csv`.

## Colour (whole video)

| | Cu Chi | Cave |
|---|---|---|
| Mean RGB | 98 / 67 / 50 (#624332) | 82 / 63 / 46 (#523F2E) |
| Luma mean | 72.6 | 65.7 |
| Luma p05 / p50 / p95 | 38.5 / 69.0 / 117.3 | 17.1 / 59.3 / 136.1 |
| Luma std (in-frame contrast) | 26.0 | 41.0 |
| Pixels < 64 (shadows) | 40.1% | 63.2% |
| Pixels > 192 (highlights) | 0.5% | 3.1% |
| Crushed < 8 / clipped > 250 | 0.48% / 0.11% | 1.83% / 0.14% |
| Saturation (HSV mean) | 50.9% | 46.1% |
| Correlated colour temp. (median) | 3,148 K | 3,877 K |
| R − B | +47.2 | +36.0 |
| Centre − edge luma | +0.5 | +26.8 |
| Luma range over time (frame means) | 24.9 – 148.5 | 23.8 – 135.8 |

### Palette (k-means, 10 clusters, % of all pixels)

**Cu Chi:**

| Hex | % | Hue° | Sat% | Val% |
|---|---|---|---|---|
| #6F3A25 | 27.4 | 18 | 67 | 44 |
| #7E4A33 | 13.1 | 18 | 60 | 49 |
| #582A19 | 12.2 | 16 | 72 | 35 |
| #2A1A12 | 11.4 | 20 | 57 | 16 |
| #353529 | 11.1 | 60 | 23 | 21 |
| #544F3C | 8.5 | 48 | 29 | 33 |
| #877450 | 6.5 | 40 | 41 | 53 |
| #919597 | 4.9 | 200 | 4 | 59 |
| #5E6569 | 3.9 | 202 | 11 | 41 |
| #D0C5B8 | 1.1 | 32 | 11 | 82 |

**Cave:**

| Hex | % | Hue° | Sat% | Val% |
|---|---|---|---|---|
| #291F16 | 30.9 | 28 | 46 | 16 |
| #170F0A | 18.3 | 24 | 56 | 9 |
| #38322D | 11.8 | 28 | 20 | 22 |
| #635547 | 7.7 | 30 | 28 | 39 |
| #B47C48 | 6.7 | 28 | 60 | 71 |
| #925B1D | 5.7 | 32 | 80 | 57 |
| #C8A382 | 5.6 | 28 | 35 | 78 |
| #7F746A | 5.4 | 28 | 16 | 50 |
| #60370C | 5.1 | 30 | 87 | 38 |
| #EDD7C4 | 2.9 | 28 | 17 | 93 |

### 5-second bins — Cu Chi

| s | Mean | Luma | Std | p05 | p95 | Sat% | CCT K | R−B | Ctr−edge |
|---|---|---|---|---|---|---|---|---|---|
| 0–5 | #694C36 | 81.4 | 28.5 | 44.5 | 135.5 | 46.5 | 3269 | 50.8 | 3.0 |
| 5–10 | #6D5035 | 84.7 | 26.6 | 44.4 | 129.8 | 50.2 | 3261 | 55.1 | −5.1 |
| 10–15 | #674836 | 77.8 | 27.3 | 39.3 | 126.1 | 46.2 | 3437 | 49.2 | 4.9 |
| 15–20 | #694630 | 76.1 | 23.5 | 40.7 | 112.7 | 53.1 | 2883 | 57.8 | −0.1 |
| 20–25 | #3B251B | 41.3 | 19.4 | 13.8 | 70.8 | 53.5 | 3544 | 31.8 | 4.8 |
| 25–30 | #66402D | 71.2 | 25.6 | 35.3 | 113.9 | 55.1 | 2966 | 56.7 | −3.9 |
| 30–35 | #685344 | 87.1 | 29.4 | 47.6 | 138.4 | 45.9 | 4624 | 36.0 | 8.4 |
| 35–40 | #56403A | 69.0 | 17.5 | 45.7 | 91.5 | 44.4 | 3447 | 28.2 | 1.9 |
| 40–45 | #634939 | 78.0 | 27.3 | 42.4 | 130.4 | 45.0 | 3218 | 41.6 | 7.2 |
| 45–50 | #623729 | 64.1 | 19.1 | 36.9 | 94.8 | 58.3 | 2441 | 57.6 | −6.6 |
| 50–55 | #643C2C | 68.2 | 24.9 | 37.9 | 109.6 | 57.3 | 2559 | 56.7 | −1.7 |
| 55–60 | #674F41 | 83.5 | 40.2 | 40.5 | 160.2 | 48.0 | 4068 | 37.4 | −6.0 |
| 60–65 | #5D3726 | 62.6 | 24.7 | 33.9 | 98.6 | 58.8 | 2689 | 55.0 | −3.1 |
| 65–70 | #5E422F | 71.2 | 29.4 | 35.7 | 128.2 | 50.1 | 3453 | 47.1 | 3.3 |

### 5-second bins — Cave

| s | Mean | Luma | Std | p05 | p95 | Sat% | CCT K | R−B | Ctr−edge |
|---|---|---|---|---|---|---|---|---|---|
| 0–5 | #3E342B | 53.9 | 29.8 | 17.6 | 93.4 | 39.4 | 4522 | 18.6 | 1.2 |
| 5–10 | #3B2C1E | 46.8 | 30.5 | 18.2 | 100.9 | 45.5 | 4131 | 29.1 | 24.0 |
| 10–15 | #5F4B39 | 78.7 | 51.6 | 27.1 | 172.0 | 41.6 | 4025 | 38.2 | 48.9 |
| 15–20 | #56493C | 75.2 | 44.1 | 14.7 | 137.1 | 37.3 | 4433 | 26.1 | 29.3 |
| 20–25 | #5B4D3F | 79.2 | 37.3 | 21.0 | 138.3 | 34.4 | 4576 | 28.6 | 19.2 |
| 25–30 | #7D644E | 104.0 | 65.6 | 27.7 | 211.5 | 39.9 | 3995 | 46.3 | 74.4 |
| 30–35 | #513C28 | 63.4 | 26.5 | 22.0 | 103.4 | 53.4 | 3698 | 41.6 | 5.9 |
| 35–40 | #5D4832 | 75.1 | 45.5 | 20.2 | 157.9 | 49.0 | 3591 | 43.0 | 15.7 |
| 40–45 | #42301E | 51.3 | 30.3 | 18.7 | 107.3 | 54.3 | 3767 | 35.7 | 20.1 |
| 45–50 | #483726 | 57.9 | 40.1 | 11.9 | 137.4 | 46.1 | 3784 | 33.9 | 15.4 |
| 50–55 | #44372C | 57.4 | 38.0 | 9.0 | 125.2 | 33.4 | 5100 | 24.2 | 16.5 |
| 55–60 | #63452A | 73.9 | 58.7 | 12.9 | 186.3 | 51.9 | 3052 | 56.5 | 72.3 |
| 60–65 | #654223 | 71.8 | 48.7 | 11.3 | 162.7 | 71.1 | 2297 | 65.5 | 18.9 |
| 65–70 | #2A2017 | 34.2 | 29.9 | 7.4 | 79.3 | 48.2 | 4861 | 19.6 | 14.5 |

## Narration timing (Whisper word timestamps)

| | Cu Chi | Cave |
|---|---|---|
| Words | 278 | 268 |
| Speech span | 0.00–68.86 s | 0.00–68.86 s |
| Words per second | 4.04 | 3.89 |
| Word duration mean / median | 0.226 / 0.220 s | 0.231 / 0.240 s |
| Inter-word gap mean / max | 0.022 / 0.40 s | 0.026 / 0.50 s |
| Gaps > 0.25 s | 7 | 11 |
| Clauses / mean clause length | 33 / 2.09 s | 29 / 2.37 s |
| Tail after last word | 1.57 s | 1.57 s |
| Integrated loudness / loudness range | −15.6 LUFS / 1.9 LU | −15.3 LUFS / 1.6 LU |
| Sections below −40 dB (>0.15 s) | 0 | 1 |
