# Gate-4 animatic: 360x640 / 4 spp / RT off / MB off (in-memory overrides only), resumable 200-frame chunks, then mux VO
cd "/d/3d shorts/_temp/dam_build"; OUT="D:/3d shorts/_temp/g4anim"; mkdir -p "$OUT"
B=/d/blender/blender-5.2.4-windows-x64/blender.exe
for s in $(seq 1 200 1560); do
  e=$((s+199)); [ $e -gt 1560 ] && e=1560
  for try in 1 2 3; do
    MISS=$(python -c "import os;print(','.join(str(f) for f in range($s,$e+1) if not os.path.exists(r'$OUT/f%04d.png'%f)))")
    [ -z "$MISS" ] && break
    t0=$(date +%s); "$B" -b --factory-startup "D:/3d shorts/dam/dam.blend" --python dm_animatic.py -- anim "$OUT" "$MISS" > "logs/anim_$s.log" 2>&1
    echo "chunk $s-$e try $try $(( $(date +%s)-t0 ))s $(grep -c '^RENDER' logs/anim_$s.log) frames"
  done
done
N=$(ls "$OUT"/f*.png | wc -l); echo "frames $N"
/d/ffmpeg/bin/ffmpeg -loglevel error -y -framerate 30 -start_number 1 -i "$OUT/f%04d.png" -i "D:/3d shorts/dam/dam_vo.wav" \
  -map 0:v -map 1:a -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -t 52.0 -movflags +faststart \
  "D:/3d shorts/dam/previews/gate4/dam_gate4_animatic.mp4" && echo MUXED
