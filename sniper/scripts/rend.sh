# rend.sh <pct> <spp> <outdir under _temp/sniper_v2> <frames>
cd "/d/3d shorts/sniper"; /d/blender/blender-5.2.4-windows-x64/blender.exe -b sniper_v2.blend --python-exit-code 3 --python scripts/v2_render.py -- $1 $2 "D:/3d shorts/_temp/sniper_v2/$3" $4 2>&1 | grep -v "Shadow buffer" | grep -E "FRAME|DONE|Error|rror:|line [0-9]+"
