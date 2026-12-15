#!/bin/bash
# FINAL polish pass: clean build -> anim -> fit -> anim (from the clean build each time)
cd "D:/3d shorts/_temp/cave_build"; B=/d/blender/blender-5.2.4-windows-x64/blender.exe; L=g2logs; BL="D:/3d shorts/cave/cave.blend"
if [ "$1" != "noBuild" ]; then
"$B" -b --factory-startup --python cv_build.py > $L/build_pp.log 2>&1; echo "build exit $?"; grep -E "Traceback|Error|saved" $L/build_pp.log | cut -c1-120
fi
rm -f cam_overrides.json
"$B" -b "D:/3d shorts/_temp/cave_built.blend" --python cv_anim.py > $L/anim_pp_a.log 2>&1; echo "anim1 exit $?"; grep -E "LOOP_LOCK|Traceback|Error" $L/anim_pp_a.log | head -5
"$B" -b "$BL" --python cam_fit.py > $L/camfit_pp.log 2>&1; echo "fit exit $?"; grep -E "Traceback|Error" $L/camfit_pp.log | head -3; grep -c "^FIT" $L/camfit_pp.log
"$B" -b "D:/3d shorts/_temp/cave_built.blend" --python cv_anim.py > $L/anim_pp_b.log 2>&1; echo "anim2 exit $?"; grep -E "LOOP_LOCK|outlet|locked ranges|saved|Traceback|Error" $L/anim_pp_b.log | cut -c1-200 | head -8
echo PP_DONE
