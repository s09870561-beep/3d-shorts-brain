"""FINAL 1080x1920 from render_full PNGs (--nocap: no word captions). Clock, yards, numbers, one-word captions + locked VO.  python mux_preview.py <frames dir> <out.mp4> [--sheet f1,f2,...]"""
import sys,os,json,subprocess,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
src,dst=sys.argv[1],sys.argv[2];NOCAP="--nocap" in sys.argv;B=r"D:\3d shorts\ripcurrent";W,H=1080,1920;N=1117;FP=r"D:\3d shorts\assets\fonts\montserrat\Montserrat-ExtraBold.ttf";_f={}
def F(s):
    s=max(16,int(s*2));_f.setdefault(s,ImageFont.truetype(FP,s));return _f[s]
words=json.load(open(B+r"\ripcurrent_timestamps.json",encoding="utf-8"))["words"]
YEL,WHT,PCH=(255,212,40),(255,255,255),(245,184,138)
CK=[(139,60),(184,58),(433,58),(443,30),(533,27),(604,27),(632,22),(706,10),(726,10)];YD=[(443,50),(499,50),(533,52),(604,52),(632,60),(706,80),(726,80)]
def ip(K,f):
    if f<=K[0][0]:return K[0][1]
    for(a,x),(b,y) in zip(K,K[1:]):
        if a<=f<=b:return x+(y-x)*(f-a)/(b-a)
    return K[-1][1]
def pop(f,a,n=5,k=.28):return 1+k*max(0,1-(f-a)/n)**2 if f>=a else 1
def fade(f,a,b,i=2,o=4):return max(0,min(1,(f-a+1)/i,(b-f+1)/o))
# caption height per shot: lower where the subject is in the middle of the picture
CAP=[(1,.62),(43,.66),(62,.68),(82,.40),(139,.60),(173,.40),(208,.72),(265,.60),(308,.66),(396,.70),(434,.48),(466,.50),(499,.68),(534,.68),(562,.70),(605,.70),(632,.68),(670,.70),(727,.66),(787,.70),(850,.68),(900,.72),(934,.70),(959,.70),(1001,.70),(1036,.66)]
def draw(f,im):
    L=Image.new("RGBA",(W,H),(0,0,0,0));S=Image.new("L",(W,H),0);d=ImageDraw.Draw(L);s=ImageDraw.Draw(S)
    def t(x,y,txt,size,col,al=1.):
        a=int(255*al);d.text((x,y),txt,font=F(size),fill=(*col,a),anchor="mm");s.text((x,y),txt,font=F(size),fill=int(a*.85),anchor="mm",stroke_width=max(4,int(size*.12)),stroke_fill=int(a*.85))
    def clock(v,col,al,k=1.):v=max(0,int(math.ceil(v-1e-6)));t(W/2,H*.185,f"{v//60}:{v%60:02d}",62*k,col,al)
    if 96<=f<=138:clock(60,WHT,fade(f,96,138,1,4),pop(f,96,6,.45))
    if 139<=f<=726:
        dim=.45 if 538<=f<=604 else 1.;stop=185<=f<=433;hot=434<=f<=446 or f>=706;k=max(pop(f,a) if f<a+6 else 1 for a in(139,185,443,706));clock(ip(CK,f),YEL if hot else WHT,dim*(.80 if stop and f>200 else 1)*fade(f,-9,726),k)
    if 466<=f<=726:
        y=ip(YD,f);t(W/2,H*.240,f"{y:.0f} YARDS OUT",25,WHT if f<706 else YEL,(.45 if 538<=f<=604 else .95)*fade(f,466,726,4,4))
    def big(a,b,txt,size,y,col=YEL,x=W/2,o=4):
        if a<=f<=b:t(x,H*y,txt,size*pop(f,a),col,fade(f,a,b,2,o))
    big(208,262,"4 IN 5",80,.275);big(443,465,"50 YARDS OUT",54,.262);big(503,533,"5 FT/S",50,.285);big(692,726,"80 FT",70,.470)
    big(729,749,"2017",92,.20);big(750,786,"2",118,.205)
    if 787<=f<=849:
        n=min(7,1+(f-787)//6);t(W/2,H*.205,f"+{n}",118*pop(f,787+(n-1)*6,5,.18),YEL,fade(f,787,849))
    big(857,899,"9",128,.205);big(909,957,"80",118,.205);big(979,1000,"80",118,.205)
    w=[x for x in words if x["frame_start"]<=f]
    if w:
        x=w[-1];i=words.index(x);nx=words[i+1]["frame_start"] if i+1<len(words) else N+1
        if NOCAP:pass
        elif f<min(nx,x["frame_end"]+9):tx=x["word"].strip().rstrip(".,");tx=tx[:1].upper()+tx[1:];cy=[c for c in CAP if c[0]<=f][-1][1];t(W/2,H*cy,tx,min(54,54*8.6/max(8.6,len(tx)*.92)),WHT)
    sh=S.filter(ImageFilter.GaussianBlur(10));im=im.convert("RGBA");im.paste((0,0,0),(0,0),sh.point(lambda v:int(v*.62)));return Image.alpha_composite(im,L).convert("RGB")
def load(q):return Image.open(q).convert("RGB")
if __name__=="__main__":
    if "--sheet" in sys.argv:
        fs=[int(x) for x in sys.argv[sys.argv.index("--sheet")+1].split(",")];n=min(9,len(fs));s=Image.new("RGB",(n*215,(len(fs)+n-1)//n*382))
        for i,f in enumerate(fs):im=draw(f,load(f"{src}/f{f:04d}.png"));ImageDraw.Draw(im).text((6,H-22),str(f),font=F(17),fill=(255,255,0));s.paste(im.resize((215,382),Image.LANCZOS),(i%n*215,i//n*382))
        s.save(dst,quality=90);sys.exit()
    end=int(sys.argv[sys.argv.index("--to")+1]) if "--to" in sys.argv else N
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-i",B+r"\ripcurrent_vo_LOCKED.wav","-c:v","libx264","-crf","14","-preset","slow","-profile:v","high","-r","30","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",dst],stdin=subprocess.PIPE);miss=0;last=None
    for f in range(1,end+1):
        q=f"{src}/f{f:04d}.png"
        if os.path.exists(q):last=load(q)
        else:miss+=1
        p.stdin.write(draw(f,last.copy()).tobytes())
    p.stdin.close();p.wait();print("ok",dst,"missing",miss)
