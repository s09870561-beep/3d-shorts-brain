"""python beesting/scripts/assemble.py FRAMES_DIR OUT.mp4 AUDIO.wav [A B]   run from the project root. Writes OUT (captions + clock) and OUT_nocaps (clock only).
Captions: one short phrase at a time, 72 % height. Clock: real 20 s, f77 -> 0 at f677 ("credit"), replayed fast in S12."""
import sys,json,subprocess,cv2,os,math
D,out,AUD=sys.argv[1:4];A,B=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else (1,1100);R="beesting/";CS=116
G="You have|twenty seconds|to get this|stinger out|The bee is gone|but her stinger|is still working|It ripped|out of her|with its own|muscles|and its own|bundle of nerves|Two barbed|blades|take turns|sawing deeper|into your skin|And every stroke|pumps in|more venom|It even|gives off|a smell|like bananas|To other bees|that means|sting here|You've probably|heard|scrape it|with a|credit card|never|pinch it|So one|scientist took|seventy stings|to find out|It made|no difference|Only|speed did|So forget|the card|Just|get it out|Because|after twenty|seconds|nearly all|the venom|is already|in you".split("|")
w=json.load(open(R+"beesting_timestamps.json",encoding="utf8"))["words"];i=0;ev=[];cl=lambda s:s.lower().strip(".,")
for g in G:
    k=g.split();assert [cl(x) for x in k]==[cl(x["word"]) for x in w[i:i+len(k)]],(g,i);ev.append([w[i]["frame_start"],w[i+len(k)-1]["frame_end"],g]);i+=len(k)
assert i==len(w)
for a,b in zip(ev,ev[1:]): a[1]=b[0] if b[0]-a[1]<=14 else a[1]+6
ev[-1][1]=min(1101,ev[-1][1]+4)
H,W=cv2.imread(f"{D}/f{A:04d}.png").shape[:2];s=H/1920;ts=lambda f:"%d:%02d:%05.2f"%((lambda t:(int(t//3600),int(t//60%60),t%60))(max(0,(f-A)/30)))
Y,RD,K="&H0020D4FF","&H003030FF","&H00181818"
st=lambda n,size,c,o:f"Style: {n},Tahoma,{size*s:.0f},{c},{K},&H70000000,-1,1,{o*s:.1f},{3*s:.1f},5,0,0,0"
L=["[Script Info]","ScriptType: v4.00+",f"PlayResX: {W}",f"PlayResY: {H}","[V4+ Styles]","Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV",st("C",CS,"&H00FFFFFF",7),st("T",190,Y,10),st("L",92,"&H00FFFFFF",7),"[Events]","Format: Layer,Start,End,Style,Text"]
clk=[(13,77,20)]+[(77+30*k,77+30*(k+1),20-k) for k in range(20)]+[(677,703,0)]+[(981+2*k,983+2*k,20-k) for k in range(20)]+[(1021,1062,0)]
pos=f"\\pos({W*.17:.0f},{H*.175:.0f})";T=[]
for a,b,n in clk:
    if b<=A or a>B: continue
    col=RD if n<=5 else Y;pop="\\fscx150\\fscy150\\t(0,130,\\fscx100\\fscy100)" if n in(20,0) else ("\\fscx118\\fscy118\\t(0,120,\\fscx100\\fscy100)" if b-a>5 else "")
    T.append(f"Dialogue: 1,{ts(a)},{ts(b)},T,{{{pos}\\1c{col}&{pop}}}{n}")
POP=[749.]+[763+46*(k/69)**.85 for k in range(1,70)];at=lambda f:math.ceil(f-1e-6)          # the 70 stings, counted as each bump appears
for k in range(70):
    a=at(POP[k]);b=at(POP[k+1]) if k<69 else 832
    if b<=a or b<=A or a>B: continue
    pop="\\fscx165\\fscy165\\t(0,170,\\fscx115\\fscy115)" if k==69 else "\\fscx108\\fscy108\\t(0,60,\\fscx100\\fscy100)";T.append(f"Dialogue: 1,{ts(a)},{ts(b)},T,{{\\pos({W/2:.0f},{H*.165:.0f}){pop}}}{k+1}")
for a,b,t,x in((836,863,"scraped",.24),(836,863,"pinched",.76),(869,904,"fast",.24),(876,904,"slow",.76)):
    if b>A and a<=B: T.append(f"Dialogue: 1,{ts(a)},{ts(b)},L,{{\\pos({W*x:.0f},{H*.27:.0f})\\fscx60\\fscy60\\t(0,120,\\fscx100\\fscy100)}}{t}")
C=[f"Dialogue: 0,{ts(a)},{ts(b)},C,{{\\pos({W/2:.0f},{H*.72:.0f})}}{t}" for a,b,t in ev if b>A and a<=B]
os.makedirs("_temp",exist_ok=True);open("_temp/bs_caps.ass","w",encoding="utf8").write("\n".join(L+T+C));open("_temp/bs_clock.ass","w",encoding="utf8").write("\n".join(L+T))
c=["-c:v","libx264","-preset","slow","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","256k","-movflags","+faststart","-t",f"{(B-A+1)/30:.6f}"];sc="scale=out_color_matrix=bt709:out_range=tv"
for o,ass in((out[:-4]+"_nocaps.mp4","bs_clock"),(out,"bs_caps")):
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate","30","-start_number",str(A),"-i",f"{D}/f%04d.png","-ss",f"{(A-1)/30:.5f}","-i",AUD,"-map","0:v","-map","1:a","-vf",f"subtitles=_temp/{ass}.ass,{sc},format=yuv420p","-crf","15",*c,o],check=True);print("done",o,os.path.getsize(o)//1024,"KB")
print("shortest caption",min(b-a for a,b,_ in ev),"frames",[(g,b-a) for a,b,g in ev if b-a<9])
