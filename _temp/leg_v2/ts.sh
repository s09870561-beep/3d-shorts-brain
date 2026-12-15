#!/bin/bash
# ts.sh script out frames...   renders test frames and tiles them
cd "/d/3d shorts/stitches/scripts/leg"; s=$1; o=$2; shift 2; FR=$(IFS=,; echo "$*") ./run.sh $s "D:/3d shorts/stitches/leg_anim_v2.blend" | grep -v "^y -0" | tail -${TL:-6}
cd "/d/3d shorts/_temp/leg_v2"; a=(); for f in "$@"; do a+=(-i e_$(printf %04d $((10#$f))).png); done; ffmpeg -v error -y "${a[@]}" -filter_complex hstack=$# $o.png
