#!/bin/bash
cd "D:/3d shorts/_temp/cave_build"; B=/d/blender/blender-5.2.4-windows-x64/blender.exe; L=g2logs; BL="D:/3d shorts/cave/cave.blend"
bash g_pp.sh noBuild
grep -E "boulder" $L/anim_pp_b.log | cut -c1-120
"$B" -b "$BL" --python cv_check.py -- 2 > $L/check_pp2.log 2>&1; grep -E "^CHECK|Traceback" $L/check_pp2.log | cut -c1-220 | head -20
"$B" -b "$BL" --python qa_camera.py > $L/qa_cam_pp2.log 2>&1; grep -E "^QA_CAM|Traceback" $L/qa_cam_pp2.log | cut -c1-260 | head -12
"$B" -b "$BL" --python qa_luma.py -- 1 15 40 465 675 795 989 1425 1769 1865 1995 > $L/qa_luma_pp2.log 2>&1; grep -E "ALL PASS|FAIL|Traceback" $L/qa_luma_pp2.log
O="D:/3d shorts/cave/previews/gate4_fix"
for j in "142:fix_01_hook_impact_f142" "1875:fix_02_steam_f1875" "1995:fix_03_loop_f1995"; do
  IFS=: read f n <<< "$j"; rm -f "$O/$n.png"
  for t in 1 2 3; do "$B" -b "$BL" --python cv_still4.py -- $f "$O/$n.png" 50 8 > "$L/$n.log" 2>&1; [ -f "$O/$n.png" ] && break; echo "retry $n"; done
done; ls "$O"
for c in "1:179:hook:gate4_hook_check" "520:830:mid:gate4_fix_f520_830"; do
  IFS=: read a b tag out <<< "$c"; D="D:/3d shorts/_temp/clip_${tag}2"; mkdir -p "$D"
  for t in 1 2 3; do
    CLIP_DIR="$D" "$B" -b "$BL" --python clip_prep.py -s $a -e $b -a > "$L/clip_$tag.log" 2>&1
    miss=0; for f in $(seq $a 2 $b); do [ -f "$D/c_$(printf %04d $f).png" ] || miss=$((miss + 1)); done
    echo "clip $tag try $t missing $miss"; [ $miss -eq 0 ] && break
  done
  python clip_mux.py "$D" $a $b "D:/3d shorts/cave/previews/$out.mp4"
done
BENCH_PAIRS="15_16 1830_1831" bash bench_g4.sh
echo FINAL_DONE
