#!/bin/bash
# run.sh script.py [blend]
B="/d/blender/blender-5.2.4-windows-x64/blender.exe"; S="D:/3d shorts/stitches/scripts/leg/$1"
"$B" -b ${2:+"$2"} --python-exit-code 3 --python "$S" 2>&1 | grep -v -E "^(Read prefs|Blender [0-9]|Fra:|Saved:|$)|Blender quit|Time:|blendkit|HG_INFO|BlenderMCP|Created history|Deprecation|use_nodes|render  "
