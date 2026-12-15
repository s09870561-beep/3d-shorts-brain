#!/bin/bash
# Full-res 1080x1920 / 24 spp stress render of the payoff, with nvidia-smi peak-VRAM sampling and luma stats.
OUT="D:/3d shorts/cave/previews/gate2_v2/vram_test_1080p.png"; LOG="D:/3d shorts/_temp/cave_build/g2logs/vram_test"
mkdir -p "D:/3d shorts/cave/previews/gate2_v2" "D:/3d shorts/_temp/cave_build/g2logs"; rm -f "$OUT"
base=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
( while true; do nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1; sleep 0.5; done ) > "$LOG.vram" &
MON=$!
t0=$(date +%s.%N)
/d/blender/blender-5.2.4-windows-x64/blender.exe -b --factory-startup "D:/3d shorts/cave/cave.blend" --python cv_still.py -- cozy_payoff 1830 "$OUT" 100 24 > "$LOG.log" 2>&1
rc=$?; t1=$(date +%s.%N); kill $MON 2>/dev/null
peak=$(sort -n "$LOG.vram" | tail -1)
echo "exit=$rc wall_s=$(echo "$t1 - $t0" | bc) vram_baseline_MiB=$base vram_peak_MiB=$peak of 4096 | file: $( [ -f "$OUT" ] && echo written || echo MISSING )"
grep -E "Time:|Rendered|Saved:" "$LOG.log" | tail -2
[ -f "$OUT" ] && python - "$OUT" <<'PY'
import sys, numpy as np, subprocess
raw = subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
a = np.frombuffer(raw, np.uint8).reshape(1920, 1080, 3).astype(np.float32)
Y = 0.2126*a[...,0] + 0.7152*a[...,1] + 0.0722*a[...,2]
print(f"size 1080x1920 | luma mean {Y.mean():.1f} median {np.median(Y):.1f} p5 {np.percentile(Y,5):.1f} p95 {np.percentile(Y,95):.1f} /255 | "
      f"crushed (Y<=4) {100*(Y<=4).mean():.2f}% | clipped (any ch>=254) {100*(a.max(2)>=254).mean():.3f}% | "
      f"safe-zone box luma {Y[346:1421,130:799].mean():.1f}")
PY
