# FINAL captions + labels + clock -> sniper/captions/sniper_FINAL.ass and .srt  (same layout the user approved, plus key-word colour)
import json,os,re
B=r"D:\3d shorts\sniper\scripts"; full=open(B+r"\overlay_full.py",encoding="utf8").read(); base=open(B+r"\overlay.py",encoding="utf8").read()
C=r"D:\3d shorts\sniper\captions"; os.makedirs(C,exist_ok=True)
KEY={34:"COR",96:"YEL",240:"YEL",356:"YEL",485:"YEL",493:"YEL",503:"YEL",592:"YEL",602:"YEL",997:"COR",1042:"YEL"}      # first frame of the word -> colour
new='''    k=KEY.get(a) or KEY.get(s); c={"COR":COR,"YEL":YEL}.get(k,"FFFFFF"); s=s+("?" if w["word"].endswith("?") else "")
    txt(a,b,540,1330,s,116 if k else 104,c,pop=False)'''
assert base.count("    txt(a,b,540,1330,s,104,pop=False)")==1
KEY.update({"Misses":"YEL","Again":"COR"})
patched=base.replace("    txt(a,b,540,1330,s,104,pop=False)",new)
code=full.replace(r'src=open(r"D:\3d shorts\sniper\scripts\overlay.py",encoding="utf8").read()','src=patched').replace(r'open(R+r"\previews\v2_full.ass"','open(os.path.join(C,"sniper_FINAL.ass")')
assert "src=patched" in code and "sniper_FINAL.ass" in code
exec(code)
# upload subtitles: one sentence per cue, split at 42 characters
def st(t): ms=int(round(t*1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
cues=[];cur=[]
for w in W:
    if cur and len(" ".join(x["word"] for x in cur+[w]))>42: cues.append(cur);cur=[]
    cur.append(w)
    if w["word"][-1] in ".?!": cues.append(cur);cur=[]
if cur: cues.append(cur)
open(C+r"\sniper_FINAL_en.srt","w",encoding="utf8").write("\n".join(f"{i+1}\n{st(c[0]['start'])} --> {st(min(c[-1]['end']+.15,cues[i+1][0]['start'] if i+1<len(cues) else 39.5))}\n{' '.join(x['word'] for x in c)}\n" for i,c in enumerate(cues)))
print(len(cues),"srt cues; coloured:",[(w["word"],w["frame_start"]) for w in W if KEY.get(w["frame_start"]) or KEY.get(w["word"].strip(".,?!").capitalize())])
