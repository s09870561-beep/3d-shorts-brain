# one word at a time, Title Case, white; key words coloured. 70 % height so the flap is never covered
import json,os
R="D:/3d shorts/dragon/"; W=json.load(open(R+"dragon_timestamps.json"))["words"]; os.makedirs(R+"captions",exist_ok=True)
ts=lambda f:(lambda cs:f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}")(int(round(((f-1)/30+.002)*100)))
KEY={51:"FF9A3C",95:"FF9A3C",172:"FFC92E",247:"FFFFFF",253:"5FD8F0",290:"FF9A3C",363:"FF9A3C",418:"FFC92E",515:"5FD8F0",575:"FFC92E",650:"FFC92E",755:"FF9A3C",806:"FFC92E",883:"5FD8F0",1005:"FF9A3C",1060:"FFC92E",1093:"FFC92E",1171:"FFC92E"}; ev=[]
GR_=[]; T_=lambda q:(lambda t:t[:1].upper()+t[1:])(q["word"].strip(".,!"))
for i,w in enumerate(W):      # a word shown for 3 frames or less only flickers: it shares the screen with the next one
    if GR_ and w["frame_start"]-GR_[-1][0]["frame_start"]<=3: GR_[-1].append(w)
    else: GR_.append([w])
for i,g in enumerate(GR_):
    a=g[0]["frame_start"]; n=GR_[i+1][0]["frame_start"] if i+1<len(GR_) else 1186; b=n if n-g[-1]["frame_end"]<=6 else g[-1]["frame_end"]+4; bgr=lambda q:(lambda c:c[4:6]+c[2:4]+c[:2])(KEY.get(q["frame_start"],"FFFFFF")); t0=" ".join(T_(q) for q in g); t1=" ".join(rf"{{\1c&H{bgr(q)}&}}{T_(q)}" for q in g); z=152 if any(q["frame_start"] in KEY for q in g) else 134; z=int(z*min(1,10.5/len(t0))) if len(g)>1 else z; up=404 if a>=1116 else 0
    for l,st,x,y,tg,t in((4,"Sh",544,1352-up,r"\blur10",t0),(5,"Cap",540,1344-up,"",t1)): ev.append(rf"Dialogue: {l},{ts(a)},{ts(b)},{st},,0,0,0,,{{\an5\pos({x},{y})\fs{z}{tg}}}{t}")
H="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Montserrat ExtraBold,104,&H00FFFFFF,&H00FFFFFF,&H00101010,&H00000000,0,0,0,0,100,100,0,0,1,5,0,5,0,0,0,1
Style: Sh,Montserrat ExtraBold,104,&H70000000,&H70000000,&H70000000,&H00000000,0,0,0,0,100,100,0,0,1,8,0,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(R+"captions/dragon_preview.ass","w",encoding="utf8").write(H+"\n".join(ev)+"\n"); print(len(W),"words")
