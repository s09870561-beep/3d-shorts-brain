#!/bin/bash
# usage: g2_run.sh <outdir> [pct] [spp] [states...] -> Gate-2 stills, one Blender process each, 3 retries; makes sheet.jpg
B=/d/blender/blender-5.2.4-windows-x64/blender.exe
OUT=$1; PCT=${2:-50}; SPP=${3:-8}; shift 3 2>/dev/null; mkdir -p "$OUT"
ALL=${JOBS:-"river:g2_01_river_valley pressure:g2_02_pressure_cutaway gravity:g2_03_gravity_turbine payoff:g2_04_village_payoff"}
for job in $ALL; do
  IFS=: read st name <<< "$job"
  if [ $# -gt 0 ] && [[ " $* " != *" $st "* ]]; then continue; fi
  rm -f "$OUT/$name.png"
  for try in 1 2 3; do
    "$B" -b --factory-startup "D:/3d shorts/dam/dam.blend" --python dm_still.py -- $st "$OUT/$name.png" $PCT $SPP > "$OUT/$name.log" 2>&1
    [ -f "$OUT/$name.png" ] && break
    echo "[$st] crash, retry $try"
  done
  grep -E "ZONE_REPORT|Error|Traceback" "$OUT/$name.log" | sed "s/ZONE_REPORT/[$st]/"
  [ -f "$OUT/$name.png" ] || echo "[$st] FAILED"
done
