#!/bin/bash
# Stall watchdog (2026-12-18): EEVEE sometimes hangs on one frame for 40-105 min without crashing (lucas f214, f299).
# If no new frame PNG appears in the active output folders for 25 min, kill the background (-b) Blender renderers;
# the queue's retry loop restarts the chunk and render_final.py skips frames already written.
# Never touches the GUI Blender (PID in $GUI). Stops when the queue writes ALLDONE.
GUI=18576; LIM=1500; LOG="/d/3d shorts/_temp/queue.log"
DIRS=("/d/3d shorts/lucas/render_full" "/d/3d shorts/dna/render_v2" "/d/3d shorts/skybullet/render_v2")
while ! grep -q ALLDONE "$LOG" 2>/dev/null; do
  sleep 60
  newest=0
  for d in "${DIRS[@]}"; do
    t=$(ls -t "$d"/f*.png 2>/dev/null | head -1); [ -n "$t" ] && m=$(stat -c %Y "$t") && [ "$m" -gt "$newest" ] && newest=$m
  done
  age=$(( $(date +%s) - newest ))
  pids=$(tasklist //FI "IMAGENAME eq blender.exe" //FO CSV //NH 2>/dev/null | tr -d '"' | awk -F, -v g=$GUI '$2!=g{print $2}')
  if [ -n "$pids" ] && [ "$age" -gt "$LIM" ]; then
    echo "watchdog: no new frame for ${age}s, restarting renderer ($pids) $(date +%H:%M)" >> "$LOG"
    for p in $pids; do taskkill //PID $p //F > /dev/null 2>&1; done
    sleep 120
  fi
done
