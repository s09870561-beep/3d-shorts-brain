#!/bin/bash
LOG="/d/3d shorts/_temp/finish.log"; cd "/d/3d shorts/skybullet"
while [ ! -f render_v2/DONE.txt ]; do sleep 60; done
echo "sky frames $(ls render_v2/f*.png | wc -l) $(date +%H:%M)" >> "$LOG"
python scripts/mux_sky.py "D:/3d shorts/skybullet/render_v2" "D:/3d shorts/skybullet/SKYBULLET_FINAL_v2_1080x1920.mp4" --pat "f{:04d}.png" --audio "D:/3d shorts/skybullet/audio/sky_mix_v1.wav" --ass "D:/3d shorts/skybullet/captions/sky_FINAL.ass" >> "$LOG" 2>&1
echo "sky muxed $(date +%H:%M)" >> "$LOG"
