# usage: tighten.sh in.wav out.wav pad_seconds
IN=$1; OUT=$2; PAD=$3
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
ffmpeg -hide_banner -i "$IN" -af silencedetect=noise=-40dB:d=0.22 -f null - 2>&1 | grep -oE "silence_(start|end): [0-9.]+" | awk '{print $2}' > /tmp_sil.txt 2>/dev/null || true
