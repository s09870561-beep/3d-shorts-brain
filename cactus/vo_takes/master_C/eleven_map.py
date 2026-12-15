"""ElevenLabs character alignment of cactus_s37 -> word starts on the locked master timeline (through master_C edits). Writes C_eleven.json."""
import json,re,numpy as np
d=json.load(open('../natural/cactus_s37.json'));a=d['alignment'];ch=a['characters'];cs=a['character_start_times_seconds'];ce=a['character_end_times_seconds']
txt="".join(ch);k=txt.index(']')+1
W=[];i=k
while i<len(ch):
    if ch[i].strip():
        j=i
        while j<len(ch) and ch[j].strip():j+=1
        W.append((txt[i:j],cs[i],ce[j-1]));i=j
    else:i+=1
M=json.load(open('C_meta.json'));L=M['lead_trim_s'];E=M['edits']  # (a,b,removed,c0)
def mp(t):
    return t-L-sum(r for a,b,r,c0 in E if t>c0)
out=[dict(w=w,s=round(mp(s),3),e=round(mp(e),3)) for w,s,e in W]
json.dump(out,open('C_eleven.json','w'),indent=0)
wh=json.load(open('C_whisper.json'))
print(len(out),len(wh))
diff=[o['s']-h['s'] for o,h in zip(out,wh)]
print('median eleven-whisper',np.median(diff).round(3))
for n,(o,h,dd) in enumerate(zip(out,wh,diff)):print(n,o['w'],h['w'],o['s'],h['s'],round(dd,3))
