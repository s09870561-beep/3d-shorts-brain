#!/bin/bash
# One GPU queue (2026-12-18 evening). Log: _temp/queue.log
#  1. wait for the Lucas main pass (render_full/DONE.txt)
#  2. Lucas patch: f1-300 were rendered with the old 9-20 Hz camera shake (barcode eyes under motion blur) -> re-render with the new sway
#  3. Lucas final mux (sniper captions, sound v2)
#  4. DNA v2 partial render (render_v2_frames.json) + copy unchanged frames + final mux
#  5. Sky-bullet v2 partial render + copy unchanged frames + final mux
LOG="/d/3d shorts/_temp/queue.log"; B="/d/blender/blender-5.2.4-windows-x64/blender.exe"
say() { echo "$1 $(date +%H:%M)" >> "$LOG"; }
cd "/d/3d shorts/lucas"
while [ ! -f render_full/DONE.txt ]; do sleep 60; done
say "lucas main pass done: $(ls render_full/f*.png | wc -l) frames"
mkdir -p "/d/3d shorts/_temp/lucas_oldshake"
for f in $(seq 1 300); do p=$(printf "f%04d.png" $f); [ -f render_full/$p ] && mv render_full/$p "/d/3d shorts/_temp/lucas_oldshake/$p"; done
for s in $(seq 1 30 300); do
  e=$((s+29))
  for t in 1 2 3; do
    "$B" -b lucas.blend -P scripts/render_final.py -- $s $e 48 >> render_full/render_patch.log 2>&1
    n=0; for f in $(seq $s $e); do [ -f render_full/f$(printf %04d $f).png ] && n=$((n+1)); done
    [ $n -eq 30 ] && break
  done
done
n=$(ls render_full/f*.png | wc -l); say "lucas patch done: $n frames"
python scripts/mux_lucas.py render_full LUCAS_FINAL_1080x1920.mp4 --pat "f{:04d}.png" --audio audio/lucas_mix_v2.wav --ass captions/lucas_FINAL.ass >> "$LOG" 2>&1
say "lucas muxed"

cd "/d/3d shorts/dna"; mkdir -p render_v2
for pass in 1 2 3 4; do
  for s in $(seq 1 40 1129); do
    e=$((s+39)); [ $e -gt 1129 ] && e=1129
    "$B" -b dna.blend -P scripts/render_v2.py -- $s $e 64 >> render_v2/blender.log 2>&1
  done
  n=$(ls render_v2/f*.png 2>/dev/null | wc -l); say "dna pass $pass: $n"
  [ "$n" -ge 865 ] && break
done
for f in $(seq 1 1129); do p=$(printf "f%04d.png" $f); [ -f render_v2/$p ] || cp render_full/$p render_v2/$p; done
echo "frames=$(ls render_v2/f*.png | wc -l) $(date)" > render_v2/DONE.txt
python scripts/mux_preview.py render_v2 previews/DNA_FINAL_v2_1080x1920.mp4 --final --audio audio/dna_mix_v1.wav --ass captions/dna_FINAL.ass >> "$LOG" 2>&1
say "dna muxed"

cd "/d/3d shorts/skybullet"; mkdir -p render_v2
export SKY_OUT="D:\\3d shorts\\skybullet\\render_v2" SKY_ONLY="D:\\3d shorts\\skybullet\\render_v2_frames.json"
for pass in 1 2 3; do
  for s in $(seq 1 30 1201); do
    e=$((s+29)); [ $e -gt 1201 ] && e=1201
    "$B" -b skybullet.blend -P scripts/render_final.py -- $s $e 48 >> render_v2/render.log 2>&1
  done
  n=$(ls render_v2/f*.png 2>/dev/null | wc -l); say "sky pass $pass: $n"
  [ "$n" -ge 959 ] && break
done
for f in $(seq 1 1201); do p=$(printf "f%04d.png" $f); [ -f render_v2/$p ] || cp render_full/$p render_v2/$p; done
echo "frames=$(ls render_v2/f*.png | wc -l) $(date)" > render_v2/DONE.txt
unset SKY_OUT SKY_ONLY
python scripts/mux_sky.py "D:/3d shorts/skybullet/render_v2" "D:/3d shorts/skybullet/SKYBULLET_FINAL_v2_1080x1920.mp4" --pat "f{:04d}.png" --audio "D:/3d shorts/skybullet/audio/sky_mix_v1.wav" --ass "D:/3d shorts/skybullet/captions/sky_FINAL.ass" >> "$LOG" 2>&1
say "sky muxed"; say ALLDONE
