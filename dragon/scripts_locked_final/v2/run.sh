# run.sh <name> : submits <name>.py to the server and waits for its log
W="/d/3d shorts/_temp/dragon/st"; rm -f "$W/job_$1.log"; cp "$W/$1.py" "$W/tmp_$1"; mv "$W/tmp_$1" "$W/job_$1.py"
for i in $(seq 1 3000); do [ -f "$W/job_$1.log" ] && break; sleep .5; tasklist | grep -q "blender.exe" || { echo DEAD; break; }; done; cat "$W/job_$1.log" | tail -${2:-40}
