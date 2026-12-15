"""FINAL 1080x1920 overlay. python overlay_final.py out.mp4 [--audio mix.wav] [--nocap] | --sheet out.jpg f1,f2,.. [--cy .52] | --srt
Frames: render_full/fNNNN.png (falls back to the half-res preview frame only in --sheet)."""
import sys, os, json, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0,r"D:\3d shorts\freefall\scripts"); import fall_model as FM
B=r"D:\3d shorts\freefall"; W,H=1080,1920; N=1097; FP=r"D:\3d shorts\assets\fonts\montserrat\Montserrat-ExtraBold.ttf"; _f={}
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

def arg(k,d=None): return sys.argv[sys.argv.index(k)+1] if k in sys.argv else d
SRC=B+r"\render_full"; CY=float(arg('--cy','.69')); NOCAP='--nocap' in sys.argv; INK=(18,18,20); COR=(255,116,100)
# ---- captions: one word, hard swap; a word that would be on screen for under 4 frames joins the next one
KEY={2:YEL,3:YEL,5:YEL,6:YEL,11:YEL,12:YEL,15:COR,19:YEL,20:YEL,21:YEL,24:COR,25:YEL,26:YEL,30:YEL,36:YEL,39:YEL,40:YEL,45:YEL,47:YEL,57:YEL,59:YEL,62:COR,73:YEL,77:COR,78:COR,81:YEL,82:YEL,83:YEL,90:YEL,91:YEL,94:YEL,98:YEL,103:COR,105:COR,106:COR}
def build():
    G=[]; i=0
    while i<len(words):
        ix=[i]
        while ix[-1]+1<len(words) and words[ix[-1]+1]['frame_start']-words[ix[0]]['frame_start']<4: ix.append(ix[-1]+1)
        a=words[ix[0]]['frame_start']; n=words[ix[-1]+1]['frame_start'] if ix[-1]+1<len(words) else N+1; e=words[ix[-1]]['frame_end']
        b=n if n-e<=5 else e+4
        tx=' '.join((lambda w:w[:1].upper()+w[1:])(words[k]['word'].strip().rstrip('.,')) for k in ix)
        G.append([1 if a<=2 else a,b,tx,next((KEY[k] for k in ix if k in KEY),WHT)]); i=ix[-1]+1
    return G
CAP=build()
def draw(f,im):
    L=Image.new('RGBA',(W,H),(0,0,0,0)); S=Image.new('L',(W,H),0); d=ImageDraw.Draw(L); s=ImageDraw.Draw(S)
    def t(x,y,txt,size,col,al=1.): a=int(255*al); size*=2; k=max(3,round(size*.042)); d.text((x,y),txt,font=F(size),fill=(*col,a),anchor='mm',stroke_width=k,stroke_fill=(*INK,a)); s.text((x,y+size*.05),txt,font=F(size),fill=int(a*.9),anchor='mm',stroke_width=k+int(size*.05),stroke_fill=int(a*.9))
    # clock
    c=None
    if f<=137: c=(max(1,int(math.ceil(hookclock(f)-1e-6))),)
    elif f<950: v=ck(f); c=(int(math.ceil(v-1e-6)),)
    elif f>=1072: c=(int(math.ceil(hookclock(f)-1e-6)),)
    if c:
        v=c[0]; col=RED if 764<=f<950 or ((f<=137 or f>=1072) and v<=10) else YEL if 483<=f<500 else WHT; k=max(pop(f,a) if f<a+6 else 1 for a in(14,40,102,240,483,764,917,1072)); al=fade(f,-9,949) if f<950 else 1
        t(W/2,H*.185,f"{v//60}:{v%60:02d}",62*k,col,al)
        if 483<=f<=516: t(W/2+250,H*.185-(f-483)*1.,'+20',34*pop(f,483),YEL,fade(f,483,516,2,8))
    def big(a,b,txt,size,y,col=YEL):
        if a<=f<=b: t(W/2,H*y,txt,size*pop(f,a),col,fade(f,a,b))
    big(173,208,'22,000 FT',64,.262); big(802,838,'1943',104,.295); big(839,893,'ALAN MAGEE',58,.278)
    if 289<=f<=336: t(W/2,H*.285,'200 MPH',72*pop(f,289),YEL,fade(f,289,336)); t(W/2,H*.342,'320 KM/H',34,WHT,fade(f,289,336))
    if 337<=f<=535:
        v=speed(f); txt=f"{v:.0f} MPH"; al=fade(f,337,535,6,8); col=YEL if (400<=f<433 or 483<=f<530) else WHT; t(W/2,H*.245,txt,34*(pop(f,400) if f<410 else pop(f,483) if f>=483 else 1),col,al)
        if 400<=f<433 or 483<=f<530: yy=H*.245+6*math.sin(f*.5); d.polygon([(W/2+196,yy-12),(W/2+240,yy-12),(W/2+218,yy+18)],fill=(*YEL,int(255*al)),outline=(*INK,int(255*al)),width=4)
    if 541<=f<=583:                             # impact bar drops to half
        al=fade(f,541,583,5,6); q=1-.5*(1-(1-min(1,max(0,(f-559)/7)))**3); x0,x1,y=W*.2,W*.8,H*.268; d.rounded_rectangle((x0-8,y-8,x1+8,y+52),20,fill=(10,16,26,int(150*al))); d.rounded_rectangle((x0,y,x0+(x1-x0)*q,y+44),14,fill=(*(RED if q>.75 else YEL),int(255*al))); t(W/2,y-50,'IMPACT',25,WHT,al)
        if f>=559: t(W/2,y+122,'HALF',44*pop(f,559),YEL,al)
    if 619<=f<=652:                             # red X draws in two strokes
        al=fade(f,619,652,1,6); cx,cy,r=W/2,H*.545,148*pop(f,619,6,.35); p=min(1,(f-618)/3); q=min(1,max(0,(f-621)/3))
        for a,b,u in(((cx-r,cy-r),(cx+r,cy+r),p),((cx+r,cy-r),(cx-r,cy+r),q)):
            if u>0: e=(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u); d.line([a,e],fill=(*RED,int(255*al)),width=48); [d.ellipse((m[0]-24,m[1]-24,m[0]+24,m[1]+24),fill=(*RED,int(255*al))) for m in(a,e)]; s.line([a,e],fill=int(200*al),width=64)
    # caption
    if not NOCAP:
        for a,b,tx,col in CAP:
            if a<=f<b:
                size=min(52,445/(F(100).getlength(tx)/100)); t(W/2,H*capy(f),tx,size*(pop(f,a,3,.12) if col!=WHT else 1),col)
    sh=S.resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(3)).resize((W,H),Image.BILINEAR); im=im.convert('RGBA'); im.paste((0,0,0),(0,0),sh.point(lambda v:int(v*.5))); return Image.alpha_composite(im,L).convert('RGB')
def capy(f): return CY
def frame(f,fallback=False):
    p=f"{SRC}/f{f:04d}.png"
    if os.path.exists(p): return Image.open(p).convert('RGB'),True
    if fallback: return Image.open(f"{B}/previews/pv1/f{f:04d}.jpg").convert('RGB').resize((W,H),Image.BICUBIC),False
    raise SystemExit(f'missing frame {f}')
if __name__=='__main__':
    if '--srt' in sys.argv:
        ts=lambda f:(lambda m:f"{m//3600000:02d}:{m//60000%60:02d}:{m//1000%60:02d},{m%1000:03d}")(int(round(max(0,f-1)/30*1000))); out=[]; sent=[[]]
        for w in words:
            sent[-1].append(w)
            if w['word'][-1]=='.': sent.append([])
        for S_ in [x for x in sent if x]:
            tot=' '.join(x['word'] for x in S_); n=-(-len(tot)//34); parts=[S_]
            if n>1:                                # split into n even lines, commas preferred
                import itertools
                best=min(itertools.combinations(range(1,len(S_)),n-1),key=lambda c:sum((len(' '.join(x['word'] for x in S_[i:j]))-len(tot)/n)**2-(60 if j<len(S_) and S_[j-1]['word'][-1]==',' else 0) for i,j in zip((0,)+c,c+(len(S_),))))
                parts=[S_[i:j] for i,j in zip((0,)+best,best+(len(S_),))]
            for q in parts: i=words.index(q[-1]); nx=words[i+1]['frame_start'] if i+1<len(words) else N; out.append((q[0]['frame_start'],min(q[-1]['frame_end']+8,nx),' '.join(x['word'] for x in q)))
        open(B+r"\freefall_captions.srt",'w',encoding='utf-8').write('\n'.join(f"{i+1}\n{ts(a)} --> {ts(b)}\n{l}\n" for i,(a,b,l) in enumerate(out))); print(len(out),'lines'); sys.exit()
    if '--sheet' in sys.argv:
        dst=arg('--sheet'); fs=[int(x) for x in sys.argv[sys.argv.index('--sheet')+2].split(',')]; n=min(8,len(fs)); s=Image.new('RGB',(n*270,(len(fs)+n-1)//n*480))
        for i,f in enumerate(fs): im,ok=frame(f,True); im=draw(f,im).resize((270,480),Image.LANCZOS); ImageDraw.Draw(im).text((6,460),f"{f}{'' if ok else ' pv'}",font=F(15),fill=(255,255,0)); s.paste(im,(i%n*270,i//n*480))
        s.save(dst,quality=90); sys.exit()
    dst=sys.argv[1]; au=arg('--audio',B+r'\freefall_vo_LOCKED.wav')
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',au,'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','16','-preset','slow','-profile:v','high','-level','4.2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-ar','48000','-t',f'{N/30:.5f}','-movflags','+faststart',dst],stdin=subprocess.PIPE)
    for f in range(1,N+1): p.stdin.write(draw(f,frame(f)[0]).tobytes())
    p.stdin.close(); sys.exit(p.wait())
