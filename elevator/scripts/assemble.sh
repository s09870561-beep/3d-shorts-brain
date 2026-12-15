#!/bin/sh
# usage: assemble.sh <frames_dir> <prefix> <H> <out.mp4> [audio.wav]
FR="$1"; PRE="$2"; H="$3"; OUTMP4="$4"; AUD="${5:-/d/3d shorts/audio/VO_elevator_v3.wav}"
WORK="$(dirname "$OUTMP4")/_post_$H"
PY="/d/3d shorts/_temp/stt_venv/Scripts/python.exe"
"$PY" "/d/3d shorts/elevator/scripts/make_post.py" "$FR" "$PRE" "$H" "$WORK" || exit 1
cd "$WORK" || exit 1
ffmpeg -v error -y -f concat -safe 0 -i frames.txt -i "$AUD" \
  -/vf post_filter.txt -map 0:v -map 1:a \
  -r 30 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest "$OUTMP4" && echo "OK $OUTMP4"
