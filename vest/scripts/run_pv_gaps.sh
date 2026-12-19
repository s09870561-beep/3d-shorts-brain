#!/bin/bash
# re-render missing preview frames: ranges given as A-B args, 2 tries each (written frames are skipped)
cd "/d/3d shorts/vest"
B="/d/blender/blender-5.2.4-windows-x64/blender.exe"
for r in "$@"; do
  s=${r%-*}; e=${r#*-}
  for t in 1 2; do
    "$B" -b vest.blend -P scripts/render_preview.py -s $s -e $e -a -- "D:\\3d shorts\\vest\\previews\\pv1" >> previews/pv1_gaps.log 2>&1
  done
done
echo ALLDONE >> previews/pv1_gaps.log
