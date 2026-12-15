#!/bin/bash
# usage: BENCH_STATE=payoff BENCH_OPT=... bench.sh <tag>  -> frames 1-2 full res in ONE process, peak VRAM sampled
TAG=${1:-run}; LOG="D:/3d shorts/_temp/dam_build/logs/bench_$TAG"; mkdir -p "D:/3d shorts/_temp/dam_build/bench"
( while true; do nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1; sleep 0.5; done ) > "$LOG.vram" &
MON=$!; s0=$(date +%s)
/d/blender/blender-5.2.4-windows-x64/blender.exe -b --factory-startup "D:/3d shorts/dam/dam.blend" --python bench_prep.py -s 1 -e 2 -a > "$LOG.log" 2>&1
rc=$?; s1=$(date +%s); kill $MON 2>/dev/null
echo "[$TAG] exit=$rc wall_s=$((s1 - s0)) vram_peak_MiB=$(sort -n "$LOG.vram" | tail -1)"
grep -E "BENCH|Error" "$LOG.log" | tail -4
