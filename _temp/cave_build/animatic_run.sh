#!/bin/bash
# Full-length Gate-4 animatic: chunked background renders (resume + retry), then mux with the locked VO.
B=/d/blender/blender-5.2.4-windows-x64/blender.exe
D="D:/3d shorts/_temp/animatic"; mkdir -p "$D"
for s in $(seq 1 250 1999); do
  e=$((s + 249)); [ $e -gt 1999 ] && e=1999
  for t in 1 2 3 4; do
    "$B" -b "D:/3d shorts/cave/cave.blend" --python animatic_prep.py -s $s -e $e -a > "D:/3d shorts/_temp/cave_build/g2logs/animatic_${s}.log" 2>&1
    miss=0; for f in $(seq $s 2 $e); do [ -f "$D/a_$(printf %04d $f).png" ] || miss=$((miss + 1)); done
    echo "chunk $s-$e try $t missing $miss"
    [ $miss -eq 0 ] && break
  done
done
python "D:/3d shorts/_temp/cave_build/animatic_mux.py"
