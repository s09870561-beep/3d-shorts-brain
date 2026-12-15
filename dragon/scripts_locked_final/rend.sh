# rend.sh <pct> <spp> <dir under _temp/dragon> <frames> [--nomb]
cd "/d/3d shorts/dragon/scripts"; /d/blender/blender-5.2.4-windows-x64/blender.exe -b --factory-startup "D:/3d shorts/dragon/dragon.blend" --python render.py -- $1 $2 "D:/3d shorts/_temp/dragon/$3" "$4" $5 2>&1 | grep -E "FRAME|DONE|rror|line [0-9]"
