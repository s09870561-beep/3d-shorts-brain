#!/bin/bash
cd "D:/3d shorts/_temp/cave_build"; B=/d/blender/blender-5.2.4-windows-x64/blender.exe; L=g2logs; BL="D:/3d shorts/cave/cave.blend"
bash g_pp.sh noBuild | grep -E "LOOP|exit"
"$B" -b "$BL" --python cv_check.py -- 2 > $L/check_pp3.log 2>&1; grep -E "^CHECK|Traceback" $L/check_pp3.log | cut -c1-220 | head -10
"$B" -b "$BL" --python qa_camera.py > $L/qa_cam_pp3.log 2>&1; grep -E "^QA_CAM|Traceback" $L/qa_cam_pp3.log | cut -c1-200 | head -8
D="D:/3d shorts/_temp/clip_mid3"; mkdir -p "$D"
CLIP_DIR="$D" "$B" -b "$BL" --python clip_prep.py -s 520 -e 830 -a > "$L/clip_mid3.log" 2>&1
python clip_mux.py "$D" 520 830 "D:/3d shorts/cave/previews/gate4_fix_f520_830.mp4"
echo FIX2_DONE
