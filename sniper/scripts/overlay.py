import json,math,os
R=r"D:\3d shorts\sniper"; d=json.load(open(R+r"\sniper_timestamps.json")); W=d["words"]
def ts(f): # frame (1-based) start -> ass time
    t=max(0,(f-1)/30)+.002; cs=int(round(t*100)); return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"
ev=[]
def add(l,a,b,st,tx): ev.append(f"Dialogue: {l},{ts(a)},{ts(b)},{st},,0,0,0,,{tx}")
POP=r"\fscx40\fscy40\t(0,90,\fscx112\fscy112)\t(90,170,\fscx100\fscy100)"
def txt(a,b,x,y,s,size,c="FFFFFF",pop=True,an=5):
    c=c[4:6]+c[2:4]+c[0:2]; p=POP if pop else ""
    add(4,a,b,"Sh",rf"{{\an{an}\blur10\pos({x+4},{y+8})\fs{size}{p}}}{s}"); add(5,a,b,"Cap",rf"{{\an{an}\pos({x},{y})\fs{size}\1c&H{c}&{p}}}{s}")
YEL="FFC92E"; GRN="5BE584"; COR="FF7468"
# captions: one word, Title Case, hard swap
for i,w in enumerate(W):
    a=w["frame_start"]; n=W[i+1]["frame_start"] if i+1<len(W) else 1186; b=n if n-w["frame_end"]<=5 else w["frame_end"]+3
    s=w["word"].strip(".,?!"); s=s[:1].upper()+s[1:]
    txt(a,b,540,1330,s,104,pop=False)
# countdown
K=[(1,9.0),(129,8.2),(424,7.0),(526,6.0),(635,4.0),(745,3.0),(868,1.0),(1066,0.0)]
def clk(f):
    for (a,x),(b,y) in zip(K,K[1:]):
        if a<=f<=b: return x+(y-x)*(f-a)/(b-a)
    return 0
for lo,hi in ((1,129),(424,745),(868,1066)):
    f=lo
    while f<hi:
        g=min(f+3,hi+1 if f+3>=hi else f+3); v=clk(f); txt(f,g,540,330,f"{v:.1f}",150,COR if v<=1.0 else "FFFFFF",False); f=g
    txt(lo,hi+1,540,430,"SECONDS",46,"FFFFFF",False)
for f in (526,635,868): pass
# distance rewind
def eio(a,b,f,p=3.2): t=max(0,min(1,(f-a)/(b-a))); return t**p/(t**p+(1-t)**p)
for f in range(130,187,2): txt(f,min(f+2,187),540,330,f"{2.2*eio(130,174,f):.1f}",150,YEL if f>=172 else "FFFFFF",False)
txt(130,187,540,430,"MILES",46,"FFFFFF",False)
txt(395,424,540,330,"139 m",140,YEL); txt(395,424,540,430,"GREAT PYRAMID",46,"FFFFFF")
txt(493,526,700,905,"200+ m",120,YEL)
txt(602,635,500,600,"10 m",130,YEL)
txt(728,746,540,1190,"~1 m",120,YEL)
txt(776,836,540,330,"2017",150,"FFFFFF"); txt(804,836,540,430,"CANADIAN SNIPER, IRAQ",46,"FFFFFF")
txt(843,868,540,330,"3,540 m",150,YEL)
for k,(f,s) in enumerate(((895,"GRAVITY"),(913,"WIND"),(940,"PLANET"))):
    y=540+k*76; txt(f+3,987,400,y,s,58,GRN,True,4)
    add(5,f+3,987,"Cap",rf"{{\an5\pos(350,{y})\bord5\1c&H84E55B&\p1{POP}}}m 0 22 l 8 13 l 18 24 l 42 0 l 50 8 l 18 40 l 0 22{{\p0}}")
txt(1068,1089,540,330,"MISS",170,YEL)
# full-frame flashes: shots and cloud passes
def flash(a,seq):
    for i,al in enumerate(seq): add(1,a+i,a+i+1,"Cap",rf"{{\an7\pos(0,0)\bord0\1c&HF4FAFF&\1a&H{int(255*(1-al)):02X}&\p1}}m 0 0 l 1080 0 l 1080 1920 l 0 1920{{\p0}}")
flash(189,[.55,.25,.08]); flash(1157,[.75,.35,.12]); flash(631,[.12,.35,.65,.95,.8,.5,.25,.1]); flash(741,[.1,.3,.6,.85,.95,.75,.45,.2,.08])
H=r"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Montserrat ExtraBold,100,&H00FFFFFF,&H00FFFFFF,&H00141414,&H00000000,0,0,0,0,100,100,0,0,1,5,0,5,20,20,0,1
Style: Sh,Montserrat ExtraBold,100,&H70000000,&H70000000,&H70000000,&H00000000,0,0,0,0,100,100,0,0,1,9,0,5,20,20,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(R+r"\previews\overlay.ass","w",encoding="utf-8-sig").write(H+"\n".join(ev)+"\n"); print(len(ev))
