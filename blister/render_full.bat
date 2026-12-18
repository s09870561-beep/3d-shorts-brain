@echo off
rem resumable: run again to continue. Finished frames are skipped.
cd /d "D:\3d shorts\blister"
set B="C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
set R="D:\3d shorts\blister\scripts\render_full.py"
set SET=foot
%B% -b --factory-startup --python %R% -- 100 48 "D:/3d shorts/blister/render_full/foot" "1-262" >> render_full.log 2>&1
set SET=macro
%B% -b --factory-startup --python %R% -- 100 48 "D:/3d shorts/blister/render_full/macro" "256-640" >> render_full.log 2>&1
set SET=foot
%B% -b --factory-startup --python %R% -- 100 48 "D:/3d shorts/blister/render_full/foot" "630-1098" >> render_full.log 2>&1
echo QUEUEDONE >> render_full.log