# Evidence summary: snowsniper
Video: `snowsniper/previews/SNOWSNIPER_preview_v2.mp4` | 540x960 | 30.000 fps | 1053 frames | 35.10 s | video h264 | audio aac

| Measure | Value | House target |
|---|---|---|
| Mean luma (0-255) | 125.2 (min 12.0 f868, max 253.0 f653) | 65-73 (Rec.709 0-255, youmadeit3d ref 72.6); bright-world reels may sit higher; never a dark void |
| Frames with >1 % crushed blacks (<8) | 170 | < 1 % crushed per frame |
| Frames with >3 % clipped whites | 28 | flashes only |
| Mean saturation | 0.202 | phone-readable, 60-30-10 |
| Frames with visible change (motion > 1) | 82.9 % | 80-94 % moving |
| Exact/near repeats of the previous frame | 32 | 0 inside a moving shot (frozen render) |
| Loop seam mean abs diff (last vs first, 0-255) | 1.22 | < 3 = seamless |
| Integrated loudness | -14.8 LUFS | -14 to -15.5 |
| LRA | 1.6 LU | < 2-5 |
| True peak | -2.6 dBFS | <= -1.0 |
| Silences < -45 dB (0.25 s+) | 0 | 0 (no dead air) |

Repeat frames: [33, 35, 223, 225, 227, 229, 231, 367, 369, 371, 385, 387, 389, 391, 393, 523, 525, 527, 529, 531, 533, 645, 647, 649, 651, 681, 683, 685, 687, 689, 785, 787]
Crushed frames: [85, 86, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 125, 126, 127, 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 197, 198, 199, 200, 201, 202, 203, 204, 205, 206, 207, 208, 209, 210, 211, 212, 213, 214, 292, 293, 294, 295, 296, 297, 298, 299, 300, 301, 302, 303, 304, 305, 306, 307, 308, 309, 310, 311, 312, 313, 314, 315, 316]
Clipped frames: [431, 432, 433, 434, 435, 436, 437, 438, 439, 440, 441, 442, 443, 444, 448, 653, 654, 833, 834, 876, 877, 878, 879, 880, 881, 882, 883, 884]

Files: hook_f001-090.jpg (every frame of the first 3 s), sheet_NN.jpg (every 6th frame), safe_NN.jpg (red = 15 % / 75 % safe lines, yellow = middle 60 % width, blue = caption line 52 %), loop_pair.jpg (last | first), stats_strip.png, frames.csv, audio.json.
