cd "/d/3d shorts/_temp/dragon/st"; touch stop; sleep 2; rm -f stop ready job_*
(/d/blender/blender-5.2.4-windows-x64/blender.exe -b --factory-startup "D:/3d shorts/dragon/dragon_v3_rig.blend" --python srv.py > srv.out 2>&1 &); for i in $(seq 1 100); do [ -f ready ] && break; sleep 1; done; ls ready
