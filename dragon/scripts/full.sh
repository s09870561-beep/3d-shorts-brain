# render everything, restarting Blender if it dies
D="/d/3d shorts/_temp/dragon/prev1"; mkdir -p "$D"
for i in $(seq 1 30); do n=$(ls "$D" | wc -l); [ $n -ge 1191 ] && break; echo "== pass $i have $n"; bash "/d/3d shorts/dragon/scripts/rend.sh" 50 16 prev1 1-1191:4,3-1191:4,2-1191:2; done; echo "ALL $(ls "$D" | wc -l)"
