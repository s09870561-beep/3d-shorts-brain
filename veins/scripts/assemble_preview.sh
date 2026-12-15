#!/bin/bash
# Assemble the half-res preview: each segment keeps its exact place on the locked VO timeline (30 fps).
set -e
cd "/d/3d shorts/veins/preview"
VO="../veins_vo_LOCKED.wav"; FR="${FRDIR:-frames}/f_%04d.png"
FONT="C\\:/Windows/Fonts/arialbd.ttf"
seg () {  # name first last label
  local n=$1 a=$2 b=$3 lab=$4; local cnt=$((b-a+1)); local t0=$(python -c "print(($a-1)/30)"); local du=$(python -c "print($cnt/30)")
  ffmpeg -v error -y -framerate 30 -start_number $a -i "$FR" -ss $t0 -t $du -i "$VO" -frames:v $cnt \
    -vf "drawtext=fontfile='$FONT':text='$lab  f%{eif\:n+$a\:d}':x=18:y=18:fontsize=22:fontcolor=white@0.85:box=1:boxcolor=black@0.45:boxborderw=6" \
    -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -b:a 192k -shortest "$n.mp4"
}
seg seg_S01 1 82 "PREVIEW S01"
seg seg_S03_S04 223 333 "PREVIEW S03-S04"
printf "file 'seg_S01.mp4'\nfile 'seg_S03_S04.mp4'\n" > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy ${OUTNAME:-veins_PREVIEW_inside_v1_540x960.mp4}
ls -la ${OUTNAME:-veins_PREVIEW_inside_v1_540x960.mp4}
