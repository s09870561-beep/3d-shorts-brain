#!/bin/bash
# final frames + final captions + final mix -> release mp4 (and a caption-free copy)
cd "/d/3d shorts/_temp/sniper" || exit 1
S="/d/3d shorts/sniper"; F="$S/final_frames"; cp "$S/captions/sniper_FINAL.ass" rel.ass; A="$S/audio/sniper_mix_FINAL.wav"
[ "$(ls "$F"/f_????.png | wc -l)" = 1185 ] || { echo "frames missing"; exit 1; }
V="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:v libx264 -preset slow -crf 14 -profile:v high -c:a aac -b:a 320k -frames:v 1185 -movflags +faststart"
C="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
ffmpeg -y -v error -framerate 30 -start_number 1 -i "$F/f_%04d.png" -i "$A" -vf "ass=rel.ass:fontsdir=fonts,$C" $V "$S/sniper_RELEASE_1080x1920.mp4"
ffmpeg -y -v error -framerate 30 -start_number 1 -i "$F/f_%04d.png" -i "$A" -vf "$C" $V "$S/sniper_RELEASE_no_text.mp4"
for f in "$S"/sniper_RELEASE_*.mp4; do ls -la "$f"; ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -of csv "$f"; ffmpeg -hide_banner -nostats -i "$f" -af ebur128=peak=true -f null - 2>&1 | tail -13 | grep -E "I:|LRA:|Peak:"; done
