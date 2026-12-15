#!/bin/bash
# Gate 3/4 after cv_build: animate -> fit camera keys to hero safe zone -> re-animate with overrides -> audit -> stills
B=/d/blender/blender-5.2.4-windows-x64/blender.exe; BL="D:/3d shorts/cave/cave.blend"; L="D:/3d shorts/_temp/cave_build/g2logs"
cd "D:/3d shorts/_temp/cave_build"
rm -f cam_overrides.json
"$B" -b "D:/3d shorts/_temp/cave_built.blend" --python cv_anim.py > "$L/anim_a.log" 2>&1; echo "anim1 exit $?"; grep -E "LOOP_LOCK|Traceback|Error" "$L/anim_a.log" | head -5
"$B" -b "$BL" --python cam_fit.py > "$L/camfit.log" 2>&1; echo "fit exit $?"; grep -E "^FIT|Traceback|Error" "$L/camfit.log" | cut -c1-170
"$B" -b "D:/3d shorts/_temp/cave_built.blend" --python cv_anim.py > "$L/anim_b.log" 2>&1; echo "anim2 exit $?"; grep -E "LOOP_LOCK|saved|Traceback|Error" "$L/anim_b.log" | cut -c1-200 | head -5
"$B" -b "$BL" --python cv_check.py -- 2 > "$L/check_g4.log" 2>&1; grep -E "^CHECK|Traceback" "$L/check_g4.log" | cut -c1-230
O="D:/3d shorts/cave/previews/gate4"; mkdir -p "$O"
for j in "125:g4_01_boulders_f125" "272:g4_02_arch_peach_f272" "488:g4_03_trench_chips_f488" "1095:g4_04_co_twist_f1095" "1168:g4_05_flue_bore_f1168" "1355:g4_06_thermal_f1355"; do
  IFS=: read f n <<< "$j"; rm -f "$O/$n.png"
  for t in 1 2 3; do "$B" -b "$BL" --python cv_still4.py -- $f "$O/$n.png" 50 8 > "$L/$n.log" 2>&1; [ -f "$O/$n.png" ] && break; echo "retry $n"; done
done
ls "$O"
