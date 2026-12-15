#!/bin/sh
# Final render with auto-resume after a crash, then assemble MP4 with sound + captions.
cd "/d/3d shorts/tunnel57" || exit 1
F=renders/final_frames; mkdir -p $F
# the 3 earlier test frames were rendered with old settings -> redo them
start=$(date +%s)
for try in 1 2 3 4 5 6; do
  "/d/blender/blender-5.2.4-windows-x64/blender.exe" -b tunnel57.blend --enable-autoexec --python scripts/render_final.py >> renders/final_log.txt 2>&1
  n=$(ls $F | wc -l)
  echo "attempt $try: $n/1365 frames after $(( ($(date +%s)-start)/60 )) min"
  [ "$n" -ge 1365 ] && break
done
[ "$(ls $F | wc -l)" -ge 1365 ] || { echo "RENDER INCOMPLETE"; exit 1; }
sh make_final_video.sh > renders/assemble_log.txt 2>&1 && echo "FINAL VIDEO DONE after $(( ($(date +%s)-start)/60 )) min" || echo "ASSEMBLY FAILED"
