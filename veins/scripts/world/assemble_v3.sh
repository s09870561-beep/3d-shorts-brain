#!/bin/bash
# assemble_v3.sh <render_root> <out_prefix> [mix.wav]
# post composites -> <render_root>/final/f_####.png, then <out_prefix>_no_captions.mp4 and <out_prefix>.mp4 (captions burned in)
set -e
ROOT="$1"; OUTP="$2"; MIX="${3:-/d/3d shorts/veins/audio/veins_mix_v3.wav}"
cd "/d/3d shorts/veins"
python scripts/world/post_v3.py "$ROOT" "$ROOT/final"
python scripts/world/captions_v3.py
FONTS="D\:/3d shorts/assets/fonts/montserrat"
ENC="-c:v libx264 -preset slow -crf 16 -profile:v high -level 4.2 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 320k -movflags +faststart"
SC=$(python -c "from PIL import Image; import sys; im=Image.open(sys.argv[1]); print('1' if im.size==(1080,1920) else '0')" "$ROOT/final/f_0001.png")
VF="scale=1080:1920:flags=lanczos:out_color_matrix=bt709"
ffmpeg -v error -y -framerate 30 -start_number 1 -i "$ROOT/final/f_%04d.png" -i "$MIX" -frames:v 1076 -vf "$VF" $ENC -shortest "${OUTP}_no_captions.mp4"
ffmpeg -v error -y -framerate 30 -start_number 1 -i "$ROOT/final/f_%04d.png" -i "$MIX" -frames:v 1076 \
  -vf "$VF,subtitles='D\:/3d shorts/veins/captions/veins_v3.ass':fontsdir='$FONTS'" $ENC -shortest "${OUTP}.mp4"
ls -la "${OUTP}"*.mp4
