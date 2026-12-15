#!/bin/bash
# usage: g2_run.sh <outdir> [pct] [spp] [states...]  -> Gate-2 audit stills, one Blender process each, 3 retries
B=/d/blender/blender-5.2.4-windows-x64/blender.exe
OUT=$1; PCT=${2:-50}; SPP=${3:-8}; shift 3 2>/dev/null; mkdir -p "$OUT"
ALL=${JOBS:-"hook:15:g2v2_01_hook arch_drain:490:g2v2_02_arch_drain wall_hearth:960:g2v2_03_wall_hearth thermal_10ft:1340:g2v2_04_thermal_10ft cozy_payoff:1830:g2v2_05_cozy_payoff"}
for job in $ALL; do
  IFS=: read st fr name <<< "$job"
  if [ $# -gt 0 ] && [[ " $* " != *" $st "* ]]; then continue; fi
  rm -f "$OUT/$name.png"
  for try in 1 2 3; do
    "$B" -b --factory-startup "D:/3d shorts/cave/cave.blend" --python cv_still.py -- $st $fr "$OUT/$name.png" $PCT $SPP > "$OUT/$name.log" 2>&1
    [ -f "$OUT/$name.png" ] && break
    echo "[$st] crash, retry $try"
  done
  grep -E "ZONE_REPORT" "$OUT/$name.log" | sed "s/ZONE_REPORT/[$st]/"
  [ -f "$OUT/$name.png" ] || echo "[$st] FAILED"
done
