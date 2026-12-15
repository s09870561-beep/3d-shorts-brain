s=open('scripts/mux_preview.py',encoding='utf-8').read()
a=s.index("def draw(f,im):"); 
head=s[:a].replace('"""Clock, numbers, impact bar, red X, one-word captions + locked VO.  python mux_preview.py <frames dir> <out.mp4> [--sheet f1,f2,...]"""',
'''"""FINAL 1080x1920 overlay. python overlay_final.py out.mp4 [--audio mix.wav] [--nocap] | --sheet out.jpg f1,f2,.. [--cy .52] | --srt
Frames: render_full/fNNNN.png (falls back to the half-res preview frame only in --sheet)."""''')
head=head.replace('src,dst=sys.argv[1],sys.argv[2]; ','').replace('W,H=540,960','W,H=1080,1920')
head+='''
def arg(k,d=None): return sys.argv[sys.argv.index(k)+1] if k in sys.argv else d
SRC=B+r"\\render_full"; CY=float(arg('--cy','.52')); NOCAP='--nocap' in sys.argv; INK=(18,18,20); COR=(255,104,88)
# ---- captions: one word, hard swap; a word that would be on screen for under 4 frames joins the next one
KEY={1:COR,2:COR,3:COR,5:YEL,6:YEL,11:YEL,12:YEL,15:COR,19:YEL,20:YEL,21:YEL,24:COR,25:YEL,26:YEL,30:YEL,36:YEL,39:YEL,40:YEL,45:YEL,47:YEL,57:YEL,59:YEL,62:COR,73:YEL,77:COR,78:COR,81:YEL,82:YEL,83:YEL,90:YEL,91:YEL,94:YEL,98:COR,103:COR,105:COR,106:COR}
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
'''
body=s[a:s.index("if __name__=='__main__':")]
# scale every pixel constant x2
body=body.replace("def t(x,y,txt,size,col,al=1.): a=int(255*al); d.text((x,y),txt,font=F(size),fill=(*col,a),anchor='mm'); s.text((x,y),txt,font=F(size),fill=int(a*.85),anchor='mm',stroke_width=max(2,int(size*.06)),stroke_fill=int(a*.85))",
"def t(x,y,txt,size,col,al=1.): a=int(255*al); size*=2; k=max(3,round(size*.042)); d.text((x,y),txt,font=F(size),fill=(*col,a),anchor='mm',stroke_width=k,stroke_fill=(*INK,a)); s.text((x,y+size*.05),txt,font=F(size),fill=int(a*.9),anchor='mm',stroke_width=k+int(size*.05),stroke_fill=int(a*.9))")
R=[("W/2+118,H*.185-(f-483)*.5","W/2+250,H*.185-(f-483)*1."),
("yy=H*.245+3*math.sin(f*.5); d.polygon([(W/2+92,yy-5),(W/2+112,yy-5),(W/2+102,yy+9)],fill=(*YEL,int(255*al)))","yy=H*.245+6*math.sin(f*.5); d.polygon([(W/2+196,yy-12),(W/2+240,yy-12),(W/2+218,yy+18)],fill=(*YEL,int(255*al)),outline=(*INK,int(255*al)),width=4)"),
("d.rounded_rectangle((x0-4,y-4,x1+4,y+26),10,","d.rounded_rectangle((x0-8,y-8,x1+8,y+52),20,"),("(x0,y,x0+(x1-x0)*q,y+22),7,","(x0,y,x0+(x1-x0)*q,y+44),14,"),("t(W/2,y-24,","t(W/2,y-50,"),("t(W/2,y+58,","t(W/2,y+122,"),
("74*pop(f,619,6,.35)","148*pop(f,619,6,.35)"),("width=24)","width=48)"),("(m[0]-12,m[1]-12,m[0]+12,m[1]+12)","(m[0]-24,m[1]-24,m[0]+24,m[1]+24)"),("width=32)","width=64)")]
for o,n in R: assert body.count(o)==1,(o,body.count(o)); body=body.replace(o,n)
c=body.index("    # caption: one word"); body=body[:c]+'''    # caption
    if not NOCAP:
        for a,b,tx,col in CAP:
            if a<=f<b:
                size=min(52,445/(F(100).getlength(tx)/100)); t(W/2,H*cy(f),tx,size*(pop(f,a,3,.12) if col!=WHT else 1),col)
    sh=S.resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(3)).resize((W,H),Image.BILINEAR); im=im.convert('RGBA'); im.paste((0,0,0),(0,0),sh.point(lambda v:int(v*.5))); return Image.alpha_composite(im,L).convert('RGB')
def cy(f): return CY
def frame(f,fallback=False):
    p=f"{SRC}/f{f:04d}.png"
    if os.path.exists(p): return Image.open(p).convert('RGB'),True
    if fallback: return Image.open(f"{B}/previews/pv1/f{f:04d}.jpg").convert('RGB').resize((W,H),Image.BICUBIC),False
    raise SystemExit(f'missing frame {f}')
if __name__=='__main__':
    if '--srt' in sys.argv:
        ts=lambda f:(lambda m:f"{m//3600000:02d}:{m//60000%60:02d}:{m//1000%60:02d},{m%1000:03d}")(int(round(max(0,f-1)/30*1000))); out=[]; cur=[]
        for i,w in enumerate(words):
            cur.append(w); L=' '.join(x['word'] for x in cur); nx=words[i+1] if i+1<len(words) else None
            if nx is None or w['word'][-1] in '.' or (w['word'][-1]==',' and len(L)>14) or len(L)+1+len(nx['word'])>32: out.append((cur[0]['frame_start'],min(w['frame_end']+6,nx['frame_start'] if nx else N),L)); cur=[]
        open(B+r"\\freefall_captions.srt",'w',encoding='utf-8').write('\\n'.join(f"{i+1}\\n{ts(a)} --> {ts(b)}\\n{l}\\n" for i,(a,b,l) in enumerate(out))); print(len(out),'lines'); sys.exit()
    if '--sheet' in sys.argv:
        dst=arg('--sheet'); fs=[int(x) for x in sys.argv[sys.argv.index('--sheet')+2].split(',')]; n=min(8,len(fs)); s=Image.new('RGB',(n*270,(len(fs)+n-1)//n*480))
        for i,f in enumerate(fs): im,ok=frame(f,True); im=draw(f,im).resize((270,480),Image.LANCZOS); ImageDraw.Draw(im).text((6,460),f"{f}{'' if ok else ' pv'}",font=F(15),fill=(255,255,0)); s.paste(im,(i%n*270,i//n*480))
        s.save(dst,quality=90); sys.exit()
    dst=sys.argv[1]; au=arg('--audio',B+r'\\freefall_vo_LOCKED.wav')
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',au,'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','16','-preset','slow','-profile:v','high','-level','4.2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-ar','48000','-t',f'{N/30:.5f}','-movflags','+faststart',dst],stdin=subprocess.PIPE)
    for f in range(1,N+1): p.stdin.write(draw(f,frame(f)[0]).tobytes())
    p.stdin.close(); sys.exit(p.wait())
'''
open('scripts/overlay_final.py','w',encoding='utf-8').write(head+body)
