# full rebuild (25 s) + Gate-4 timeline bake; dm_anim must always run on a FRESH build (rest transforms)
cd "/d/3d shorts/_temp/dam_build"; B=/d/blender/blender-5.2.4-windows-x64/blender.exe
$B -b --factory-startup --python dm_build.py > logs/build.log 2>&1; tail -2 logs/build.log | head -1
grep -E "Traceback|Error" logs/build.log | head -5
$B -b --factory-startup "D:/3d shorts/dam/dam.blend" --python dm_anim.py > logs/anim.log 2>&1
grep -E "rror|Traceback|File \"|ANIM|CAMRIG" logs/anim.log | head -12
