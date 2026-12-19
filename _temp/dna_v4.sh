#!/bin/bash
# DNA v4 (2026-12-19): waits for the sky-bullet finisher (ALLDONE in queue.log, one GPU), renders the 218 camera-v4 frames
# into render_v4 (30-frame chunks, retries, resumable), links the other frames from render_v3, muxes v4 A + B.
LOG="/d/3d shorts/_temp/queue.log"; B="/d/blender/blender-5.2.4-windows-x64/blender.exe"
say() { echo "$1 $(date +%H:%M)" >> "$LOG"; }
while ! grep -q ALLDONE "$LOG"; do sleep 60; done
cd "/d/3d shorts/dna"; mkdir -p render_v4
export DNA_OUT="D:\\3d shorts\\dna\\render_v4" DNA_ONLY="D:\\3d shorts\\dna\\render_v4_frames.json"
missing() { python -c "
import json,os
t=json.load(open('render_v4_frames.json')); print(' '.join(str(f) for f in t if not os.path.exists('render_v4/f%04d.png'%f)))"; }
say "dna v4 start: $(missing | wc -w) frames"
for pass in 1 2 3; do
  [ -z "$(missing)" ] && break
  for r in "1 37" "64 103" "122 151" "152 181" "182 210" "1078 1104" "1105 1129"; do
    set -- $r; "$B" -b dna.blend -P scripts/render_v2.py -- $1 $2 64 >> render_v4/blender.log 2>&1
  done
done
M=$(missing); if [ -n "$M" ]; then say "DNA V4 INCOMPLETE: $M"; exit 1; fi
python -c "
import os
for f in range(1,1130):
    d='render_v4/f%04d.png'%f
    if not os.path.exists(d): os.link('render_v3/f%04d.png'%f, d)"
unset DNA_OUT DNA_ONLY
python scripts/mux_v3.py render_v4 previews/DNA_FINAL_v4_1080x1920.mp4 --audio audio/dna_mix_v3a.wav --ass captions/dna_v4.ass >> "$LOG" 2>&1
cd previews && ffmpeg -v error -y -i DNA_FINAL_v4_1080x1920.mp4 -i ../audio/dna_mix_v3b.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart DNA_FINAL_v4_soundB_1080x1920.mp4
say "dna v4 muxed"
