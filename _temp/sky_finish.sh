#!/bin/bash
# Sky-bullet v2 finisher (2026-12-19 13:30). Replaces the sky step of queue2.sh:
#  - renders only the changed frames that are still missing (queue2 counted files, so links or failures could fool it)
#  - waits while drive D: has < 400 MB free (it filled up during this render) instead of crashing chunk after chunk
#  - hard-links the 242 unchanged rooftop frames from render_full (no extra space), verifies 1201 frames, muxes
LOG="/d/3d shorts/_temp/queue.log"; B="/d/blender/blender-5.2.4-windows-x64/blender.exe"
say() { echo "$1 $(date +%H:%M)" >> "$LOG"; }
cd "/d/3d shorts/skybullet"
export SKY_OUT="D:\\3d shorts\\skybullet\\render_v2" SKY_ONLY="D:\\3d shorts\\skybullet\\render_v2_frames.json"
missing() { python -c "
import json,os
t=json.load(open('render_v2_frames.json')); print(' '.join(str(f) for f in t if not os.path.exists('render_v2/f%04d.png'%f)))"; }
freemb() { df -m /d | awk 'NR==2{print $4}'; }
say "sky_finish start: $(missing | wc -w) changed frames missing"
for pass in 1 2 3 4; do
  M=$(missing); [ -z "$M" ] && break
  for s in $(seq 1 30 1201); do
    e=$((s+29)); [ $e -gt 1201 ] && e=1201
    need=0; for f in $M; do [ $f -ge $s ] && [ $f -le $e ] && need=1 && break; done
    [ $need -eq 0 ] && continue
    w=0; while [ "$(freemb)" -lt 400 ]; do [ $w -eq 0 ] && say "sky waiting: drive D: has $(freemb) MB free"; w=1; sleep 60; done
    "$B" -b skybullet.blend -P scripts/render_final.py -- $s $e 48 >> render_v2/render.log 2>&1
  done
  say "sky pass $pass done: $(missing | wc -w) missing"
done
M=$(missing)
if [ -n "$M" ]; then say "SKY INCOMPLETE ($(echo $M | wc -w) missing), not muxed"; say ALLDONE; exit 1; fi
python - <<'EOF'
import json, os
t = set(json.load(open("render_v2_frames.json")))
for f in range(1, 1202):
    d = "render_v2/f%04d.png" % f
    if f not in t and not os.path.exists(d): os.link("render_full/f%04d.png" % f, d)
EOF
n=$(ls render_v2/f*.png | wc -l); echo "frames=$n $(date)" > render_v2/DONE.txt; say "sky frames: $n/1201"
unset SKY_OUT SKY_ONLY
if [ "$n" -eq 1201 ]; then
  while [ "$(freemb)" -lt 150 ]; do sleep 60; done
  python scripts/mux_sky.py "D:/3d shorts/skybullet/render_v2" "D:/3d shorts/skybullet/SKYBULLET_FINAL_v2_1080x1920.mp4" --pat "f{:04d}.png" --audio "D:/3d shorts/skybullet/audio/sky_mix_v1.wav" --ass "D:/3d shorts/skybullet/captions/sky_FINAL.ass" >> "$LOG" 2>&1
  say "sky muxed"
fi
say ALLDONE
