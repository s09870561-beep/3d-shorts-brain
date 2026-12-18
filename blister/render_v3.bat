@echo off
rem resumable: run again to continue. Finished frames are skipped. Every part is tried up to 4 times in case Blender crashes.
cd /d "D:\3d shorts\blister"
set B="C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
set R="D:\3d shorts\blister\scripts\render_full.py"
for %%T in (1 2 3 4) do (
  set SET=foot
  %B% -b --factory-startup --python %R% -- 100 48 "D:/3d shorts/blister/render_v3/foot" "1-262" >> render_v3.log 2>&1
  set SET=macro
  %B% -b --factory-startup --python %R% -- 100 48 "D:/3d shorts/blister/render_v3/macro" "256-640" >> render_v3.log 2>&1
  set SET=foot
  %B% -b --factory-startup --python %R% -- 100 48 "D:/3d shorts/blister/render_v3/foot" "630-1098" >> render_v3.log 2>&1
)
echo QUEUEDONE >> render_v3.log
