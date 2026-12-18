import re,sys
s=open("beesting/audio/mix_beesting.py",encoding="utf8").read()
s+='''
ph1=lambda z:ste(flt(z.mean(1),'band',[300,7000]),int(.06*SR))
V=ph1(vo);M_=ph1(mu);X=ph1(he+fx+wh);vp=np.percentile(V,95)
for n,f in dict(sting=5,rip=41,tick1=77,tick10=347,tick16=527,tick19=647,zero=677,muscle=208,saw=326,plunge=362,pump=458,scent=491,banana=515,swarm=560,target=595,flyby=624,scrape=666,wipe=739,bee_held=745,pop1=765,pop40=792,seventy=811,nodiff=851,pluck2=881,throw=931,pinch=944,out=962,rewind=985,fast=1000,zero2=1021,bee2=1080).items():
    a=slice(S(max(1,f-3)),S(min(1099,f+7)));g=lambda Z:round(20*np.log10(Z[a].max()/vp),1);print(f"{n:9s} f{f:4d} voice {g(V):6} fx {g(X):6} music {g(M_):6}")
'''
exec(compile(s,"m","exec"))
