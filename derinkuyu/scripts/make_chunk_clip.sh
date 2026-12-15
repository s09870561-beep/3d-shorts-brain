#!/usr/bin/env bash
# Usage: make_chunk_clip.sh <name> <first_frame> <last_frame>
# Waits for renders/<name>/f_<last>.jpg, then builds renders/review/<name>.mp4 with the matching VO slice,
# one-word captions and stat overlays (vo/stats.json).
set -e
NAME="$1"; F0="$2"; F1="$3"
D="/d/3d shorts/derinkuyu/renders"
LAST=$(printf "%s/%s/f_%04d.jpg" "$D" "$NAME" "$F1")
until [ -f "$LAST" ]; do sleep 5; done
sleep 3
cd "$D/review"
cp ../../vo/VO_derinkuyu_words.srt captions.srt
OFF=$(python -c "print(($F0-1)/30)"); DUR=$(python -c "print(($F1-$F0+1)/30)")
H=$(python -s -c "import sys,site; sys.path.append(site.getusersitepackages()); from PIL import Image; print(Image.open(sys.argv[1]).size[1])" "$LAST")
STATS=$(python "D:/3d shorts/derinkuyu/scripts/stats_filter.py" "$F0" "$H")
[ -n "$STATS" ] && STATS=",$STATS"
STYLE="Fontname=Arial Black,Fontsize=17,PrimaryColour=&H00FFFFFF,OutlineColour=&H00202020,BorderStyle=1,Outline=1.6,Shadow=0.8,Alignment=2,MarginV=132,Bold=1"
ffmpeg -hide_banner -loglevel error -y -framerate 30 -start_number "$F0" -itsoffset "$OFF" -i "../$NAME/f_%04d.jpg" \
  -i "../../vo/VO_derinkuyu.wav" -vf "subtitles=captions.srt:force_style='${STYLE}'${STATS}" \
  -ss "$OFF" -t "$DUR" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac "$NAME.mp4"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$NAME.mp4"
