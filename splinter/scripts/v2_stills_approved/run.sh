# run.sh start : (re)start the v2 server.  run.sh <name> < job : run a job and print its log
W="/d/3d shorts/_temp/splinter/v2/st"; cd "$W"
if [ "$1" = start ]; then touch stop; sleep 2; rm -f stop ready job_*; (/d/blender/blender-5.2.4-windows-x64/blender.exe -b --factory-startup --python "D:/3d shorts/splinter/scripts/v2/srv.py" > srv.out 2>&1 &); for i in $(seq 60); do [ -f ready ] && break; sleep 1; done; ls ready; exit; fi
rm -f job_$1.*; cat > tmp_$1; mv tmp_$1 job_$1.py
for i in $(seq 1 1100); do [ -f job_$1.log ] && break; sleep .5; done; tail -${2:-40} job_$1.log || { echo NO LOG; tail -5 srv.out; }
