#!/bin/bash
# frames_v1 + overlay + mix -> preview mp4
cd "/d/3d shorts/_temp/sniper" || exit 1
cp "/d/3d shorts/sniper/previews/overlay.ass" o.ass
P="/d/3d shorts/sniper/previews"
ffmpeg -y -v error -framerate 30 -start_number 1 -i "$P/frames_v1b/f_%04d.png" -i "$P/sniper_preview_mix.wav" -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,eq=contrast=1.05:saturation=1.12,vignette=PI/7,ass=o.ass:fontsdir=fonts,format=yuv420p" -c:v libx264 -preset medium -crf 18 -c:a aac -b:a 256k -frames:v 1185 -movflags +faststart "$P/${1:-sniper_PREVIEW_v1.mp4}"
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -of csv "$P/${1:-sniper_PREVIEW_v1.mp4}"
