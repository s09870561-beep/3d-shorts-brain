"""python ingrown/scripts/assemble.py MERGED_DIR OUT.mp4 AUDIO.wav [ext prefix: f|p]   writes OUT (captions) and OUT_nocaps. Captions: one short phrase at a time, locked to the word timings, 72 % height, like the skin tag reel."""
import sys,json,subprocess,cv2,os
D,out,AUD=sys.argv[1:4];pre=sys.argv[4] if len(sys.argv)>4 else "f";N=925;R="ingrown/";CS=116
G="Shave a hair|and you can|turn it into|a tiny spear|Normally|it grows|straight out|But a curly hair|can bend over|and stab|right back|into your skin|Your body|attacks it|like a splinter|The skin swells|turns red|and traps it|inside|That's an|ingrown hair|So you rip|it out|with tweezers|Feels good|But if it snaps|a piece|stays buried|and the swelling|comes back|Instead|a sterile|needle|can lift|just the tip|free|Then leave|the razor|alone|and the hair|grows out|on its own|Until you|shave again".split("|")
w=json.load(open(R+"ingrown_timestamps.json",encoding="utf8"))["words"];i=0;ev=[];cl=lambda s:s.lower().strip(".,")
for g in G:
    k=g.split();assert [cl(x) for x in k]==[cl(x["word"]) for x in w[i:i+len(k)]],(g,i);ev.append([w[i]["frame_start"],w[i+len(k)-1]["frame_end"],g]);i+=len(k)
assert i==len(w)
for a,b in zip(ev,ev[1:]): a[1]=b[0] if b[0]-a[1]<=14 else a[1]+6
ev[-1][1]=min(N+1,ev[-1][1]+4)
H,W=cv2.imread(f"{D}/{pre}0001.png").shape[:2];s=H/1920;ts=lambda f:"%d:%02d:%05.2f"%((lambda t:(int(t//3600),int(t//60%60),t%60))((f-1)/30))
L=["[Script Info]","ScriptType: v4.00+",f"PlayResX: {W}",f"PlayResY: {H}","[V4+ Styles]","Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV",f"Style: C,Tahoma,{CS*s:.0f},&H00FFFFFF,&H00181818,&H70000000,-1,1,{7*s:.1f},{3*s:.1f},5,0,0,0","[Events]","Format: Layer,Start,End,Style,Text"]
L+=[f"Dialogue: 0,{ts(a)},{ts(b)},C,{{\\pos({W/2:.0f},{H*.72:.0f})}}{t}" for a,b,t in ev];open("_temp/ing_caps.ass","w",encoding="utf8").write("\n".join(L))
c=["-c:v","libx264","-preset","slow","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","256k","-movflags","+faststart","-t",f"{N/30:.6f}"];sc="scale=out_color_matrix=bt709:out_range=tv"
for o,vf in((out[:-4]+"_nocaps.mp4",sc+",format=yuv420p"),(out,"subtitles=_temp/ing_caps.ass,"+sc+",format=yuv420p")):
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate","30","-start_number","1","-i",f"{D}/{pre}%04d.png","-i",AUD,"-map","0:v","-map","1:a","-vf",vf,"-crf","15",*c,o],check=True);print("done",o,os.path.getsize(o)//1048576,"MB")
print([(g,b-a) for a,b,g in ev if b-a<9]);print(min(b-a for a,b,_ in ev),"frames = shortest caption")
