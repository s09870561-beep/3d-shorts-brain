#!/bin/sh
# Assemble rendered frames + word-by-word captions into the 8s sample.
cd "/d/3d shorts" || exit 1
# word|start|end (seconds)
WORDS="You|0.2|0.6
Dig|0.6|1.0
A|1.0|1.3
Deep|1.3|1.8
Hole|1.8|2.3
In|2.3|2.6
Your|2.6|3.0
Yard|3.0|3.8
Toss|3.8|4.2
The|4.2|4.5
Dirt|4.5|4.9
Aside|4.9|5.7
Put|5.7|6.1
A|6.1|6.4
Lid|6.4|6.9
On|6.9|7.3
It|7.3|8.0"
FONT="C\\:/Windows/Fonts/seguibl.ttf"
F=""
IFS='
'
for line in $WORDS; do
  w=${line%%|*}; rest=${line#*|}; s=${rest%%|*}; e=${rest#*|}
  F="$F,drawtext=fontfile='$FONT':text='$w':fontsize=58:fontcolor=white:borderw=6:bordercolor=black:x=(w-tw)/2:y=h*0.43:enable='between(t,$s,$e)'"
done
F=${F#,}
ffmpeg -y -v error -framerate 30 -i renders/sample_frames/f_%04d.png -vf "$F" \
  -c:v libx264 -pix_fmt yuv420p -crf 18 renders/bunker_sample_8s.mp4 && echo DONE
