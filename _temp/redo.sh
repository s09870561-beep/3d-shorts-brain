cd "/d/3d shorts"
bash _temp/rh.sh arm 100 32 render_full "34-37" force
while [ "$(powershell -NoProfile -Command "@(Get-CimInstance Win32_Process -Filter \"Name='blender.exe'\" | Where-Object { \$_.CommandLine -match 'render_anim.py' }).Count")" != "0" ]; do sleep 20; done
echo "main macro run ended: $(ls skintag/render_full/macro_*.ok | wc -l)/643"; grep -a "ALLDONE\|Error" _temp/rh_macro.txt
bash _temp/rh.sh macro 100 32 render_full "110-690,774-835"; grep -a "ALLDONE\|Error" _temp/rh_macro.txt
bash _temp/rh.sh macro 100 32 render_full "$(cat _temp/redo.txt)" force; grep -a "ALLDONE\|Error" _temp/rh_macro.txt
rm -f _temp/awake.flag; echo "redo finished"
