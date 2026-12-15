#!/bin/bash
cd "/d/3d shorts/basement"; mkdir -p previews/final_qa
for f in basement_FINAL.mp4 basement_CLEAN_NO_CAPTIONS.mp4; do
  echo "== $f"
  ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_read_frames,profile,level,pix_fmt,color_space -of default=nw=1 "$f" | tr '\n' ' '; echo
  ffprobe -v error -show_entries format=duration,size,bit_rate -of default=nw=1 "$f" | tr '\n' ' '; echo
  ffprobe -v error -select_streams a:0 -show_entries stream=codec_name,sample_rate,channels,duration -of default=nw=1 "$f" | tr '\n' ' '; echo
  ffmpeg -hide_banner -nostats -i "$f" -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -A14 Summary | grep -E "I:|LRA:|Peak:" | tr -s ' ' | tr '\n' ' '; echo
done
ffmpeg -y -hide_banner -loglevel error -i basement_FINAL.mp4 -vf "select=eq(n\,504)" -vframes 1 previews/final_qa/qa_v2_f505_single40tons.png
ffmpeg -y -hide_banner -loglevel error -i basement_FINAL.mp4 -vf "select=eq(n\,884)" -vframes 1 previews/final_qa/qa_v2_f885_clean_backfill.png
ls -la previews/final_qa | grep qa_v2
