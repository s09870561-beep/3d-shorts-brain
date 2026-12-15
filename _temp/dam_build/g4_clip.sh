# 12 s option-C verification clip f1220-1560 (every 2nd frame -> 30 fps) + matching VO slice
cd "/d/3d shorts/_temp/dam_build"; OUT="D:/3d shorts/_temp/g4clip"; B=/d/blender/blender-5.2.4-windows-x64/blender.exe
for try in 1 2 3; do
  python -c "import os,glob;[os.remove(p) for p in glob.glob(r'$OUT/f*.png') if os.path.getsize(p)==0]" 2>/dev/null
  MISS=$(python -c "import os;print(sum(1 for f in range(1220,1561,2) if not os.path.exists(r'$OUT/f%04d.png'%f)))")
  [ "$MISS" = "0" ] && break
  "$B" -b --factory-startup "D:/3d shorts/dam/dam.blend" --python dm_animatic_fast.py -- "$OUT" 1220 1560 2 > logs/clip_$try.log 2>&1
  echo "try $try: $(grep -c '^RENDER' logs/clip_$try.log) frames $(grep -o 'DONE.*' logs/clip_$try.log)"
done
python - <<'PY'
import os
src = r"D:/3d shorts/_temp/g4clip"; dst = src + "_seq"; os.makedirs(dst, exist_ok=True)
for i, f in enumerate(range(1220, 1561, 2)):
    q = os.path.join(dst, "s%04d.png" % i)
    if os.path.exists(q): os.remove(q)
    os.link(os.path.join(src, "f%04d.png" % f), q)
print("seq", i + 1)
PY
mkdir -p "D:/3d shorts/dam/previews/gate4_fix"
/d/ffmpeg/bin/ffmpeg -loglevel error -y -framerate 15 -i "D:/3d shorts/_temp/g4clip_seq/s%04d.png" -ss 40.6333 -t 11.3667 -i "D:/3d shorts/dam/dam_vo.wav" \
  -map 0:v -map 1:a -vf "fps=30" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -t 11.3667 -movflags +faststart \
  "D:/3d shorts/dam/previews/gate4_fix/dam_finale_check.mp4" && echo MUXED
