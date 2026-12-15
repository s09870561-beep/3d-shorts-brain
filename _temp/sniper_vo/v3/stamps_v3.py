import json,math,re,numpy as np,soundfile as sf,sys
sys.stdout.reconfigure(encoding='utf-8')
T=open(r'D:/3d shorts/sniper/vo_draft_v3.txt',encoding='utf-8').read().split()
S=[float(v) for v in """.02 .27 .56 .79 .93 1.12 1.42 2.14 2.42 2.55 2.82 3.17 3.61 4.31 4.40 4.56 4.85 5.05 5.29 5.57 5.86 6.29 6.74 6.91 7.49 7.64 7.80 7.98
8.83 8.93 9.08 9.38 9.57 9.93 10.13 10.27 10.915 11.0 11.17 11.38 11.59 11.86 12.55 12.93 13.07 13.16 13.43 14.10 14.37 14.86 15.30 15.42 15.58 15.84 16.16 16.42 16.76
17.515 17.77 18.525 18.64 19.02 19.26 19.53 19.73 20.04 20.24 21.13 21.46 22.09 22.32 22.47 22.75 23.02 23.38 23.72 24.04 24.25
24.855 25.725 25.84 26.08 26.68 26.79 27.25 27.59 27.83 28.07 28.30 28.91 29.17 29.815 30.42 30.89 30.98 31.32 31.88 32.09 32.88 33.22
34.11 34.24 34.45 34.72 35.39 35.50 36.28 36.48 36.62 36.73 36.80 37.40 37.50 37.55 37.88 38.22 38.54 38.85""".split()]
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
for e in (2.0,6.2,7.35,12.4,13.9,26.65,30.40,30.82,37.24):
    k=max(i for i in range(len(S)) if S[i]<e);assert e<=E[k]+.01;E[k]=e
used=0
for a,b in P[:-1]:
    k=max(i for i in range(len(S)) if S[i]<a);E[k]=a;used+=1
    d=S[k+1]-b;print(f'{a:.2f}-{b:.2f} {T[k]}|{T[k+1]} {d:+.3f}',end='  ')
    if abs(d)<.03:S[k+1]=b
print('\npauses',used,'of',len(P)-1)
R=[]
for w in (w for s in json.load(open('tight_whisper.json',encoding='utf-8'))['segments'] for w in s['words']):
    t=re.sub(r'\W','',w['word'])
    R+= [w['start'],(w['start']+w['end'])/2] if t in('2017','200') else [w['start']]
d=np.array(R)-np.array(S);print('vs Whisper: median late',np.median(d).round(3),'| >0.16 s:',[(T[i],round(d[i],2)) for i in range(len(d)) if abs(d[i])>.16])
fr=lambda t:int(math.floor(t*30+1e-9))+1;key=[re.sub(r'\W','',w).lower() for w in T]
B=[('B01','Threat: nine seconds, one tiny thing','this bullet hits'),('B02','Two miles away, faster than sound','it was fired'),('B03','Aimed at empty sky / Great Pyramid','but the rifle'),('B04','Gravity drop 200+ m','because gravity'),('B05','SIX seconds: wind 10 m','six seconds'),('B06','FOUR seconds: Earth turns','four seconds'),('B07','Impossible? Iraq 2017','impossible'),('B08','ONE second: all solved','one second'),('B09','Except YOU (quiet)','except you'),('B10','One step, it misses','you take one'),('B11','Hear the shot / already fired again (loop)','then you hear')]
idx=[];c=0
for _,_,p in B:
    p=p.split();c=next(i for i in range(c,len(key)) if key[i:i+len(p)]==p);idx.append(c)
beats=[]
for z,(b,i) in enumerate(zip(B,idx)):
    j=idx[z+1] if z+1<len(B) else len(T);fs=1 if z==0 else fr(S[i]);fe=fr(S[j])-1 if j<len(T) else N
    beats.append(dict(id=b[0],name=b[1],frame_start=fs,frame_end=fe,speech_end_frame=fr(E[j-1]),text=' '.join(T[i:j])));print(f'{b[0]} f{fs}-{fe} {(fe-fs+1)/30:.2f}s {beats[-1]["text"]}')
W=[dict(i=k,word=w,start=round(s,3),end=round(e,3),frame_start=fr(s),frame_end=fr(e)) for k,(w,s,e) in enumerate(zip(T,S,E))];assert all(w['start']<w['end']<=w2['start']+1e-6 for w,w2 in zip(W,W[1:]))
json.dump(dict(audio=r'D:\3d shorts\sniper\sniper_vo_v3_LOCKED.wav',script=r'sniper\vo_draft_v3.txt',fps=30,frame_rule='frame = floor(t*30)+1',N=N,duration_s=M['duration_s'],speech_end_s=M['speech_end_s'],speech_end_frame=fr(M['speech_end_s']),loudness=dict(I_LUFS=M['I'],TP_dBTP=M['TP'],LRA_LU=M['LRA']),tempo=1.0,word_count=len(W),words=W,beats=beats,silences=[dict(start=round(a,3),end=round(b,3),frame_start=fr(a),frame_end=fr(b)) for a,b in P]),open('stamps.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)
cum=0
for a,b,c,c0 in M['edits']:
    t=c0-cum;cum+=c;s=x[int((t-.012)*sr):int((t+.012)*sr)];print(f'join {t:.2f}s {20*np.log10(np.sqrt((s**2).mean())+1e-9):.0f}dB',end=' | ')
print(f'\noverall {len(T)/M["speech_end_s"]:.2f} w/s')
