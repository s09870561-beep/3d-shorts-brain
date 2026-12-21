#!/bin/bash
BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; [ -x "$BL" ] || BL="/d/blender/blender-5.2.4-windows-x64/blender.exe"
# preview: state dump -> fill evens -> post -> assemble (VO only + captions)   run from the project root
set -e
P="D:/3d shorts/snowsniper"
"$BL" -b "$P/snowsniper.blend" --python "$P/scripts/state_dump.py" -- "$P/overlay_state.json" > "$P/_prev/state_log.txt" 2>&1 || true
grep "STATE DONE" "$P/_prev/state_log.txt"
python "$P/scripts/fill_evens.py" "$P/_prev/raw" 1053
python "$P/scripts/post.py" "$P/_prev/raw" "$P/_prev/post" "$P/overlay_state.json"
python snowsniper/scripts/assemble.py "$P/_prev/post" snowsniper/previews/SNOWSNIPER_preview_v1.mp4 snowsniper/snowsniper_vo_LOCKED.wav --up 2 --crf 20
