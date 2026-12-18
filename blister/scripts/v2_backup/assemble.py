"""python blister/scripts/assemble.py FRAMES_DIR OUT.mp4 AUDIO.wav [A B]   run from the project root. Writes OUT (captions + counter) and OUT_nocaps (counter only).
Captions: one short phrase at a time, 72 % height. Counter: runs to 83 on the spoken number."""
import sys,json,subprocess,cv2,os,math
D,out,AUD=sys.argv[1:4];A,B=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else (1,1098);R="blister/";CS=116
G="This needle|just popped|your blister|and now|infection|can walk|right in|And it wasn't|your shoe|rubbing|It was your|own bone|Every step|your sock|grips|the skin|while your|heel bone|keeps|sliding|Until the skin|tears|from the inside|Then|clear fluid|from your blood|fills|the gap|like a cushion|And within|a day|new skin|is already|growing|underneath|In the sixties|scientists|gave|eighty-three|people|blisters|on purpose|The ones|who kept|the skin on|hurt less|So if it's|huge|and painful|make one|tiny|clean hole|at the edge|But never|peel it|Because|the blister|isn't|the injury|It's the bandage".split("|")
w=json.load(open(R+"blister_timestamps.json",encoding="utf8"))["words"];i=0;ev=[];cl=lambda s:s.lower().strip(".,")
for g in G:
    k=g.split();assert [cl(x) for x in k]==[cl(x["word"]) for x in w[i:i+len(k)]],(g,i);ev.append([w[i]["frame_start"],w[i+len(k)-1]["frame_end"],g]);i+=len(k)
assert i==len(w);ev[0][0]=1          # words on screen from the very first frame
for a,b in zip(ev,ev[1:]): a[1]=b[0] if b[0]-a[1]<=14 else a[1]+6
ev[-1][1]=min(1099,ev[-1][1]+4)
H,W=cv2.imread(f"{D}/f{A:04d}.png").shape[:2];s=H/1920;ts=lambda f:"%d:%02d:%05.2f"%((lambda t:(int(t//3600),int(t//60%60),t%60))(max(0,(f-A)/30)))
Y,RD,K="&H0020D4FF","&H003030FF","&H00181818"
st=lambda n,size,c,o:f"Style: {n},Tahoma,{size*s:.0f},{c},{K},&H70000000,-1,1,{o*s:.1f},{3*s:.1f},5,0,0,0"
L=["[Script Info]","ScriptType: v4.00+",f"PlayResX: {W}",f"PlayResY: {H}","[V4+ Styles]","Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV",st("C",CS,"&H00FFFFFF",7),st("T",190,Y,10),st("L",92,"&H00FFFFFF",7),"[Events]","Format: Layer,Start,End,Style,Text"]
T=[];CN=[(683+k*1.0,n) for k,n in enumerate((1,3,7,12,18,25,33,41,49,57,64,70,75,79,81,82))]+[(699,83)];at=lambda f:math.ceil(f-1e-6)
for k,(f0,n) in enumerate(CN):
    a=at(f0);b=at(CN[k+1][0]) if k<len(CN)-1 else 762
    if b<=a or b<=A or a>B: continue
    pop="\\fscx160\\fscy160\\t(0,170,\\fscx118\\fscy118)" if n==83 else "";T.append(f"Dialogue: 1,{ts(a)},{ts(b)},T,{{\\pos({W/2:.0f},{H*.19:.0f}){pop}}}{n}")
C=[f"Dialogue: 0,{ts(a)},{ts(b)},C,{{\\pos({W/2:.0f},{H*.72:.0f})}}{t}" for a,b,t in ev if b>A and a<=B]
os.makedirs("_temp",exist_ok=True);open("_temp/bl_caps.ass","w",encoding="utf8").write("\n".join(L+T+C));open("_temp/bl_clock.ass","w",encoding="utf8").write("\n".join(L+T))
c=["-c:v","libx264","-preset","slow","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","256k","-movflags","+faststart","-t",f"{(B-A+1)/30:.6f}"];sc="scale=out_color_matrix=bt709:out_range=tv"
for o,ass in((out[:-4]+"_nocaps.mp4","bl_clock"),(out,"bl_caps")):
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate","30","-start_number",str(A),"-i",f"{D}/f%04d.png","-ss",f"{(A-1)/30:.5f}","-i",AUD,"-map","0:v","-map","1:a","-vf",f"subtitles=_temp/{ass}.ass,{sc},format=yuv420p","-crf","15",*c,o],check=True);print("done",o,os.path.getsize(o)//1024,"KB")
print("shortest caption",min(b-a for a,b,_ in ev),"frames",[(g,b-a) for a,b,g in ev if b-a<9])
