#!/bin/bash
cd "D:/3d shorts/_temp/cave_build"; B=/d/blender/blender-5.2.4-windows-x64/blender.exe; L=g2logs; BL="D:/3d shorts/cave/cave.blend"
if [ "$1" != "noBuild" ]; then
"$B" -b --factory-startup --python cv_build.py > $L/build_micro.log 2>&1; echo "build exit $?"; grep -E "Traceback|Error|saved" $L/build_micro.log | cut -c1-120
fi
"$B" -b "D:/3d shorts/_temp/cave_built.blend" --python cv_anim.py > $L/anim_micro.log 2>&1; echo "anim exit $?"
grep -E "outlet plug|water stream|locked ranges|LOOP_LOCK|saved|Traceback|Error" $L/anim_micro.log | cut -c1-240; grep -A8 Traceback $L/anim_micro.log | head -12
"$B" -b "$BL" --python cv_check.py -- 2 > $L/check_micro.log 2>&1; grep -E "^CHECK|Traceback" $L/check_micro.log | cut -c1-220 | head -10
"$B" -b "$BL" --python qa_camera.py > $L/qa_cam_micro.log 2>&1; grep -E "^QA_CAM|Traceback" $L/qa_cam_micro.log | cut -c1-200 | head -8
"$B" -b "$BL" --python qa_luma.py -- 1 465 795 1425 1769 1995 > $L/qa_luma_micro.log 2>&1; grep -E "ALL PASS|FAIL|Traceback" $L/qa_luma_micro.log
O="D:/3d shorts/cave/previews/gate4_micro"; mkdir -p "$O"
for j in "142:m_01_cracks_f142" "570:m_02_drain_f570" "805:m_03_door_f805" "1995:m_04_loop_f1995"; do
  IFS=: read f n <<< "$j"; rm -f "$O/$n.png"
  for t in 1 2 3; do "$B" -b "$BL" --python cv_still4.py -- $f "$O/$n.png" 50 8 > "$L/$n.log" 2>&1; [ -f "$O/$n.png" ] && break; echo "retry $n"; done
done; ls "$O"
D2="D:/3d shorts/_temp/pp/m1"; mkdir -p "$D2"; "$B" -b "$BL" --python multi_still.py -- "$D2" 34 4 482 495 550 590 810 > "$D2/log.txt" 2>&1; python sheet.py "$D2" 5
echo MICRO_DONE
