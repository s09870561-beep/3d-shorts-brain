# post4.py : post3 with true motion blur frames from render_v2_sub where they exist, and the cream faded in over 673-678. <frames dir> <out.mp4 without captions> <out.mp4 with captions> <mix.wav> : motion blur, joins, grade, fine grain against banding, sound, captions
import sys,os,subprocess,numpy as np,cv2
from functools import lru_cache
from multiprocessing import Pool
import mblur
D_=sys.argv[1]; H_,W_=1920,1080; JOIN=[(194,3,3),(702,2,2),(956,3,3),(1063,3,3)]
@lru_cache(5)
def ld(f):
    a=cv2.imread(f"{D_}/f_{f:04d}.png"); assert a is not None,f; return a[...,::-1].copy()
@lru_cache(8)
def field(j): return sum(cv2.resize(cv2.GaussianBlur(cv2.resize(ld(f),(9,16),interpolation=cv2.INTER_AREA).astype(np.float32),(0,0),1.6),(W_,H_),interpolation=cv2.INTER_CUBIC) for f in(j-1,j))/2
@lru_cache(1)
def res(): b=lambda f:cv2.GaussianBlur(ld(f).astype(np.float32),(0,0),13); return b(64)-b(65)
Y,X=np.mgrid[0:H_,0:W_].astype(np.float32); r2=((X/W_-.5)/.5)**2*.5+((Y/H_-.5)/.5)**2*.7; VG=(1-.14*np.clip(r2-.3,0,2)**1.2)[...,None]
def grade(a):
    """same numbers as grade2.py, kept in float"""
    a=a/255; b=cv2.GaussianBlur(np.clip((a-.72)/.28,0,1),(0,0),W_*.016); a=1-(1-a)*(1-.16*b); L=np.array([.2126,.7152,.0722],np.float32); l=(a@L)[...,None]; a=np.clip(l+(a-l)*1.24,0,1); s=a*a*(3-2*a); a=a*.60+s*.40+np.clip(1-l*2.2,0,1)*np.array([-.004,0,.010],np.float32); return a*VG
SUB="D:/3d shorts/splinter/render_v2_sub"; CRM={673:.08,674:.22,675:.40,676:.60,677:.78,678:.92}
def frame(f):
    cv2.setNumThreads(1); q=f"{SUB}/f_{f:04d}.png"
    if os.path.exists(q): im=cv2.imread(q)[...,::-1].astype(np.float32)
    elif f in CRM: w=CRM[f]; im=ld(max(f,676)).astype(np.float32)*w+ld(min(f,675)).astype(np.float32)*(1-w)
    else: im=mblur.blur(f,ld,shutter=.42)[0].astype(np.float32)
    if 65<=f<77: k=1-(f-64.)/13; im=np.clip(im+res()*k*k*(3-2*k),0,255)
    for j,a,b in JOIN:
        if j-a<=f<j+b: k=(f-(j-a)+1)/(a+.6) if f<j else (j+b-f)/(b+.6); k=k*k*(3-2*k); im=cv2.GaussianBlur(im,(0,0),max(.1,W_*.045*k))*(1-.88*k)+field(j)*.88*k
    g=np.random.default_rng(f if f<1078 else 1).normal(0,1,(H_,W_,1)).astype(np.float32); return (np.clip(grade(im)*255+g*1.1+.5,0,255)).astype(np.uint8)
if __name__=="__main__":
    OUT,CAP,MIX=sys.argv[2:5]; R="D:/3d shorts/splinter/"; C=["-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-color_range","tv","-frames:v","1078","-c:v","libx264","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart"]; mst=R+"render_v2_master.mkv"
    ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W_}x{H_}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",*C[:8],"-c:v","libx264","-crf","8","-preset","fast","-pix_fmt","yuv420p",mst],stdin=subprocess.PIPE)
    with Pool(4) as p:
        for i,a in enumerate(p.imap(frame,range(1,1079),chunksize=6),1):
            ff.stdin.write(a.tobytes())
            if i%100==0: print(i,flush=True)
    ff.stdin.close(); assert ff.wait()==0; os.chdir(R+"captions")
    for out,vf in((OUT,"format=yuv420p"),(CAP,"ass=splinter_v3.ass:fontsdir=../../assets/fonts/montserrat,format=yuv420p")): subprocess.run(["ffmpeg","-y","-v","error","-i",mst,"-i",MIX,"-map","0:v","-map","1:a","-vf",vf,*C,"-crf","16","-maxrate","28M","-bufsize","40M","-c:a","aac","-b:a","320k",out],check=True)
    print("done")
