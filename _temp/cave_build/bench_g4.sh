#!/bin/bash
# Gate-4 re-verify on the ANIMATED cave.blend at locked production settings: f1830->f1831 and f1165->f1166,
# each pair in ONE headless Blender process (frame 1 = compile/warm-up, frame 2 = pure per-frame), peak VRAM sampled.
L="D:/3d shorts/_temp/cave_build/g2logs"; mkdir -p "D:/3d shorts/_temp/bench"
for pair in ${BENCH_PAIRS:-"1830_1831 1165_1166"}; do pair=${pair/_/ }
  set -- $pair; TAG="g4_$1"
  ( while true; do nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1; sleep 0.5; done ) > "$L/bench_$TAG.vram" &
  MON=$!
  /d/blender/blender-5.2.4-windows-x64/blender.exe -b "D:/3d shorts/cave/cave.blend" --python "D:/3d shorts/_temp/cave_build/bench_anim.py" -s $1 -e $2 -a > "$L/bench_$TAG.log" 2>&1
  rc=$?; kill $MON 2>/dev/null
  echo "PAIR f$1->f$2 exit=$rc vram_peak_MiB=$(sort -n "$L/bench_$TAG.vram" | tail -1) of 4096"
  grep -E "^BENCH" "$L/bench_$TAG.log"
done
