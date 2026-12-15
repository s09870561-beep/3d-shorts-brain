#!/bin/bash
cd "/d/3d shorts/_temp"
COMMON=(-map 0:v -map 1:a -c:v libx264 -crf 16 -preset slow -profile:v high -level 4.2 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -r 30 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -t 73.33333)
S=$(date +%s)
ffmpeg -y -hide_banner -loglevel error -framerate 30 -start_number 1 -i "../basement/frames/frame_%04d.png" -i basement_mix_master.wav \
  -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" "${COMMON[@]}" "../basement/basement_CLEAN_NO_CAPTIONS.mp4" && echo "CLEAN done $(( $(date +%s) - S )) s"
S=$(date +%s)
ffmpeg -y -hide_banner -loglevel error -framerate 30 -start_number 1 -i "../basement/frames/frame_%04d.png" -i basement_mix_master.wav \
  -vf "subtitles=g7/captions.ass:fontsdir=g7/fonts,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" "${COMMON[@]}" "../basement/basement_FINAL.mp4" && echo "FINAL done $(( $(date +%s) - S )) s"
