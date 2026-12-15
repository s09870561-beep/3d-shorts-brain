#!/bin/bash
# Gate 4 earthy pass: clean build -> anim -> camera fit (0.8x push-in) -> anim -> audit -> 5 earthy stills
cd "D:/3d shorts/_temp/cave_build"; B=/d/blender/blender-5.2.4-windows-x64/blender.exe; L=g2logs; BL="D:/3d shorts/cave/cave.blend"
"$B" -b --factory-startup --python cv_build.py > $L/build_e.log 2>&1; echo "build exit $?"; grep -E "retint|forest|saved|Traceback|Error" $L/build_e.log | cut -c1-200
"$B" -b "D:/3d shorts/_temp/cave_built.blend" --python cv_anim.py > $L/anim_e1.log 2>&1; echo "anim1 exit $?"; grep -E "LOOP_LOCK|Traceback|Error" $L/anim_e1.log | head -5
"$B" -b "$BL" --python cam_fit.py > $L/camfit_e.log 2>&1; echo "fit exit $?"; grep -E "OUTSIDE|Traceback|Error" $L/camfit_e.log | cut -c1-170; grep -c "^FIT" $L/camfit_e.log
"$B" -b "D:/3d shorts/_temp/cave_built.blend" --python cv_anim.py > $L/anim_e2.log 2>&1; echo "anim2 exit $?"; grep -E "LOOP_LOCK|saved|Traceback|Error" $L/anim_e2.log | cut -c1-200 | head -5
"$B" -b "$BL" --python cv_check.py -- 2 > $L/check_e.log 2>&1; grep -E "^CHECK|Traceback" $L/check_e.log | cut -c1-230
O="D:/3d shorts/cave/previews/gate4_earthy"; mkdir -p "$O"
for j in "15:g4e_01_hook_f15" "465:g4e_02_drain_f465" "705:g4e_03_wind_wall_f705" "1425:g4e_04_thermal_f1425" "1995:g4e_05_payoff_end_f1995"; do
  IFS=: read f n <<< "$j"; rm -f "$O/$n.png"
  for t in 1 2 3; do "$B" -b "$BL" --python cv_still4.py -- $f "$O/$n.png" 50 8 > "$L/$n.log" 2>&1; [ -f "$O/$n.png" ] && break; echo "retry $n"; done
done; ls "$O"
