#!/bin/bash
# Queue v2 (2026-12-19 02:20): replaces queue_all.sh after the main pass, which left f606-630 missing.
# A fresh Blender renders its FIRST frame there fine, then crashes (EXCEPTION_ACCESS_VIOLATION in eevee render_read_result)
# on the next one -> render that range one frame per process. f1-300 are already moved to _temp/lucas_oldshake: do NOT move again.
LOG="/d/3d shorts/_temp/queue.log"; B="/d/blender/blender-5.2.4-windows-x64/blender.exe"
say() { echo "$1 $(date +%H:%M)" >> "$LOG"; }
have() { n=0; for f in $(seq $1 $2); do [ -f render_full/f$(printf %04d $f).png ] && n=$((n+1)); done; echo $n; }
cd "/d/3d shorts/lucas"
say "queue2 start (patch 1-300 resumes, then gap 606-630 per frame)"
for s in $(seq 1 30 300); do
  e=$((s+29))
  for t in 1 2 3 4; do
    [ "$(have $s $e)" -eq 30 ] && break
    "$B" -b lucas.blend -P scripts/render_final.py -- $s $e 48 >> render_full/render_patch.log 2>&1
  done
done
say "lucas patch 1-300: $(have 1 300)/300"
for f in $(seq 606 630); do
  for t in 1 2 3; do
    [ "$(have $f $f)" -eq 1 ] && break
    "$B" -b lucas.blend -P scripts/render_final.py -- $f $f 48 >> render_full/render_gap.log 2>&1
  done
done
n=$(have 1 1062); say "lucas frames: $n/1062"
if [ "$n" -eq 1062 ]; then
  python scripts/mux_lucas.py render_full LUCAS_FINAL_1080x1920.mp4 --pat "f{:04d}.png" --audio audio/lucas_mix_v2.wav --ass captions/lucas_FINAL.ass >> "$LOG" 2>&1
  say "lucas muxed"
else
  say "LUCAS INCOMPLETE, not muxed"
fi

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
n=$(ls render_v2/f*.png | wc -l); echo "frames=$n $(date)" > render_v2/DONE.txt; say "dna frames: $n/1129"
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
n=$(ls render_v2/f*.png | wc -l); echo "frames=$n $(date)" > render_v2/DONE.txt; say "sky frames: $n/1201"
unset SKY_OUT SKY_ONLY
python scripts/mux_sky.py "D:/3d shorts/skybullet/render_v2" "D:/3d shorts/skybullet/SKYBULLET_FINAL_v2_1080x1920.mp4" --pat "f{:04d}.png" --audio "D:/3d shorts/skybullet/audio/sky_mix_v1.wav" --ass "D:/3d shorts/skybullet/captions/sky_FINAL.ass" >> "$LOG" 2>&1
say "sky muxed"; say ALLDONE
