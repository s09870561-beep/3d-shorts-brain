#!/bin/sh
# Final edit: [cold-open hook = frames 990-1071] + [film = frames 1-1365] + master audio + captions/graphics
cd "/d/3d shorts/tunnel57/renders" || exit 1
ffmpeg -y -framerate 30 -start_number 829 -i final_frames/f_%04d.png \
       -framerate 30 -start_number 1 -i final_frames/f_%04d.png \
       -i "/d/3d shorts/audio/Tunnel57_FINAL_AUDIO_v2.wav" \
  -filter_complex "[0:v]trim=end_frame=82,setpts=PTS-STARTPTS[h];[1:v]trim=end_frame=1365,setpts=PTS-STARTPTS[m];[h][m]concat=n=2:v=1:a=0[v]" \
  -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -c:a aac -b:a 320k -shortest _concat.mp4 || exit 1
ffmpeg -y -i _concat.mp4 -/vf overlays_1920.txt -map 0:v -map 0:a -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -c:a copy Tunnel57_FINAL.mp4 && rm -f _concat.mp4
