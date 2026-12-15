#!/bin/bash
# Half-res preview: world_frames + locked VO, shot ID + frame number burned in (review copy).
set -e
cd "/d/3d shorts/veins/preview"
FONT="C\:/Windows/Fonts/arialbd.ttf"
S=( "S01 1 82" "S02 83 171" "S03 172 263" "S04 264 333" "S05 334 421" "S06 422 518" "S07 519 632" "S08 633 739" "S09 740 832" "S10 833 890" "S11 891 973" "S12 974 1076" )
VF=""
for s in "${S[@]}"; do set -- $s
  VF="${VF}drawtext=fontfile='$FONT':text='$1':x=14:y=14:fontsize=22:fontcolor=white@0.85:box=1:boxcolor=black@0.45:boxborderw=5:enable='between(n,$(($2-1)),$(($3-1)))',"
done
VF="${VF}drawtext=fontfile='$FONT':text='f%{eif\:n+1\:d}':x=w-tw-14:y=14:fontsize=18:fontcolor=white@0.8:box=1:boxcolor=black@0.4:boxborderw=4"
ffmpeg -v error -y -framerate 30 -start_number 1 -i world_frames/f_%04d.png -i ../veins_vo_LOCKED.wav -frames:v 1076 \
  -vf "$VF" -c:v libx264 -pix_fmt yuv420p -crf 17 -c:a aac -b:a 192k -shortest veins_PREVIEW_world_v1_540x960.mp4
ffmpeg -v error -y -framerate 30 -start_number 1 -i world_frames/f_%04d.png -i ../veins_vo_LOCKED.wav -frames:v 1076 \
  -c:v libx264 -pix_fmt yuv420p -crf 17 -c:a aac -b:a 192k -shortest veins_PREVIEW_world_v1_540x960_clean.mp4
ls -la veins_PREVIEW_world_v1_540x960*.mp4
