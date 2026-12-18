#!/bin/bash
# blr.sh SET PCT SPP OUT frames cols
cd "/d/3d shorts/blister/scripts"; export SET=$1
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python "D:/3d shorts/blister/scripts/still.py" -- $2 $3 "D:/3d shorts/blister/stills/$4" $5 2>&1 | grep -E '^(BUILT|STILL|Traceback|  File|[A-Za-z]*Error)' | tail -${7:-40};[ -f "../stills/$4/f$(printf %04d ${5##*,}).png" ] && python sheet.py ../stills/$4 $5 $6
