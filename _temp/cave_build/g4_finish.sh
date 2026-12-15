#!/bin/bash
cd "D:/3d shorts/_temp/cave_build"; B=/d/blender/blender-5.2.4-windows-x64/blender.exe; L=g2logs
"$B" -b "D:/3d shorts/_temp/cave_built.blend" --python cv_anim.py > $L/anim_final3.log 2>&1; echo "anim exit $?"; grep -E "LOOP_LOCK|saved|Traceback" $L/anim_final3.log | cut -c1-260
"$B" -b "D:/3d shorts/cave/cave.blend" --python cv_check.py -- 2 > $L/check_final.log 2>&1; grep -E "^CHECK|Traceback" $L/check_final.log | cut -c1-200
bash bench_g4.sh
rm -rf "D:/3d shorts/_temp/animatic"; bash animatic_run.sh
