#!/bin/bash
# half-res preview: 100-frame chunks, fresh Blender each (resumable: placeholders/existing frames skipped)
cd "/d/3d shorts/vest"
B="/d/blender/blender-5.2.4-windows-x64/blender.exe"
for s in $(seq 1 100 1066); do
  e=$((s+99)); [ $e -gt 1066 ] && e=1066
  "$B" -b vest.blend -P scripts/render_preview.py -s $s -e $e -a -- "D:\\3d shorts\\vest\\previews\\pv1" >> previews/pv1.log 2>&1
done
echo ALLDONE >> previews/pv1.log
