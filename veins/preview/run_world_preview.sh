#!/bin/bash
# resumable: rerun to fill gaps; delete a png to re-render it
cd "/d/3d shorts/veins"
for a in 1 181 361 541 721 901; do
  b=$((a+179)); [ $b -gt 1076 ] && b=1076
  for try in 1 2 3; do
    "/d/blender/blender-5.2.4-windows-x64/blender.exe" -b veins_world.blend --python scripts/world/render_world_preview.py -- 50 16 $a $b > /dev/null 2>&1
    n=$(ls preview/world_frames/f_*.png 2>/dev/null | wc -l)
    miss=0; for f in $(seq $a $b); do [ -f "preview/world_frames/f_$(printf %04d $f).png" ] || miss=1; done
    [ $miss -eq 0 ] && break
    echo "retry $a-$b ($try)" >> preview/render_world.log
  done
done
echo ALLDONE >> preview/render_world.log
