"""Per-segment look + motion stats. usage: ref_segstats.py <root> start:end:name ..."""
import csv,sys,numpy as np
root=sys.argv[1]
m=list(csv.DictReader(open(f'{root}/motion.csv')));a=list(csv.DictReader(open(f'{root}/analysis.csv')))
f=lambda rows,k:np.array([float(r[k]) for r in rows])
dx,dy,z,inl=f(m,'dx_pct'),f(m,'dy_pct'),f(m,'zoom_pct'),f(m,'inlier')
mag=np.hypot(dx,dy)+abs(z)
print('frames moving (>0.3%/f):',(mag>0.3).mean().round(3),' (>1%/f):',(mag>1).mean().round(3))
L,S,C=f(a,'mean_lum'),f(a,'sat'),f(a,'crushed')
for s in sys.argv[2:]:
    s0,e0,n=s.split(':');i=slice(int(float(s0)*30),int(float(e0)*30))
    print(f'{n:16s} {float(s0):5.1f}-{float(e0):5.1f} luma {L[i].mean():.2f} sat {S[i].mean():.2f} crushed {C[i].mean()*100:4.1f}% moving {(mag[i]>0.3).mean():.2f}')
print('overall luma',L.mean().round(3),'sat',S.mean().round(3),'crushed',(C.mean()*100).round(1),'%')
