# v2 captions, clock and measured labels for the whole reel -> previews/v2_full.ass
src=open(r"D:\3d shorts\sniper\scripts\overlay.py",encoding="utf8").read(); src=src.replace("t=max(0,(f-1)/30)+.002; cs=int(round(t*100))","cs=max(0,math.ceil((f-1)/30*100-1e-6)-1)"); exec(src.split("# countdown")[0])
AN=json.load(open(R+r"\previews\v2_anchors.json"))
# clock: (first frame, end frame, value at start, value at end, slam length)
CL=[(34,130,9.0,8.2,9),(424,526,7.0,6.1,9),(526,635,6.0,4.1,9),(635,746,4.0,3.0,9),(868,987,1.0,.6,9),(987,1024,.6,.2,0)]
def slam(x,y,s,size,a,b,c="FFFFFF"):
    c=c[4:6]+c[2:4]+c[0:2]
    add(4,a,b,"Sh",rf"{{\an5\blur10\pos({x+4},{y+8})\fs{size}\fscx230\fscy230\alpha&HFF&\t(0,70,\fscx94\fscy94\alpha&H70&)\t(70,150,\fscx100\fscy100)}}{s}")
    add(5,a,b,"Cap",rf"{{\an5\pos({x},{y})\fs{size}\1c&H{c}&\fscx230\fscy230\alpha&H80&\t(0,70,\fscx94\fscy94\alpha&H00&)\t(70,150,\fscx100\fscy100)}}{s}")
def digits(v,f,g,c):
    a,b=f"{v:.1f}".split(".")
    for s,x in ((a,497),(".",541),(b,585)): txt(f,g,x,300,s,150,c,False)
for a,b,v0,v1,sl in CL:
    val=lambda f: v0 if f<a+sl else v0+(v1-v0)*(f-a-sl)/(b-1-a-sl); col=lambda v: COR if v<=1.0001 else "FFFFFF"; f=a
    if sl: slam(540,300,f"{v0:.1f}",150,a,a+sl,col(v0)); f=a+sl
    while f<b:
        g=f+1
        while g<b and f"{val(g):.1f}"==f"{val(f):.1f}": g+=1
        digits(val(f),f,g,col(val(f))); f=g
    txt(a+(3 if sl and a in (34,424,868) else 0),b,540,398,"SECONDS",46,"FFFFFF",False)
# measured labels, each on its word
txt(403,424,540,300,"139 m",140,YEL); txt(403,424,540,398,"GREAT PYRAMID",46,"FFFFFF")
txt(500,526,350,880,"200+ m",120,YEL)
x,y=AN["ten:615"]; txt(602,635,round(x*1080),round(y*1920)-95,"10 m",120,YEL)
txt(783,836,540,300,"2017",150,"FFFFFF",True); txt(804,836,540,398,"CANADIAN SNIPER",46,"FFFFFF",True)
txt(843,868,540,300,"3,540 m",150,YEL)
exec(src[src.index('H=r"""'):src.rindex('open(R+r"')]); open(R+r"\previews\v2_full.ass","w",encoding="utf-8-sig").write(H+"\n".join(ev)+"\n"); print(len(ev))
