# g5b_audition.sh <audio.wav> <out.mp4>: preview picture (Gate-4 animatic f1-1219 + finale clip f1220-1560) + audio + ALL-CAPS captions
P="D:/3d shorts/dam/previews"; cd "/d/3d shorts/dam/captions"
/d/ffmpeg/bin/ffmpeg -y -hide_banner -loglevel error -i "$P/gate4/dam_gate4_animatic.mp4" -i "$P/gate4_fix/dam_finale_check.mp4" -i "$1" \
  -filter_complex "[0:v]trim=end_frame=1219,setpts=PTS-STARTPTS[a];[1:v]trim=end_frame=341,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0,fps=30,subtitles=dam_captions.ass:fontsdir=fonts,format=yuv420p[v]" \
  -map "[v]" -map 2:a -frames:v 1560 -c:v libx264 -profile:v high -crf 18 -preset veryfast -c:a aac -b:a 320k -ar 48000 -movflags +faststart "$2"
/d/ffmpeg/bin/ffprobe -v error -count_frames -show_entries stream=codec_type,nb_read_frames,duration -of compact "$2"
