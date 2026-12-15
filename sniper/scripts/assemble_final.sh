#!/bin/bash
# 1185 full-resolution PNGs + captions + master -> final mp4 (no scaling)
cd "/d/3d shorts/_temp/sniper" || exit 1
S="/d/3d shorts/sniper"; F="$S/final_frames"; cp "$S/previews/v2_full.ass" o3.ass
n=$(ls "$F"/f_????.png | wc -l); [ "$n" = 1185 ] || { echo "only $n frames"; exit 1; }
ffmpeg -y -v error -framerate 30 -start_number 1 -i "$F/f_%04d.png" -i "$S/previews/v2_full.wav" -vf "ass=o3.ass:fontsdir=fonts,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:v libx264 -preset slow -crf 14 -profile:v high -c:a aac -b:a 320k -frames:v 1185 -movflags +faststart "$S/sniper_FINAL_1080x1920.mp4"
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -of csv "$S/sniper_FINAL_1080x1920.mp4"; ls -la "$S/sniper_FINAL_1080x1920.mp4"
