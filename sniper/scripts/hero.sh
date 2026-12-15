#!/bin/bash
# hero.sh <frames> <pct> <spp> <tag>
cd "/d/3d shorts/sniper"
for f in ${1//,/ }; do /d/blender/blender-5.2.4-windows-x64/blender.exe -b sniper_v2_base.blend --python-exit-code 3 --python scripts/v2_hero.py -- $f $2 $3 $4 2>&1 | grep -E "RENDERED|Error|error|Traceback|line |OK" ; done
cd scripts && python sheet2.py "D:/3d shorts/_temp/sniper_v2/$4_*.png" "D:/3d shorts/_temp/sniper_v2/$4sheet.png" 640 1138 3
