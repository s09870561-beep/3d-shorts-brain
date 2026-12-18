"""python blister/scripts/assemble.py FRAMES_DIR OUT.mp4 AUDIO.wav [A B]   run from the project root. Writes OUT (captions + counter) and OUT_nocaps (counter only).
Captions: sniper style, one word at a time (see v3 note below). Counter: runs to 83 on the spoken number."""
import sys,json,subprocess,cv2,os,math
D,out,AUD=sys.argv[1:4];A,B=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else (1,1098);R="blister/";CS=116
# v3 (user, 2026-12-18): captions exactly like the sniper release: one word at a time, Title Case, Montserrat ExtraBold 104,
# white with a 5 px dark outline, plus a soft blurred shadow copy 4 px right / 8 px down; centre at y=1330 of 1920. Numbers pop: 116, coral.
FONTS="assets/fonts/montserrat";HI={"eighty-three"}
w=json.load(open(R+"blister_timestamps.json",encoding="utf8"))["words"];tc=lambda t:"-".join(p[:1].upper()+p[1:] for p in t.strip(".,?!").split("-"))
ev=[[x["frame_start"],x["frame_end"],tc(x["word"]),x["word"].strip(".,?!").lower() in HI] for x in w];ev[0][0]=1          # words on screen from the very first frame
for a,b in zip(ev,ev[1:]): a[1]=b[0] if b[0]-a[1]<=14 else a[1]+6
ev[-1][1]=min(1099,ev[-1][1]+4)
H,W=cv2.imread(f"{D}/f{A:04d}.png").shape[:2];s=H/1920;ts=lambda f:"%d:%02d:%05.2f"%((lambda t:(int(t//3600),int(t//60%60),t%60))(max(0,(f-A)/30)))
Y="&H0020D4FF"
L=["[Script Info]","ScriptType: v4.00+",f"PlayResX: {W}",f"PlayResY: {H}","WrapStyle: 2","ScaledBorderAndShadow: yes","YCbCr Matrix: TV.709","","[V4+ Styles]",
 "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
 f"Style: Cap,Montserrat ExtraBold,{100*s:.0f},&H00FFFFFF,&H00FFFFFF,&H00141414,&H00000000,0,0,0,0,100,100,0,0,1,{5*s:.1f},0,5,20,20,0,1",
 f"Style: Sh,Montserrat ExtraBold,{100*s:.0f},&H70000000,&H70000000,&H70000000,&H00000000,0,0,0,0,100,100,0,0,1,{9*s:.1f},0,5,20,20,0,1",
 f"Style: T,Montserrat ExtraBold,{190*s:.0f},{Y},&H00FFFFFF,&H00181818,&H70000000,0,0,0,0,100,100,0,0,1,{10*s:.1f},{3*s:.1f},5,0,0,0,1",
 "","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
T=[];CN=[(683+k*1.0,n) for k,n in enumerate((1,3,7,12,18,25,33,41,49,57,64,70,75,79,81,82))]+[(699,83)];at=lambda f:math.ceil(f-1e-6)
for k,(f0,n) in enumerate(CN):
    a=at(f0);b=at(CN[k+1][0]) if k<len(CN)-1 else 762
    if b<=a or b<=A or a>B: continue
    pop="\\fscx160\\fscy160\\t(0,170,\\fscx118\\fscy118)" if n==83 else "";T.append(f"Dialogue: 1,{ts(a)},{ts(b)},T,,0,0,0,,{{\\pos({W/2:.0f},{H*.19:.0f}){pop}}}{n}")
C=[]
for a,b,t,hi in ev:
    if b<=A or a>B: continue
    fs,col=(116,"&H6874FF&") if hi else (104,"&HFFFFFF&")
    C+=[f"Dialogue: 4,{ts(a)},{ts(b)},Sh,,0,0,0,,{{\\an5\\blur10\\pos({544*s:.0f},{1338*s:.0f})\\fs{fs*s:.0f}}}{t}",f"Dialogue: 5,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\an5\\pos({540*s:.0f},{1330*s:.0f})\\fs{fs*s:.0f}\\1c{col}}}{t}"]
os.makedirs("_temp",exist_ok=True);open("_temp/bl_caps.ass","w",encoding="utf8").write("\n".join(L+T+C));open("_temp/bl_clock.ass","w",encoding="utf8").write("\n".join(L+T))
c=["-c:v","libx264","-preset","slow","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","256k","-movflags","+faststart","-t",f"{(B-A+1)/30:.6f}"];sc="scale=out_color_matrix=bt709:out_range=tv"
for o,ass in((out[:-4]+"_nocaps.mp4","bl_clock"),(out,"bl_caps")):
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate","30","-start_number",str(A),"-i",f"{D}/f%04d.png","-ss",f"{(A-1)/30:.5f}","-i",AUD,"-map","0:v","-map","1:a","-vf",f"subtitles=_temp/{ass}.ass:fontsdir={FONTS},{sc},format=yuv420p","-crf","15",*c,o],check=True);print("done",o,os.path.getsize(o)//1024,"KB")
print("words",len(ev),"shortest caption",min(b-a for a,b,_,_ in ev),"frames",[(g,b-a) for a,b,g,_ in ev if b-a<5])
