# assemble.sh <out name> : graded frames + captions + mix -> dragon/previews/<name>.mp4 (and a copy without captions)
cd "/d/3d shorts/_temp/dragon" || exit 1; mkdir -p fonts; cp -n ../sniper/fonts/Montserrat-ExtraBold.ttf fonts/; cp "/d/3d shorts/dragon/captions/dragon_preview.ass" cap.ass
python "D:/3d shorts/dragon/scripts/post.py" prev1 prev1_post; n=$(ls prev1_post/f_????.png | wc -l); [ "$n" = 1191 ] || { echo "frames: $n"; exit 1; }
P="/d/3d shorts/dragon/previews"; C="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"; V="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:v libx264 -preset slow -crf 15 -c:a aac -b:a 256k -frames:v 1191 -movflags +faststart"
ffmpeg -y -v error -framerate 30 -start_number 1 -i prev1_post/f_%04d.png -i "/d/3d shorts/dragon/audio/dragon_mix_preview.wav" -vf "ass=cap.ass:fontsdir=fonts,$C" $V "$P/$1.mp4"
ffmpeg -y -v error -framerate 30 -start_number 1 -i prev1_post/f_%04d.png -i "/d/3d shorts/dragon/audio/dragon_mix_preview.wav" -vf "$C" $V "$P/$1_no_captions.mp4"
for f in "$P/$1"*.mp4; do ls -la "$f"; ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -of csv "$f"; done
