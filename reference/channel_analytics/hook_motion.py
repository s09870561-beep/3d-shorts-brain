"""First-3-seconds hook check: picture motion per second vs our hits.

usage: python reference/channel_analytics/hook_motion.py <video.mp4> [more.mp4 ...]
Mean absolute frame difference on a 54x96 grey proxy (0-255 scale).
Measured 2026-12-21 on our posted reels (first 2 s average):
  HITS   stitches 3.3 (80.1 % stayed), splinter 5.7 (81.2), sniper 7.5 (84.5)
  FLOPS  bee 10.0 (73.5), lucas 16.7 (76.0), ingrown 17.6 (74.5), vest 17.7 (78.6), freefall 19.3 (69.0)
Rule: keep the 0-2 s average under ~8. One object does one clear thing; the camera stays calm.
Low motion alone is not enough (skin tag 3.0 -> 65 %: mild danger, tiny object).
"""
import sys, subprocess, numpy as np
W, H = 54, 96
for f in sys.argv[1:]:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-t', '3', '-i', f, '-vf', f'scale={W}:{H},format=gray',
                          '-f', 'rawvideo', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(float)
    d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    s = [d[i*30:(i+1)*30].mean() for i in range(3)]
    first2 = d[:60].mean()
    verdict = 'OK (hit range)' if first2 <= 8 else ('BORDERLINE' if first2 <= 11 else 'TOO BUSY (flop range)')
    print(f"{f}\n  0-1s {s[0]:5.1f} | 1-2s {s[1]:5.1f} | 2-3s {s[2]:5.1f} | first 2 s avg {first2:5.1f} -> {verdict}")
