# g4_bench.sh <a-b> <tag>: full-res production benchmark of baked frames + peak VRAM (nvidia-smi 0.5 s)
cd "/d/3d shorts/_temp/dam_build"; OUT="D:/3d shorts/_temp/g4bench"; mkdir -p "$OUT"
( while true; do nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1; sleep 0.5; done ) > "$OUT/$2.vram" & MON=$!
BENCH_FRAMES=$1 /d/blender/blender-5.2.4-windows-x64/blender.exe -b --factory-startup "D:/3d shorts/dam/dam.blend" --python dm_bench.py -- g4 "$OUT" > "$OUT/$2.log" 2>&1
kill $MON; echo "[$2] $(grep -E '^BENCH' "$OUT/$2.log" | tr '\n' ' ') peakVRAM $(sort -n "$OUT/$2.vram" | tail -1) MiB"; grep -E "Error|out of memory" "$OUT/$2.log" | head -3
