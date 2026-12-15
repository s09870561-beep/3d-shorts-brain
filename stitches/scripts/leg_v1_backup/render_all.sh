#!/bin/bash
# renders every missing frame in chunks; a chunk with missing frames is tried again
H="/d/3d shorts/_temp/leg_anim"; mkdir -p "$H/half"; cd "$(dirname "$0")"; rm -f "$H/ALLDONE"
for a in $(seq 1 78 780); do b=$((a+77)); for try in 1 2 3; do
  miss=0; for f in $(seq $a $b); do [ -f "$H/half/f_$(printf %04d $f).png" ] || miss=1; done; [ $miss = 0 ] && break
  FA=$a FB=$b ./run.sh render_anim.py "D:/3d shorts/stitches/leg_anim.blend" > "$H/r_$a.log" 2>&1; done; done; echo ALLDONE > "$H/ALLDONE"
