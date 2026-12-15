import json,math,re,numpy as np,soundfile as sf,sys
sys.stdout.reconfigure(encoding='utf-8')
T=open(r'D:/3d shorts/dragon/vo_clean.txt',encoding='utf-8').read().split()
S=[float(v) for v in """.02 .22 .28 1.10 1.38 1.70 2.24 2.37 2.49 2.68 3.72 4.05 4.12 4.50 4.93 5.26
5.98 6.34 6.62 7.23 7.53 7.72 8.17 8.29 8.66 8.80 8.95 9.56 9.65 9.89 10.02 10.11 10.19 10.81 11.25
11.88 12.06 12.17 12.40 12.64 12.97 13.39 13.51 13.66 14.33 14.42 14.51 14.86 15.19 15.80 16.03 16.15
16.815 17.00 17.24 17.55 17.92 18.64 18.73 19.27 19.63 19.885 20.14 20.35
20.955 21.08 21.805 21.99 22.24 23.005 23.42 23.57 23.79 23.97 24.09
24.845 25.02 25.18 25.84 26.32 26.40 26.92 26.98 27.64 27.91 28.28 28.69 28.80 29.645 29.88 30.725 31.22 31.64
32.45 32.58 32.72 33.40 33.48 33.825 33.91 34.30 34.37 34.455 35.315 35.39 35.78 36.17 36.945 37.09 37.26""".split()]
print(len(T),len(S));assert len(T)==len(S) and all(a<b for a,b in zip(S,S[1:]))
M=json.load(open('tight_meta.json'));N=M['N'];x,sr=sf.read('tight.wav');assert len(x)==N*1600
h=240;n=len(x)//h;db=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-9)
P=[];i=0;q=db<-42
while i<n:
    if q[i]:
        j=i
        while j<n and q[j]:j+=1
        if (j-i)*.005>=.13:P.append((i*.005,j*.005))
        i=j
    else:i+=1
E=S[1:]+[M['speech_end_s']]
for e in (.87,2.15,15.725,19.80,23.35,25.635,27.45,31.135):
    k=max(i for i in range(len(S)) if S[i]<e);assert e<=E[k]+.01;E[k]=e
used=0
for a,b in P[:-1]:
    k=max(i for i in range(len(S)) if S[i]<a);E[k]=a;used+=1
    d=S[k+1]-b;print(f'{a:.2f}-{b:.2f} {T[k]}|{T[k+1]} {d:+.3f}',end='  ')
    if abs(d)<.03:S[k+1]=b
print('\npauses',used,'of',len(P)-1)
R=[w['s'] for w in json.load(open('tight_whisper.json'))]
d=np.array(R)-np.array(S);print('vs Whisper: median late',np.median(d).round(3),'| >0.16 s:',[(T[i],round(d[i],2)) for i in range(len(d)) if abs(d[i])>.16])
fr=lambda t:int(math.floor(t*30+1e-9))+1;key=[re.sub(r'\W','',w).lower() for w in T]
B=[('B01','Breathe fire once, head explodes',"youre a dragon"),('B02','One real animal (tease)','unless you copy'),('B03','Two liquids, ignite on touch','never store fire'),('B04','Mix in mouth: goodbye, face','but mix them'),('B05','Armored chamber grows','so you grow'),('B06','Blast shoots backward into fuel','but the blast'),('B07','One soft flap, door slams shut','so add one'),('B08','Safe one second, then cook inside','youre safe for'),('B09','Pulse: hundreds a second, cold fuel','so you pulse'),('B10','Now breathe: one perfect flame','now breathe one'),('B11','Beetle reveal','and that animal'),('B12','Boiling chemicals from its butt (loop)','it fires boiling')]
idx=[];c=0
for _,_,p in B:
    p=p.split();c=next(i for i in range(c,len(key)) if key[i:i+len(p)]==p);idx.append(c)
beats=[]
for z,(b,i) in enumerate(zip(B,idx)):
    j=idx[z+1] if z+1<len(B) else len(T);fs=1 if z==0 else fr(S[i]);fe=fr(S[j])-1 if j<len(T) else N
    beats.append(dict(id=b[0],name=b[1],frame_start=fs,frame_end=fe,speech_end_frame=fr(E[j-1]),text=' '.join(T[i:j])));print(f'{b[0]} f{fs}-{fe} {(fe-fs+1)/30:.2f}s {beats[-1]["text"]}')
W=[dict(i=k,word=w,start=round(s,3),end=round(e,3),frame_start=fr(s),frame_end=fr(e)) for k,(w,s,e) in enumerate(zip(T,S,E))];assert all(w['start']<w['end']<=w2['start']+1e-6 for w,w2 in zip(W,W[1:]))
json.dump(dict(audio=r'D:\3d shorts\dragon\dragon_vo_LOCKED.wav',script=r'dragon\vo_clean.txt',fps=30,frame_rule='frame = floor(t*30)+1',N=N,duration_s=M['duration_s'],speech_end_s=M['speech_end_s'],speech_end_frame=fr(M['speech_end_s']),loudness=dict(I_LUFS=M['I'],TP_dBTP=M['TP'],LRA_LU=M['LRA']),tempo=1.0,word_count=len(W),words=W,beats=beats,silences=[dict(start=round(a,3),end=round(b,3),frame_start=fr(a),frame_end=fr(b)) for a,b in P]),open('stamps.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)
cum=0
for a,b,c,c0 in M['edits']:
    t=c0-cum;cum+=c;s=x[int((t-.012)*sr):int((t+.012)*sr)];print(f'join {t:.2f}s {20*np.log10(np.sqrt((s**2).mean())+1e-9):.0f}dB',end=' | ')
print(f'\noverall {len(T)/M["speech_end_s"]:.2f} w/s')
