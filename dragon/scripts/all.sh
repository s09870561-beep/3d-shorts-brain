# all.sh [base]: rebuild (optionally the base too) and bake the animation
cd "/d/3d shorts/dragon/scripts"; B=/d/blender/blender-5.2.4-windows-x64/blender.exe
[ "$1" = base ] && { bash bl.sh build.py 2>&1 | grep -E "rror|line |SAVED|GAS"; }
$B -b --factory-startup "D:/3d shorts/dragon/dragon_base.blend" --python anim.py -- --bake 2>&1 | grep -E "rror|line |BAKED|audio"
