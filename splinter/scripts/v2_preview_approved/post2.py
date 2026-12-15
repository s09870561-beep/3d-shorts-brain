# post2.py <frames dir> <out name> <mix.wav> : covers the joins with the colour that is already in front of the lens, grades, adds sound and captions. Writes <name>.mp4 and <name>_no_captions.mp4
import sys,os,subprocess,numpy as np
from PIL import Image,ImageFilter
from grade2 import grade
D_,NAME,MIX=sys.argv[1:4]; R="D:/3d shorts/splinter/"
JOIN=[(194,3,3),(702,3,3),(956,3,3),(1063,3,3)]          # (first frame of the new side, frames out, frames in): defocus, and one shared colour field at the join
ld=lambda f:Image.open(f"{D_}/f_{f:04d}.png").convert("RGB"); w,h=ld(1).size
def field(f): return np.asarray(ld(f).resize((9,16),Image.BOX).filter(ImageFilter.GaussianBlur(2)).resize((w,h),Image.BICUBIC),np.float32)
FLD={j:(field(j-1)+field(j))/2 for j,_,_ in JOIN}
RES=np.asarray(ld(64).filter(ImageFilter.GaussianBlur(w*.012)),np.float32)-np.asarray(ld(65).filter(ImageFilter.GaussianBlur(w*.012)),np.float32)      # small colour step where the hand set hands over to the cutaway set
def frame(f):
    im=ld(f)
    if 65<=f<77: k=1-(f-64.)/13; return Image.fromarray((np.asarray(im,np.float32)+RES*k*k*(3-2*k)+.5).clip(0,255).astype(np.uint8))
    for j,a,b in JOIN:
        if j-a<=f<j+b:
            k=(f-(j-a)+1)/(a+.6) if f<j else (j+b-f)/(b+.6); k=k*k*(3-2*k); x=np.asarray(im.filter(ImageFilter.GaussianBlur(w*.045*k)),np.float32); return Image.fromarray((x*(1-.88*k)+FLD[j]*.88*k+.5).clip(0,255).astype(np.uint8))
    return im
C=["-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-color_range","tv","-frames:v","1078","-c:v","libx264","-crf","15","-preset","medium","-pix_fmt","yuv420p","-movflags","+faststart"]
tmp=R+f"previews/{NAME}_no_captions.mp4"; ff=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","30","-i","-","-i",MIX,"-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",*C,"-c:a","aac","-b:a","256k",tmp],stdin=subprocess.PIPE)
for f in range(1,1079): ff.stdin.write(grade(frame(f)).tobytes())
ff.stdin.close(); assert ff.wait()==0; os.chdir(R+"captions")
subprocess.run(["ffmpeg","-y","-v","error","-i",tmp,"-vf","ass=splinter_v2.ass:fontsdir=../../assets/fonts/montserrat,format=yuv420p",*C,"-c:a","copy",R+f"previews/{NAME}.mp4"],check=True); print("done")
