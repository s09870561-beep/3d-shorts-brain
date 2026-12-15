#!/usr/bin/env bash
# Full 70 s preview: preview_seq frames + one-word captions + stats + a finished mix.  Usage: make_full_preview.sh <mix_name>
set -e
MIX="$1"; D="/d/3d shorts/derinkuyu/renders"
cd "$D/review"; cp ../../vo/VO_derinkuyu_words.srt captions.srt
H=$(python -s -c "import sys,site; sys.path.append(site.getusersitepackages()); from PIL import Image; print(Image.open(sys.argv[1]).size[1])" "$D/preview_seq/f_0001.jpg")
STATS=$(python "D:/3d shorts/derinkuyu/scripts/stats_filter.py" 1 "$H"); [ -n "$STATS" ] && STATS=",$STATS"
STYLE="Fontname=Arial Black,Fontsize=17,PrimaryColour=&H00FFFFFF,OutlineColour=&H00202020,BorderStyle=1,Outline=1.6,Shadow=0.8,Alignment=2,MarginV=132,Bold=1"
ffmpeg -hide_banner -loglevel error -y -framerate 30 -i "../preview_seq/f_%04d.jpg" -i "../../audio/$MIX.wav" \
  -vf "subtitles=captions.srt:force_style='${STYLE}'${STATS}" -c:v libx264 -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest "FULL_${MIX}.mp4"
ffprobe -v error -show_entries format=duration -of csv=p=0 "FULL_${MIX}.mp4"
