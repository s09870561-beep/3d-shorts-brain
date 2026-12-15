#!/bin/bash
# assemble_v2.sh <frames dir> : pv frames + v2 overlay + v2 mix -> two preview mp4s
cd "/d/3d shorts/_temp/sniper" || exit 1
P="/d/3d shorts/sniper/previews"; F="/d/3d shorts/_temp/sniper_v2/$1"; cp "$P/v2_overlay.ass" o2.ass
go(){ # name start count
 T=$(python -c "print(($2-1)/30)")
 ffmpeg -y -v error -framerate 30 -start_number $2 -i "$F/f_%04d.png" -i "$P/v2_$1.wav" -vf "scale=1080:1920:flags=lanczos,setpts=PTS+$T/TB,ass=o2.ass:fontsdir=fonts,setpts=PTS-STARTPTS,format=yuv420p" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -preset slow -crf 16 -c:a aac -b:a 256k -frames:v $3 -movflags +faststart "$P/sniper_v2_$1_PREVIEW.mp4"
 ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -of csv "$P/sniper_v2_$1_PREVIEW.mp4"; }
go hook 1 129; go miss 987 136
