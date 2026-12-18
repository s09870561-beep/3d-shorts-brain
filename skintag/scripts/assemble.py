"""assemble.py <render dir> <out mp4>: merge blur samples (linear light), dissolve the hidden joins, captions, sound (3rd argument: mixed wav, default = locked voice)."""
import sys,glob,json,cv2,subprocess,os,numpy as np
R='skintag/';CS=116;src,out=sys.argv[1],sys.argv[2];AUD=sys.argv[3] if len(sys.argv)>3 else R+'skintag_vo_LOCKED.wav';N=931
JOIN=[(110,119,'arm','macro'),(678,688,'macro','arm'),(774,782,'arm','macro'),(825,832,'macro','arm')]
def load(w,f):
    n=int(open(f'{src}/{w}_{f:04d}.ok').read());return np.mean([(cv2.imread(f'{src}/{w}_{f:04d}_{k}.png').astype(np.float32)/255)**2.2 for k in range(n)],0)
# spin (degrees) and zoom smear that buries a join: (first, last, spin, zoom)
SMEAR=[(107,122,15.,.10),(675,691,15.,.10),(823,835,0.,.20)]
def smear(i,f):
    for a,b,sp,zo in SMEAR:
        if a<f<b:
            k=np.sin(np.pi*(f-a)/(b-a))**1.5;h,w=i.shape[:2];o=np.zeros_like(i);n=28
            for q in range(n): u=(q/(n-1)-.5)*k;o+=cv2.warpAffine(i,cv2.getRotationMatrix2D((w/2,h*.46),sp*u,1+zo*(u+.5*k)),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            return o/n
    return i
def who(f): return 'arm' if f<115 else 'macro' if f<683 else 'arm' if f<778 else 'macro' if f<828 else 'arm'
def frame(f):
    for a,b,x,y in JOIN:
        if a<=f<=b: t=(f-a+.5)/(b-a+1);t=t*t*(3-2*t);i=load(x,f)*(1-t)+load(y,f)*t;break
    else: i=load(who(f),f)
    i=smear(i,f)
    return (np.clip(i,0,1)**(1/2.2)*255+.5).astype(np.uint8)
def captions(W,H,path):
    G=["If you|rip off|a skin tag|this is|what you're|really tearing|It looks like|a loose|bit of skin|but it hangs|from your body|by a thin|stalk|And inside|runs|a living|blood vessel|rooted|in skin|full of nerves|So when|you pull|the skin|stretches|the vessel|snaps|and it can|bleed more|than you'd|expect|That leaves|an open hole|where bacteria|can climb|right in|Instead|a doctor|can freeze it|with liquid|nitrogen|The blood|supply|shuts down|the tag|turns dark|and within|weeks|it just|falls off"][0].split('|')
    w=json.load(open(R+'skintag_timestamps.json'))['words'];i=0;ev=[];cl=lambda s:s.lower().strip('.,')
    for g in G:
        k=g.split();assert [cl(x) for x in k]==[cl(x['word']) for x in w[i:i+len(k)]],(g,i);ev.append([w[i]['frame_start'],w[i+len(k)-1]['frame_end'],g]);i+=len(k)
    assert i==len(w)
    for a,b in zip(ev,ev[1:]): a[1]=b[0] if b[0]-a[1]<=14 else a[1]+6
    ts=lambda f:'%d:%02d:%05.2f'%((lambda s:(int(s//3600),int(s//60%60),s%60))((f-1)/30))
    s=H/1920;L=['[Script Info]','ScriptType: v4.00+',f'PlayResX: {W}',f'PlayResY: {H}','[V4+ Styles]','Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV',f'Style: C,Tahoma,{CS*s:.0f},&H00FFFFFF,&H00181818,&H70000000,-1,1,{7*s:.1f},{3*s:.1f},5,0,0,0','[Events]','Format: Layer,Start,End,Style,Text']
    L+=[f'Dialogue: 0,{ts(a)},{ts(b)},C,{{\\pos({W/2:.0f},{H*.72:.0f})}}{t}' for a,b,t in ev];open(path,'w',encoding='utf8').write('\n'.join(L))
i=frame(1);H,W=i.shape[:2];captions(W,H,'_temp/st_caps.ass');tmp=out[:-4]+'_nocaps.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',AUD,'-map','0:v','-map','1:a','-c:v','libx264','-crf','14','-preset','medium','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
for f in range(1,N+1): p.stdin.write(frame(f).tobytes())
p.stdin.close();assert p.wait()==0
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',tmp,'-vf','subtitles=_temp/st_caps.ass','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-movflags','+faststart',out],check=True);print('done',out)
