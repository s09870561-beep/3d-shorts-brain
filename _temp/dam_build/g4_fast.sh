# Option C animatic: 3 resumable chunks (odd frames 1..1559), then 15 fps -> 30 fps mux with the locked VO
cd "/d/3d shorts/_temp/dam_build"; OUT="D:/3d shorts/_temp/g4animC"; B=/d/blender/blender-5.2.4-windows-x64/blender.exe
for r in "1 519" "521 1039" "1041 1559"; do set -- $r
  for try in 1 2 3; do
    python -c "import os,sys;[os.remove(p) for p in [r'$OUT/f%04d.png'%f for f in range($1,$2+1,2)] if os.path.exists(p) and os.path.getsize(p)==0]" 2>/dev/null
    MISS=$(python -c "import os;print(sum(1 for f in range($1,$2+1,2) if not os.path.exists(r'$OUT/f%04d.png'%f)))")
    [ "$MISS" = "0" ] && break
    t0=$(date +%s); "$B" -b --factory-startup "D:/3d shorts/dam/dam.blend" --python dm_animatic_fast.py -- "$OUT" $1 $2 2 > "logs/animC_$1.log" 2>&1
    echo "chunk $1-$2 try $try $(( $(date +%s)-t0 ))s $(grep -c '^RENDER' logs/animC_$1.log) frames"
  done
done
python - <<'PY'
import os
src = r"D:/3d shorts/_temp/g4animC"; dst = src + "_seq"; os.makedirs(dst, exist_ok=True)
for i, f in enumerate(range(1, 1560, 2)):
    p = os.path.join(src, "f%04d.png" % f); q = os.path.join(dst, "s%04d.png" % i)
    if os.path.exists(q): os.remove(q)
    os.link(p, q)
print("seq", i + 1)
PY
/d/ffmpeg/bin/ffmpeg -loglevel error -y -framerate 15 -start_number 0 -i "D:/3d shorts/_temp/g4animC_seq/s%04d.png" -i "D:/3d shorts/dam/dam_vo.wav" \
  -map 0:v -map 1:a -vf "fps=30" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -t 52.0 -movflags +faststart \
  "D:/3d shorts/dam/previews/gate4/dam_gate4_animatic.mp4" && echo MUXED
