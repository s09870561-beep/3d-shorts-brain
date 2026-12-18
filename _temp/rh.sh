B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
cd "/d/3d shorts"
"$B" -b "D:/3d shorts/skintag/skintag_$1.blend" --python "D:/3d shorts/skintag/scripts/render_anim.py" -- "$1" $2 $3 "D:/3d shorts/skintag/$4" "$5" $6 > "_temp/rh_$1.txt" 2>&1
