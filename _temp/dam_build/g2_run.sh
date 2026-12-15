#!/bin/bash
# usage: g2_run.sh <outdir> <pct> <spp> [states...]  -> one fresh Blender process per still, peak VRAM + RAM sampled, 2 retries
B=/d/blender/blender-5.2.4-windows-x64/blender.exe
OUT=$1; PCT=${2:-50}; SPP=${3:-16}; shift 3; mkdir -p "$OUT"
ALL=${JOBS:-"river_valley:cine_01_river_valley pressure_cutaway:cine_02_pressure_cutaway gravity_turbine:cine_03_gravity_turbine village_payoff:cine_04_village_payoff"}
cd "/d/3d shorts/_temp/dam_build" || exit 9
for job in $ALL; do
  IFS=: read st name <<< "$job"
  if [ $# -gt 0 ] && [[ " $* " != *" $st "* ]]; then continue; fi
  rm -f "$OUT/$name.png"
  for try in 1 2 3; do
    ( while true; do nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1; sleep 0.5; done ) > "$OUT/$name.vram" &
    MON=$!
    typeperf "\Memory\Committed Bytes" "\Process(blender)\Private Bytes" -si 1 > "$OUT/$name.mem" 2>/dev/null &
    TP=$!; s0=$(date +%s)
    "$B" -b --factory-startup "D:/3d shorts/dam/dam.blend" --python dm_still.py -- $st "$OUT/$name.png" $PCT $SPP ${POSE:--} ${FLOW:-1.3} > "$OUT/$name.log" 2>&1
    s1=$(date +%s); kill $MON $TP 2>/dev/null; taskkill //F //IM typeperf.exe >/dev/null 2>&1
    [ -f "$OUT/$name.png" ] && break
    echo "[$st] crash, retry $try"; grep -E "Error|EXCEPTION|out of memory|Malloc" "$OUT/$name.log" | tail -3
    [ -n "$NORETRY" ] && break
  done
  PRAM=$(tr -d '"' < "$OUT/$name.mem" | awk -F, 'NR>2 && $3+0>m {m=$3+0} NR>2 && $2+0>c {c=$2+0} END {printf "procRAM %.0f MiB commit %.0f MiB", m/1048576, c/1048576}')
  echo "[$st] wall $((s1-s0))s peakVRAM $(sort -n "$OUT/$name.vram" | tail -1) MiB $PRAM | $(grep -E '^STILL' "$OUT/$name.log")"
done
