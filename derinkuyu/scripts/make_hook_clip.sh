#!/usr/bin/env bash
# Wait for the in-Blender hook render, then assemble hook_v3.mp4 (frames + VO + captions).
set -e
D="/d/3d shorts/derinkuyu/renders"
until [ -f "$D/hook_v3/f_0160.jpg" ]; do sleep 5; done
sleep 3
cd "$D/review"
cp ../../vo/VO_derinkuyu_words.srt captions.srt
STYLE="Fontname=Arial Black,Fontsize=17,PrimaryColour=&H00FFFFFF,OutlineColour=&H00202020,BorderStyle=1,Outline=1.6,Shadow=0.8,Alignment=2,MarginV=132,Bold=1"
ffmpeg -hide_banner -loglevel error -y -framerate 30 -i "../hook_v3/f_%04d.jpg" -i "../../vo/VO_derinkuyu.wav" \
  -vf "subtitles=captions.srt:force_style='${STYLE}'" -frames:v 160 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest hook_v3.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 hook_v3.mp4
