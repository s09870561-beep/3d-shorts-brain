#!/bin/bash
T="/d/3d shorts/_temp/leg_anim"; S="/d/3d shorts/stitches"
until [ -f "$T/ALLDONE" ]; do sleep 4; done
cd "$S/scripts/leg"; rm -f "$T"/half/f_025[789].png "$T"/half/f_026[01].png; FA=257 FB=261 ./run.sh render_anim.py "D:/3d shorts/stitches/leg_anim.blend" | tail -1
cd "$T"; ls half/f_*.png | wc -l; python blend.py && python flow.py
cd "$S/audio"; python mix_st.py v1 2>&1 | tail -2
python "$S/scripts/leg/post_leg.py" "D:/3d shorts/_temp/leg_anim/final" "f_%04d.png"
cd "$S"; mkdir -p "$T/fonts"; find "/d/3d shorts/assets/fonts" -iname "*.ttf" -exec cp {} "$T/fonts/" \; ; cp captions/stitches.ass "$T/st.ass"; cd "$T"
enc() { ffmpeg -v error -y -framerate 30 -i final/f_%04d.png -i "$S/audio/stitches_mix_v1.wav" -vf "$1" -c:v libx264 -crf 15 -preset slow -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -frames:v 780 -movflags +faststart "$2"; }
enc "subtitles=st.ass:fontsdir=fonts,scale=out_color_matrix=bt709,format=yuv420p" "$S/previews/leg_preview_half_v1.mp4"
enc "scale=out_color_matrix=bt709,format=yuv420p" "$S/previews/leg_preview_half_v1_no_captions.mp4"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 "$S/previews/leg_preview_half_v1.mp4"; echo FINISHED
