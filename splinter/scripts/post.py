# post.py <frames dir> <out name> : blends the joins, grades lightly, pipes to ffmpeg with voice (and captions). Writes <name>.mp4 and <name>_no_captions.mp4
import sys,os,glob,subprocess,numpy as np
from PIL import Image
D_,NAME=sys.argv[1:3]; R="D:/3d shorts/splinter/"; JOIN=[(88,92,"A","B"),(189,196,"B","C"),(700,708,"C","B"),(962,963,"B","D"),(1057,1063,"D","A")]; os.makedirs(R+"previews",exist_ok=True)
def views(f):
    cur="A"
    for a,b,x,y in JOIN:
        if f<a: return [(x,1.)]
        if f<=b: t=(f-a+1)/(b-a+2); t=t*t*(3-2*t); return [(x,1-t),(y,t)]
        cur=y
    return [(cur,1.)]
ld=lambda f,s:np.asarray(Image.open(f"{D_}/f_{f:04d}_{s}.png").convert("RGB"),np.float32)/255; h,w=ld(1,"A").shape[:2]; Y,X=np.mgrid[0:h,0:w]; r2=((X/w-.5)/.5)**2*.55+((Y/h-.47)/.5)**2*.75; VG=(1-.16*np.clip(r2-.25,0,2)**1.2)[...,None]
def grade(a):
    a=a*VG; l=(a*[.2126,.7152,.0722]).sum(-1,keepdims=True); a=l+(a-l)*1.16; a=np.clip(a,0,1); s=a*a*(3-2*a); return a*.72+s*.28
tmp=R+f"previews/{NAME}_no_captions.mp4"; ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","30","-i","-","-i",R+"splinter_vo_v2_LOCKED.wav","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-color_range","tv","-frames:v","1078","-c:v","libx264","-crf","15","-preset","slow","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:a","aac","-b:a","256k","-movflags","+faststart",tmp],stdin=subprocess.PIPE)
for f in range(1,1079): a=sum(ld(f,s)*k for s,k in views(f)); ff.stdin.write((np.clip(grade(a),0,1)*255+.5).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); os.chdir(R+"captions")
subprocess.run(["ffmpeg","-y","-v","error","-i",tmp,"-vf","ass=splinter.ass:fontsdir=../../assets/fonts/montserrat,format=yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-color_range","tv","-frames:v","1078","-c:v","libx264","-crf","15","-preset","slow","-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",R+f"previews/{NAME}.mp4"],check=True); print("done")
