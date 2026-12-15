#!/bin/bash
# Gate-6 protection: f1830 + f1831 at locked 1080x1920 / 24 spp in ONE headless Blender process, peak VRAM sampled.
TAG=${1:-run}; LOG="D:/3d shorts/_temp/cave_build/g2logs/bench_$TAG"
mkdir -p "D:/3d shorts/_temp/bench"
( while true; do nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1; sleep 0.5; done ) > "$LOG.vram" &
MON=$!
s0=$(date +%s)
/d/blender/blender-5.2.4-windows-x64/blender.exe -b --factory-startup "D:/3d shorts/cave/cave.blend" --python bench_prep.py -s ${BS:-1830} -e ${BE:-1831} -a > "$LOG.log" 2>&1
rc=$?; s1=$(date +%s); kill $MON 2>/dev/null
echo "exit=$rc process_wall_s=$((s1 - s0)) vram_peak_MiB=$(sort -n "$LOG.vram" | tail -1) of 4096"
grep -E "BENCH|Time:|Saved:|EXCEPTION|Error" "$LOG.log" | grep -v "^$" | tail -12
