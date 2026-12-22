import json,sys
d=json.load(open(sys.argv[1]))['videos']
def at(R,L,t):
    x=t/L*99; i=int(x); f=x-i
    if i>=99: return R[99]
    return R[i]*(1-f)+R[i+1]*f
rows=[]
for k,v in d.items():
    R,L=v['R'],v['len']
    if not R: continue
    r0=R[0]
    n=lambda t: at(R,L,t)/r0*100
    # worst 2-second window after 3 s (mid-video cliff), excluding last 2 s
    best=(0,0)
    t=3.0
    while t+2<=L-2:
        drop=at(R,L,t)-at(R,L,t+2)
        if drop>best[0]: best=(drop,t)
        t+=0.25
    end=at(R,L,L-2.5)-R[99]
    rows.append((v['stayed'],k,r0,n(1),n(2),n(3),n(5),n(10),R[99]/r0*100,best[1],best[0],end,v['pct']))
rows.sort(reverse=True)
print(f"{'reel':9} stay  R0   @1s  @2s  @3s  @5s @10s  end | cliff(2s window) | lastdrop  %viewed")
for s,k,r0,a,b,c,e,f,g,ct,cd,end,p in rows:
    print(f"{k:9} {s:4.1f} {r0:4d} {a:5.1f}{b:5.1f}{c:5.1f}{e:5.1f}{f:5.1f}{g:5.1f} | {ct:4.1f}s -{cd:4.1f} | -{end:4.1f}  {p}")
