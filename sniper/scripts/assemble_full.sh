#!/bin/bash
# all 1185 preview frames + captions + sound -> one mp4 (S06 comes from full6)
cd "/d/3d shorts/_temp/sniper" || exit 1
P="/d/3d shorts/sniper/previews"; F="/d/3d shorts/_temp/sniper_v2/full"; cp "$P/v2_full.ass" o3.ass
cp ../sniper_v2/full6/f_*.png "$F/"; [ "$(ls ../sniper_v2/full8/f_*.png | wc -l)" = 226 ] || { echo "full8 incomplete"; exit 1; }; cp ../sniper_v2/full8/f_*.png "$F/"; n=$(ls "$F"/f_*.png | wc -l); [ "$n" = 1185 ] || { echo "only $n frames"; exit 1; }
ffmpeg -y -v error -framerate 30 -start_number 1 -i "$F/f_%04d.png" -i "$P/v2_full.wav" -vf "scale=1080:1920:flags=lanczos,ass=o3.ass:fontsdir=fonts,format=yuv420p" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -preset slow -crf 17 -c:a aac -b:a 256k -frames:v 1185 -movflags +faststart "$P/sniper_v2_FULL_PREVIEW.mp4"
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -of csv "$P/sniper_v2_FULL_PREVIEW.mp4"; ls -la "$P/sniper_v2_FULL_PREVIEW.mp4"
