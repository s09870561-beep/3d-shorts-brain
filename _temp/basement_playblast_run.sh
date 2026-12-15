#!/bin/bash
B="/d/blender/blender-5.2.4-windows-x64/blender.exe"; F="D:/3d shorts/basement/basement.blend"
cd "/d/3d shorts/_temp"; mkdir -p playblast_frames; : > playblast_log.txt
for s in $(seq 1 220 2200); do
  e=$((s+219)); [ $e -gt 2200 ] && e=2200
  t0=$(date +%s)
  "$B" -b "$F" --python basement_playblast_settings.py -s $s -e $e -a > "playblast_chunk_$s.log" 2>&1
  echo "chunk $s-$e rc=$? $(( $(date +%s)-t0 ))s frames=$(ls playblast_frames | wc -l)" >> playblast_log.txt
done
echo DONE >> playblast_log.txt
