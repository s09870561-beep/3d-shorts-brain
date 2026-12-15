# run.sh <name> : reads a job from stdin, sends it to the server, prints its log.  run.sh start : (re)starts the server
W="/d/3d shorts/_temp/splinter/st"; cd "$W"
if [ "$1" = start ]; then touch stop; sleep 1.5; rm -f stop ready job_*; (/d/blender/blender-5.2.4-windows-x64/blender.exe -b --factory-startup --python "D:/3d shorts/splinter/scripts/srv.py" > srv.out 2>&1 &); for i in $(seq 60); do [ -f ready ] && break; sleep 1; done; ls ready; exit; fi
rm -f job_$1.*; cat > tmp_$1; mv tmp_$1 job_$1.py
for i in $(seq 1 1100); do [ -f job_$1.log ] && break; sleep .5; done; tail -${2:-40} job_$1.log || { echo NO LOG; tail -5 srv.out; }
