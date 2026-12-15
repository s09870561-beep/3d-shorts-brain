# v2 captions + clock for the hook and the miss -> previews/v2_overlay.ass (full timeline times)
src=open(r"D:\3d shorts\sniper\scripts\overlay.py",encoding="utf8").read(); src=src.replace("t=max(0,(f-1)/30)+.002; cs=int(round(t*100))","cs=max(0,math.ceil((f-1)/30*100-1e-6)-1)"); exec(src.split("# countdown")[0])   # events start just before their frame
K=[(34,9.0),(43,9.0),(129,8.2),(987,.6),(1023,.2)]
def clk(f):
    for (a,x),(b,y) in zip(K,K[1:]):
        if a<=f<=b: return x+(y-x)*(f-a)/(b-a)
def slam(x,y,s,size,a,b):
    add(4,a,b,"Sh",rf"{{\an5\blur10\pos({x+4},{y+8})\fs{size}\fscx230\fscy230\alpha&HFF&\t(0,70,\fscx94\fscy94\alpha&H70&)\t(70,150,\fscx100\fscy100)}}{s}")
    add(5,a,b,"Cap",rf"{{\an5\pos({x},{y})\fs{size}\fscx230\fscy230\alpha&H80&\t(0,70,\fscx94\fscy94\alpha&H00&)\t(70,150,\fscx100\fscy100)}}{s}")
slam(540,300,"9.0",150,34,43)
# the clock digits sit in fixed cells so they never jitter
def digits(v,f,g,c):
    a,b=f"{v:.1f}".split(".")
    for s,x in ((a,497),(".",541),(b,585)): txt(f,g,x,300,s,150,c,False)
for lo,hi in ((43,130),(987,1024)):
    f=lo
    while f<hi:
        g=f+1
        while g<hi and f"{clk(g):.1f}"==f"{clk(f):.1f}": g+=1
        digits(clk(f),f,g,COR if clk(f)<=1 else "FFFFFF"); f=g
txt(37,130,540,398,"SECONDS",46,"FFFFFF",False); txt(987,1024,540,398,"SECONDS",46,"FFFFFF",False)
exec(src[src.index('H=r"""'):src.rindex('open(R+r"')]); open(R+r"\previews\v2_overlay.ass","w",encoding="utf-8-sig").write(H+"\n".join(ev)+"\n"); print(len(ev))
