#!/bin/bash
# DNA v2: waits for the Lucas full render (one GPU), then re-renders the lawn + space frames into render_v2,
# copies the unchanged cell/vessel frames from render_full, writes render_v2/DONE.txt.
cd "/d/3d shorts/dna"; mkdir -p render_v2
while [ ! -f "/d/3d shorts/lucas/render_full/DONE.txt" ]; do sleep 60; done
B="/d/blender/blender-5.2.4-windows-x64/blender.exe"
for pass in 1 2 3 4; do
  for s in $(seq 1 40 1129); do
    e=$((s+39)); [ $e -gt 1129 ] && e=1129
    "$B" -b dna.blend -P scripts/render_v2.py -- $s $e 64 >> render_v2/blender.log 2>&1
  done
  n=$(ls render_v2/f*.png 2>/dev/null | wc -l); echo "pass $pass: $n $(date +%H:%M)" >> render_v2/log.txt
  [ "$n" -ge 865 ] && break
done
for f in $(seq 1 1129); do p=$(printf "f%04d.png" $f); [ -f render_v2/$p ] || cp render_full/$p render_v2/$p; done
echo "frames=$(ls render_v2/f*.png | wc -l) $(date)" > render_v2/DONE.txt
