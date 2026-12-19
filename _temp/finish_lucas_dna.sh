#!/bin/bash
# Waits for each render, checks the frame count, builds the finals (sniper captions via libass). Log: _temp/finish.log
LOG="/d/3d shorts/_temp/finish.log"
cd "/d/3d shorts/lucas"
while [ ! -f render_full/DONE.txt ]; do sleep 60; done
n=$(ls render_full/f*.png | wc -l); echo "lucas frames $n $(date +%H:%M)" >> "$LOG"
python scripts/mux_lucas.py render_full LUCAS_FINAL_1080x1920.mp4 --pat "f{:04d}.png" --audio audio/lucas_mix_v2.wav --ass captions/lucas_FINAL.ass >> "$LOG" 2>&1
echo "lucas muxed $(date +%H:%M)" >> "$LOG"
cd "/d/3d shorts/dna"
while [ ! -f render_v2/DONE.txt ]; do sleep 60; done
n=$(ls render_v2/f*.png | wc -l); echo "dna frames $n $(date +%H:%M)" >> "$LOG"
python scripts/mux_preview.py render_v2 previews/DNA_FINAL_v2_1080x1920.mp4 --final --audio audio/dna_mix_v1.wav --ass captions/dna_FINAL.ass >> "$LOG" 2>&1
echo "dna muxed $(date +%H:%M)" >> "$LOG"; echo ALLDONE >> "$LOG"
