#!/bin/bash
# full Gate 3/4 chain: clean build -> anim/fit/audit/beat stills -> my review stills -> benchmark -> animatic
cd "D:/3d shorts/_temp/cave_build"; B=/d/blender/blender-5.2.4-windows-x64/blender.exe; L="D:/3d shorts/_temp/cave_build/g2logs"
"$B" -b --factory-startup --python cv_build.py > "$L/build_final.log" 2>&1; echo "build exit $?"; grep -E "saved|Traceback|Assert" "$L/build_final.log" | cut -c1-90
bash g4_pipeline.sh | grep -vE "^FIT"
R="D:/3d shorts/_temp/g4_review"; mkdir -p "$R"
for f in 760 805 1240 1300 1545 1625 1690 1750 1860 1999; do
  for t in 1 2; do "$B" -b "D:/3d shorts/cave/cave.blend" --python cv_still4.py -- $f "$R/r_$f.png" 50 8 > "$L/rev_$f.log" 2>&1; [ -f "$R/r_$f.png" ] && break; done
done; echo "review stills done"
bash bench_g4.sh
bash animatic_run.sh
