#!/bin/bash
# usage: still_run.sh <outdir> <pct> <spp> <state[:pose]>...   one fresh background Blender per still, peak VRAM sampled
B=/d/blender/blender-5.2.4-windows-x64/blender.exe
OUT=$1; PCT=$2; SPP=$3; shift 3; mkdir -p "$OUT"
for job in "$@"; do
  IFS=: read st pose name <<< "$job"; pose=${pose:--}; name=${name:-$st}
  ( while true; do nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1; sleep 0.5; done ) > "$OUT/$name.vram" &
  MON=$!; s0=$(date +%s)
  "$B" -b "D:/3d shorts/dam/dam.blend" --python dm_still.py -- $st "$OUT/$name.png" $PCT $SPP $pose > "$OUT/$name.log" 2>&1
  rc=$?; s1=$(date +%s); kill $MON 2>/dev/null
  echo "[$name] exit=$rc wall=$((s1-s0))s vram_peak=$(sort -n "$OUT/$name.vram" | tail -1)MiB $(grep -E '^STILL' "$OUT/$name.log" | sed 's/.*render_s/render_s/') $(grep -ciE 'out of memory|EXCEPTION_ACCESS|Error:' "$OUT/$name.log") errs"
done
