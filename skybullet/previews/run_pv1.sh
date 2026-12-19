#!/bin/bash
# chunks of 150 frames, a fresh Blender process each (resumable: existing frames are skipped)
cd "/d/3d shorts/skybullet"
B="/d/blender/blender-5.2.4-windows-x64/blender.exe"
for s in $(seq 1 150 1201); do
  e=$((s+149)); [ $e -gt 1201 ] && e=1201
  "$B" -b skybullet.blend -P scripts/render_preview.py -s $s -e $e -a -- "D:/3d shorts/skybullet/previews/pv1" >> previews/pv1.log 2>&1
done
echo ALLDONE >> previews/pv1.log
