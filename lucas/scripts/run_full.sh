#!/bin/bash
# full-res render: 30-frame chunks, a fresh Blender each, up to 3 tries per chunk (resumable: written frames are skipped)
cd "/d/3d shorts/lucas"
mkdir -p render_full
B="/d/blender/blender-5.2.4-windows-x64/blender.exe"
for s in $(seq 1 30 1062); do
  e=$((s+29)); [ $e -gt 1062 ] && e=1062
  for t in 1 2 3; do
    "$B" -b lucas.blend -P scripts/render_final.py -- $s $e 48 >> render_full/render.log 2>&1
    n=0; for f in $(seq $s $e); do [ -f render_full/f$(printf %04d $f).png ] && n=$((n+1)); done
    [ $n -eq $((e-s+1)) ] && break
    echo "RETRY $s-$e try $t ($n done)" >> render_full/render.log
  done
done
echo ALLDONE >> render_full/render.log; date > render_full/DONE.txt
