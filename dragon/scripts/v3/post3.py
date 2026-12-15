# post3.py <indir> <out.mp4> [--wav x.wav] [--ass x.ass] [--crf 15] [--miss]  : grade, hidden joins, flashes, sun rays -> straight into ffmpeg (no second PNG set)
import cv2,numpy as np,sys,os,subprocess
from multiprocessing import Pool
A_=sys.argv; I=A_[1]; B="D:/3d shorts/dragon/scripts/"
def opt(k,d=None): return A_[A_.index(k)+1] if k in A_ else d
_s=A_; sys.argv=["x",I,I]; exec(open(B+"post.py").read().split("def fx(im,f)")[0]); sys.argv=_s      # ss, fbm, scroll, grade
JOIN={145:("A","M",3),203:("M","B",3),963:("B","T",2),1047:("W","N",3)}      # both views are rendered around the join and melt inside the fast move
def rd(p): x=cv2.imread(p); return None if x is None else x[...,::-1].astype(np.float32)/255
def emb(x):
    """where the falling ember is (pixels)"""
    h,w=x.shape[:2]; m=np.clip(x[...,0]-x[...,2]-.45,0,1); m[:int(h*.2)]=0; m[int(h*.75):]=0; m[:,:int(w*.3)]=0; m[:,int(w*.7):]=0
    if m.sum()<2: return None
    y,q=np.mgrid[0:h,0:w]; return np.float32([(m*q).sum(),(m*y).sum()])/m.sum()
def mv(x,d): h,w=x.shape[:2]; return cv2.warpAffine(x,np.float32([[1,0,d[0]],[0,1,d[1]]]),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def src(f):
    for J,(a,b,n) in JOIN.items():
        if J-n<=f<J+n:
            k=ss(f+.5,J-n,J+n); me=rd(f"{I}/f_{f:04d}.png"); ot=rd(f"{I}/x_{f:04d}_{b if f<J else a}.png")
            if ot is None or me is None: return me
            a_,b_=(me,ot) if f<J else (ot,me)
            if J in(145,1047):      # one ember, not two: both pictures slide so their embers sit on the same spot
                pa,pb=emb(a_),emb(b_)
                if pa is not None and pb is not None: t=pa+(pb-pa)*k; a_,b_=mv(a_,t-pa),mv(b_,t-pb)
                else: print("no ember",f,pa,pb)
            return a_*(1-k)+b_*k
    q=f
    while q>0 and not os.path.exists(f"{I}/f_{q:04d}.png"): q-=1
    return rd(f"{I}/f_{max(1,q):04d}.png")
def rays(im,f):
    """light through the hole the flame punched"""
    k=ss(f,1009,1018)*(1-ss(f,1034,1044))
    if k<=0: return im
    h,w=im.shape[:2]; s=cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA); m=np.clip((s.min(-1)*.5+s[...,1]*.5-.42)/.25,0,1)*np.clip((s[...,0]-s[...,2]-.02)/.1,0,1); m[int(h/4*.50):]=0
    if m.sum()<20: return im
    y,x=np.mgrid[0:h//4,0:w//4]; cx,cy=(m*x).sum()/m.sum(),(m*y).sum()/m.sum(); r=m.copy()
    for z in(1.06,1.13,1.28,1.6): M=np.float32([[z,0,cx*(1-z)],[0,z,cy*(1-z)]]); r=(r+cv2.warpAffine(r,M,(w//4,h//4)))*.5
    a=np.arctan2(y-cy,x-cx); st=.86+.07*np.sin(a*9+1.7*np.sin(a*2+1)+f*.03)+.07*np.sin(a*23+2.1*np.sin(a*3)-f*.02); r=cv2.resize((r*st).astype(np.float32),(w,h)); return 1-(1-np.clip(im,0,1))*(1-np.clip(.34*k*r[...,None]*np.float32([1.,.76,.42]),0,1))
def flash(im,a,c): return 1-(1-np.clip(im,0,1))*(1-a*np.float32(c))
FL={103:(.85,(1.,.86,.60)),104:(.40,(1.,.86,.60)),293:(.45,(1.,.9,.7)),294:(.2,(1.,.9,.7)),365:(.80,(1.,.82,.52)),366:(.35,(1.,.82,.52)),466:(.45,(1.,.80,.50)),467:(.18,(1.,.80,.50)),977:(.92,(1.,.84,.56)),978:(.50,(1.,.80,.48)),979:(.22,(1.,.76,.42)),1009:(.22,(1.,.86,.6)),1010:(.12,(1.,.86,.6))}
def fx3(im,f):
    h,w=im.shape[:2]; im=rays(im,f)
    if f in FL: im=flash(im,*FL[f])
    if 957<=f<977: im=im*(1-.96*ss(f,957,962.5)*(1-ss(f,967.4,972.5)))      # dark inside the throat, then the mouth opens
    k=ss(f,1179,1186)*(1-.68*ss(f,1187,1192)) if f>1100 else(.32*(1-ss(f,-1,8)) if f<8 else 0)      # steam: covers the lens at the end, thins over the first frames -> loop
    if k>0: ph=(f if f<100 else f-1191)+20; dz=int(ph*h*.006); n=fbm(int(h*1.2),w,31,0,0)[dz:dz+h];  a=np.clip((n-(.98-1.12*k))/.34,0,1)[...,None]*min(1,k*1.15); im=im*(1-a)+np.float32([.70,.72,.75])*(.86+.22*(n[...,None]-.5))*a
    return im
def one3(f):
    cv2.setNumThreads(1); im=src(f); im=fx3(grade(im,f),f); bl=cv2.GaussianBlur(im,(0,0),1.1); im=im+(im-bl)*.25
    g=np.random.RandomState(f).normal(0,.0085,im.shape[:2]).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),.6)*1.6; L=im.mean(-1); im=im+(g*(1-.6*np.abs(2*L-1)))[...,None]; return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=="__main__":
    out=A_[2]; have=sum(os.path.exists(f"{I}/f_{f:04d}.png") for f in range(1,1192)); print("frames",have)
    if have<1191 and "--miss" not in A_: sys.exit("missing frames")
    h,w=cv2.imread(f"{I}/f_0001.png").shape[:2]; wav=opt("--wav"); ass=opt("--ass"); C="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"; os.chdir("D:/3d shorts/_temp/dragon")
    if ass: import shutil; shutil.copy(ass,"cap3.ass"); C="ass=cap3.ass:fontsdir=fonts,"+C
    cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","30","-i","-"]+(["-i",wav] if wav else [])+["-vf",C,"-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-color_range","tv","-c:v","libx264","-preset","slow","-crf",opt("--crf","15")]+(["-c:a","aac","-b:a","256k"] if wav else [])+["-frames:v","1191","-movflags","+faststart",out]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    with Pool(int(opt("--n","5"))) as P:
        for x in P.imap(one3,range(1,1192),4): p.stdin.write(x.tobytes())
    p.stdin.close(); p.wait(); print("done",out,os.path.getsize(out)//1000,"kB")
