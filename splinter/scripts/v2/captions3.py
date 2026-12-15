# one word at a time, Title Case, white; key words coloured. 70 % height so the splinter is never covered
import json,os
R="D:/3d shorts/splinter/"; W=json.load(open(R+"splinter_timestamps.json"))["words"]; os.makedirs(R+"captions",exist_ok=True)
ts=lambda f:(lambda cs:f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}")(int(round(((f-1)/30+.002)*100)))
RED,YEL,GRN="FF5A46","FFD23C","8CF06A"; KEY={"snapped":YEL,"deep":YEL,"war":RED,"eat":YEL,"skyscraper":YEL,"bleach":GRN,"attack":GRN,"care":YEL,"melt":RED,"die":RED,"pus":YEL,"up":YEL,"opens":YEL,"out":YEL,"stays":RED,"ten":YEL,"years":YEL}
cl=lambda w:w["word"].strip(".,!?"); T=lambda w:(lambda t:t[:1].upper()+t[1:])(cl(w)); GR=[]
for w in W:            # words shown for 4 frames or less share the screen with the next one
    if GR and w["frame_start"]-GR[-1][0]["frame_start"]<=4: GR[-1].append(w)
    else: GR.append([w])
bgr=lambda c:c[4:6]+c[2:4]+c[:2]; ev=[]
for i,g in enumerate(GR):
    a=g[0]["frame_start"]; n=GR[i+1][0]["frame_start"] if i+1<len(GR) else 1075; b=n if n-g[-1]["frame_end"]<=6 else g[-1]["frame_end"]+4; t0=" ".join(T(w) for w in g); k=any(cl(w).lower() in KEY for w in g); t1=" ".join(rf"{{\1c&H{bgr(KEY.get(cl(w).lower(),'FFFFFF'))}&}}{T(w)}" for w in g); z=int((146 if k else 128)*min(1,11.5/max(1,len(t0))))
    yc=430 if 797<=a<854 else 1500 if 700<=a<947 else 1344
    for l,st,x,y,tg,t in((4,"Sh",544,yc+8,r"\blur10",t0),(5,"Cap",540,yc,"",t1)): ev.append(rf"Dialogue: {l},{ts(a)},{ts(b)},{st},,0,0,0,,{{\an5\pos({x},{y})\fs{z}{tg}}}{t}")
H=open("D:/3d shorts/dragon/captions/dragon_preview.ass",encoding="utf8").read().split("Dialogue:")[0]
open(R+"captions/splinter_v3.ass","w",encoding="utf8").write(H+"\n".join(ev)+"\n"); print(len(W),"words",len(GR),"captions")
