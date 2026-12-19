#!/bin/bash
# chunks of 120 frames, one Blender process each (resumable)
cd "/d/3d shorts/dna"
B="/d/blender/blender-5.2.4-windows-x64/blender.exe"
for s in $(seq 1 120 1129); do
  e=$((s+119)); [ $e -gt 1129 ] && e=1129
  "$B" -b dna.blend -P scripts/render_preview.py -- $s $e "D:/3d shorts/dna/previews/pv1" >> previews/pv1.log 2>&1
done
echo ALLDONE >> previews/pv1.log
