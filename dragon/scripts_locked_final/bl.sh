# bl.sh <script.py> [args]: run a script in background blender, errors only + our prints
/d/blender/blender-5.2.4-windows-x64/blender.exe -b --factory-startup --python "$1" -- "${@:2}" 2>&1 | grep -vE "^(Fra|Saved| Time|$)|DeprecationWarning|render +\| Saved|Shadow buffer|^Blender|read_homefile"
