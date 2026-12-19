# Phrase subtitles (SRT) from the locked word timings, for YouTube search.
import json
d=json.load(open(r"D:\3d shorts\ripcurrent\ripcurrent_timestamps.json"))
W=d["words"]
def ts(t):
    ms=int(round(t*1000));h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"
cues=[];cur=[]
for w in W:
    cur.append(w)
    if w["word"][-1] in ".,?!" or w["word"].endswith("..."):
        if len(cur)>6: h=(len(cur)+1)//2;cues+=[cur[:h],cur[h:]]
        else: cues.append(cur)
        cur=[]
if cur: cues.append(cur)
out=[]
for i,c in enumerate(cues):
    a=c[0]["start"];b=cues[i+1][0]["start"] if i+1<len(cues) and cues[i+1][0]["start"]-c[-1]["end"]<.6 else c[-1]["end"]+.25
    out.append(f"{i+1}\n{ts(a)} --> {ts(b)}\n{' '.join(x['word'] for x in c)}\n")
open(r"D:\3d shorts\ripcurrent\ripcurrent_captions.srt","w",encoding="utf-8").write("\n".join(out))
print(len(cues))
