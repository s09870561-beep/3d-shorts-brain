#!/bin/bash
# Sky-bullet v2 (real sky, deep sea, lit night city, s04 orbit): waits for the DNA v2 render (one GPU),
# re-renders the 959 changed frames into render_v2, copies the unchanged rooftop frames, writes render_v2/DONE.txt.
cd "/d/3d shorts/skybullet"; mkdir -p render_v2
while [ ! -f "/d/3d shorts/dna/render_v2/DONE.txt" ]; do sleep 60; done
export SKY_OUT="D:\\3d shorts\\skybullet\\render_v2" SKY_ONLY="D:\\3d shorts\\skybullet\\render_v2_frames.json"
B="/d/blender/blender-5.2.4-windows-x64/blender.exe"
for pass in 1 2 3; do
  for s in $(seq 1 30 1201); do
    e=$((s+29)); [ $e -gt 1201 ] && e=1201
    "$B" -b skybullet.blend -P scripts/render_final.py -- $s $e 48 >> render_v2/render.log 2>&1
  done
  n=$(ls render_v2/f*.png 2>/dev/null | wc -l); echo "pass $pass: $n $(date +%H:%M)" >> render_v2/log2.txt
  [ "$n" -ge 959 ] && break
done
for f in $(seq 1 1201); do p=$(printf "f%04d.png" $f); [ -f render_v2/$p ] || cp render_full/$p render_v2/$p; done
echo "frames=$(ls render_v2/f*.png | wc -l) $(date)" > render_v2/DONE.txt
