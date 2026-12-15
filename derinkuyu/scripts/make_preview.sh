#!/usr/bin/env bash
# Blockout review video: frames + VO + one-word captions (52% height) + frame counter.
set -e
cd "/d/3d shorts/derinkuyu"
mkdir -p renders/review
# captions: SRT -> libass. PlayResY 288 for srt; MarginV from bottom = 0.48*288 = 138 (word centred at ~52% height)
STYLE="Fontname=Arial Black,Fontsize=17,PrimaryColour=&H00FFFFFF,OutlineColour=&H00202020,BorderStyle=1,Outline=1.6,Shadow=0.8,Alignment=2,MarginV=132,Bold=1"
cp vo/VO_derinkuyu_words.srt renders/review/captions.srt
cd renders/review
ffmpeg -hide_banner -loglevel error -y \
  -framerate 30 -start_number 1 -i "../blockout/f_%04d.jpg" -i "../../vo/VO_derinkuyu.wav" \
  -vf "subtitles=captions.srt:force_style='${STYLE}',drawtext=fontfile='C\:/Windows/Fonts/arial.ttf':text='f%{frame_num}':start_number=1:x=10:y=10:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.5" \
  -af apad -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest blockout_preview_v2.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 blockout_preview_v2.mp4
