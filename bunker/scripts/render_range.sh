#!/usr/bin/env bash
# Crash-proof range render: one fresh Blender per frame, skip finished frames, retry failures.
# usage: render_range.sh <settings.py> <out_dir> <start> <end>
B="/d/blender/blender-5.2.4-windows-x64/blender.exe"
S="$1"; OUT="$2"; A="$3"; Z="$4"
cd "/d/3d shorts/bunker"
for f in $(seq "$A" "$Z"); do
  p="$OUT/f_$(printf %04d $f).jpg"
  for try in 1 2 3; do
    [ -s "$p" ] && break
    "$B" -b bunker.blend --python "$S" -f "$f" > /dev/null 2>&1
  done
  [ -s "$p" ] && echo "f$f ok" || echo "f$f FAILED"
done
