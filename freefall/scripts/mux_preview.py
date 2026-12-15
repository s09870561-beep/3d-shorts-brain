"""Clock, numbers, impact bar, red X, one-word captions + locked VO.  python mux_preview.py <frames dir> <out.mp4> [--sheet f1,f2,...]"""
import sys, os, json, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0,r"D:\3d shorts\freefall\scripts"); import fall_model as FM
src,dst=sys.argv[1],sys.argv[2]; B=r"D:\3d shorts\freefall"; W,H=540,960; N=1097; FP=r"D:\3d shorts\assets\fonts\montserrat\Montserrat-ExtraBold.ttf"; _f={}
def F(s):
    s=max(8,int(s)); _f.setdefault(s,ImageFont.truetype(FP,s)); return _f[s]
words=json.load(open(B+r"\freefall_timestamps.json",encoding='utf-8'))['words']; FR=FM.run(22000,lambda t:170 if t<30 else 120)
YEL,WHT,RED,PCH=(255,212,40),(255,255,255),(255,58,46),(245,184,138)
CK=[(1,80),(240,60),(400,54),(482.99,51),(483,71),(764,10),(917,0)]
def hookclock(f):
    """clock of the new hook: 0:02 as the ground comes, spins back up, dives to 0:01 on the glass, spins up again; the end dives into frame 1"""
    e=lambda x,k:1-(1-max(0,min(1,x)))**k
    if f<=27: return 2 if f<14 else 1
    if f<40: return 1+79*e((f-27)/12,1.6)
    if f<80: return 80-(f-40)*.1
    if f<=101: return 76-75*((f-79)/22)**1.5
    if f<=127: return 1
    if f<=137: return 1+69.4*e((f-127)/9,1.8)
    if 1072<=f: return 80 if f<1080 else max(2,80-78*((f-1079)/14)**1.3)
    return None
def ck(f):
    for (a,x),(b,y) in zip(CK,CK[1:]):
        if a<=f<=b: return x+(y-x)*(f-a)/(b-a)
    return 0
def speed(f): c=ck(f); return FM.at(FR,(80-c) if f<483 else 101-c)[2]
def pop(f,a,n=5,k=.28): return 1+k*max(0,1-(f-a)/n)**2 if f>=a else 1
def fade(f,a,b,i=2,o=4): return max(0,min(1,(f-a+1)/i,(b-f+1)/o))
def draw(f,im):
    L=Image.new('RGBA',(W,H),(0,0,0,0)); S=Image.new('L',(W,H),0); d=ImageDraw.Draw(L); s=ImageDraw.Draw(S)
    def t(x,y,txt,size,col,al=1.): a=int(255*al); d.text((x,y),txt,font=F(size),fill=(*col,a),anchor='mm'); s.text((x,y),txt,font=F(size),fill=int(a*.85),anchor='mm',stroke_width=max(2,int(size*.06)),stroke_fill=int(a*.85))
    # clock
    c=None
    if f<=137: c=(max(1,int(math.ceil(hookclock(f)-1e-6))),)
    elif f<950: v=ck(f); c=(int(math.ceil(v-1e-6)),)
    elif f>=1072: c=(int(math.ceil(hookclock(f)-1e-6)),)
    if c:
        v=c[0]; col=RED if 764<=f<950 or ((f<=137 or f>=1072) and v<=10) else YEL if 483<=f<500 else WHT; k=max(pop(f,a) if f<a+6 else 1 for a in(14,40,102,240,483,764,917,1072)); al=fade(f,-9,949) if f<950 else 1
        t(W/2,H*.185,f"{v//60}:{v%60:02d}",62*k,col,al)
        if 483<=f<=516: t(W/2+118,H*.185-(f-483)*.5,'+20',34*pop(f,483),YEL,fade(f,483,516,2,8))
    def big(a,b,txt,size,y,col=YEL):
        if a<=f<=b: t(W/2,H*y,txt,size*pop(f,a),col,fade(f,a,b))
    big(173,208,'22,000 FT',64,.262); big(802,838,'1943',104,.295); big(839,893,'ALAN MAGEE',58,.278)
    if 289<=f<=336: t(W/2,H*.285,'200 MPH',72*pop(f,289),YEL,fade(f,289,336)); t(W/2,H*.342,'320 KM/H',34,WHT,fade(f,289,336))
    if 337<=f<=535:
        v=speed(f); txt=f"{v:.0f} MPH"; al=fade(f,337,535,6,8); col=YEL if (400<=f<433 or 483<=f<530) else WHT; t(W/2,H*.245,txt,34*(pop(f,400) if f<410 else pop(f,483) if f>=483 else 1),col,al)
        if 400<=f<433 or 483<=f<530: yy=H*.245+3*math.sin(f*.5); d.polygon([(W/2+92,yy-5),(W/2+112,yy-5),(W/2+102,yy+9)],fill=(*YEL,int(255*al)))
    if 541<=f<=583:                             # impact bar drops to half
        al=fade(f,541,583,5,6); q=1-.5*(1-(1-min(1,max(0,(f-559)/7)))**3); x0,x1,y=W*.2,W*.8,H*.268; d.rounded_rectangle((x0-4,y-4,x1+4,y+26),10,fill=(10,16,26,int(150*al))); d.rounded_rectangle((x0,y,x0+(x1-x0)*q,y+22),7,fill=(*(RED if q>.75 else YEL),int(255*al))); t(W/2,y-24,'IMPACT',25,WHT,al)
        if f>=559: t(W/2,y+58,'HALF',44*pop(f,559),YEL,al)
    if 619<=f<=652:                             # red X draws in two strokes
        al=fade(f,619,652,1,6); cx,cy,r=W/2,H*.70,74*pop(f,619,6,.35); p=min(1,(f-618)/3); q=min(1,max(0,(f-621)/3))
        for a,b,u in(((cx-r,cy-r),(cx+r,cy+r),p),((cx+r,cy-r),(cx-r,cy+r),q)):
            if u>0: e=(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u); d.line([a,e],fill=(*RED,int(255*al)),width=24); [d.ellipse((m[0]-12,m[1]-12,m[0]+12,m[1]+12),fill=(*RED,int(255*al))) for m in(a,e)]; s.line([a,e],fill=int(200*al),width=32)
    # caption: one word, hard swap
    w=[x for x in words if x['frame_start']<=f]
    if w:
        x=w[-1]; i=words.index(x); nx=words[i+1]['frame_start'] if i+1<len(words) else N+1
        if f<min(nx,x['frame_end']+9): tx=x['word'].strip().rstrip('.,'); tx=tx[:1].upper()+tx[1:]; t(W/2,H*.52,tx,min(52,52*8.6/max(8.6,len(tx)*.92)),WHT)
    sh=S.filter(ImageFilter.GaussianBlur(5)); im=im.convert('RGBA'); im.paste((0,0,0),(0,0),sh.point(lambda v:int(v*.62))); return Image.alpha_composite(im,L).convert('RGB')
if __name__=='__main__':
    if '--sheet' in sys.argv:
        fs=[int(x) for x in sys.argv[sys.argv.index('--sheet')+1].split(',')]; n=min(8,len(fs)); s=Image.new('RGB',(n*270,(len(fs)+n-1)//n*480))
        for i,f in enumerate(fs): im=draw(f,Image.open(f"{src}/f{f:04d}.jpg").convert('RGB')); ImageDraw.Draw(im).text((6,H-22),str(f),font=F(15),fill=(255,255,0)); s.paste(im.resize((270,480),Image.LANCZOS),(i%n*270,i//n*480))
        s.save(dst,quality=90); sys.exit()
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',B+r'\freefall_vo_LOCKED.wav','-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',dst],stdin=subprocess.PIPE); miss=0; last=None
    for f in range(1,N+1):
        q=f"{src}/f{f:04d}.jpg"
        if os.path.exists(q): last=Image.open(q).convert('RGB')
        else: miss+=1
        p.stdin.write(draw(f,last.copy()).tobytes())
    p.stdin.close(); p.wait(); print('ok',dst,'missing',miss)
