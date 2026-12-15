#!/bin/bash
# Director pass: clean build -> anim -> fit -> anim -> safe-zone audit -> camera QA -> 6 stills -> luma QA
cd "D:/3d shorts/_temp/cave_build"; B=/d/blender/blender-5.2.4-windows-x64/blender.exe; L=g2logs; BL="D:/3d shorts/cave/cave.blend"
"$B" -b --factory-startup --python cv_build.py > $L/build_d.log 2>&1; echo "build exit $?"; grep -E "runoff|saved|Traceback|Error" $L/build_d.log | cut -c1-160
rm -f cam_overrides.json
"$B" -b "D:/3d shorts/_temp/cave_built.blend" --python cv_anim.py > $L/anim_d1.log 2>&1; echo "anim1 exit $?"; grep -E "LOOP_LOCK|Traceback|Error" $L/anim_d1.log | head -5
"$B" -b "$BL" --python cam_fit.py > $L/camfit_d.log 2>&1; echo "fit exit $?"; grep -E "OUTSIDE|Traceback|Error" $L/camfit_d.log | cut -c1-170; grep -c "^FIT" $L/camfit_d.log
"$B" -b "D:/3d shorts/_temp/cave_built.blend" --python cv_anim.py > $L/anim_d2.log 2>&1; echo "anim2 exit $?"; grep -E "LOOP_LOCK|saved|Traceback|Error" $L/anim_d2.log | cut -c1-200 | head -5
"$B" -b "$BL" --python cv_check.py -- 2 > $L/check_d.log 2>&1; grep -E "^CHECK|Traceback" $L/check_d.log | cut -c1-200 | head -40
"$B" -b "$BL" --python qa_camera.py > $L/qa_cam_d.log 2>&1; grep -E "^QA_CAM|Traceback" $L/qa_cam_d.log | cut -c1-260 | head -40
O="D:/3d shorts/cave/previews/gate4_director"; mkdir -p "$O"
for j in "10:dir_01_hook_f10" "480:dir_02_trench_f480" "760:dir_03_wall_orbit_f760" "1095:dir_04_co_lit_f1095" "1425:dir_05_thermal_f1425" "1865:dir_06_payoff_f1865"; do
  IFS=: read f n <<< "$j"; rm -f "$O/$n.png"
  for t in 1 2 3; do "$B" -b "$BL" --python cv_still4.py -- $f "$O/$n.png" 50 8 > "$L/$n.log" 2>&1; [ -f "$O/$n.png" ] && break; echo "retry $n"; done
done; ls "$O"
"$B" -b "$BL" --python qa_luma.py -- 15 465 989 1425 1769 1865 > $L/qa_luma_d.log 2>&1; grep -E "^QA_LUMA|Traceback|Error" $L/qa_luma_d.log
echo PIPELINE_DONE
